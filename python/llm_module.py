"""
LLM Module for AVA Voice Assistant
CPU-optimized quantized Llama-3.2-1B-Instruct integration
Optimized for 8GB systems with memory-efficient inference
"""
import logging
import asyncio
import gc
import time
import threading
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass
from enum import Enum
import json
import re
from datetime import datetime, timedelta

import torch
from transformers import (
    AutoTokenizer, 
    AutoModelForCausalLM, 
    BitsAndBytesConfig,
    GenerationConfig
)
import psutil
import os
from config import get_config

# Google Gemini support
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    logger.warning("Google Gemini not available. Install with: pip install google-generativeai")

# Configure logging
logger = logging.getLogger(__name__)

# Load configuration
config = get_config()

class IntentType(Enum):
    """Supported intent types"""
    APP_LAUNCH = "app_launch"
    WEB_SEARCH = "web_search"
    EMAIL_DRAFT = "email_draft"
    CALENDAR_EVENT = "calendar_event"
    UNKNOWN = "unknown"

@dataclass
class Intent:
    """Intent classification result"""
    type: IntentType
    confidence: float
    parameters: Dict[str, Any]
    raw_text: str
    processing_time: float = 0.0

@dataclass
class LLMResponse:
    """LLM response structure"""
    text: str
    intent: Optional[Intent] = None
    processing_time: float = 0.0
    memory_usage_mb: float = 0.0

class LLMProcessingError(Exception):
    """Exception for LLM processing errors"""
    pass

class LLMModule:
    """
    CPU-optimized LLM module using quantized Llama-3.2-1B-Instruct
    Features:
    - Lazy loading and model caching
    - Memory management with automatic unloading
    - Intent parsing optimized for low-resource environments
    - Parameter extraction with lightweight prompts
    """
    
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self._model_loaded = False
        self._last_used = None
        self._lock = threading.Lock()
        self._model_path = r"D:\AVA\Llama-3.2-1B-Instruct"
        self._max_memory_mb = config["memory"]["max_llm_memory_mb"]
        self._idle_timeout = config["memory"]["model_idle_timeout_minutes"]
        self._generation_config = None
        
        # Gemini configuration
        self._use_gemini = config.get("llm", {}).get("use_gemini", False)
        self._gemini_model = None
        self._gemini_api_key = os.getenv("GEMINI_API_KEY")
        
        if self._use_gemini:
            if not GEMINI_AVAILABLE:
                logger.warning("Gemini requested but google-generativeai not installed. Run: pip install google-generativeai")
                self._use_gemini = False
            elif not self._gemini_api_key:
                logger.warning("Gemini requested but GEMINI_API_KEY not set in environment")
                self._use_gemini = False
            else:
                self._initialize_gemini()
                logger.info("Using Google Gemini for LLM processing")
        
        if not self._use_gemini:
            logger.info("Using local Llama model for LLM processing")
        
        # Enhanced intent parsing patterns for comprehensive coverage
        self._intent_patterns = {
            IntentType.APP_LAUNCH: [
                # Basic patterns
                r"open\s+(\w+)",
                r"launch\s+(\w+)", 
                r"start\s+(\w+)",
                r"run\s+(\w+)",
                # Natural language variations
                r"(?:can you |please |could you )?open\s+(?:the\s+)?(\w+)(?:\s+(?:app|application))?",
                r"(?:can you |please |could you )?launch\s+(?:the\s+)?(\w+)(?:\s+(?:app|application))?",
                r"(?:can you |please |could you )?start\s+(?:the\s+)?(\w+)(?:\s+(?:app|application))?",
                r"(?:i want to |i need to |help me )?open\s+(?:my\s+)?(\w+)",
                r"(?:i want to |i need to |help me )?use\s+(\w+)"
            ],
            IntentType.WEB_SEARCH: [
                # Basic patterns
                r"search\s+(google|wikipedia)\s+for\s+(.+)",
                r"google\s+(.+)",
                r"wikipedia\s+(.+)",
                r"look\s+up\s+(.+)",
                # Natural language variations
                r"(?:can you |please |could you )?search\s+(?:for\s+)?(.+?)(?:\s+on\s+(google|wikipedia))?",
                r"(?:can you |please |could you )?find\s+(?:information about\s+)?(.+?)(?:\s+on\s+(google|wikipedia))?",
                r"(?:i want to |i need to |help me )?(?:search for|look up|find)\s+(.+?)(?:\s+on\s+(google|wikipedia))?",
                r"what(?:'s| is)\s+(.+)",
                r"tell me about\s+(.+)",
                r"(?:i want to |i need to )?learn about\s+(.+)"
            ],
            IntentType.EMAIL_DRAFT: [
                # Basic patterns - now supports names and email addresses
                r"draft\s+email\s+to\s+([^\s]+)(?:\s+about\s+(.+))?",
                r"compose\s+email\s+to\s+([^\s]+)(?:\s+about\s+(.+))?", 
                r"write\s+email\s+to\s+([^\s]+)(?:\s+about\s+(.+))?",
                # Natural language variations with names
                r"(?:can you |please |could you )?(?:draft|compose|write)\s+(?:an\s+)?email\s+to\s+([^\s]+)(?:\s+about\s+(.+))?",
                r"(?:i want to |i need to |help me )?(?:send|write)\s+(?:an\s+)?email\s+to\s+([^\s]+)(?:\s+about\s+(.+))?",
                r"email\s+([^\s]+)(?:\s+about\s+(.+))?",
                # Support for full names (two words)
                r"draft\s+email\s+to\s+([a-zA-Z]+\s+[a-zA-Z]+)(?:\s+about\s+(.+))?",
                r"compose\s+email\s+to\s+([a-zA-Z]+\s+[a-zA-Z]+)(?:\s+about\s+(.+))?",
                r"write\s+email\s+to\s+([a-zA-Z]+\s+[a-zA-Z]+)(?:\s+about\s+(.+))?"
            ],
            IntentType.CALENDAR_EVENT: [
                # Basic patterns
                r"schedule\s+(?:(?:a|an)\s+)?(?:meeting\s+)?(.+?)\s+(?:on\s+|for\s+)?(.+?)\s+at\s+(.+)",
                r"create\s+(?:(?:a|an)\s+)?(?:meeting\s+)?(.+?)\s+(?:on\s+|for\s+)?(.+?)\s+at\s+(.+)",
                r"book\s+(?:(?:a|an)\s+)?(?:meeting\s+)?(.+?)\s+(?:on\s+|for\s+)?(.+?)\s+at\s+(.+)",
                # Natural language variations
                r"(?:can you |please |could you )?schedule\s+(?:(?:a|an)\s+)?(.+?)\s+(?:on\s+|for\s+)?(.+?)\s+at\s+(.+)",
                r"(?:i want to |i need to |help me )?(?:schedule|set up|arrange)\s+(?:(?:a|an)\s+)?(.+?)\s+(?:on\s+|for\s+)?(.+?)\s+at\s+(.+)",
                r"(?:add|create)\s+(?:(?:a|an)\s+)?(?:meeting|appointment|event)\s+(.+?)\s+(?:on\s+|for\s+)?(.+?)\s+at\s+(.+)"
            ]
        }
        
        # Start background cleanup task
        self._cleanup_task = None
        self._start_cleanup_task()
    
    def _initialize_gemini(self):
        """Initialize Google Gemini AI"""
        try:
            genai.configure(api_key=self._gemini_api_key)
            self._gemini_model = genai.GenerativeModel('gemini-pro')
            logger.info("Google Gemini initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini: {e}")
            self._use_gemini = False
    
    def _start_cleanup_task(self):
        """Start background task for automatic model cleanup"""
        async def cleanup_loop():
            while True:
                await asyncio.sleep(60)  # Check every minute
                if self._should_unload_model():
                    await self._unload_model()
        
        try:
            loop = asyncio.get_event_loop()
            self._cleanup_task = loop.create_task(cleanup_loop())
        except RuntimeError:
            # No event loop running, will start when needed
            pass
    
    def _should_unload_model(self) -> bool:
        """Check if model should be unloaded due to inactivity"""
        if not self._model_loaded or not self._last_used:
            return False
        
        idle_time = time.time() - self._last_used
        return idle_time > (self._idle_timeout * 60)
    
    def _get_memory_usage(self) -> float:
        """Get current memory usage in MB"""
        process = psutil.Process()
        return process.memory_info().rss / (1024 * 1024)
    
    def _check_memory_availability(self) -> bool:
        """Check if enough memory is available for model loading"""
        memory = psutil.virtual_memory()
        available_mb = memory.available / (1024 * 1024)
        return available_mb > self._max_memory_mb
    
    async def _load_model(self) -> bool:
        """Load the quantized Llama model with memory optimization"""
        if self._model_loaded:
            return True
        
        with self._lock:
            if self._model_loaded:  # Double-check after acquiring lock
                return True
            
            try:
                logger.info("Loading quantized Llama-3.2-1B-Instruct model...")
                start_time = time.time()
                
                # Check memory availability
                if not self._check_memory_availability():
                    raise LLMProcessingError(
                        f"Insufficient memory for model loading. Need {self._max_memory_mb}MB available."
                    )
                
                # Configure quantization for CPU inference
                quantization_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_compute_dtype=torch.float32,
                    bnb_4bit_quant_type="fp4",
                    bnb_4bit_use_double_quant=False,
                    llm_int8_enable_fp32_cpu_offload=True
                )
                
                # Load tokenizer
                logger.info("Loading tokenizer...")
                self.tokenizer = AutoTokenizer.from_pretrained(
                    self._model_path,
                    local_files_only=True,
                    trust_remote_code=False
                )
                
                # Ensure pad token is set
                if self.tokenizer.pad_token is None:
                    self.tokenizer.pad_token = self.tokenizer.eos_token
                
                # Load model with CPU optimization
                logger.info("Loading model with quantization...")
                self.model = AutoModelForCausalLM.from_pretrained(
                    self._model_path,
                    local_files_only=True,
                    device_map="cpu",
                    trust_remote_code=False,
                    low_cpu_mem_usage=True
                )
                
                # Configure generation parameters for efficiency
                self._generation_config = GenerationConfig(
                    max_new_tokens=150,
                    temperature=0.7,
                    top_p=0.9,
                    do_sample=True,
                    pad_token_id=self.tokenizer.pad_token_id,
                    eos_token_id=self.tokenizer.eos_token_id,
                    use_cache=True
                )
                
                # Set model to evaluation mode
                self.model.eval()
                
                # Force garbage collection
                gc.collect()
                
                self._model_loaded = True
                self._last_used = time.time()
                
                load_time = time.time() - start_time
                memory_usage = self._get_memory_usage()
                
                logger.info(f"Model loaded successfully in {load_time:.2f}s, using {memory_usage:.1f}MB")
                return True
                
            except Exception as e:
                logger.error(f"Failed to load model: {e}")
                await self._cleanup_failed_load()
                raise LLMProcessingError(f"Model loading failed: {e}")
    
    async def _cleanup_failed_load(self):
        """Clean up after failed model loading"""
        self.model = None
        self.tokenizer = None
        self._model_loaded = False
        gc.collect()
    
    async def _unload_model(self):
        """Unload model to free memory"""
        with self._lock:
            if not self._model_loaded:
                return
            
            logger.info("Unloading LLM model to free memory...")
            
            self.model = None
            self.tokenizer = None
            self._generation_config = None
            self._model_loaded = False
            self._last_used = None
            
            # Force garbage collection
            gc.collect()
            
            logger.info("LLM model unloaded successfully")
    
    def _parse_intent_with_patterns(self, text: str) -> Intent:
        """Parse intent using regex patterns (fast fallback)"""
        text_lower = text.lower().strip()
        
        for intent_type, patterns in self._intent_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, text_lower)
                if match:
                    parameters = {}
                    
                    if intent_type == IntentType.APP_LAUNCH:
                        parameters["app"] = match.group(1)
                    
                    elif intent_type == IntentType.WEB_SEARCH:
                        if len(match.groups()) == 2:
                            parameters["engine"] = match.group(1)
                            parameters["query"] = match.group(2)
                        else:
                            parameters["engine"] = "google"
                            parameters["query"] = match.group(1)
                    
                    elif intent_type == IntentType.EMAIL_DRAFT:
                        parameters["recipient"] = match.group(1)
                        if len(match.groups()) > 1 and match.group(2):
                            parameters["context"] = match.group(2)
                    
                    elif intent_type == IntentType.CALENDAR_EVENT:
                        parameters["title"] = match.group(1)
                        parameters["date"] = match.group(2)
                        parameters["time"] = match.group(3)
                    
                    return Intent(
                        type=intent_type,
                        confidence=0.8,  # Pattern matching confidence
                        parameters=parameters,
                        raw_text=text
                    )
        
        return Intent(
            type=IntentType.UNKNOWN,
            confidence=0.0,
            parameters={},
            raw_text=text
        )
    
    async def _parse_intent_with_llm(self, text: str) -> Intent:
        """Parse intent using LLM (more accurate but slower)"""
        
        # Use Gemini if available and configured
        if self._use_gemini and self._gemini_model:
            return await self._parse_intent_with_gemini(text)
        
        # Otherwise use local Llama model
        if not self._model_loaded:
            await self._load_model()
        
        # Lightweight prompt optimized for 1B model
        prompt = f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>

You are a voice assistant intent classifier. Classify the user's command into one of these categories:
- app_launch: opening applications (e.g., "open Notion")
- web_search: searching web (e.g., "search Google for weather")
- email_draft: composing emails (e.g., "draft email to john@example.com")
- calendar_event: scheduling meetings (e.g., "schedule meeting tomorrow at 2 PM")
- unknown: if unclear

Respond with only: INTENT_TYPE|parameter1=value1|parameter2=value2

<|eot_id|><|start_header_id|>user<|end_header_id|>

{text}<|eot_id|><|start_header_id|>assistant<|end_header_id|>

"""
        
        try:
            # Tokenize input
            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True
            )
            
            # Generate response
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    generation_config=self._generation_config,
                    pad_token_id=self.tokenizer.pad_token_id
                )
            
            # Decode response
            response = self.tokenizer.decode(
                outputs[0][inputs['input_ids'].shape[1]:],
                skip_special_tokens=True
            ).strip()
            
            # Parse LLM response
            return self._parse_llm_response(response, text)
            
        except Exception as e:
            logger.error(f"Local LLM intent parsing failed: {e}")
            # Fallback to pattern matching
            return self._parse_intent_with_patterns(text)
    
    async def _parse_intent_with_gemini(self, text: str) -> Intent:
        """Parse intent using Google Gemini"""
        prompt = f"""You are a voice assistant intent classifier. Classify this user command into one of these categories:

Categories:
- app_launch: opening applications (e.g., "open Notion", "launch Chrome")
- web_search: searching web (e.g., "search Google for weather", "look up Python tutorials")
- email_draft: composing emails (e.g., "draft email to john@example.com about meeting")
- calendar_event: scheduling meetings (e.g., "schedule meeting tomorrow at 2 PM")
- unknown: if unclear or doesn't match above categories

User command: "{text}"

Respond with only: INTENT_TYPE|parameter1=value1|parameter2=value2

Examples:
- "open Spotify" → app_launch|app=Spotify
- "search Google for weather" → web_search|engine=Google|query=weather
- "draft email to john@example.com about project" → email_draft|recipient=john@example.com|subject=project
- "schedule meeting tomorrow at 2 PM" → calendar_event|title=meeting|date=tomorrow|time=2 PM
"""
        
        try:
            response = await asyncio.to_thread(
                self._gemini_model.generate_content, prompt
            )
            
            # Parse Gemini response
            gemini_text = response.text.strip()
            logger.debug(f"Gemini response: {gemini_text}")
            
            return self._parse_llm_response(gemini_text, text)
            
        except Exception as e:
            logger.error(f"Gemini intent parsing failed: {e}")
            # Fallback to pattern matching
            return self._parse_intent_with_patterns(text)
    
    def _parse_llm_response(self, response: str, original_text: str) -> Intent:
        """Parse LLM response into Intent object"""
        try:
            parts = response.split('|')
            intent_type_str = parts[0].strip().lower()
            
            # Map string to enum
            intent_type = IntentType.UNKNOWN
            for it in IntentType:
                if it.value == intent_type_str:
                    intent_type = it
                    break
            
            # Parse parameters
            parameters = {}
            for part in parts[1:]:
                if '=' in part:
                    key, value = part.split('=', 1)
                    parameters[key.strip()] = value.strip()
            
            return Intent(
                type=intent_type,
                confidence=0.9,  # LLM confidence
                parameters=parameters,
                raw_text=original_text
            )
            
        except Exception as e:
            logger.error(f"Failed to parse LLM response: {e}")
            return Intent(
                type=IntentType.UNKNOWN,
                confidence=0.0,
                parameters={},
                raw_text=original_text
            )
    
    async def parse_intent(self, text: str, use_llm: bool = True) -> Intent:
        """
        Parse user intent from text
        Args:
            text: User input text
            use_llm: Whether to use LLM for parsing (fallback to patterns if False)
        """
        start_time = time.time()
        
        try:
            self._last_used = time.time()
            
            # Always try pattern matching first (fast and reliable)
            pattern_intent = self._parse_intent_with_patterns(text)
            
            # If pattern matching found a match, use it (even if use_llm=True)
            if pattern_intent.type != IntentType.UNKNOWN:
                pattern_intent.processing_time = time.time() - start_time
                logger.info(f"Intent resolved by pattern matching: {pattern_intent.type.value}")
                return pattern_intent
            
            # Only use LLM/Gemini for truly unknown/complex queries
            if use_llm:
                logger.info("Pattern matching failed, falling back to LLM/Gemini...")
                llm_intent = await self._parse_intent_with_llm(text)
                llm_intent.processing_time = time.time() - start_time
                return llm_intent
            
            # Return unknown if no LLM fallback requested
            pattern_intent.processing_time = time.time() - start_time
            return pattern_intent
            
        except Exception as e:
            logger.error(f"Intent parsing failed: {e}")
            return Intent(
                type=IntentType.UNKNOWN,
                confidence=0.0,
                parameters={},
                raw_text=text,
                processing_time=time.time() - start_time
            )
    
    async def generate_response(self, intent: Intent, context: Dict[str, Any] = None) -> LLMResponse:
        """
        Generate contextual response based on intent
        Args:
            intent: Parsed intent
            context: Additional context for response generation
        """
        start_time = time.time()
        memory_before = self._get_memory_usage()
        
        try:
            self._last_used = time.time()
            
            # Use templates for known intents (fast), Gemini only for unknown intents
            if intent.type != IntentType.UNKNOWN:
                response_text = self._generate_template_response(intent)
                logger.info(f"Response generated by template for {intent.type.value}")
            elif self._use_gemini and self._gemini_model:
                response_text = await self._generate_response_with_gemini(intent, context)
                logger.info("Response generated by Gemini for unknown intent")
            else:
                response_text = self._generate_template_response(intent)
            
            processing_time = time.time() - start_time
            memory_after = self._get_memory_usage()
            
            return LLMResponse(
                text=response_text,
                intent=intent,
                processing_time=processing_time,
                memory_usage_mb=memory_after - memory_before
            )
            
        except Exception as e:
            logger.error(f"Response generation failed: {e}")
            return LLMResponse(
                text="I encountered an error processing your request.",
                intent=intent,
                processing_time=time.time() - start_time,
                memory_usage_mb=0.0
            )
    
    def _generate_template_response(self, intent: Intent) -> str:
        """Generate template-based response with natural variations"""
        import random
        
        if intent.type == IntentType.APP_LAUNCH:
            app_name = intent.parameters.get("app", "application")
            responses = [
                f"Opening {app_name} for you now.",
                f"Sure! Launching {app_name}.",
                f"Starting {app_name} right away.",
                f"Got it! Opening {app_name}."
            ]
            return random.choice(responses)
        
        elif intent.type == IntentType.WEB_SEARCH:
            engine = intent.parameters.get("engine", "Google")
            query = intent.parameters.get("query", "your search")
            responses = [
                f"Searching {engine} for {query}...",
                f"I'll look up {query} on {engine} for you.",
                f"Finding information about {query} on {engine}.",
                f"Let me search {engine} for {query}."
            ]
            return random.choice(responses)
        
        elif intent.type == IntentType.EMAIL_DRAFT:
            recipient = intent.parameters.get("recipient", "recipient")
            subject = intent.parameters.get("subject", intent.parameters.get("context", ""))
            if subject:
                responses = [
                    f"Drafting an email to {recipient} about {subject}.",
                    f"I'll compose an email to {recipient} regarding {subject}.",
                    f"Creating an email for {recipient} about {subject}."
                ]
            else:
                responses = [
                    f"Drafting an email to {recipient}.",
                    f"I'll compose an email to {recipient} for you.",
                    f"Creating a new email for {recipient}."
                ]
            return random.choice(responses)
        
        elif intent.type == IntentType.CALENDAR_EVENT:
            title = intent.parameters.get("title", "meeting")
            date = intent.parameters.get("date", "the specified date")
            time_str = intent.parameters.get("time", "the specified time")
            responses = [
                f"Scheduling {title} on {date} at {time_str}.",
                f"I'll set up {title} for {date} at {time_str}.",
                f"Creating a calendar event for {title} on {date} at {time_str}.",
                f"Got it! Booking {title} for {date} at {time_str}."
            ]
            return random.choice(responses)
        
        else:
            responses = [
                "I'm not sure how to help with that. Could you please rephrase your request?",
                "I didn't quite understand that. Can you try asking in a different way?",
                "I'm not familiar with that command. Could you be more specific?",
                "Sorry, I don't know how to handle that request. Can you try rephrasing it?"
            ]
            return random.choice(responses)
    
    async def _generate_response_with_gemini(self, intent: Intent, context: Dict[str, Any] = None) -> str:
        """Generate natural response using Gemini"""
        prompt = f"""You are AVA, a helpful voice assistant. Generate a natural, conversational response for this user request.

Intent: {intent.type.value}
Parameters: {intent.parameters}
Original request: "{intent.raw_text}"
Context: {context or {}}

Guidelines:
- Be conversational and friendly
- Confirm what you're doing
- Keep responses concise (1-2 sentences)
- Sound natural, not robotic

Examples:
- For app launch: "Sure! I'm opening Spotify for you now."
- For web search: "I'll search Google for weather information right away."
- For email: "I'm drafting an email to john@example.com about the project meeting."
- For calendar: "Perfect! I'm scheduling your meeting for tomorrow at 2 PM."

Generate response:"""
        
        try:
            response = await asyncio.to_thread(
                self._gemini_model.generate_content, prompt
            )
            
            gemini_response = response.text.strip()
            logger.debug(f"Gemini response: {gemini_response}")
            
            return gemini_response
            
        except Exception as e:
            logger.error(f"Gemini response generation failed: {e}")
            # Fallback to template response
            return self._generate_template_response(intent)
    
    async def extract_parameters(self, text: str, intent_type: IntentType) -> Dict[str, Any]:
        """
        Extract parameters from text for specific intent type
        Args:
            text: User input text
            intent_type: Target intent type for parameter extraction
        """
        try:
            self._last_used = time.time()
            
            # Use pattern matching for parameter extraction (efficient)
            if intent_type in self._intent_patterns:
                for pattern in self._intent_patterns[intent_type]:
                    match = re.search(pattern, text.lower())
                    if match:
                        parameters = {}
                        groups = match.groups()
                        
                        if intent_type == IntentType.APP_LAUNCH:
                            parameters["app"] = groups[0] if groups else ""
                        
                        elif intent_type == IntentType.WEB_SEARCH:
                            if len(groups) >= 2:
                                parameters["engine"] = groups[0]
                                parameters["query"] = groups[1]
                            elif len(groups) == 1:
                                parameters["engine"] = "google"
                                parameters["query"] = groups[0]
                        
                        elif intent_type == IntentType.EMAIL_DRAFT:
                            parameters["recipient"] = groups[0] if groups else ""
                            if len(groups) > 1 and groups[1]:
                                parameters["context"] = groups[1]
                        
                        elif intent_type == IntentType.CALENDAR_EVENT:
                            if len(groups) >= 3:
                                parameters["title"] = groups[0]
                                parameters["date"] = groups[1]
                                parameters["time"] = groups[2]
                        
                        return parameters
            
            return {}
            
        except Exception as e:
            logger.error(f"Parameter extraction failed: {e}")
            return {}
    
    async def _generate_with_llm(self, prompt: str) -> str:
        """Generate text response using LLM for conversation"""
        try:
            if not self._model_loaded:
                await self._load_model()
            
            self._last_used = time.time()
            
            # Tokenize input
            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True
            )
            
            # Generate response with conversation-optimized settings
            generation_config = GenerationConfig(
                max_new_tokens=100,  # Shorter responses for conversation
                temperature=0.8,     # More creative for conversation
                top_p=0.9,
                top_k=50,
                repetition_penalty=1.1,
                do_sample=True,
                pad_token_id=self.tokenizer.pad_token_id,
                eos_token_id=self.tokenizer.eos_token_id
            )
            
            # Generate response
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    generation_config=generation_config
                )
            
            # Decode response
            response = self.tokenizer.decode(
                outputs[0][inputs['input_ids'].shape[1]:],
                skip_special_tokens=True
            ).strip()
            
            # Clean up response
            response = self._clean_conversation_response(response)
            
            return response
            
        except Exception as e:
            logger.error(f"LLM conversation generation failed: {e}")
            return ""
    
    def _clean_conversation_response(self, response: str) -> str:
        """Clean up LLM response for conversation"""
        # Remove common artifacts
        response = response.replace("User:", "").replace("AVA:", "").strip()
        
        # Remove repetitive patterns
        lines = response.split('\n')
        if lines:
            response = lines[0].strip()  # Take first line only
        
        # Limit length
        if len(response) > 200:
            response = response[:200].rsplit(' ', 1)[0] + "..."
        
        return response
    
    def get_status(self) -> Dict[str, Any]:
        """Get current LLM module status"""
        memory_usage = self._get_memory_usage()
        
        return {
            "model_loaded": self._model_loaded,
            "model_path": self._model_path,
            "memory_usage_mb": round(memory_usage, 2),
            "max_memory_mb": self._max_memory_mb,
            "last_used": self._last_used,
            "idle_timeout_minutes": self._idle_timeout,
            "supported_intents": [intent.value for intent in IntentType if intent != IntentType.UNKNOWN]
        }
    
    async def cleanup(self):
        """Clean up resources"""
        if self._cleanup_task and not self._cleanup_task.done():
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass
        
        await self._unload_model()

# Global LLM module instance
llm_module = LLMModule()
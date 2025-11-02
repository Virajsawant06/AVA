"""
FastAPI application and routing for AVA Voice Assistant
Optimized for 8GB systems with CPU-only inference
"""
import logging
import traceback
from contextlib import asynccontextmanager
from typing import Dict, Any, Optional, List

from fastapi import FastAPI, HTTPException, Request, status, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, ValidationError
import uvicorn
import psutil
import os
from datetime import datetime

from config import get_config, validate_system_requirements

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Load configuration
config = get_config()

# Custom exception classes
class AVAException(Exception):
    """Base exception for AVA system"""
    def __init__(self, message: str, error_code: str, recoverable: bool = True):
        self.message = message
        self.error_code = error_code
        self.recoverable = recoverable
        super().__init__(self.message)

class VoiceProcessingError(AVAException):
    """Exception for voice processing errors"""
    pass

class LLMProcessingError(AVAException):
    """Exception for LLM processing errors"""
    pass

class SystemResourceError(AVAException):
    """Exception for system resource issues"""
    pass

class EmailError(AVAException):
    """Exception for email operations"""
    pass

class CalendarError(AVAException):
    """Exception for calendar operations"""
    pass

# Response models
class HealthResponse(BaseModel):
    status: str
    message: str
    system_info: Dict[str, Any]
    memory_usage: Dict[str, float]
    timestamp: str

class ErrorResponse(BaseModel):
    success: bool = False
    error: Dict[str, Any]

class SuccessResponse(BaseModel):
    success: bool = True
    data: Optional[Dict[str, Any]] = None
    message: Optional[str] = None

# System monitoring utilities
def get_system_status() -> Dict[str, Any]:
    """Get current system status and resource usage"""
    try:
        memory = psutil.virtual_memory()
        cpu_percent = psutil.cpu_percent(interval=1)
        
        return {
            "cpu_usage_percent": cpu_percent,
            "memory_total_gb": round(memory.total / (1024**3), 2),
            "memory_available_gb": round(memory.available / (1024**3), 2),
            "memory_used_gb": round(memory.used / (1024**3), 2),
            "memory_percent": memory.percent,
            "cpu_count": psutil.cpu_count(),
            "python_process_memory_mb": round(psutil.Process().memory_info().rss / (1024**2), 2)
        }
    except Exception as e:
        logger.error(f"Error getting system status: {e}")
        return {"error": str(e)}

def check_memory_usage():
    """Check if memory usage is within acceptable limits"""
    memory = psutil.virtual_memory()
    available_gb = memory.available / (1024**3)
    
    if available_gb < 1.0:  # Less than 1GB available
        raise SystemResourceError(
            f"Low memory warning: Only {available_gb:.1f}GB available",
            "LOW_MEMORY_WARNING",
            recoverable=True
        )

# Application lifespan management
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application startup and shutdown"""
    # Startup
    logger.info("Starting AVA FastAPI server...")
    try:
        validate_system_requirements()
        logger.info("System requirements validated successfully")
    except Exception as e:
        logger.error(f"System validation failed: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down AVA FastAPI server...")

# Create FastAPI application
app = FastAPI(
    title="AVA Voice Assistant API",
    description="Local voice assistant API optimized for 8GB systems",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration for Node.js communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=config["server"]["cors_origins"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

# Global exception handlers
@app.exception_handler(AVAException)
async def ava_exception_handler(request: Request, exc: AVAException):
    """Handle custom AVA exceptions"""
    logger.error(f"AVA Exception: {exc.error_code} - {exc.message}")
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=ErrorResponse(
            error={
                "code": exc.error_code,
                "message": exc.message,
                "recoverable": exc.recoverable,
                "suggested_action": "Please check the logs and try again"
            }
        ).dict()
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle request validation errors"""
    logger.error(f"Validation error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=ErrorResponse(
            error={
                "code": "VALIDATION_ERROR",
                "message": "Invalid request data",
                "details": exc.errors(),
                "recoverable": True,
                "suggested_action": "Please check your request format and try again"
            }
        ).dict()
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions"""
    logger.error(f"Unexpected error: {exc}")
    logger.error(traceback.format_exc())
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse(
            error={
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred",
                "recoverable": False,
                "suggested_action": "Please contact support if the issue persists"
            }
        ).dict()
    )

# Middleware for memory monitoring
@app.middleware("http")
async def memory_monitoring_middleware(request: Request, call_next):
    """Monitor memory usage for each request"""
    try:
        check_memory_usage()
    except SystemResourceError as e:
        logger.warning(e.message)
    
    response = await call_next(request)
    return response

# Health check endpoints
@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Basic health check endpoint"""
    from datetime import datetime
    
    system_info = get_system_status()
    
    return HealthResponse(
        status="healthy",
        message="AVA FastAPI server is running",
        system_info=system_info,
        memory_usage={
            "available_gb": system_info.get("memory_available_gb", 0),
            "used_percent": system_info.get("memory_percent", 0),
            "python_process_mb": system_info.get("python_process_memory_mb", 0)
        },
        timestamp=datetime.utcnow().isoformat()
    )

@app.get("/health/detailed")
async def detailed_health_check():
    """Detailed health check with component status"""
    system_info = get_system_status()
    
    # Component status checks
    components = {
        "fastapi_server": "active",
        "voice_module": "active" if voice_module._model_loaded and voice_module._voice_loaded else "not_loaded",
        "llm_module": "active" if llm_module._model_loaded else "not_loaded",
        "email_module": "active" if email_module.validate_smtp_config() else "not_configured",
        "calendar_module": "active"
    }
    
    return SuccessResponse(
        data={
            "components": components,
            "system_info": system_info,
            "config": {
                "memory_limit_gb": config["memory"]["max_memory_usage_gb"],
                "cpu_threads": config["inference"]["num_threads"],
                "server_port": config["server"]["port"]
            }
        },
        message="Detailed system status retrieved successfully"
    )

@app.get("/")
async def root():
    """Root endpoint"""
    return SuccessResponse(
        data={"service": "AVA Voice Assistant API", "version": "1.0.0"},
        message="AVA FastAPI server is running"
    )

# Voice processing API routes
from voice_module import voice_module, VoiceProcessingError

# Request/Response models for voice processing
class TranscribeRequest(BaseModel):
    audio_data: str  # Base64 encoded audio data
    
class TranscribeResponse(BaseModel):
    success: bool = True
    transcription: str
    processing_time_seconds: float

class SynthesizeRequest(BaseModel):
    text: str
    
class SynthesizeResponse(BaseModel):
    success: bool = True
    audio_data: str  # Base64 encoded audio data
    processing_time_seconds: float

@app.get("/api/voice/status")
async def voice_status():
    """Voice module status endpoint"""
    try:
        status = voice_module.get_status()
        return SuccessResponse(
            data=status,
            message="Voice module status retrieved successfully"
        )
    except Exception as e:
        logger.error(f"Error getting voice status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/voice/transcribe", response_model=TranscribeResponse)
async def transcribe_audio(request: TranscribeRequest):
    """
    Transcribe audio to text using Whisper Tiny
    Maximum request size: 25MB
    """
    import base64
    import time
    
    start_time = time.time()
    
    try:
        # Decode base64 audio data
        try:
            audio_bytes = base64.b64decode(request.audio_data)
        except Exception as e:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid base64 audio data: {e}"
            )
        
        # Validate audio input
        voice_module.validate_audio_input(audio_bytes)
        
        # Initialize voice module if needed
        if not voice_module._model_loaded:
            await voice_module.initialize()
        
        # Transcribe audio
        transcription = await voice_module.transcribe_audio(audio_bytes)
        
        processing_time = time.time() - start_time
        
        logger.info(f"Audio transcription completed in {processing_time:.2f}s")
        
        return TranscribeResponse(
            transcription=transcription,
            processing_time_seconds=round(processing_time, 2)
        )
        
    except VoiceProcessingError as e:
        logger.error(f"Voice processing error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Transcription endpoint error: {e}")
        raise HTTPException(status_code=500, detail=f"Transcription failed: {e}")

@app.post("/api/voice/synthesize", response_model=SynthesizeResponse)
async def synthesize_speech(request: SynthesizeRequest):
    """
    Convert text to speech using Piper TTS
    Maximum text length: 500 characters
    """
    import base64
    import time
    
    start_time = time.time()
    
    try:
        # Validate text input
        if not request.text or not request.text.strip():
            raise HTTPException(status_code=400, detail="Empty text provided")
        
        if len(request.text) > 500:
            raise HTTPException(
                status_code=400, 
                detail="Text too long (max 500 characters)"
            )
        
        # Initialize voice module if needed
        if not voice_module._voice_loaded:
            await voice_module.initialize()
        
        # Synthesize speech
        audio_bytes = await voice_module.synthesize_speech(request.text)
        
        # Encode audio as base64
        audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
        
        processing_time = time.time() - start_time
        
        logger.info(f"Speech synthesis completed in {processing_time:.2f}s")
        
        return SynthesizeResponse(
            audio_data=audio_base64,
            processing_time_seconds=round(processing_time, 2)
        )
        
    except VoiceProcessingError as e:
        logger.error(f"Voice processing error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Synthesis endpoint error: {e}")
        raise HTTPException(status_code=500, detail=f"Speech synthesis failed: {e}")

@app.post("/api/voice/initialize")
async def initialize_voice_module():
    """Initialize voice processing models"""
    try:
        success = await voice_module.initialize()
        if success:
            return SuccessResponse(
                data=voice_module.get_status(),
                message="Voice module initialized successfully"
            )
        else:
            raise HTTPException(
                status_code=500, 
                detail="Failed to initialize voice module"
            )
    except Exception as e:
        logger.error(f"Voice module initialization error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/voice/transcribe-file")
async def transcribe_audio_file(audio_file: UploadFile = File(...)):
    """
    Transcribe uploaded audio file to text
    Accepts common audio formats (wav, mp3, m4a, etc.)
    Maximum file size: 25MB
    """
    import time
    
    start_time = time.time()
    
    try:
        # Validate file size
        if audio_file.size and audio_file.size > 25 * 1024 * 1024:  # 25MB
            raise HTTPException(
                status_code=413, 
                detail="File too large (max 25MB)"
            )
        
        # Read audio file
        audio_bytes = await audio_file.read()
        
        # Validate audio input
        voice_module.validate_audio_input(audio_bytes)
        
        # Initialize voice module if needed
        if not voice_module._model_loaded:
            await voice_module.initialize()
        
        # Transcribe audio
        transcription = await voice_module.transcribe_audio(audio_bytes)
        
        processing_time = time.time() - start_time
        
        logger.info(f"File transcription completed in {processing_time:.2f}s")
        
        return TranscribeResponse(
            transcription=transcription,
            processing_time_seconds=round(processing_time, 2)
        )
        
    except VoiceProcessingError as e:
        logger.error(f"Voice processing error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"File transcription error: {e}")
        raise HTTPException(status_code=500, detail=f"File transcription failed: {e}")

@app.post("/api/voice/cleanup")
async def cleanup_voice_models():
    """Clean up voice models to free memory"""
    try:
        await voice_module.cleanup_models()
        return SuccessResponse(
            message="Voice models cleaned up successfully"
        )
    except Exception as e:
        logger.error(f"Voice cleanup error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# LLM processing API routes
from llm_module import llm_module, LLMProcessingError, IntentType, Intent, LLMResponse

# Request/Response models for LLM processing
class ProcessIntentRequest(BaseModel):
    text: str
    use_llm: bool = True

class ProcessIntentResponse(BaseModel):
    success: bool = True
    intent_type: str
    confidence: float
    parameters: Dict[str, Any]
    processing_time_seconds: float

class GenerateResponseRequest(BaseModel):
    text: str
    intent_type: Optional[str] = None
    context: Optional[Dict[str, Any]] = None

class GenerateResponseResponse(BaseModel):
    success: bool = True
    response_text: str
    intent_type: Optional[str] = None
    processing_time_seconds: float
    memory_usage_mb: float

class ExtractParametersRequest(BaseModel):
    text: str
    intent_type: str

class ExtractParametersResponse(BaseModel):
    success: bool = True
    parameters: Dict[str, Any]
    processing_time_seconds: float

@app.get("/api/llm/status")
async def llm_status():
    """LLM module status endpoint"""
    try:
        status = llm_module.get_status()
        return SuccessResponse(
            data=status,
            message="LLM module status retrieved successfully"
        )
    except Exception as e:
        logger.error(f"Error getting LLM status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/llm/process-intent", response_model=ProcessIntentResponse)
async def process_intent(request: ProcessIntentRequest):
    """
    Process user text and extract intent with parameters
    Supports both pattern matching and LLM-based parsing
    """
    import time
    
    start_time = time.time()
    
    try:
        # Validate input
        if not request.text or not request.text.strip():
            raise HTTPException(status_code=400, detail="Empty text provided")
        
        if len(request.text) > 500:
            raise HTTPException(
                status_code=400, 
                detail="Text too long (max 500 characters)"
            )
        
        # Parse intent
        intent = await llm_module.parse_intent(request.text, request.use_llm)
        
        processing_time = time.time() - start_time
        
        logger.info(f"Intent processing completed in {processing_time:.2f}s: {intent.type.value}")
        
        return ProcessIntentResponse(
            intent_type=intent.type.value,
            confidence=intent.confidence,
            parameters=intent.parameters,
            processing_time_seconds=round(processing_time, 2)
        )
        
    except LLMProcessingError as e:
        logger.error(f"LLM processing error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Intent processing endpoint error: {e}")
        raise HTTPException(status_code=500, detail=f"Intent processing failed: {e}")

@app.post("/api/llm/generate-response", response_model=GenerateResponseResponse)
async def generate_response(request: GenerateResponseRequest):
    """
    Generate contextual response based on user input or intent
    Can work with raw text or pre-parsed intent
    """
    import time
    
    start_time = time.time()
    
    try:
        # Validate input
        if not request.text or not request.text.strip():
            raise HTTPException(status_code=400, detail="Empty text provided")
        
        # Parse intent if not provided
        if request.intent_type:
            # Create intent from provided type
            try:
                intent_enum = IntentType(request.intent_type)
            except ValueError:
                intent_enum = IntentType.UNKNOWN
            
            intent = Intent(
                type=intent_enum,
                confidence=1.0,
                parameters=request.context or {},
                raw_text=request.text
            )
        else:
            # Parse intent from text
            intent = await llm_module.parse_intent(request.text, use_llm=True)
        
        # Generate response
        response = await llm_module.generate_response(intent, request.context)
        
        processing_time = time.time() - start_time
        
        logger.info(f"Response generation completed in {processing_time:.2f}s")
        
        return GenerateResponseResponse(
            response_text=response.text,
            intent_type=intent.type.value,
            processing_time_seconds=round(processing_time, 2),
            memory_usage_mb=response.memory_usage_mb
        )
        
    except LLMProcessingError as e:
        logger.error(f"LLM processing error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Response generation endpoint error: {e}")
        raise HTTPException(status_code=500, detail=f"Response generation failed: {e}")

@app.post("/api/llm/extract-parameters", response_model=ExtractParametersResponse)
async def extract_parameters(request: ExtractParametersRequest):
    """
    Extract parameters from text for specific intent type
    Useful for parsing structured data from voice commands
    """
    import time
    
    start_time = time.time()
    
    try:
        # Validate input
        if not request.text or not request.text.strip():
            raise HTTPException(status_code=400, detail="Empty text provided")
        
        # Validate intent type
        try:
            intent_type = IntentType(request.intent_type)
        except ValueError:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid intent type: {request.intent_type}"
            )
        
        # Extract parameters
        parameters = await llm_module.extract_parameters(request.text, intent_type)
        
        processing_time = time.time() - start_time
        
        logger.info(f"Parameter extraction completed in {processing_time:.2f}s")
        
        return ExtractParametersResponse(
            parameters=parameters,
            processing_time_seconds=round(processing_time, 2)
        )
        
    except LLMProcessingError as e:
        logger.error(f"LLM processing error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Parameter extraction endpoint error: {e}")
        raise HTTPException(status_code=500, detail=f"Parameter extraction failed: {e}")

@app.post("/api/llm/initialize")
async def initialize_llm_module():
    """Initialize LLM model (load into memory)"""
    try:
        success = await llm_module._load_model()
        if success:
            return SuccessResponse(
                data=llm_module.get_status(),
                message="LLM module initialized successfully"
            )
        else:
            raise HTTPException(
                status_code=500, 
                detail="Failed to initialize LLM module"
            )
    except Exception as e:
        logger.error(f"LLM module initialization error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/llm/cleanup")
async def cleanup_llm_models():
    """Clean up LLM models to free memory"""
    try:
        await llm_module.cleanup()
        return SuccessResponse(
            message="LLM models cleaned up successfully"
        )
    except Exception as e:
        logger.error(f"LLM cleanup error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Email processing API routes
from email_module import email_module, EmailError, EmailDraft, EmailSendResult

# Request/Response models for email processing
class DraftEmailRequest(BaseModel):
    recipient: str
    context: Optional[str] = None
    use_llm: bool = True

class DraftEmailResponse(BaseModel):
    success: bool = True
    draft: Dict[str, Any]
    processing_time_seconds: float

class SendEmailRequest(BaseModel):
    recipient: str
    subject: str
    body: str
    sender: Optional[str] = None

class SendEmailResponse(BaseModel):
    success: bool
    message: str
    message_id: Optional[str] = None
    error_code: Optional[str] = None

@app.get("/api/email/status")
async def email_status():
    """Email module status endpoint"""
    try:
        status = email_module.get_status()
        return SuccessResponse(
            data=status,
            message="Email module status retrieved successfully"
        )
    except Exception as e:
        logger.error(f"Error getting email status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/email/draft", response_model=DraftEmailResponse)
async def draft_email(request: DraftEmailRequest):
    """
    Draft an email using LLM or templates
    Supports context-aware email generation
    """
    import time
    
    start_time = time.time()
    
    try:
        # Validate input
        if not request.recipient or not request.recipient.strip():
            raise HTTPException(status_code=400, detail="Recipient email is required")
        
        # Draft email
        draft = await email_module.draft_email(
            recipient=request.recipient.strip(),
            context=request.context,
            use_llm=request.use_llm
        )
        
        processing_time = time.time() - start_time
        
        logger.info(f"Email draft completed in {processing_time:.2f}s for {request.recipient}")
        
        # Convert draft to dictionary for response
        draft_dict = {
            "recipient": draft.recipient,
            "subject": draft.subject,
            "body": draft.body,
            "sender": draft.sender,
            "created_at": draft.created_at.isoformat(),
            "context": draft.context,
            "template_used": draft.template_used
        }
        
        return DraftEmailResponse(
            draft=draft_dict,
            processing_time_seconds=round(processing_time, 2)
        )
        
    except EmailError as e:
        logger.error(f"Email drafting error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Draft email endpoint error: {e}")
        raise HTTPException(status_code=500, detail=f"Email drafting failed: {e}")

@app.post("/api/email/send", response_model=SendEmailResponse)
async def send_email(request: SendEmailRequest):
    """
    Send an email using SMTP
    Requires SMTP configuration in environment variables
    """
    try:
        # Validate input
        if not request.recipient or not request.recipient.strip():
            raise HTTPException(status_code=400, detail="Recipient email is required")
        
        if not request.subject or not request.subject.strip():
            raise HTTPException(status_code=400, detail="Email subject is required")
        
        if not request.body or not request.body.strip():
            raise HTTPException(status_code=400, detail="Email body is required")
        
        # Create email draft from request
        draft = EmailDraft(
            recipient=request.recipient.strip(),
            subject=request.subject.strip(),
            body=request.body.strip(),
            sender=request.sender or email_module.smtp_config.get("default_sender", "assistant@example.com"),
            created_at=datetime.utcnow()
        )
        
        # Send email
        result = await email_module.send_email(draft)
        
        logger.info(f"Email send attempt completed for {request.recipient}: {result.success}")
        
        return SendEmailResponse(
            success=result.success,
            message=result.message,
            message_id=result.message_id,
            error_code=result.error_code
        )
        
    except EmailError as e:
        logger.error(f"Email sending error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Send email endpoint error: {e}")
        raise HTTPException(status_code=500, detail=f"Email sending failed: {e}")

@app.post("/api/email/validate-config")
async def validate_email_config():
    """Validate email SMTP configuration"""
    try:
        is_valid = email_module.validate_smtp_config()
        
        if is_valid:
            return SuccessResponse(
                data={"configured": True},
                message="Email configuration is valid"
            )
        else:
            return SuccessResponse(
                data={"configured": False},
                message="Email configuration is incomplete. Please check environment variables."
            )
            
    except Exception as e:
        logger.error(f"Email config validation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Calendar processing API routes
from calendar_module import calendar_module, CalendarError, Event, EventCreateResult

# Request/Response models for calendar processing
class CreateEventRequest(BaseModel):
    title: str
    date: str
    time: str
    duration_minutes: Optional[int] = None
    description: Optional[str] = None
    location: Optional[str] = None

class CreateEventResponse(BaseModel):
    success: bool
    message: str
    event: Optional[Dict[str, Any]] = None
    error_code: Optional[str] = None

class GetEventsRequest(BaseModel):
    start_date: Optional[str] = None
    end_date: Optional[str] = None

class GetEventsResponse(BaseModel):
    success: bool = True
    events: List[Dict[str, Any]]
    count: int

@app.get("/api/calendar/status")
async def calendar_status():
    """Calendar module status endpoint"""
    try:
        status = calendar_module.get_status()
        return SuccessResponse(
            data=status,
            message="Calendar module status retrieved successfully"
        )
    except Exception as e:
        logger.error(f"Error getting calendar status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/calendar/create-event", response_model=CreateEventResponse)
async def create_calendar_event(request: CreateEventRequest):
    """
    Create a calendar event with natural language date/time parsing
    Supports various date and time formats
    """
    try:
        # Validate input
        if not request.title or not request.title.strip():
            raise HTTPException(status_code=400, detail="Event title is required")
        
        if not request.date or not request.date.strip():
            raise HTTPException(status_code=400, detail="Event date is required")
        
        if not request.time or not request.time.strip():
            raise HTTPException(status_code=400, detail="Event time is required")
        
        # Create event
        result = await calendar_module.create_event(
            title=request.title.strip(),
            date_str=request.date.strip(),
            time_str=request.time.strip(),
            duration_minutes=request.duration_minutes,
            description=request.description,
            location=request.location
        )
        
        logger.info(f"Calendar event creation attempt: {result.success}")
        
        # Convert event to dictionary for response
        event_dict = None
        if result.event:
            event_dict = {
                "title": result.event.title,
                "start_time": result.event.start_time.isoformat(),
                "end_time": result.event.end_time.isoformat(),
                "description": result.event.description,
                "location": result.event.location,
                "created_at": result.event.created_at.isoformat() if result.event.created_at else None,
                "event_id": result.event.event_id
            }
        
        return CreateEventResponse(
            success=result.success,
            message=result.message,
            event=event_dict,
            error_code=result.error_code
        )
        
    except CalendarError as e:
        logger.error(f"Calendar error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Create event endpoint error: {e}")
        raise HTTPException(status_code=500, detail=f"Event creation failed: {e}")

@app.post("/api/calendar/events", response_model=GetEventsResponse)
async def get_calendar_events(request: GetEventsRequest):
    """
    Get calendar events for a date range
    Supports natural language date parsing
    """
    try:
        start_date = None
        end_date = None
        
        # Parse date strings if provided
        if request.start_date:
            try:
                start_date = calendar_module._parse_date(request.start_date.lower().strip())
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Invalid start date: {e}")
        
        if request.end_date:
            try:
                end_date = calendar_module._parse_date(request.end_date.lower().strip())
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Invalid end date: {e}")
        
        # Get events
        events = await calendar_module.get_events(start_date, end_date)
        
        # Convert events to dictionaries
        events_list = []
        for event in events:
            events_list.append({
                "title": event.title,
                "start_time": event.start_time.isoformat(),
                "end_time": event.end_time.isoformat(),
                "description": event.description,
                "location": event.location,
                "created_at": event.created_at.isoformat() if event.created_at else None,
                "event_id": event.event_id
            })
        
        logger.info(f"Retrieved {len(events)} calendar events")
        
        return GetEventsResponse(
            events=events_list,
            count=len(events_list)
        )
        
    except CalendarError as e:
        logger.error(f"Calendar error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Get events endpoint error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve events: {e}")

@app.post("/api/calendar/parse-datetime")
async def parse_datetime_endpoint(request: dict):
    """
    Parse natural language date and time strings
    Useful for testing and validation
    """
    try:
        date_str = request.get("date", "")
        time_str = request.get("time", "")
        
        if not date_str or not time_str:
            raise HTTPException(status_code=400, detail="Both date and time are required")
        
        # Parse datetime
        parsed_datetime = calendar_module.parse_datetime(date_str, time_str)
        
        return SuccessResponse(
            data={
                "input_date": date_str,
                "input_time": time_str,
                "parsed_datetime": parsed_datetime.isoformat(),
                "formatted": parsed_datetime.strftime("%B %d, %Y at %I:%M %p")
            },
            message="Date/time parsed successfully"
        )
        
    except CalendarError as e:
        logger.error(f"DateTime parsing error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Parse datetime endpoint error: {e}")
        raise HTTPException(status_code=500, detail=f"DateTime parsing failed: {e}")

# Command processing pipeline endpoint
class ProcessCommandRequest(BaseModel):
    audio_data: str  # Base64 encoded audio data
    use_llm: bool = True
    timeout_seconds: Optional[int] = 5

class ProcessCommandResponse(BaseModel):
    success: bool = True
    transcription: str
    intent: Dict[str, Any]
    response: str
    processing_time_seconds: float
    memory_usage_mb: float

@app.post("/api/command/process", response_model=ProcessCommandResponse)
async def process_voice_command(request: ProcessCommandRequest):
    """
    Complete voice command processing pipeline
    Integrates transcription, intent parsing, and response generation
    """
    import base64
    import time
    
    start_time = time.time()
    initial_memory = psutil.Process().memory_info().rss / (1024**2)
    
    try:
        # Check memory before processing
        check_memory_usage()
        
        # Step 1: Transcribe audio
        logger.info("Starting voice command processing pipeline...")
        
        try:
            audio_bytes = base64.b64decode(request.audio_data)
        except Exception as e:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid base64 audio data: {e}"
            )
        
        # Validate audio input
        voice_module.validate_audio_input(audio_bytes)
        
        # Initialize modules if needed
        if not voice_module._model_loaded:
            await voice_module.initialize()
        
        # Transcribe audio
        transcription = await voice_module.transcribe_audio(audio_bytes)
        logger.info(f"Transcription: {transcription}")
        
        # Step 2: Parse intent
        intent = await llm_module.parse_intent(transcription, request.use_llm)
        logger.info(f"Intent: {intent.type.value} (confidence: {intent.confidence})")
        
        # Step 3: Generate response
        response = await llm_module.generate_response(intent)
        
        processing_time = time.time() - start_time
        final_memory = psutil.Process().memory_info().rss / (1024**2)
        memory_used = final_memory - initial_memory
        
        # Check processing time requirement (5 seconds)
        if processing_time > request.timeout_seconds:
            logger.warning(f"Processing time exceeded target: {processing_time:.2f}s > {request.timeout_seconds}s")
        
        logger.info(f"Command processing completed in {processing_time:.2f}s")
        
        return ProcessCommandResponse(
            transcription=transcription,
            intent={
                "type": intent.type.value,
                "confidence": intent.confidence,
                "parameters": intent.parameters
            },
            response=response.text,
            processing_time_seconds=round(processing_time, 2),
            memory_usage_mb=round(memory_used, 2)
        )
        
    except VoiceProcessingError as e:
        logger.error(f"Voice processing error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except LLMProcessingError as e:
        logger.error(f"LLM processing error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except SystemResourceError as e:
        logger.error(f"System resource error: {e}")
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error(f"Command processing error: {e}")
        raise HTTPException(status_code=500, detail=f"Command processing failed: {e}")

# Memory monitoring and cleanup endpoints
@app.post("/api/system/cleanup")
async def cleanup_system_resources():
    """Clean up system resources and free memory"""
    try:
        logger.info("Starting system resource cleanup...")
        
        # Cleanup voice models
        await voice_module.cleanup_models()
        
        # Cleanup LLM models
        await llm_module.cleanup()
        
        # Force garbage collection
        import gc
        gc.collect()
        
        # Get memory usage after cleanup
        memory_usage = psutil.Process().memory_info().rss / (1024**2)
        
        logger.info(f"System cleanup completed. Memory usage: {memory_usage:.2f}MB")
        
        return SuccessResponse(
            data={
                "memory_usage_mb": round(memory_usage, 2),
                "cleanup_timestamp": datetime.utcnow().isoformat()
            },
            message="System resources cleaned up successfully"
        )
        
    except Exception as e:
        logger.error(f"System cleanup error: {e}")
        raise HTTPException(status_code=500, detail=f"System cleanup failed: {e}")

@app.get("/api/system/memory")
async def get_memory_status():
    """Get current memory usage and system status"""
    try:
        system_info = get_system_status()
        
        return SuccessResponse(
            data={
                "system_memory": {
                    "total_gb": system_info.get("memory_total_gb", 0),
                    "available_gb": system_info.get("memory_available_gb", 0),
                    "used_gb": system_info.get("memory_used_gb", 0),
                    "percent": system_info.get("memory_percent", 0)
                },
                "process_memory": {
                    "python_process_mb": system_info.get("python_process_memory_mb", 0)
                },
                "cpu_usage": system_info.get("cpu_usage_percent", 0),
                "timestamp": datetime.utcnow().isoformat()
            },
            message="Memory status retrieved successfully"
        )
        
    except Exception as e:
        logger.error(f"Memory status error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    # Run the server
    uvicorn.run(
        "main:app",
        host=config["server"]["host"],
        port=config["server"]["port"],
        workers=config["server"]["workers"],
        reload=False,  # Disable reload for production
        log_level="info"
    )
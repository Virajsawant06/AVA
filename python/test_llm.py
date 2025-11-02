#!/usr/bin/env python3
"""
Test script for LLM module functionality
Tests intent parsing and response generation
"""
import asyncio
import logging
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from llm_module import llm_module, IntentType

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_intent_parsing():
    """Test intent parsing with various commands"""
    test_commands = [
        "open Notion",
        "search Google for weather today",
        "draft email to john@example.com about meeting",
        "schedule meeting tomorrow at 2 PM",
        "search Wikipedia for artificial intelligence",
        "launch Spotify",
        "this is unclear text that should be unknown"
    ]
    
    logger.info("Testing intent parsing...")
    
    for command in test_commands:
        logger.info(f"\nTesting: '{command}'")
        
        # Test pattern matching (fast)
        intent_pattern = await llm_module.parse_intent(command, use_llm=False)
        logger.info(f"Pattern result: {intent_pattern.type.value} (confidence: {intent_pattern.confidence})")
        logger.info(f"Parameters: {intent_pattern.parameters}")
        
        # Test LLM parsing (if model loads successfully)
        try:
            intent_llm = await llm_module.parse_intent(command, use_llm=True)
            logger.info(f"LLM result: {intent_llm.type.value} (confidence: {intent_llm.confidence})")
            logger.info(f"Parameters: {intent_llm.parameters}")
            logger.info(f"Processing time: {intent_llm.processing_time:.2f}s")
        except Exception as e:
            logger.warning(f"LLM parsing failed (expected on low-memory systems): {e}")

async def test_response_generation():
    """Test response generation for different intents"""
    logger.info("\nTesting response generation...")
    
    test_intents = [
        (IntentType.APP_LAUNCH, {"app": "notion"}),
        (IntentType.WEB_SEARCH, {"engine": "google", "query": "weather"}),
        (IntentType.EMAIL_DRAFT, {"recipient": "test@example.com"}),
        (IntentType.CALENDAR_EVENT, {"title": "meeting", "date": "tomorrow", "time": "2 PM"}),
        (IntentType.UNKNOWN, {})
    ]
    
    for intent_type, parameters in test_intents:
        from llm_module import Intent
        intent = Intent(
            type=intent_type,
            confidence=0.9,
            parameters=parameters,
            raw_text=f"test command for {intent_type.value}"
        )
        
        response = await llm_module.generate_response(intent)
        logger.info(f"{intent_type.value}: {response.text}")

async def test_parameter_extraction():
    """Test parameter extraction for specific intent types"""
    logger.info("\nTesting parameter extraction...")
    
    test_cases = [
        ("open Visual Studio Code", IntentType.APP_LAUNCH),
        ("search Google for Python tutorials", IntentType.WEB_SEARCH),
        ("draft email to alice@company.com about project update", IntentType.EMAIL_DRAFT),
        ("schedule team meeting on Friday at 3 PM", IntentType.CALENDAR_EVENT)
    ]
    
    for text, intent_type in test_cases:
        parameters = await llm_module.extract_parameters(text, intent_type)
        logger.info(f"'{text}' -> {intent_type.value}: {parameters}")

async def test_memory_management():
    """Test memory management and cleanup"""
    logger.info("\nTesting memory management...")
    
    # Get initial status
    status = llm_module.get_status()
    logger.info(f"Initial status: {status}")
    
    # Try to load model (may fail on low-memory systems)
    try:
        await llm_module._load_model()
        status = llm_module.get_status()
        logger.info(f"After loading: Memory usage: {status['memory_usage_mb']}MB")
    except Exception as e:
        logger.warning(f"Model loading failed (expected on low-memory systems): {e}")
    
    # Test cleanup
    await llm_module.cleanup()
    status = llm_module.get_status()
    logger.info(f"After cleanup: {status}")

async def main():
    """Run all tests"""
    logger.info("Starting LLM module tests...")
    
    try:
        await test_intent_parsing()
        await test_response_generation()
        await test_parameter_extraction()
        await test_memory_management()
        
        logger.info("\nAll tests completed successfully!")
        
    except Exception as e:
        logger.error(f"Test failed: {e}")
        return 1
    
    finally:
        # Cleanup
        await llm_module.cleanup()
    
    return 0

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
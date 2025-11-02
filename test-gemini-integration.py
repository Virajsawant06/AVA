#!/usr/bin/env python3
"""
Test script to verify Google Gemini integration with AVA
"""

import asyncio
import os
import sys
from pathlib import Path

# Add the python directory to the path
sys.path.insert(0, str(Path(__file__).parent / "python"))

from llm_module import llm_module

async def test_gemini_integration():
    """Test Gemini integration with various voice commands"""
    
    print("🧪 Testing Google Gemini Integration with AVA")
    print("=" * 50)
    
    # Test commands
    test_commands = [
        "open Spotify",
        "search Google for weather today",
        "draft email to john@example.com about the meeting",
        "schedule meeting tomorrow at 2 PM",
        "what's the weather like today?"
    ]
    
    for i, command in enumerate(test_commands, 1):
        print(f"\n{i}. Testing: '{command}'")
        print("-" * 30)
        
        try:
            # Test intent parsing
            intent = await llm_module.parse_intent(command, use_llm=True)
            print(f"Intent: {intent.type.value}")
            print(f"Confidence: {intent.confidence}")
            print(f"Parameters: {intent.parameters}")
            print(f"Processing time: {intent.processing_time:.2f}s")
            
            # Test response generation
            response = await llm_module.generate_response(intent)
            print(f"Response: {response.text}")
            print(f"Response time: {response.processing_time:.2f}s")
            
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("\n" + "=" * 50)
    print("✅ Gemini integration test completed!")

if __name__ == "__main__":
    # Set environment variable to use Gemini
    os.environ["USE_GEMINI"] = "true"
    
    # Run the test
    asyncio.run(test_gemini_integration())
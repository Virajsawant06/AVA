#!/usr/bin/env python3
"""
Test script to verify Google Gemini-only processing (bypassing pattern matching)
"""

import asyncio
import os
import sys
from pathlib import Path

# Add the python directory to the path
sys.path.insert(0, str(Path(__file__).parent / "python"))

from llm_module import llm_module

async def test_gemini_only():
    """Test Gemini-only processing by using complex commands that bypass patterns"""
    
    print("🤖 Testing Google Gemini-Only Processing")
    print("=" * 50)
    
    # Test commands that should bypass pattern matching and use Gemini
    test_commands = [
        "Could you please help me open my music application?",
        "I need to find information about artificial intelligence on the web",
        "Can you compose a professional email to my colleague about our project?",
        "I'd like to set up a team meeting for next week",
        "What's the best way to learn Python programming?"
    ]
    
    for i, command in enumerate(test_commands, 1):
        print(f"\n{i}. Testing: '{command}'")
        print("-" * 40)
        
        try:
            # Force LLM usage (should use Gemini since USE_GEMINI=true)
            intent = await llm_module.parse_intent(command, use_llm=True)
            print(f"Intent: {intent.type.value}")
            print(f"Confidence: {intent.confidence}")
            print(f"Parameters: {intent.parameters}")
            print(f"Processing time: {intent.processing_time:.2f}s")
            
            # Test Gemini response generation
            response = await llm_module.generate_response(intent)
            print(f"Response: {response.text}")
            print(f"Response time: {response.processing_time:.2f}s")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 50)
    print("✅ Gemini-only processing test completed!")

if __name__ == "__main__":
    # Ensure Gemini is enabled
    os.environ["USE_GEMINI"] = "true"
    
    # Run the test
    asyncio.run(test_gemini_only())
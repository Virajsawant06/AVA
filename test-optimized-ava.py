#!/usr/bin/env python3
"""
Test script to demonstrate optimized AVA with fast pattern matching
and Gemini fallback only for complex queries
"""

import asyncio
import os
import sys
import time
from pathlib import Path

# Add the python directory to the path
sys.path.insert(0, str(Path(__file__).parent / "python"))

from llm_module import llm_module

async def test_optimized_ava():
    """Test optimized AVA system with fast pattern matching"""
    
    print("🚀 Testing Optimized AVA Voice Assistant")
    print("=" * 60)
    print("✨ Fast pattern matching for common tasks")
    print("🤖 Gemini AI fallback for complex queries")
    print("=" * 60)
    
    # Test commands - mix of simple (pattern) and complex (Gemini) queries
    test_cases = [
        # Simple commands (should use pattern matching - FAST)
        ("Simple Commands (Pattern Matching)", [
            "open Spotify",
            "launch Chrome", 
            "start Notion",
            "search Google for weather",
            "look up Python tutorials",
            "draft email to john@example.com about meeting",
            "schedule meeting tomorrow at 2 PM",
            "create appointment next Friday at 10 AM"
        ]),
        
        # Complex commands (should use Gemini - SLOWER but more intelligent)
        ("Complex Queries (Gemini AI)", [
            "What's the best programming language to learn in 2024?",
            "How do I improve my productivity while working from home?",
            "Explain quantum computing in simple terms"
        ])
    ]
    
    total_start = time.time()
    
    for category, commands in test_cases:
        print(f"\n📋 {category}")
        print("-" * 50)
        
        category_start = time.time()
        
        for i, command in enumerate(commands, 1):
            print(f"\n{i}. '{command}'")
            
            try:
                start_time = time.time()
                
                # Parse intent
                intent = await llm_module.parse_intent(command, use_llm=True)
                
                # Generate response
                response = await llm_module.generate_response(intent)
                
                end_time = time.time()
                total_time = end_time - start_time
                
                # Display results
                print(f"   Intent: {intent.type.value}")
                print(f"   Response: {response.text}")
                print(f"   ⚡ Time: {total_time:.3f}s")
                
                # Color code based on speed
                if total_time < 0.1:
                    print("   🟢 FAST (Pattern matching)")
                elif total_time < 1.0:
                    print("   🟡 MEDIUM")
                else:
                    print("   🔴 SLOW (AI processing)")
                    
            except Exception as e:
                print(f"   ❌ Error: {e}")
        
        category_time = time.time() - category_start
        print(f"\n📊 Category total time: {category_time:.2f}s")
    
    total_time = time.time() - total_start
    print(f"\n" + "=" * 60)
    print(f"🎯 Total test time: {total_time:.2f}s")
    print("✅ Optimized AVA test completed!")
    print("\n💡 Key Benefits:")
    print("   • Common tasks are lightning fast (pattern matching)")
    print("   • Complex queries get intelligent AI responses (Gemini)")
    print("   • Best of both worlds: Speed + Intelligence")

if __name__ == "__main__":
    # Enable Gemini for complex queries
    os.environ["USE_GEMINI"] = "true"
    
    # Run the test
    asyncio.run(test_optimized_ava())
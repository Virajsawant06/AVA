#!/usr/bin/env python3
"""
Test Google Gemini API and list available models
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

try:
    import google.generativeai as genai
    
    # Configure Gemini
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("❌ GEMINI_API_KEY not found in .env file")
        exit(1)
    
    genai.configure(api_key=api_key)
    
    print("🔍 Testing Gemini API connection...")
    
    # List available models
    print("\n📋 Available Gemini models:")
    for model in genai.list_models():
        if 'generateContent' in model.supported_generation_methods:
            print(f"  ✅ {model.name}")
    
    # Test with available models
    test_models = ['gemini-2.5-flash', 'gemini-flash-latest', 'gemini-2.0-flash']
    
    for model_name in test_models:
        try:
            print(f"\n🧪 Testing {model_name}...")
            model = genai.GenerativeModel(model_name)
            response = model.generate_content("Say hello")
            print(f"✅ {model_name} works! Response: {response.text}")
            break
        except Exception as e:
            print(f"❌ {model_name} failed: {e}")
    else:
        print("\n❌ All test models failed")
    
except ImportError:
    print("❌ google-generativeai package not installed")
    print("Install with: pip install google-generativeai")
except Exception as e:
    print(f"❌ Error: {e}")
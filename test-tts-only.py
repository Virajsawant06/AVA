#!/usr/bin/env python3
"""
Text-to-Speech Test for AVA
Tests all TTS methods: Windows SAPI, gTTS, pyttsx3, and fallback
"""

import asyncio
import sys
import os
import time

# Add the python directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'python'))

from voice_module import voice_module

async def test_tts_methods():
    """Test all TTS methods"""
    print("🔊 AVA Text-to-Speech Test")
    print("Testing all TTS methods available")
    
    # Initialize voice module
    print("\n🔧 Initializing voice module...")
    success = await voice_module.initialize()
    if not success:
        print("❌ Failed to initialize voice module")
        return
    print("✅ Voice module ready")
    
    # Test phrases
    test_phrases = [
        "Hello, I am AVA, your voice assistant.",
        "Opening calculator application now.",
        "Searching Google for today's weather.",
        "I have successfully completed your request.",
        "Thank you for using AVA voice assistant."
    ]
    
    print(f"\n🎯 Testing {len(test_phrases)} phrases with TTS...")
    
    for i, phrase in enumerate(test_phrases, 1):
        print(f"\n--- Test {i}/{len(test_phrases)} ---")
        print(f"📝 Text: '{phrase}'")
        
        try:
            start_time = time.time()
            
            # Generate speech
            audio_bytes = await voice_module.synthesize_speech(phrase)
            
            processing_time = time.time() - start_time
            
            if audio_bytes and len(audio_bytes) > 1000:  # Reasonable audio size
                print(f"✅ TTS Success: {len(audio_bytes)} bytes in {processing_time:.2f}s")
                
                # Save audio file
                filename = f"tts_test_{i}_{int(time.time())}.wav"
                with open(filename, 'wb') as f:
                    f.write(audio_bytes)
                print(f"💾 Saved to: {filename}")
                
                # Try to play the audio (Windows only)
                if os.name == 'nt':
                    try:
                        import winsound
                        print("🔊 Playing audio...")
                        winsound.PlaySound(filename, winsound.SND_FILENAME)
                        print("✅ Audio played successfully")
                    except ImportError:
                        print("⚠️ winsound not available - audio saved but not played")
                    except Exception as e:
                        print(f"⚠️ Audio playback failed: {e}")
                else:
                    print("💡 Audio saved - play manually to test")
                
            else:
                print(f"❌ TTS Failed: Generated {len(audio_bytes) if audio_bytes else 0} bytes")
            
        except Exception as e:
            print(f"❌ TTS Error: {e}")
        
        # Small delay between tests
        await asyncio.sleep(1)
    
    print(f"\n🎉 TTS Testing Complete!")
    print(f"\n📊 Results Summary:")
    print(f"• Generated {len(test_phrases)} audio files")
    print(f"• Check the .wav files in current directory")
    print(f"• Files can be played with any audio player")
    
    # Cleanup
    await voice_module.cleanup_models()
    print("\n🧹 Cleanup completed")

async def test_individual_tts_methods():
    """Test each TTS method individually"""
    print("\n" + "="*50)
    print("🔬 INDIVIDUAL TTS METHOD TESTING")
    print("="*50)
    
    test_text = "This is a test of AVA text to speech."
    
    # Test Windows SAPI
    print("\n1️⃣ Testing Windows SAPI...")
    try:
        audio = await voice_module._synthesize_with_sapi(test_text)
        if audio:
            with open("test_sapi.wav", 'wb') as f:
                f.write(audio)
            print(f"✅ SAPI Success: {len(audio)} bytes → test_sapi.wav")
        else:
            print("❌ SAPI: No audio generated")
    except Exception as e:
        print(f"❌ SAPI Failed: {e}")
    
    # Test gTTS (requires internet)
    print("\n2️⃣ Testing Google TTS (requires internet)...")
    try:
        audio = await voice_module._synthesize_with_gtts(test_text)
        if audio:
            with open("test_gtts.wav", 'wb') as f:
                f.write(audio)
            print(f"✅ gTTS Success: {len(audio)} bytes → test_gtts.wav")
        else:
            print("❌ gTTS: No audio generated")
    except Exception as e:
        print(f"❌ gTTS Failed: {e}")
    
    # Test pyttsx3
    print("\n3️⃣ Testing pyttsx3...")
    try:
        audio = await voice_module._synthesize_with_pyttsx3(test_text)
        if audio:
            with open("test_pyttsx3.wav", 'wb') as f:
                f.write(audio)
            print(f"✅ pyttsx3 Success: {len(audio)} bytes → test_pyttsx3.wav")
        else:
            print("❌ pyttsx3: No audio generated")
    except Exception as e:
        print(f"❌ pyttsx3 Failed: {e}")
    
    # Test fallback
    print("\n4️⃣ Testing Fallback Tone...")
    try:
        audio = voice_module._generate_fallback_audio(test_text)
        if audio:
            with open("test_fallback.wav", 'wb') as f:
                f.write(audio)
            print(f"✅ Fallback Success: {len(audio)} bytes → test_fallback.wav")
        else:
            print("❌ Fallback: No audio generated")
    except Exception as e:
        print(f"❌ Fallback Failed: {e}")

async def interactive_tts_test():
    """Interactive TTS test - user can type text to convert"""
    print("\n" + "="*50)
    print("🎤 INTERACTIVE TTS TEST")
    print("="*50)
    print("Type text and AVA will speak it!")
    
    await voice_module.initialize()
    
    while True:
        text = input("\nEnter text to speak (or 'quit' to exit): ").strip()
        
        if text.lower() in ['quit', 'exit', 'q']:
            break
        
        if not text:
            print("⚠️ Please enter some text")
            continue
        
        try:
            print(f"🔊 Converting to speech: '{text}'")
            audio = await voice_module.synthesize_speech(text)
            
            if audio:
                filename = f"interactive_tts_{int(time.time())}.wav"
                with open(filename, 'wb') as f:
                    f.write(audio)
                print(f"✅ Generated: {filename} ({len(audio)} bytes)")
                
                # Try to play on Windows
                if os.name == 'nt':
                    try:
                        import winsound
                        winsound.PlaySound(filename, winsound.SND_FILENAME)
                    except:
                        pass
            else:
                print("❌ TTS failed")
                
        except Exception as e:
            print(f"❌ Error: {e}")

async def main():
    """Main TTS test function"""
    print("🚀 Starting AVA TTS Testing Suite...")
    
    # Test 1: Standard TTS test
    await test_tts_methods()
    
    # Test 2: Individual method testing
    choice = input("\nTest individual TTS methods? (y/n): ").lower().strip()
    if choice == 'y':
        await test_individual_tts_methods()
    
    # Test 3: Interactive testing
    choice = input("\nRun interactive TTS test? (y/n): ").lower().strip()
    if choice == 'y':
        await interactive_tts_test()
    
    print("\n🎉 All TTS tests completed!")
    print("📁 Check the generated .wav files to verify audio quality")

if __name__ == "__main__":
    asyncio.run(main())
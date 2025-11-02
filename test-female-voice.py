#!/usr/bin/env python3
"""
Female Voice Test for AVA
Tests and configures female voice selection
"""

import asyncio
import sys
import os
import time

# Add the python directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'python'))

from voice_module import voice_module

async def list_available_voices():
    """List all available voices on the system"""
    print("🎤 Available Voices on Your System:")
    print("="*50)
    
    # Test Windows SAPI voices
    print("\n1️⃣ Windows SAPI Voices:")
    try:
        import win32com.client
        voice = win32com.client.Dispatch("SAPI.SpVoice")
        voices = voice.GetVoices()
        
        for i in range(voices.Count):
            voice_info = voices.Item(i)
            voice_name = voice_info.GetDescription()
            
            # Determine if likely female
            is_female = any(name in voice_name.lower() for name in ['zira', 'hazel', 'female', 'woman', 'cortana'])
            is_male = any(name in voice_name.lower() for name in ['david', 'mark', 'male', 'man', 'george'])
            
            gender_indicator = "👩 (Female)" if is_female else "👨 (Male)" if is_male else "❓ (Unknown)"
            
            print(f"  {i+1}. {voice_name} {gender_indicator}")
    
    except Exception as e:
        print(f"  ❌ SAPI voices not available: {e}")
    
    # Test pyttsx3 voices
    print("\n2️⃣ pyttsx3 Voices:")
    try:
        import pyttsx3
        engine = pyttsx3.init()
        voices = engine.getProperty('voices')
        
        if voices:
            for i, voice in enumerate(voices):
                voice_name = voice.name
                
                # Determine if likely female
                is_female = any(name in voice_name.lower() for name in ['zira', 'hazel', 'female', 'woman', 'cortana'])
                is_male = any(name in voice_name.lower() for name in ['david', 'mark', 'male', 'man', 'george'])
                
                gender_indicator = "👩 (Female)" if is_female else "👨 (Male)" if is_male else "❓ (Unknown)"
                
                print(f"  {i+1}. {voice_name} {gender_indicator}")
                print(f"      ID: {voice.id}")
        else:
            print("  ❌ No pyttsx3 voices found")
        
        engine.stop()
    
    except Exception as e:
        print(f"  ❌ pyttsx3 voices not available: {e}")

async def test_female_voice():
    """Test female voice synthesis"""
    print("\n" + "="*50)
    print("👩 FEMALE VOICE TEST")
    print("="*50)
    
    # Initialize voice module
    await voice_module.initialize()
    
    # Test phrases that sound good in female voice
    female_test_phrases = [
        "Hello, I'm AVA, your personal voice assistant.",
        "How can I help you today?",
        "I'd be happy to assist you with that.",
        "Your request has been completed successfully.",
        "Is there anything else I can do for you?"
    ]
    
    print(f"Testing {len(female_test_phrases)} phrases with female voice...")
    
    for i, phrase in enumerate(female_test_phrases, 1):
        print(f"\n--- Female Voice Test {i} ---")
        print(f"💬 AVA says: '{phrase}'")
        
        try:
            # Generate speech with female voice
            audio_bytes = await voice_module.synthesize_speech(phrase)
            
            if audio_bytes and len(audio_bytes) > 1000:
                filename = f"female_voice_{i}.wav"
                with open(filename, 'wb') as f:
                    f.write(audio_bytes)
                
                print(f"✅ Generated: {filename} ({len(audio_bytes)} bytes)")
                
                # Play the audio
                if os.name == 'nt':
                    try:
                        import winsound
                        print("🔊 Playing female voice...")
                        winsound.PlaySound(filename, winsound.SND_FILENAME)
                        print("✅ Playback complete")
                    except Exception as e:
                        print(f"⚠️ Playback failed: {e}")
                
                # Wait for user feedback
                feedback = input("Rate this voice (1-5, or 's' to skip): ").strip()
                if feedback.isdigit():
                    rating = int(feedback)
                    print(f"📊 Voice rated: {rating}/5")
                
            else:
                print("❌ Voice generation failed")
        
        except Exception as e:
            print(f"❌ Error: {e}")
        
        await asyncio.sleep(0.5)

async def interactive_female_voice():
    """Interactive female voice test"""
    print("\n" + "="*50)
    print("🎭 INTERACTIVE FEMALE VOICE")
    print("="*50)
    print("Type what you want AVA to say in her female voice!")
    
    await voice_module.initialize()
    
    while True:
        text = input("\nAVA will say: ").strip()
        
        if text.lower() in ['quit', 'exit', 'q']:
            break
        
        if not text:
            continue
        
        try:
            print(f"👩 AVA (female voice): '{text}'")
            audio = await voice_module.synthesize_speech(text)
            
            if audio:
                filename = f"ava_female_{int(time.time())}.wav"
                with open(filename, 'wb') as f:
                    f.write(audio)
                
                print(f"💾 Saved: {filename}")
                
                # Play immediately
                if os.name == 'nt':
                    try:
                        import winsound
                        winsound.PlaySound(filename, winsound.SND_FILENAME)
                    except:
                        pass
            
        except Exception as e:
            print(f"❌ Error: {e}")

async def compare_voice_methods():
    """Compare different TTS methods for female voice quality"""
    print("\n" + "="*50)
    print("🔬 VOICE METHOD COMPARISON")
    print("="*50)
    
    test_text = "Hello, I am AVA. I'm here to help you with your tasks."
    
    methods = [
        ("Windows SAPI", voice_module._synthesize_with_sapi),
        ("pyttsx3", voice_module._synthesize_with_pyttsx3),
        ("Google TTS", voice_module._synthesize_with_gtts)
    ]
    
    for method_name, method_func in methods:
        print(f"\n🎯 Testing {method_name}...")
        try:
            audio = await method_func(test_text)
            if audio:
                filename = f"compare_{method_name.lower().replace(' ', '_')}.wav"
                with open(filename, 'wb') as f:
                    f.write(audio)
                
                print(f"✅ {method_name}: {len(audio)} bytes → {filename}")
                
                # Play for comparison
                if os.name == 'nt':
                    try:
                        import winsound
                        input(f"Press Enter to play {method_name}...")
                        winsound.PlaySound(filename, winsound.SND_FILENAME)
                    except:
                        pass
            else:
                print(f"❌ {method_name}: Failed")
        
        except Exception as e:
            print(f"❌ {method_name}: {e}")

async def main():
    """Main female voice test"""
    print("👩 AVA Female Voice Configuration & Test")
    print("Configuring AVA to use a pleasant female voice")
    
    # List available voices
    await list_available_voices()
    
    # Test female voice
    choice = input("\nTest female voice synthesis? (y/n): ").lower().strip()
    if choice == 'y':
        await test_female_voice()
    
    # Compare methods
    choice = input("\nCompare different TTS methods? (y/n): ").lower().strip()
    if choice == 'y':
        await compare_voice_methods()
    
    # Interactive test
    choice = input("\nRun interactive female voice test? (y/n): ").lower().strip()
    if choice == 'y':
        await interactive_female_voice()
    
    print("\n🎉 Female voice testing complete!")
    print("📁 Check the generated .wav files to compare voice quality")
    
    # Cleanup
    await voice_module.cleanup_models()

if __name__ == "__main__":
    asyncio.run(main())
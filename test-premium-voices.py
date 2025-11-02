#!/usr/bin/env python3
"""
Premium Natural Female Voice Test for AVA
Tests high-quality TTS engines with natural English accents
"""

import asyncio
import sys
import os
import time

# Add the python directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'python'))

from voice_module import voice_module

async def list_edge_voices():
    """List available Microsoft Edge TTS voices"""
    print("🎭 Microsoft Edge TTS Voices (Premium Quality)")
    print("="*60)
    
    try:
        import edge_tts
        
        # Get list of available voices
        voices = await edge_tts.list_voices()
        
        # Filter for English female voices
        english_female_voices = []
        for voice in voices:
            if (voice['Locale'].startswith('en-') and 
                voice['Gender'] == 'Female'):
                english_female_voices.append(voice)
        
        print(f"Found {len(english_female_voices)} English female voices:\n")
        
        for i, voice in enumerate(english_female_voices, 1):
            locale = voice['Locale']
            name = voice['ShortName']
            display_name = voice['FriendlyName']
            
            # Determine accent
            if 'GB' in locale:
                accent = "🇬🇧 British"
            elif 'US' in locale:
                accent = "🇺🇸 American"
            elif 'AU' in locale:
                accent = "🇦🇺 Australian"
            elif 'CA' in locale:
                accent = "🇨🇦 Canadian"
            elif 'IE' in locale:
                accent = "🇮🇪 Irish"
            else:
                accent = f"🌍 {locale}"
            
            print(f"{i:2d}. {display_name}")
            print(f"    Voice ID: {name}")
            print(f"    Accent: {accent}")
            print(f"    Locale: {locale}")
            print()
        
        return english_female_voices
        
    except Exception as e:
        print(f"❌ Could not list Edge voices: {e}")
        return []

async def test_premium_voices():
    """Test different premium voice engines"""
    print("\n" + "="*60)
    print("🎯 PREMIUM VOICE ENGINE COMPARISON")
    print("="*60)
    
    await voice_module.initialize()
    
    test_text = "Hello, I'm AVA, your intelligent voice assistant. I'm here to help you with whatever you need today."
    
    # Test different engines
    engines = [
        ("Microsoft Edge TTS (Sonia - British)", voice_module._synthesize_with_edge_tts),
        ("Google TTS (British Accent)", voice_module._synthesize_with_gtts),
        ("Windows SAPI (Zira)", voice_module._synthesize_with_sapi),
        ("pyttsx3 (System Default)", voice_module._synthesize_with_pyttsx3)
    ]
    
    results = []
    
    for engine_name, engine_func in engines:
        print(f"\n🔊 Testing: {engine_name}")
        try:
            start_time = time.time()
            audio = await engine_func(test_text)
            generation_time = time.time() - start_time
            
            if audio and len(audio) > 1000:
                filename = f"premium_{engine_name.lower().replace(' ', '_').replace('(', '').replace(')', '').replace('-', '_')}.wav"
                with open(filename, 'wb') as f:
                    f.write(audio)
                
                print(f"✅ Success: {len(audio)} bytes in {generation_time:.2f}s")
                print(f"💾 Saved: {filename}")
                
                results.append({
                    'name': engine_name,
                    'filename': filename,
                    'size': len(audio),
                    'time': generation_time,
                    'success': True
                })
                
                # Play for comparison
                if os.name == 'nt':
                    try:
                        import winsound
                        choice = input(f"Play {engine_name}? (y/n/q): ").lower().strip()
                        if choice == 'q':
                            break
                        elif choice == 'y':
                            print("🔊 Playing...")
                            winsound.PlaySound(filename, winsound.SND_FILENAME)
                    except:
                        pass
            else:
                print(f"❌ Failed: Generated {len(audio) if audio else 0} bytes")
                results.append({
                    'name': engine_name,
                    'success': False
                })
        
        except Exception as e:
            print(f"❌ Error: {e}")
            results.append({
                'name': engine_name,
                'success': False,
                'error': str(e)
            })
    
    # Summary
    print(f"\n📊 VOICE ENGINE COMPARISON RESULTS")
    print("="*60)
    for result in results:
        if result['success']:
            print(f"✅ {result['name']}")
            print(f"   Size: {result['size']:,} bytes")
            print(f"   Speed: {result['time']:.2f}s")
        else:
            print(f"❌ {result['name']}")
            if 'error' in result:
                print(f"   Error: {result['error']}")
        print()

async def test_different_accents():
    """Test different English accents"""
    print("\n" + "="*60)
    print("🌍 ENGLISH ACCENT COMPARISON")
    print("="*60)
    
    # Test text that showcases accent differences
    test_phrases = [
        "Hello, how are you today?",
        "I'd be delighted to assist you with that.",
        "The weather is rather lovely this afternoon.",
        "Would you like me to schedule that appointment?",
        "Thank you very much for using AVA."
    ]
    
    # Different accent configurations for Edge TTS
    accent_voices = [
        ("British (Sonia)", "en-GB-SoniaNeural"),
        ("British (Libby)", "en-GB-LibbyNeural"), 
        ("American (Aria)", "en-US-AriaNeural"),
        ("American (Jenny)", "en-US-JennyNeural"),
        ("Australian (Natasha)", "en-AU-NatashaNeural"),
        ("Irish (Emily)", "en-IE-EmilyNeural")
    ]
    
    for accent_name, voice_id in accent_voices:
        print(f"\n🎭 Testing {accent_name} accent...")
        
        for i, phrase in enumerate(test_phrases, 1):
            try:
                # Temporarily modify the voice for this test
                audio = await test_specific_voice(phrase, voice_id)
                
                if audio:
                    filename = f"accent_{accent_name.lower().replace(' ', '_').replace('(', '').replace(')', '')}_{i}.wav"
                    with open(filename, 'wb') as f:
                        f.write(audio)
                    
                    print(f"  {i}. '{phrase}' → {filename}")
                else:
                    print(f"  {i}. '{phrase}' → Failed")
            
            except Exception as e:
                print(f"  {i}. '{phrase}' → Error: {e}")

async def test_specific_voice(text: str, voice_id: str) -> bytes:
    """Test a specific Edge TTS voice"""
    try:
        import edge_tts
        import tempfile
        
        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
        temp_path = temp_file.name
        temp_file.close()
        
        try:
            # Generate speech with specific voice
            communicate = edge_tts.Communicate(text, voice_id)
            await communicate.save(temp_path)
            
            # Read the audio
            with open(temp_path, 'rb') as f:
                audio_bytes = f.read()
            
            return audio_bytes
            
        finally:
            try:
                os.unlink(temp_path)
            except:
                pass
                
    except Exception as e:
        raise Exception(f"Voice test failed: {e}")

async def interactive_premium_voice():
    """Interactive test with premium voices"""
    print("\n" + "="*60)
    print("🎤 INTERACTIVE PREMIUM VOICE TEST")
    print("="*60)
    print("AVA will speak with her premium natural voice!")
    
    await voice_module.initialize()
    
    while True:
        text = input("\nAVA will say (or 'quit'): ").strip()
        
        if text.lower() in ['quit', 'exit', 'q']:
            break
        
        if not text:
            continue
        
        try:
            print(f"🎭 AVA (Premium Voice): '{text}'")
            
            # Use the main synthesis method (will try Edge TTS first)
            audio = await voice_module.synthesize_speech(text)
            
            if audio:
                filename = f"ava_premium_{int(time.time())}.wav"
                with open(filename, 'wb') as f:
                    f.write(audio)
                
                print(f"✅ Generated: {filename} ({len(audio):,} bytes)")
                
                # Play immediately
                if os.name == 'nt':
                    try:
                        import winsound
                        winsound.PlaySound(filename, winsound.SND_FILENAME)
                    except:
                        pass
            else:
                print("❌ Voice generation failed")
        
        except Exception as e:
            print(f"❌ Error: {e}")

async def main():
    """Main premium voice test"""
    print("🎭 AVA Premium Natural Female Voice Test")
    print("Testing high-quality TTS engines with natural English accents")
    
    # List available premium voices
    await list_edge_voices()
    
    # Test premium engines
    choice = input("\nTest premium voice engines? (y/n): ").lower().strip()
    if choice == 'y':
        await test_premium_voices()
    
    # Test different accents
    choice = input("\nTest different English accents? (y/n): ").lower().strip()
    if choice == 'y':
        await test_different_accents()
    
    # Interactive test
    choice = input("\nRun interactive premium voice test? (y/n): ").lower().strip()
    if choice == 'y':
        await interactive_premium_voice()
    
    print("\n🎉 Premium voice testing complete!")
    print("🎯 Recommendation: Use Microsoft Edge TTS for best quality")
    print("📁 Check the generated .wav files to compare voice quality")
    
    # Cleanup
    await voice_module.cleanup_models()

if __name__ == "__main__":
    asyncio.run(main())
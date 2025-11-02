#!/usr/bin/env python3
"""
Simple voice test - Direct audio processing without WAV files
"""

import asyncio
import sys
import os
import time
import numpy as np

# Add the python directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'python'))

try:
    import pyaudio
    print("✅ PyAudio available for microphone input")
except ImportError:
    print("❌ PyAudio not available")
    sys.exit(1)

from voice_module import voice_module

async def simple_test():
    """Simple voice input test with direct audio processing"""
    print("🎙️ AVA Simple Voice Test")
    print("Direct audio processing - no WAV files")
    
    # Initialize voice module
    print("\n🔧 Loading Whisper model...")
    success = await voice_module.initialize()
    if not success:
        print("❌ Failed to initialize voice module")
        return
    
    print("✅ Whisper model loaded and ready!")
    
    # Setup microphone
    audio = pyaudio.PyAudio()
    
    # Audio settings - match Whisper expectations
    CHUNK = 1024
    FORMAT = pyaudio.paInt16  # 16-bit
    CHANNELS = 1              # Mono
    RATE = 16000             # 16kHz sample rate for Whisper
    RECORD_SECONDS = 5
    
    print(f"\n🎤 Recording {RECORD_SECONDS} seconds of audio...")
    print("💬 Say something clearly:")
    print("  - 'Hello AVA'")
    print("  - 'Open calculator'")
    print("  - 'Search Google for weather'")
    
    input("\nPress Enter to start recording...")
    
    # Start recording
    stream = audio.open(format=FORMAT,
                       channels=CHANNELS,
                       rate=RATE,
                       input=True,
                       frames_per_buffer=CHUNK)
    
    print("🔴 Recording... Speak clearly!")
    
    frames = []
    for i in range(0, int(RATE / CHUNK * RECORD_SECONDS)):
        data = stream.read(CHUNK, exception_on_overflow=False)
        frames.append(data)
        
        # Show progress
        progress = (i + 1) / (RATE / CHUNK * RECORD_SECONDS)
        bar_length = 20
        filled_length = int(bar_length * progress)
        bar = '█' * filled_length + '-' * (bar_length - filled_length)
        print(f'\r🎤 Recording: [{bar}] {progress*100:.0f}%', end='', flush=True)
    
    print("\n⏹️ Recording finished!")
    
    # Stop recording
    stream.stop_stream()
    stream.close()
    audio.terminate()
    
    # Convert to raw bytes for processing
    raw_audio_bytes = b''.join(frames)
    print(f"📊 Recorded {len(raw_audio_bytes)} bytes of raw audio")
    
    # Process directly with Whisper (no WAV file)
    print("🔄 Processing with Whisper...")
    try:
        # Convert bytes to numpy array directly
        audio_array = np.frombuffer(raw_audio_bytes, dtype=np.int16).astype(np.float32)
        audio_array = audio_array / 32768.0  # Normalize to [-1, 1]
        
        print(f"📈 Audio array: {len(audio_array)} samples, range: [{audio_array.min():.3f}, {audio_array.max():.3f}]")
        
        # Check if audio has content (not just silence)
        audio_level = np.sqrt(np.mean(audio_array**2))  # RMS level
        print(f"🔊 Audio level (RMS): {audio_level:.4f}")
        
        if audio_level < 0.001:
            print("⚠️ Audio level very low - try speaking louder")
        
        # Transcribe using the raw audio array
        transcription = await voice_module.transcribe_audio(audio_array)
        print(f"\n✅ Transcription: '{transcription}'")
        
        # Analyze the result
        if transcription.strip():
            print(f"\n🤖 AVA Analysis:")
            text = transcription.lower()
            if 'hello' in text or 'hi' in text:
                print("👋 Detected: Greeting")
                response = "Hello! I'm AVA, your voice assistant."
            elif 'open' in text and 'calculator' in text:
                print("🧮 Detected: Open Calculator")
                response = "Opening calculator application now."
            elif 'search' in text and 'google' in text:
                print("🔍 Detected: Google Search")
                response = "I'll search Google for you."
            else:
                print("💭 Detected: General speech")
                response = f"I heard you say: {transcription}"
            
            # Test TTS response
            print(f"\n🔊 AVA Response: '{response}'")
            try:
                tts_audio = await voice_module.synthesize_speech(response)
                print(f"✅ Generated {len(tts_audio)} bytes of TTS audio")
                
                # Save TTS for playback
                with open(f"ava_says_{int(time.time())}.wav", 'wb') as f:
                    f.write(tts_audio)
                print("💾 TTS audio saved")
                
            except Exception as e:
                print(f"⚠️ TTS error: {e}")
        else:
            print("❌ No speech detected - try speaking louder or closer to microphone")
        
    except Exception as e:
        print(f"❌ Processing failed: {e}")
        import traceback
        traceback.print_exc()
    
    # Cleanup
    await voice_module.cleanup_models()
    print("\n🧹 Cleanup completed")
    print("🎉 Simple voice test finished!")

if __name__ == "__main__":
    print("🚀 Starting Simple Voice Test...")
    asyncio.run(simple_test())
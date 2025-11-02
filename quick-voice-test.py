#!/usr/bin/env python3
"""
Quick voice test - Simple microphone recording and Whisper transcription
"""

import asyncio
import sys
import os
import time
import wave

# Add the python directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'python'))

try:
    import pyaudio
    print("✅ PyAudio available for microphone input")
except ImportError:
    print("❌ PyAudio not available")
    sys.exit(1)

from voice_module import voice_module

async def quick_test():
    """Quick voice input test"""
    print("🎙️ AVA Quick Voice Test")
    print("This will record 5 seconds of audio and transcribe it using Whisper")
    
    # Initialize voice module
    print("\n🔧 Loading Whisper model...")
    success = await voice_module.initialize()
    if not success:
        print("❌ Failed to initialize voice module")
        return
    
    print("✅ Whisper model loaded and ready!")
    
    # Setup microphone
    audio = pyaudio.PyAudio()
    
    # Audio settings
    CHUNK = 1024
    FORMAT = pyaudio.paInt16
    CHANNELS = 1
    RATE = 16000
    RECORD_SECONDS = 5
    
    print(f"\n🎤 Get ready to speak for {RECORD_SECONDS} seconds...")
    print("💬 Try saying something like:")
    print("  - 'Hello AVA, open calculator'")
    print("  - 'Search Google for today's weather'")
    print("  - 'Open notepad application'")
    
    input("\nPress Enter when ready to start recording...")
    
    # Start recording
    stream = audio.open(format=FORMAT,
                       channels=CHANNELS,
                       rate=RATE,
                       input=True,
                       frames_per_buffer=CHUNK)
    
    print("🔴 Recording... Speak now!")
    
    frames = []
    for i in range(0, int(RATE / CHUNK * RECORD_SECONDS)):
        data = stream.read(CHUNK)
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
    
    # Save audio to file
    audio_data = b''.join(frames)
    filename = f"voice_test_{int(time.time())}.wav"
    
    with wave.open(filename, 'wb') as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(audio.get_sample_size(FORMAT))
        wf.setframerate(RATE)
        wf.writeframes(audio_data)
    
    print(f"💾 Audio saved to {filename}")
    
    # Transcribe using Whisper
    print("🔄 Transcribing with Whisper...")
    try:
        transcription = await voice_module.transcribe_audio(audio_data)
        print(f"\n✅ Transcription: '{transcription}'")
        
        # Simple intent analysis
        text = transcription.lower()
        print(f"\n🤖 AVA Analysis:")
        if 'open' in text and 'calculator' in text:
            print("🧮 Detected: Open Calculator command")
        elif 'search' in text and 'google' in text:
            print("🔍 Detected: Google Search command")
        elif 'open' in text and 'notepad' in text:
            print("📝 Detected: Open Notepad command")
        elif 'hello' in text or 'hi' in text:
            print("👋 Detected: Greeting")
        else:
            print("💭 Detected: General speech")
        
        # Test TTS response
        print(f"\n🔊 AVA Response (TTS):")
        response = f"I heard you say: {transcription}"
        tts_audio = await voice_module.synthesize_speech(response)
        
        tts_filename = f"ava_response_{int(time.time())}.wav"
        with open(tts_filename, 'wb') as f:
            f.write(tts_audio)
        print(f"💾 AVA's response saved to {tts_filename}")
        
        print(f"\n🎉 Voice test completed successfully!")
        print(f"📁 Files created:")
        print(f"  - {filename} (your voice)")
        print(f"  - {tts_filename} (AVA's response)")
        
    except Exception as e:
        print(f"❌ Transcription failed: {e}")
        print("💡 This might happen if the audio is unclear or too quiet")
    
    # Cleanup
    await voice_module.cleanup_models()
    print("🧹 Cleanup completed")

if __name__ == "__main__":
    print("🚀 Starting Quick Voice Test...")
    asyncio.run(quick_test())
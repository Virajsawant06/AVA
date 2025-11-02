#!/usr/bin/env python3
"""
Real-time voice input test for AVA Voice Assistant
Captures microphone input and tests STT/TTS with actual user voice
"""

import asyncio
import sys
import os
import logging
import tempfile
import wave
import threading
import time
from pathlib import Path

# Add the python directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'python'))

try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False
    print("PyAudio not installed. Installing...")
    os.system("pip install pyaudio")
    try:
        import pyaudio
        PYAUDIO_AVAILABLE = True
    except ImportError:
        print("Failed to install PyAudio. Please install manually.")

from voice_module import voice_module, VoiceProcessingError

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class VoiceRecorder:
    """Real-time voice recorder using PyAudio"""
    
    def __init__(self, sample_rate=16000, chunk_size=1024):
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.audio = None
        self.stream = None
        self.frames = []
        self.is_recording = False
        
    def start_recording(self):
        """Start recording from microphone"""
        if not PYAUDIO_AVAILABLE:
            raise Exception("PyAudio not available for microphone recording")
        
        self.audio = pyaudio.PyAudio()
        
        # Find default input device
        try:
            device_info = self.audio.get_default_input_device_info()
            print(f"Using microphone: {device_info['name']}")
        except Exception as e:
            print(f"Could not get microphone info: {e}")
        
        self.stream = self.audio.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=self.sample_rate,
            input=True,
            frames_per_buffer=self.chunk_size
        )
        
        self.frames = []
        self.is_recording = True
        print("Recording started... Speak now!")
        
    def stop_recording(self):
        """Stop recording and return audio data"""
        if not self.is_recording:
            return None
        
        self.is_recording = False
        
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        
        if self.audio:
            self.audio.terminate()
        
        print("Recording stopped")
        
        if not self.frames:
            return None
        
        # Convert frames to bytes
        audio_data = b''.join(self.frames)
        return audio_data
    
    def record_for_duration(self, duration_seconds):
        """Record for a specific duration"""
        self.start_recording()
        
        start_time = time.time()
        while time.time() - start_time < duration_seconds and self.is_recording:
            try:
                data = self.stream.read(self.chunk_size, exception_on_overflow=False)
                self.frames.append(data)
            except Exception as e:
                print(f"Recording error: {e}")
                break
        
        return self.stop_recording()

async def test_real_voice_input():
    """Test with real user voice input"""
    print("AVA Real Voice Input Test\n")
    
    if not PYAUDIO_AVAILABLE:
        print("PyAudio is required for microphone input")
        print("Please install it with: pip install pyaudio")
        return
    
    try:
        # Initialize voice module
        print("Initializing AVA voice module...")
        success = await voice_module.initialize()
        if not success:
            print("Failed to initialize voice module")
            return
        print("Voice module ready")
        
        # Test microphone
        print("\nTesting microphone access...")
        recorder = VoiceRecorder()
        
        # Interactive voice testing loop
        while True:
            print("\n" + "="*50)
            print("AVA Voice Test Menu:")
            print("1. Record and transcribe (5 seconds)")
            print("2. Record and transcribe (10 seconds)")
            print("3. Test TTS - AVA speaks back")
            print("4. Full conversation test")
            print("5. Exit")
            print("="*50)
            
            choice = input("\nEnter your choice (1-5): ").strip()
            
            if choice == '1':
                await record_and_transcribe(recorder, 5)
            elif choice == '2':
                await record_and_transcribe(recorder, 10)
            elif choice == '3':
                await test_tts_response()
            elif choice == '4':
                await full_conversation_test(recorder)
            elif choice == '5':
                break
            else:
                print("Invalid choice. Please enter 1-5.")
        
        print("\nThanks for testing AVA voice capabilities!")
        
    except Exception as e:
        print(f"Test failed: {e}")
        logger.error(f"Voice test error: {e}")
    finally:
        # Cleanup
        try:
            await voice_module.cleanup_models()
            print("Cleanup completed")
        except Exception as e:
            print(f"Cleanup warning: {e}")

async def record_and_transcribe(recorder, duration):
    """Record user voice and transcribe it"""
    try:
        print(f"\n Recording for {duration} seconds...")
        print("💬 Say something like:")
        print("  - 'Open calculator'")
        print("  - 'Search Google for weather'")
        print("  - 'Hello AVA, how are you?'")
        
        # Countdown
        for i in range(3, 0, -1):
            print(f"Starting in {i}...")
            time.sleep(1)
        
        # Record audio
        audio_data = recorder.record_for_duration(duration)
        
        if not audio_data:
            print("No audio recorded")
            return
        
        print(f"Recorded {len(audio_data)} bytes of audio")
        
        # Save audio file for debugging
        temp_file = f"recorded_audio_{int(time.time())}.wav"
        with wave.open(temp_file, 'wb') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(16000)
            wav_file.writeframes(audio_data)
        print(f"Saved recording to {temp_file}")
        
        # Transcribe
        print("Transcribing your speech...")
        try:
            transcription = await voice_module.transcribe_audio(audio_data)
            print(f"You said: '{transcription}'")
            
            # Analyze what was said
            await analyze_voice_command(transcription)
            
        except Exception as e:
            print(f"Transcription failed: {e}")
            print("Try speaking louder or closer to the microphone")
        
    except Exception as e:
        print(f"Recording failed: {e}")

async def analyze_voice_command(transcription):
    """Analyze the transcribed voice command"""
    text = transcription.lower().strip()
    
    print(f"\nAVA analyzing: '{text}'")
    
    # Simple intent detection
    if 'open' in text and 'calculator' in text:
        print("Intent detected: Open Calculator")
        print("This would trigger: actionController.openApplication('calculator')")
    elif 'search' in text and 'google' in text:
        print("Intent detected: Google Search")
        query = text.replace('search google for', '').replace('search google', '').strip()
        print(f"This would trigger: actionController.performWebSearch('google', '{query}')")
    elif 'search' in text and 'wikipedia' in text:
        print("Intent detected: Wikipedia Search")
        query = text.replace('search wikipedia for', '').replace('search wikipedia', '').strip()
        print(f"This would trigger: actionController.performWebSearch('wikipedia', '{query}')")
    elif 'hello' in text or 'hi' in text:
        print("Intent detected: Greeting")
        print("This would trigger a friendly response")
    else:
        print("Intent: General conversation")
        print("This would be processed by the LLM for a response")

async def test_tts_response():
    """Test text-to-speech response"""
    print("\nTesting AVA's voice response...")
    
    responses = [
        "Hello! I am AVA, your voice assistant.",
        "I can help you open applications and search the web.",
        "What would you like me to do today?",
        "Calculator application is now opening.",
        "Searching Google for your query."
    ]
    
    for i, text in enumerate(responses, 1):
        print(f"\n{i}. AVA says: '{text}'")
        try:
            audio_bytes = await voice_module.synthesize_speech(text)
            print(f"Generated {len(audio_bytes)} bytes of speech audio")
            
            # Save TTS output
            tts_file = f"ava_speech_{i}.wav"
            with open(tts_file, 'wb') as f:
                f.write(audio_bytes)
            print(f"Saved AVA's speech to {tts_file}")
            
        except Exception as e:
            print(f"TTS failed: {e}")
        
        input("Press Enter to continue...")

async def full_conversation_test(recorder):
    """Full conversation test with voice input and TTS response"""
    print("\n💬 Full Conversation Test")
    print("This simulates a complete voice interaction with AVA")
    
    try:
        # Step 1: User speaks
        print("\nYour turn - speak a command:")
        audio_data = recorder.record_for_duration(5)
        
        if not audio_data:
            print("No audio recorded")
            return
        
        # Step 2: STT
        print("AVA is listening and understanding...")
        transcription = await voice_module.transcribe_audio(audio_data)
        print(f"AVA heard: '{transcription}'")
        
        # Step 3: Generate response
        response_text = generate_response(transcription)
        print(f"AVA responds: '{response_text}'")
        
        # Step 4: TTS
        print("AVA is speaking...")
        audio_response = await voice_module.synthesize_speech(response_text)
        
        # Save the conversation
        conversation_file = f"conversation_{int(time.time())}.txt"
        with open(conversation_file, 'w') as f:
            f.write(f"User: {transcription}\n")
            f.write(f"AVA: {response_text}\n")
        print(f"Conversation saved to {conversation_file}")
        
        print("Full conversation cycle completed!")
        
    except Exception as e:
        print(f"Conversation test failed: {e}")

def generate_response(user_input):
    """Generate a simple response based on user input"""
    text = user_input.lower().strip()
    
    if 'open' in text and 'calculator' in text:
        return "Opening calculator application now."
    elif 'search' in text and 'google' in text:
        return "Searching Google for your query."
    elif 'search' in text and 'wikipedia' in text:
        return "Searching Wikipedia for information."
    elif 'hello' in text or 'hi' in text:
        return "Hello! I'm AVA, your voice assistant. How can I help you today?"
    elif 'weather' in text:
        return "I'll search for the current weather information."
    elif 'time' in text:
        return "Let me check the current time for you."
    else:
        return "I understand you said: " + user_input + ". How can I help you with that?"

if __name__ == "__main__":
    print("Starting AVA Real Voice Input Test...")
    print("Make sure your microphone is connected and working!")
    asyncio.run(test_real_voice_input())
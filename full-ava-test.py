#!/usr/bin/env python3
"""
Full AVA End-to-End Test
Voice Input → Speech Recognition → Intent Processing → Action Execution → Voice Response
"""

import asyncio
import sys
import os
import time
import wave
import json
import subprocess

# Add the python directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'python'))

try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False

from voice_module import voice_module
from llm_module import llm_module

class AVAFullTest:
    """Complete AVA voice assistant test"""
    
    def __init__(self):
        self.audio = None
        self.node_controller_running = False
    
    async def initialize(self):
        """Initialize all AVA components"""
        print("🔧 Initializing AVA components...")
        
        # Initialize voice module
        voice_success = await voice_module.initialize()
        if not voice_success:
            raise Exception("Failed to initialize voice module")
        print("✅ Voice module ready")
        
        # Initialize LLM module
        try:
            llm_success = await llm_module._load_model()
            if llm_success:
                print("✅ LLM module ready")
            else:
                print("⚠️ LLM module not loaded (will use pattern matching)")
        except Exception as e:
            print(f"⚠️ LLM module failed: {e} (will use pattern matching)")
        
        print("🎉 AVA initialization complete!")
    
    def record_voice(self, duration=5):
        """Record voice input from microphone"""
        if not PYAUDIO_AVAILABLE:
            raise Exception("PyAudio not available")
        
        # Audio settings
        CHUNK = 1024
        FORMAT = pyaudio.paInt16
        CHANNELS = 1
        RATE = 16000
        
        audio = pyaudio.PyAudio()
        
        stream = audio.open(format=FORMAT,
                           channels=CHANNELS,
                           rate=RATE,
                           input=True,
                           frames_per_buffer=CHUNK)
        
        print(f"🔴 Recording for {duration} seconds... Speak now!")
        
        frames = []
        for i in range(0, int(RATE / CHUNK * duration)):
            data = stream.read(CHUNK)
            frames.append(data)
        
        print("⏹️ Recording stopped")
        
        stream.stop_stream()
        stream.close()
        audio.terminate()
        
        return b''.join(frames)
    
    async def process_voice_command(self, audio_data):
        """Process voice command through the full pipeline"""
        print("\n" + "="*60)
        print("🎯 PROCESSING VOICE COMMAND")
        print("="*60)
        
        # Step 1: Speech to Text
        print("1️⃣ Speech Recognition (Whisper)...")
        try:
            transcription = await voice_module.transcribe_audio(audio_data)
            print(f"   📝 Transcribed: '{transcription}'")
        except Exception as e:
            print(f"   ❌ STT failed: {e}")
            return None
        
        # Step 2: Intent Processing
        print("\n2️⃣ Intent Analysis (LLM)...")
        try:
            intent = await llm_module.parse_intent(transcription, use_llm=False)  # Use pattern matching for reliability
            print(f"   🎯 Intent: {intent.type.value}")
            print(f"   📊 Confidence: {intent.confidence:.2f}")
            print(f"   📋 Parameters: {intent.parameters}")
        except Exception as e:
            print(f"   ❌ Intent parsing failed: {e}")
            return None
        
        # Step 3: Action Execution (simulate)
        print("\n3️⃣ Action Execution...")
        action_result = await self.execute_action(intent)
        
        # Step 4: Generate Response
        print("\n4️⃣ Response Generation...")
        try:
            response = await llm_module.generate_response(intent)
            response_text = response.text
            print(f"   💬 Response: '{response_text}'")
        except Exception as e:
            print(f"   ⚠️ LLM response failed: {e}")
            # Fallback response
            response_text = self.generate_fallback_response(intent, action_result)
            print(f"   💬 Fallback response: '{response_text}'")
        
        # Step 5: Text to Speech
        print("\n5️⃣ Speech Synthesis (TTS)...")
        try:
            tts_audio = await voice_module.synthesize_speech(response_text)
            
            # Save TTS output
            tts_file = f"ava_response_{int(time.time())}.wav"
            with open(tts_file, 'wb') as f:
                f.write(tts_audio)
            print(f"   🔊 TTS audio saved to {tts_file}")
            
        except Exception as e:
            print(f"   ❌ TTS failed: {e}")
        
        print("\n✅ Voice command processing complete!")
        return {
            'transcription': transcription,
            'intent': intent,
            'action_result': action_result,
            'response': response_text
        }
    
    async def execute_action(self, intent):
        """Execute the action based on intent (simulate action controller)"""
        try:
            if intent.type.value == 'app_launch':
                app_name = intent.parameters.get('app', 'unknown')
                print(f"   🚀 Launching application: {app_name}")
                
                # Simulate app launch
                if app_name.lower() in ['calculator', 'calc']:
                    # Actually launch calculator for demo
                    try:
                        subprocess.Popen(['calc.exe'], shell=True)
                        return {'success': True, 'message': f'Calculator launched successfully'}
                    except Exception as e:
                        return {'success': False, 'message': f'Failed to launch calculator: {e}'}
                else:
                    return {'success': True, 'message': f'Would launch {app_name}'}
            
            elif intent.type.value == 'web_search':
                engine = intent.parameters.get('engine', 'google')
                query = intent.parameters.get('query', 'default search')
                print(f"   🔍 Web search: {engine} for '{query}'")
                
                # Simulate web search
                search_url = f"https://www.{engine}.com/search?q={query.replace(' ', '+')}"
                try:
                    subprocess.Popen(['start', search_url], shell=True)
                    return {'success': True, 'message': f'Opened {engine} search for {query}'}
                except Exception as e:
                    return {'success': False, 'message': f'Failed to open search: {e}'}
            
            else:
                print(f"   ❓ Unknown intent: {intent.type.value}")
                return {'success': False, 'message': 'Intent not supported'}
        
        except Exception as e:
            print(f"   ❌ Action execution failed: {e}")
            return {'success': False, 'message': str(e)}
    
    def generate_fallback_response(self, intent, action_result):
        """Generate a simple fallback response"""
        if action_result and action_result.get('success'):
            if intent.type.value == 'app_launch':
                app_name = intent.parameters.get('app', 'application')
                return f"I've opened {app_name} for you."
            elif intent.type.value == 'web_search':
                engine = intent.parameters.get('engine', 'Google')
                query = intent.parameters.get('query', 'your search')
                return f"I've opened {engine} search results for {query}."
            else:
                return "I've completed your request."
        else:
            return "I'm sorry, I couldn't complete that action."
    
    async def run_interactive_test(self):
        """Run interactive voice test"""
        print("🎙️ AVA Full End-to-End Voice Test")
        print("This tests the complete voice pipeline:")
        print("Voice → STT → Intent → Action → Response → TTS")
        
        if not PYAUDIO_AVAILABLE:
            print("❌ PyAudio required for microphone input")
            return
        
        await self.initialize()
        
        while True:
            print("\n" + "="*60)
            print("🎯 AVA VOICE ASSISTANT TEST")
            print("="*60)
            print("Commands to try:")
            print("  🧮 'Open calculator'")
            print("  🔍 'Search Google for weather'")
            print("  📚 'Search Wikipedia for Python'")
            print("  👋 'Hello AVA'")
            print("="*60)
            
            choice = input("\nPress Enter to record a voice command (or 'q' to quit): ").strip()
            if choice.lower() == 'q':
                break
            
            try:
                # Record voice
                audio_data = self.record_voice(duration=5)
                
                # Save recording
                recording_file = f"user_voice_{int(time.time())}.wav"
                with wave.open(recording_file, 'wb') as wf:
                    wf.setnchannels(1)
                    wf.setsampwidth(2)  # 16-bit
                    wf.setframerate(16000)
                    wf.writeframes(audio_data)
                print(f"💾 Recording saved to {recording_file}")
                
                # Process through full pipeline
                result = await self.process_voice_command(audio_data)
                
                if result:
                    print(f"\n📊 SUMMARY:")
                    print(f"   🎤 You said: '{result['transcription']}'")
                    print(f"   🎯 Intent: {result['intent'].type.value}")
                    print(f"   ⚡ Action: {result['action_result']['message']}")
                    print(f"   💬 AVA replied: '{result['response']}'")
                
            except Exception as e:
                print(f"❌ Test failed: {e}")
            
            print("\n" + "="*60)
        
        # Cleanup
        await voice_module.cleanup_models()
        print("\n👋 AVA test session ended. Goodbye!")

async def main():
    """Main test function"""
    test = AVAFullTest()
    await test.run_interactive_test()

if __name__ == "__main__":
    print("🚀 Starting Full AVA Voice Assistant Test...")
    asyncio.run(main())
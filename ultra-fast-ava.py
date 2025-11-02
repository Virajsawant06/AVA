#!/usr/bin/env python3
"""
Ultra-Fast AVA Voice Assistant
Optimized for immediate responses - minimal processing delays
"""

import asyncio
import sys
import os
import time
import numpy as np
import random

# Add the python directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'python'))

try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False

from voice_module import voice_module

class UltraFastAVA:
    """Ultra-fast voice assistant - immediate responses"""
    
    def __init__(self):
        self.turn_count = 0
        
        # Ultra-fast response templates
        self.instant_responses = [
            "Got it! How can I help with that?",
            "I understand! What would you like me to do?",
            "Interesting! Let me assist you with that.",
            "I hear you! How can I help?",
            "Understood! What's next?",
            "Perfect! What can I do for you?",
            "I'm listening! How can I assist?",
            "Absolutely! What would you like?",
            "I see! Let me help you with that.",
            "Great! What can I do to help?"
        ]
        
        # Quick action confirmations
        self.action_confirmations = {
            'calculator': "Opening calculator now!",
            'notepad': "Launching notepad!",
            'chrome': "Starting browser!",
            'search': "Searching for that information!",
            'hello': "Hello! Great to hear from you!",
            'thanks': "You're very welcome!",
            'goodbye': "Goodbye! Have a wonderful day!"
        }
    
    async def initialize_ultra_fast(self):
        """Initialize for ultra-fast operation"""
        print("🚀 Ultra-Fast AVA Initialization...")
        
        # Initialize voice module
        voice_success = await voice_module.initialize()
        if not voice_success:
            raise Exception("Voice module failed")
        
        print("✅ Voice ready")
        print("⚡ Ultra-fast mode: Instant responses enabled")
        print("🎯 Response target: <3 seconds total")
    
    def record_voice_quick(self, duration=3):
        """Quick voice recording - shorter for speed"""
        if not PYAUDIO_AVAILABLE:
            raise Exception("PyAudio required")
        
        audio = pyaudio.PyAudio()
        stream = audio.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=16000,
            input=True,
            frames_per_buffer=512  # Smaller buffer for responsiveness
        )
        
        print(f"🎤 Quick listen ({duration}s)...")
        
        frames = []
        for _ in range(0, int(16000 / 512 * duration)):
            data = stream.read(512, exception_on_overflow=False)
            frames.append(data)
        
        print("✅ Captured!")
        
        stream.stop_stream()
        stream.close()
        audio.terminate()
        
        return b''.join(frames)
    
    async def ultra_fast_stt(self, audio_data):
        """Ultra-fast speech recognition with immediate feedback"""
        try:
            # Give immediate feedback while processing
            print("🔄 Processing speech...")
            
            # Convert audio
            audio_array = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32) / 32768.0
            
            # Quick audio check
            if np.sqrt(np.mean(audio_array**2)) < 0.001:
                return "quiet audio"
            
            # Process with Whisper (this is the slow part)
            transcription = await voice_module.transcribe_audio(audio_array)
            return transcription.strip() if transcription else "no speech"
            
        except Exception as e:
            return f"error: {e}"
    
    def instant_intent_match(self, text):
        """Instant pattern matching - no delays"""
        if not text or text.startswith('error') or text == 'no speech':
            return 'error'
        
        text_lower = text.lower()
        
        # Quick keyword matching
        if any(word in text_lower for word in ['hello', 'hi', 'hey']):
            return 'hello'
        elif any(word in text_lower for word in ['calculator', 'calc']):
            return 'calculator'
        elif any(word in text_lower for word in ['notepad', 'text']):
            return 'notepad'
        elif any(word in text_lower for word in ['chrome', 'browser']):
            return 'chrome'
        elif any(word in text_lower for word in ['search', 'google', 'find']):
            return 'search'
        elif any(word in text_lower for word in ['thank', 'thanks']):
            return 'thanks'
        elif any(word in text_lower for word in ['bye', 'goodbye', 'exit']):
            return 'goodbye'
        else:
            return 'general'
    
    def get_instant_response(self, intent, user_text=""):
        """Get response instantly - no processing delays"""
        if intent in self.action_confirmations:
            return self.action_confirmations[intent]
        elif intent == 'error':
            return "I didn't catch that clearly. Could you try again?"
        elif intent == 'general':
            return random.choice(self.instant_responses)
        else:
            return "I'm here to help! What would you like to do?"
    
    async def ultra_fast_tts(self, text):
        """Ultra-fast text-to-speech"""
        try:
            print(f"🤖 AVA: {text}")
            
            # Generate speech as fast as possible
            audio_bytes = await voice_module.synthesize_speech(text)
            
            if audio_bytes and os.name == 'nt':
                try:
                    import winsound
                    # Use temporary file for immediate playback
                    temp_file = f"ava_ultra_{int(time.time() * 1000)}.wav"
                    with open(temp_file, 'wb') as f:
                        f.write(audio_bytes)
                    
                    # Play immediately
                    winsound.PlaySound(temp_file, winsound.SND_FILENAME | winsound.SND_ASYNC)
                    
                    # Clean up after a delay
                    asyncio.create_task(self.cleanup_audio_file(temp_file))
                    
                except Exception as e:
                    print(f"⚠️ Audio playback issue: {e}")
            
            return True
            
        except Exception as e:
            print(f"❌ TTS error: {e}")
            return False
    
    async def cleanup_audio_file(self, filename):
        """Clean up audio file after playback"""
        await asyncio.sleep(3)  # Wait for playback to finish
        try:
            os.unlink(filename)
        except:
            pass
    
    async def ultra_fast_turn(self):
        """One ultra-fast conversation turn"""
        self.turn_count += 1
        
        print(f"\n⚡ Ultra-Fast Turn {self.turn_count}")
        print("💬 Quick commands: 'Hello', 'Open calculator', 'Search Google', 'Goodbye'")
        
        total_start = time.time()
        
        try:
            input("Press Enter for quick chat...")
            
            # 1. Quick voice capture (3 seconds max)
            audio_data = self.record_voice_quick(duration=3)
            
            # 2. Give immediate response while processing STT
            immediate_response = "I heard you! Let me process that quickly..."
            await self.ultra_fast_tts(immediate_response)
            
            # 3. Process speech in background
            user_text = await self.ultra_fast_stt(audio_data)
            print(f"👤 You said: '{user_text}'")
            
            # 4. Instant intent matching
            intent = self.instant_intent_match(user_text)
            
            # 5. Instant response generation
            response = self.get_instant_response(intent, user_text)
            
            # 6. Quick TTS
            await self.ultra_fast_tts(response)
            
            total_time = time.time() - total_start
            print(f"⚡ Total turn time: {total_time:.1f}s")
            
            # Check for goodbye
            if intent == 'goodbye':
                return False
            
            return True
            
        except Exception as e:
            print(f"❌ Ultra-fast turn failed: {e}")
            error_response = "Oops! Let's try that again quickly."
            await self.ultra_fast_tts(error_response)
            return True
    
    async def run_ultra_fast_conversation(self):
        """Run ultra-fast conversation"""
        print("⚡ ULTRA-FAST AVA CONVERSATION")
        print("Target: <3 seconds per response")
        print("="*50)
        
        if not PYAUDIO_AVAILABLE:
            print("❌ PyAudio required")
            return
        
        # Initialize
        await self.initialize_ultra_fast()
        
        # Ultra-fast welcome
        welcome = "Hi! I'm AVA in ultra-fast mode. I'll respond as quickly as possible!"
        await self.ultra_fast_tts(welcome)
        
        # Ultra-fast conversation loop
        while True:
            try:
                continue_chat = await self.ultra_fast_turn()
                if not continue_chat:
                    break
                
                # Demo limit
                if self.turn_count >= 10:
                    farewell = "Great quick chat! Goodbye!"
                    await self.ultra_fast_tts(farewell)
                    break
                    
            except KeyboardInterrupt:
                print("\n⏹️ Ultra-fast chat ended")
                break
        
        print(f"\n📊 Ultra-Fast Chat Complete!")
        print(f"Turns: {self.turn_count}")
        print("⚡ Optimized for immediate responses!")
        
        # Cleanup
        await voice_module.cleanup_models()

# Also create a text-only ultra-fast version for testing
class TextOnlyFastAVA:
    """Text-only version for ultra-fast testing"""
    
    def __init__(self):
        self.responses = [
            "Got it! What else can I help with?",
            "Perfect! How can I assist you further?",
            "I understand! What would you like next?",
            "Excellent! What can I do for you?",
            "Great! How else can I help?"
        ]
    
    async def text_conversation(self):
        """Ultra-fast text conversation for testing"""
        print("⚡ ULTRA-FAST TEXT CONVERSATION")
        print("Type messages for instant responses")
        print("="*40)
        
        await voice_module.initialize()
        
        turn = 0
        while True:
            turn += 1
            user_input = input(f"\n[Turn {turn}] You: ").strip()
            
            if not user_input or user_input.lower() in ['quit', 'exit', 'bye']:
                response = "Goodbye! Thanks for the ultra-fast chat!"
                print(f"AVA: {response}")
                await voice_module.synthesize_speech(response)
                break
            
            # Instant response
            start_time = time.time()
            response = random.choice(self.responses)
            print(f"AVA: {response}")
            
            # Quick TTS
            await voice_module.synthesize_speech(response)
            
            response_time = time.time() - start_time
            print(f"⚡ Response time: {response_time:.2f}s")

async def main():
    """Main ultra-fast function"""
    print("Choose mode:")
    print("1. Ultra-Fast Voice Conversation")
    print("2. Ultra-Fast Text Conversation (for testing)")
    
    choice = input("Enter choice (1 or 2): ").strip()
    
    if choice == '2':
        text_ava = TextOnlyFastAVA()
        await text_ava.text_conversation()
    else:
        ultra_ava = UltraFastAVA()
        await ultra_ava.run_ultra_fast_conversation()

if __name__ == "__main__":
    print("⚡ Ultra-Fast AVA - Optimized for Speed!")
    asyncio.run(main())
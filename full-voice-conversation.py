#!/usr/bin/env python3
"""
Full Voice Conversation with AVA
Real voice input → STT → LLM conversation → TTS response
Complete natural conversation with Llama-3.2-1B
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
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False

from voice_module import voice_module
from llm_module import llm_module

class VoiceConversationAVA:
    """Full voice conversation system with AVA"""
    
    def __init__(self):
        self.conversation_history = []
        self.session_active = True
        
    async def initialize_ava(self):
        """Initialize all AVA components for conversation"""
        print("🤖 Initializing AVA for Voice Conversation...")
        
        # Initialize voice module (STT + TTS)
        voice_success = await voice_module.initialize()
        if not voice_success:
            raise Exception("Failed to initialize voice module")
        print("✅ Voice Module (STT/TTS) ready")
        
        # Initialize LLM module
        try:
            llm_success = await llm_module._load_model()
            if llm_success:
                print("✅ LLM Module (Llama-3.2-1B) ready")
            else:
                print("⚠️ LLM module not loaded - using pattern matching")
        except Exception as e:
            print(f"⚠️ LLM module: {e}")
        
        print("🎉 AVA is ready for conversation!")
        
    def record_voice_input(self, duration=5):
        """Record voice input from microphone"""
        if not PYAUDIO_AVAILABLE:
            raise Exception("PyAudio not available for microphone input")
        
        # Audio settings optimized for speech
        CHUNK = 1024
        FORMAT = pyaudio.paInt16
        CHANNELS = 1
        RATE = 16000
        
        audio = pyaudio.PyAudio()
        
        stream = audio.open(
            format=FORMAT,
            channels=CHANNELS,
            rate=RATE,
            input=True,
            frames_per_buffer=CHUNK
        )
        
        print(f"🎤 Listening for {duration} seconds... Speak now!")
        
        frames = []
        for i in range(0, int(RATE / CHUNK * duration)):
            data = stream.read(CHUNK, exception_on_overflow=False)
            frames.append(data)
            
            # Show recording progress
            progress = (i + 1) / (RATE / CHUNK * duration)
            bar_length = 20
            filled_length = int(bar_length * progress)
            bar = '█' * filled_length + '-' * (bar_length - filled_length)
            print(f'\r🎤 Recording: [{bar}] {progress*100:.0f}%', end='', flush=True)
        
        print("\n⏹️ Recording finished")
        
        stream.stop_stream()
        stream.close()
        audio.terminate()
        
        return b''.join(frames)
    
    async def process_voice_to_text(self, audio_data):
        """Convert voice to text using Whisper"""
        try:
            # Convert raw audio bytes to numpy array
            audio_array = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32) / 32768.0
            
            # Check audio level
            audio_level = np.sqrt(np.mean(audio_array**2))
            if audio_level < 0.001:
                raise Exception("Audio level too low - speak louder")
            
            # Transcribe with Whisper
            transcription = await voice_module.transcribe_audio(audio_array)
            
            if not transcription.strip():
                raise Exception("No speech detected")
            
            return transcription.strip()
            
        except Exception as e:
            raise Exception(f"Speech recognition failed: {e}")
    
    async def generate_llm_response(self, user_input):
        """Generate conversational response using Llama LLM"""
        try:
            # Create conversation context
            context = {
                "conversation_history": self.conversation_history[-5:],  # Last 5 exchanges
                "user_input": user_input
            }
            
            # Check for special commands first
            if any(word in user_input.lower() for word in ['goodbye', 'bye', 'exit', 'quit']):
                self.session_active = False
                return "Goodbye! It was lovely talking with you. Have a wonderful day!"
            
            # Check for action commands (app launch, web search, etc.)
            intent = await llm_module.parse_intent(user_input, use_llm=True)
            
            if intent.type.value != 'unknown':
                # Handle action commands
                if intent.type.value == 'app_launch':
                    app_name = intent.parameters.get('app', 'application')
                    return f"I'll open {app_name} for you right away."
                
                elif intent.type.value == 'web_search':
                    engine = intent.parameters.get('engine', 'Google')
                    query = intent.parameters.get('query', 'your search')
                    return f"I'll search {engine} for {query}. Opening your browser now."
                
                elif intent.type.value == 'email_draft':
                    recipient = intent.parameters.get('recipient', 'the recipient')
                    return f"I'll help you draft an email to {recipient}."
                
                elif intent.type.value == 'calendar_event':
                    title = intent.parameters.get('title', 'meeting')
                    return f"I'll schedule that {title} for you."
            
            # Generate conversational response using LLM
            try:
                # Create a conversational prompt for Llama
                conversation_prompt = self._build_conversation_prompt(user_input)
                
                # Use LLM for natural conversation
                response = await llm_module._generate_with_llm(conversation_prompt)
                
                if response and len(response.strip()) > 0:
                    return response.strip()
                else:
                    # Fallback to simple responses
                    return self._generate_fallback_response(user_input)
                    
            except Exception as e:
                print(f"⚠️ LLM generation failed: {e}")
                return self._generate_fallback_response(user_input)
            
        except Exception as e:
            print(f"❌ Response generation error: {e}")
            return "I'm sorry, I didn't quite catch that. Could you please repeat?"
    
    def _build_conversation_prompt(self, user_input):
        """Build a conversation prompt for the LLM"""
        # Simple conversational prompt optimized for 1B model
        prompt = f"""You are AVA, a helpful voice assistant. Respond naturally and conversationally.

User: {user_input}
AVA:"""
        return prompt
    
    def _generate_fallback_response(self, user_input):
        """Generate simple fallback responses"""
        user_lower = user_input.lower()
        
        # Greeting responses
        if any(word in user_lower for word in ['hello', 'hi', 'hey']):
            return "Hello! I'm AVA, your voice assistant. How can I help you today?"
        
        # How are you responses
        elif any(phrase in user_lower for phrase in ['how are you', 'how do you do']):
            return "I'm doing well, thank you for asking! I'm here and ready to help you with whatever you need."
        
        # What can you do responses
        elif any(phrase in user_lower for phrase in ['what can you do', 'help me', 'what do you do']):
            return "I can help you open applications, search the web, draft emails, schedule meetings, and have conversations with you. What would you like to do?"
        
        # Thank you responses
        elif any(word in user_lower for word in ['thank', 'thanks']):
            return "You're very welcome! I'm happy to help. Is there anything else you'd like to do?"
        
        # Weather questions
        elif 'weather' in user_lower:
            return "I can help you search for weather information. Would you like me to search Google for the current weather?"
        
        # Time questions
        elif 'time' in user_lower:
            current_time = time.strftime("%I:%M %p")
            return f"The current time is {current_time}."
        
        # Default response
        else:
            return f"That's interesting! You said '{user_input}'. How can I help you with that?"
    
    async def speak_response(self, text):
        """Convert text to speech and play it"""
        try:
            print(f"🔊 AVA says: '{text}'")
            
            # Generate speech using pyttsx3 (primary choice)
            audio_bytes = await voice_module.synthesize_speech(text)
            
            if audio_bytes:
                # Save audio file
                filename = f"ava_conversation_{int(time.time())}.wav"
                with open(filename, 'wb') as f:
                    f.write(audio_bytes)
                
                # Play audio on Windows
                if os.name == 'nt':
                    try:
                        import winsound
                        winsound.PlaySound(filename, winsound.SND_FILENAME)
                    except Exception as e:
                        print(f"⚠️ Audio playback failed: {e}")
                
                return True
            else:
                print("❌ Failed to generate speech")
                return False
                
        except Exception as e:
            print(f"❌ Speech synthesis error: {e}")
            return False
    
    async def conversation_turn(self):
        """Handle one turn of conversation"""
        try:
            print("\n" + "="*60)
            print("🎙️ YOUR TURN - Speak to AVA")
            print("="*60)
            print("💬 Say something like:")
            print("  • 'Hello AVA, how are you?'")
            print("  • 'What can you help me with?'")
            print("  • 'Open calculator'")
            print("  • 'Search Google for weather'")
            print("  • 'Tell me a joke'")
            print("  • 'Goodbye' (to end conversation)")
            
            input("\nPress Enter to start recording...")
            
            # Record user voice
            audio_data = self.record_voice_input(duration=5)
            
            # Convert speech to text
            print("🔄 Processing your speech...")
            user_text = await self.process_voice_to_text(audio_data)
            print(f"👤 You said: '{user_text}'")
            
            # Generate LLM response
            print("🧠 AVA is thinking...")
            ava_response = await self.generate_llm_response(user_text)
            
            # Speak the response
            await self.speak_response(ava_response)
            
            # Add to conversation history
            self.conversation_history.append({
                "user": user_text,
                "ava": ava_response,
                "timestamp": time.time()
            })
            
            return True
            
        except Exception as e:
            print(f"❌ Conversation turn failed: {e}")
            
            # AVA apologizes and continues
            apology = "I'm sorry, I had trouble understanding that. Could you please try again?"
            await self.speak_response(apology)
            return True
    
    async def run_conversation(self):
        """Run the full voice conversation loop"""
        print("🎭 AVA FULL VOICE CONVERSATION")
        print("Natural conversation with Llama-3.2-1B LLM")
        print("="*60)
        
        if not PYAUDIO_AVAILABLE:
            print("❌ PyAudio required for voice conversation")
            return
        
        # Initialize AVA
        await self.initialize_ava()
        
        # Welcome message
        welcome_msg = "Hello! I'm AVA, your voice assistant. I'm ready to have a conversation with you. What would you like to talk about?"
        await self.speak_response(welcome_msg)
        
        # Conversation loop
        turn_count = 0
        while self.session_active:
            turn_count += 1
            print(f"\n🔄 Conversation Turn {turn_count}")
            
            try:
                success = await self.conversation_turn()
                if not success:
                    break
                    
                # Check if user wants to continue
                if not self.session_active:
                    break
                    
                # Limit conversation length for demo
                if turn_count >= 10:
                    farewell = "We've had a lovely conversation! I'll say goodbye for now, but feel free to start a new conversation anytime."
                    await self.speak_response(farewell)
                    break
                    
            except KeyboardInterrupt:
                print("\n\n⏹️ Conversation interrupted by user")
                farewell = "Goodbye! Thanks for the conversation."
                await self.speak_response(farewell)
                break
            except Exception as e:
                print(f"❌ Conversation error: {e}")
                break
        
        # Conversation summary
        print(f"\n📊 CONVERSATION SUMMARY")
        print("="*40)
        print(f"Total turns: {turn_count}")
        print(f"Conversation history: {len(self.conversation_history)} exchanges")
        
        if self.conversation_history:
            print("\n💬 Conversation highlights:")
            for i, exchange in enumerate(self.conversation_history[-3:], 1):
                print(f"  {i}. You: '{exchange['user'][:50]}...'")
                print(f"     AVA: '{exchange['ava'][:50]}...'")
        
        # Cleanup
        await voice_module.cleanup_models()
        print("\n👋 Conversation ended. Goodbye!")

async def main():
    """Main conversation function"""
    conversation = VoiceConversationAVA()
    await conversation.run_conversation()

if __name__ == "__main__":
    print("🚀 Starting Full Voice Conversation with AVA...")
    asyncio.run(main())
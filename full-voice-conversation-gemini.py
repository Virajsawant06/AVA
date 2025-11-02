#!/usr/bin/env python3
"""
Full Voice Conversation with AVA using Google Gemini
Real voice input → STT → Google Gemini → TTS response
Complete natural conversation with Google's Gemini AI
"""

import asyncio
import sys
import os
import time
import numpy as np
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add the python directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'python'))

try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

from voice_module import voice_module

class VoiceConversationGemini:
    """Full voice conversation system with AVA using Google Gemini"""
    
    def __init__(self):
        self.conversation_history = []
        self.session_active = True
        self.gemini_model = None
        
        # Initialize Gemini client
        self.setup_gemini()
        
    def setup_gemini(self):
        """Setup Google Gemini client with API key from environment"""
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise Exception("GEMINI_API_KEY not found in environment variables")
        
        if not GEMINI_AVAILABLE:
            raise Exception("Google Generative AI package not installed. Run: pip install google-generativeai")
        
        # Configure Gemini
        genai.configure(api_key=api_key)
        
        # Initialize the model (using the latest available model)
        self.gemini_model = genai.GenerativeModel('gemini-2.5-flash')
        print("✅ Google Gemini client initialized")
        
    async def initialize_ava(self):
        """Initialize AVA components for conversation"""
        print("🤖 Initializing AVA for Voice Conversation with Google Gemini...")
        
        # Initialize voice module (STT + TTS)
        voice_success = await voice_module.initialize()
        if not voice_success:
            raise Exception("Failed to initialize voice module")
        print("✅ Voice Module (STT/TTS) ready")
        
        # Test Gemini connection
        try:
            response = await self.test_gemini_connection()
            print(f"✅ Gemini connection test: {response}")
        except Exception as e:
            print(f"⚠️ Gemini connection test failed: {e}")
            raise
        
        print("🎉 AVA with Google Gemini is ready for conversation!")
        
    async def test_gemini_connection(self):
        """Test Google Gemini API connection"""
        try:
            response = await asyncio.to_thread(
                self.gemini_model.generate_content,
                "Hello, respond with just 'Connected'"
            )
            return f"Connected successfully: {response.text.strip()}"
        except Exception as e:
            raise Exception(f"Gemini API test failed: {e}")
        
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
    
    async def generate_gemini_response(self, user_input):
        """Generate conversational response using Google Gemini"""
        try:
            # Check for special commands first
            if any(word in user_input.lower() for word in ['goodbye', 'bye', 'exit', 'quit']):
                self.session_active = False
                return "Goodbye! It was lovely talking with you. Have a wonderful day!"
            
            # Build conversation prompt for Gemini
            prompt = self._build_conversation_prompt(user_input)
            
            # Generate response using Gemini
            print("🧠 Asking Google Gemini...")
            response = await asyncio.to_thread(
                self.gemini_model.generate_content,
                prompt
            )
            
            assistant_response = response.text.strip()
            
            if assistant_response:
                return assistant_response
            else:
                return "I'm sorry, I didn't quite understand that. Could you please rephrase?"
                
        except Exception as e:
            print(f"❌ Gemini response generation error: {e}")
            return self._generate_fallback_response(user_input)
    
    def _build_conversation_prompt(self, user_input):
        """Build conversation prompt for Gemini"""
        # Build context from conversation history
        context = ""
        if self.conversation_history:
            context = "\n\nRecent conversation:\n"
            for exchange in self.conversation_history[-3:]:  # Last 3 exchanges
                context += f"User: {exchange['user']}\n"
                context += f"AVA: {exchange['ava']}\n"
        
        # Create the prompt
        prompt = f"""You are AVA, a helpful and friendly voice assistant. You should:
- Respond naturally and conversationally
- Keep responses concise (1-2 sentences, maximum 50 words)
- Be helpful and engaging
- If asked to perform actions like opening apps or searching, acknowledge the request positively
- Maintain a warm, professional tone
- Remember you're speaking, so avoid overly long responses
- Be conversational and personable

{context}

User: {user_input}
AVA:"""
        
        return prompt
    
    def _generate_fallback_response(self, user_input):
        """Generate simple fallback responses when Gemini fails"""
        user_lower = user_input.lower()
        
        # Greeting responses
        if any(word in user_lower for word in ['hello', 'hi', 'hey']):
            return "Hello! I'm AVA, your voice assistant. How can I help you today?"
        
        # How are you responses
        elif any(phrase in user_lower for phrase in ['how are you', 'how do you do']):
            return "I'm doing well, thank you for asking! I'm here and ready to help you."
        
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
        
        # App launch requests
        elif any(word in user_lower for word in ['open', 'launch', 'start']):
            return "I'll help you open that application right away."
        
        # Search requests
        elif any(word in user_lower for word in ['search', 'google', 'find']):
            return "I'll search for that information for you."
        
        # Default response
        else:
            return "That's interesting! How can I help you with that?"
    
    async def speak_response(self, text):
        """Convert text to speech and play it"""
        try:
            print(f"🔊 AVA (Gemini) says: '{text}'")
            
            # Generate speech using voice module
            audio_bytes = await voice_module.synthesize_speech(text)
            
            if audio_bytes:
                # Save audio file
                filename = f"ava_gemini_conversation_{int(time.time())}.wav"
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
            print("🎙️ YOUR TURN - Speak to AVA (powered by Google Gemini)")
            print("="*60)
            print("💬 Say something like:")
            print("  • 'Hello AVA, how are you today?'")
            print("  • 'What's the weather like?'")
            print("  • 'Tell me something interesting'")
            print("  • 'What can you help me with?'")
            print("  • 'Open calculator'")
            print("  • 'Search Google for news'")
            print("  • 'Tell me a joke'")
            print("  • 'Goodbye' (to end conversation)")
            
            input("\nPress Enter to start recording...")
            
            # Record user voice
            audio_data = self.record_voice_input(duration=5)
            
            # Convert speech to text
            print("🔄 Processing your speech...")
            user_text = await self.process_voice_to_text(audio_data)
            print(f"👤 You said: '{user_text}'")
            
            # Generate Gemini response
            ava_response = await self.generate_gemini_response(user_text)
            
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
        print("🎭 AVA FULL VOICE CONVERSATION WITH GOOGLE GEMINI")
        print("Natural conversation powered by Google Gemini AI")
        print("="*60)
        
        if not PYAUDIO_AVAILABLE:
            print("❌ PyAudio required for voice conversation")
            print("Install with: pip install pyaudio")
            return
        
        if not GEMINI_AVAILABLE:
            print("❌ Google Generative AI package required")
            print("Install with: pip install google-generativeai")
            return
        
        # Initialize AVA
        await self.initialize_ava()
        
        # Welcome message
        welcome_msg = "Hello! I'm AVA, your voice assistant powered by Google Gemini. I'm ready to have a natural conversation with you. What would you like to talk about?"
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
                if turn_count >= 15:
                    farewell = "We've had a wonderful conversation! I'll say goodbye for now, but feel free to start a new conversation anytime."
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
        print("Powered by: Google Gemini Pro")
        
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
    try:
        conversation = VoiceConversationGemini()
        await conversation.run_conversation()
    except Exception as e:
        print(f"❌ Failed to start conversation: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure GEMINI_API_KEY is set in your .env file")
        print("2. Install required packages: pip install google-generativeai python-dotenv")
        print("3. Check your internet connection")
        print("4. Verify your Gemini API key is valid")
        print("5. Get a Gemini API key at: https://makersuite.google.com/app/apikey")

if __name__ == "__main__":
    print("🚀 Starting Full Voice Conversation with AVA + Google Gemini...")
    asyncio.run(main())
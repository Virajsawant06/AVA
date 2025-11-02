"""
Voice processing module with CPU-optimized Whisper Tiny and Piper TTS
Optimized for 8GB systems with memory-efficient audio processing
"""
import logging
import io
import gc
import asyncio
import tempfile
import os
from typing import Optional, Dict, Any, Union
from pathlib import Path

import torch
import whisper
import numpy as np
import soundfile as sf
import librosa

# Try to import piper components with fallback
try:
    from piper import PiperVoice
    PIPER_AVAILABLE = True
except ImportError:
    PIPER_AVAILABLE = False
    PiperVoice = None

from config import get_config

logger = logging.getLogger(__name__)

class VoiceProcessingError(Exception):
    """Exception for voice processing errors"""
    pass

class VoiceModule:
    """
    Voice processing module with CPU-optimized speech recognition and synthesis
    """
    
    def __init__(self):
        self.config = get_config()
        self.whisper_model = None
        self.piper_voice = None
        self._model_loaded = False
        self._voice_loaded = False
        
        # Audio processing settings
        self.sample_rate = 16000  # Standard for Whisper
        self.chunk_duration = 30  # seconds
        self.max_audio_size_mb = 25  # Maximum audio file size
        
        logger.info("VoiceModule initialized")
    
    async def initialize(self) -> bool:
        """
        Initialize voice processing models
        Returns True if successful, False otherwise
        """
        try:
            await self._load_whisper_model()
            await self._load_piper_voice()
            logger.info("Voice module initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize voice module: {e}")
            return False
    
    async def _load_whisper_model(self):
        """Load CPU-optimized Whisper Tiny model"""
        try:
            if self.whisper_model is not None:
                return
            
            logger.info("Loading Whisper Tiny model for CPU inference...")
            
            # Set CPU-only mode
            torch.set_num_threads(self.config["inference"]["torch_num_threads"])
            
            # Load the smallest Whisper model for memory efficiency
            self.whisper_model = whisper.load_model(
                self.config["whisper"]["model_size"],
                device=self.config["whisper"]["device"]
            )
            
            # Optimize for CPU inference
            if hasattr(self.whisper_model, 'eval'):
                self.whisper_model.eval()
            
            self._model_loaded = True
            logger.info("Whisper Tiny model loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise VoiceProcessingError(f"Whisper model loading failed: {e}")
    
    async def _load_piper_voice(self):
        """Load Piper TTS voice model"""
        try:
            if not PIPER_AVAILABLE:
                raise VoiceProcessingError("Piper TTS not available - package not installed correctly")
            
            if self.piper_voice is not None:
                return
            
            logger.info("Loading Piper TTS voice...")
            
            # Create voices directory if it doesn't exist
            voices_dir = Path("./voices")
            voices_dir.mkdir(exist_ok=True)
            
            # For now, use a simple fallback approach
            # In a production environment, you would download the voice models
            try:
                # Try to load a basic voice model
                # This is a simplified approach - in production you'd download models
                logger.warning("Using simplified TTS approach - voice models need to be downloaded separately")
                
                # Create a mock voice for testing
                self.piper_voice = "mock_voice"  # Placeholder
                self._voice_loaded = True
                logger.info("Piper TTS voice loaded successfully (mock mode)")
                
            except Exception as e:
                logger.error(f"Failed to load Piper voice: {e}")
                raise VoiceProcessingError(f"Piper TTS loading failed: {e}")
            
        except Exception as e:
            logger.error(f"Failed to load Piper voice: {e}")
            raise VoiceProcessingError(f"Piper TTS loading failed: {e}")
    
    def _preprocess_audio(self, audio_data: Union[bytes, np.ndarray]) -> np.ndarray:
        """
        Preprocess audio data for Whisper
        Optimized for CPU processing with memory efficiency
        """
        try:
            # Convert bytes to numpy array if needed
            if isinstance(audio_data, bytes):
                # Convert raw audio bytes directly to numpy array
                # Assuming 16-bit PCM audio from PyAudio
                try:
                    # First try direct conversion from bytes (raw PCM)
                    audio = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32)
                    # Normalize from int16 range to float32 [-1, 1]
                    audio = audio / 32768.0
                    sr = self.sample_rate
                    logger.info(f"Loaded audio directly from bytes: {len(audio)} samples")
                except Exception as e:
                    logger.warning(f"Direct byte conversion failed: {e}, trying file method")
                    # Fallback: Use temporary file for complex audio data
                    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                        temp_file.write(audio_data)
                        temp_path = temp_file.name
                    
                    try:
                        # Load audio with librosa (memory efficient)
                        audio, sr = librosa.load(temp_path, sr=self.sample_rate, mono=True)
                    finally:
                        # Clean up temp file
                        os.unlink(temp_path)
            else:
                audio = audio_data
                sr = self.sample_rate
            
            # Ensure audio is float32 and normalized
            if audio.dtype != np.float32:
                audio = audio.astype(np.float32)
            
            # Normalize audio to [-1, 1] range
            if np.max(np.abs(audio)) > 0:
                audio = audio / np.max(np.abs(audio))
            
            # Resample if necessary
            if sr != self.sample_rate:
                audio = librosa.resample(audio, orig_sr=sr, target_sr=self.sample_rate)
            
            # Chunk audio if too long (memory optimization)
            max_samples = self.chunk_duration * self.sample_rate
            if len(audio) > max_samples:
                logger.warning(f"Audio too long ({len(audio)/self.sample_rate:.1f}s), truncating to {self.chunk_duration}s")
                audio = audio[:max_samples]
            
            return audio
            
        except Exception as e:
            logger.error(f"Audio preprocessing failed: {e}")
            raise VoiceProcessingError(f"Audio preprocessing failed: {e}")
    
    async def transcribe_audio(self, audio_data: Union[bytes, np.ndarray]) -> str:
        """
        Transcribe audio to text using Whisper Tiny
        
        Args:
            audio_data: Raw audio bytes or numpy array
            
        Returns:
            Transcribed text string
        """
        try:
            if not self._model_loaded:
                await self._load_whisper_model()
            
            # Preprocess audio
            audio = self._preprocess_audio(audio_data)
            
            # Transcribe with CPU-optimized settings
            logger.info("Starting audio transcription...")
            
            result = self.whisper_model.transcribe(
                audio,
                fp16=False,  # Use FP32 for CPU
                verbose=False
            )
            
            transcribed_text = result["text"].strip()
            
            if not transcribed_text:
                raise VoiceProcessingError("No speech detected in audio")
            
            logger.info(f"Transcription completed: '{transcribed_text[:50]}...'")
            
            # Memory cleanup
            del audio
            gc.collect()
            
            return transcribed_text
            
        except Exception as e:
            logger.error(f"Audio transcription failed: {e}")
            raise VoiceProcessingError(f"Transcription failed: {e}")
    
    async def synthesize_speech(self, text: str) -> bytes:
        """
        Convert text to speech using Windows SAPI or cross-platform TTS
        
        Args:
            text: Text to convert to speech
            
        Returns:
            Audio data as bytes (WAV format)
        """
        try:
            if not text or not text.strip():
                raise VoiceProcessingError("Empty text provided for synthesis")
            
            # Clean and prepare text
            text = text.strip()
            if len(text) > 500:  # Limit text length for memory efficiency
                text = text[:500] + "..."
                logger.warning("Text truncated to 500 characters for synthesis")
            
            logger.info(f"Synthesizing speech for text: '{text[:50]}...'")
            
            # Try different TTS methods - prioritize pyttsx3
            audio_bytes = None
            
            # Method 1: pyttsx3 (primary choice - local, reliable, female voice)
            try:
                audio_bytes = await self._synthesize_with_pyttsx3(text)
                if audio_bytes:
                    logger.info("TTS successful using pyttsx3 (primary choice)")
                    return audio_bytes
            except Exception as e:
                logger.warning(f"pyttsx3 failed: {e}")
            
            # Method 2: Windows SAPI with female voice (fallback for Windows)
            if os.name == 'nt':  # Windows
                try:
                    audio_bytes = await self._synthesize_with_sapi(text)
                    if audio_bytes:
                        logger.info("TTS successful using Windows SAPI (fallback)")
                        return audio_bytes
                except Exception as e:
                    logger.warning(f"Windows SAPI TTS failed: {e}")
            
            # Method 3: Local Piper TTS (if available)
            try:
                audio_bytes = await self._synthesize_with_local_piper(text)
                if audio_bytes:
                    logger.info("TTS successful using Local Piper TTS (fallback)")
                    return audio_bytes
            except Exception as e:
                logger.warning(f"Local Piper TTS failed: {e}")
            
            # Fallback: Generate a simple beep tone
            logger.warning("All TTS methods failed, generating tone as fallback")
            audio_bytes = self._generate_fallback_audio(text)
            
            if not audio_bytes:
                raise VoiceProcessingError("All TTS methods failed")
            
            logger.info(f"Speech synthesis completed, generated {len(audio_bytes)} bytes")
            return audio_bytes
            
        except Exception as e:
            logger.error(f"Speech synthesis failed: {e}")
            raise VoiceProcessingError(f"Speech synthesis failed: {e}")
    
    async def _synthesize_with_sapi(self, text: str) -> bytes:
        """Synthesize speech using Windows SAPI with female voice"""
        try:
            import win32com.client
            
            # Create SAPI voice object
            voice = win32com.client.Dispatch("SAPI.SpVoice")
            
            # Get available voices and select a female one
            voices = voice.GetVoices()
            female_voice = None
            
            # Look for female voices (Zira, Hazel, etc.)
            for i in range(voices.Count):
                voice_info = voices.Item(i)
                voice_name = voice_info.GetDescription()
                logger.info(f"Available voice: {voice_name}")
                
                # Prefer female voices
                if any(name in voice_name.lower() for name in ['zira', 'hazel', 'female', 'woman']):
                    female_voice = voice_info
                    logger.info(f"Selected female voice: {voice_name}")
                    break
                # Fallback: avoid obviously male voices
                elif not any(name in voice_name.lower() for name in ['david', 'mark', 'male', 'man']):
                    if female_voice is None:  # Use first non-male voice as fallback
                        female_voice = voice_info
            
            # Set the selected voice
            if female_voice:
                voice.Voice = female_voice
            
            # Create file stream for output
            file_stream = win32com.client.Dispatch("SAPI.SpFileStream")
            
            # Create temporary WAV file
            temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
            temp_path = temp_file.name
            temp_file.close()
            
            try:
                # Configure output to file
                file_stream.Open(temp_path, 3)  # 3 = SSFMCreateForWrite
                voice.AudioOutputStream = file_stream
                
                # Set voice properties for pleasant female voice
                voice.Rate = -1   # Slightly slower for clarity (-10 to 10)
                voice.Volume = 100  # Full volume (0 to 100)
                
                # Speak the text
                voice.Speak(text, 0)  # 0 = synchronous
                
                # Close the stream
                file_stream.Close()
                
                # Read the generated WAV file
                with open(temp_path, 'rb') as f:
                    audio_bytes = f.read()
                
                return audio_bytes
                
            finally:
                # Clean up temp file
                try:
                    os.unlink(temp_path)
                except:
                    pass
                    
        except ImportError:
            raise Exception("Windows SAPI not available (pywin32 not installed)")
        except Exception as e:
            raise Exception(f"SAPI synthesis failed: {e}")
    
    async def _synthesize_with_gtts(self, text: str) -> bytes:
        """Synthesize speech using Google Text-to-Speech with British accent"""
        try:
            from gtts import gTTS
            
            # Use British English for better accent
            # Available options: 'en' (US), 'en-uk' (UK), 'en-au' (Australia)
            tts = gTTS(
                text=text, 
                lang='en', 
                tld='co.uk',  # British accent
                slow=False
            )
            
            # Save to temporary file
            temp_file = tempfile.NamedTemporaryFile(suffix='.mp3', delete=False)
            temp_path = temp_file.name
            temp_file.close()
            
            try:
                # Generate speech
                tts.save(temp_path)
                
                # Convert MP3 to WAV using librosa
                audio, sr = librosa.load(temp_path, sr=22050)
                
                # Convert to WAV bytes
                audio_stream = io.BytesIO()
                sf.write(audio_stream, audio, sr, format='WAV')
                audio_bytes = audio_stream.getvalue()
                audio_stream.close()
                
                return audio_bytes
                
            finally:
                # Clean up temp file
                try:
                    os.unlink(temp_path)
                except:
                    pass
                    
        except ImportError:
            raise Exception("gTTS not available (install with: pip install gtts)")
        except Exception as e:
            raise Exception(f"gTTS synthesis failed: {e}")
    
    async def _synthesize_with_edge_tts(self, text: str) -> bytes:
        """Synthesize speech using Microsoft Edge TTS (ONLINE ONLY - NOT LOCAL)"""
        try:
            import edge_tts
            import random
            
            # Selected voices: Irish Emily, American Jenny, Australian Natasha
            selected_voices = [
                "en-IE-EmilyNeural",    # Irish Emily - warm, distinctive
                "en-US-JennyNeural",    # American Jenny - assistant-like
                "en-AU-NatashaNeural"   # Australian Natasha - friendly
            ]
            
            # Randomly select one of the 3 voices for variety
            voice = random.choice(selected_voices)
            logger.info(f"Using Edge TTS voice: {voice}")
            
            # Create temporary file for output
            temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
            temp_path = temp_file.name
            temp_file.close()
            
            try:
                # Generate speech using Edge TTS
                communicate = edge_tts.Communicate(text, voice)
                await communicate.save(temp_path)
                
                # Read the generated WAV file
                with open(temp_path, 'rb') as f:
                    audio_bytes = f.read()
                
                return audio_bytes
                
            finally:
                # Clean up temp file
                try:
                    os.unlink(temp_path)
                except:
                    pass
                    
        except ImportError:
            raise Exception("edge-tts not available (install with: pip install edge-tts)")
        except Exception as e:
            raise Exception(f"Edge TTS synthesis failed: {e}")
    
    async def _synthesize_with_azure_tts(self, text: str) -> bytes:
        """Synthesize speech using Azure Cognitive Services (requires API key)"""
        try:
            import azure.cognitiveservices.speech as speechsdk
            
            # This would require Azure API key - placeholder for now
            # In production, you'd set up Azure Speech Services
            raise Exception("Azure TTS requires API key configuration")
            
        except ImportError:
            raise Exception("Azure Speech SDK not available")
        except Exception as e:
            raise Exception(f"Azure TTS synthesis failed: {e}")
    
    async def _synthesize_with_local_piper(self, text: str) -> bytes:
        """Synthesize speech using local Piper TTS (open-source, offline)"""
        try:
            # Check if we have local Piper models
            models_dir = Path("./piper_models")
            if not models_dir.exists():
                raise Exception("Local Piper models not found. Run setup to download.")
            
            # Try to use local Piper installation
            import subprocess
            import tempfile
            
            # Available local female voices (would need to be downloaded)
            local_voices = [
                "en_US-lessac-medium.onnx",      # American female
                "en_GB-alba-medium.onnx",        # British female  
                "en_US-amy-medium.onnx"          # American female (alternative)
            ]
            
            # Find available voice model
            selected_voice = None
            for voice in local_voices:
                voice_path = models_dir / voice
                if voice_path.exists():
                    selected_voice = voice_path
                    break
            
            if not selected_voice:
                raise Exception("No local Piper voice models found")
            
            # Create temporary files
            temp_text = tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False)
            temp_audio = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
            
            try:
                # Write text to file
                temp_text.write(text)
                temp_text.close()
                temp_audio.close()
                
                # Run Piper TTS
                cmd = [
                    "piper",
                    "--model", str(selected_voice),
                    "--output_file", temp_audio.name,
                    "--input_file", temp_text.name
                ]
                
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                
                if result.returncode == 0:
                    # Read generated audio
                    with open(temp_audio.name, 'rb') as f:
                        audio_bytes = f.read()
                    return audio_bytes
                else:
                    raise Exception(f"Piper command failed: {result.stderr}")
                    
            finally:
                # Clean up temp files
                try:
                    os.unlink(temp_text.name)
                    os.unlink(temp_audio.name)
                except:
                    pass
                    
        except FileNotFoundError:
            raise Exception("Piper TTS not installed. Install with: pip install piper-tts")
        except Exception as e:
            raise Exception(f"Local Piper TTS failed: {e}")
    
    async def _setup_local_piper_models(self):
        """Download and setup local Piper TTS models"""
        try:
            models_dir = Path("./piper_models")
            models_dir.mkdir(exist_ok=True)
            
            # URLs for high-quality female voice models
            model_urls = {
                "en_US-lessac-medium.onnx": "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx",
                "en_US-lessac-medium.onnx.json": "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json",
                "en_GB-alba-medium.onnx": "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_GB/alba/medium/en_GB-alba-medium.onnx",
                "en_GB-alba-medium.onnx.json": "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_GB/alba/medium/en_GB-alba-medium.onnx.json"
            }
            
            import requests
            
            for filename, url in model_urls.items():
                model_path = models_dir / filename
                if not model_path.exists():
                    logger.info(f"Downloading {filename}...")
                    response = requests.get(url)
                    response.raise_for_status()
                    
                    with open(model_path, 'wb') as f:
                        f.write(response.content)
                    
                    logger.info(f"Downloaded {filename}")
            
            logger.info("Local Piper models setup complete")
            return True
            
        except Exception as e:
            logger.error(f"Failed to setup Piper models: {e}")
            return False
    
    async def _synthesize_with_pyttsx3(self, text: str) -> bytes:
        """Synthesize speech using pyttsx3 with female voice preference"""
        try:
            import pyttsx3
            
            # Initialize TTS engine
            engine = pyttsx3.init()
            
            # Set properties for pleasant female voice
            engine.setProperty('rate', 160)    # Slightly faster for natural speech
            engine.setProperty('volume', 0.9)  # Volume level (0.0 to 1.0)
            
            # Get available voices and prefer female ones
            voices = engine.getProperty('voices')
            selected_voice = None
            
            if voices:
                logger.info(f"Found {len(voices)} available voices:")
                
                # First pass: Look for explicitly female voices
                for voice in voices:
                    voice_name = voice.name.lower()
                    logger.info(f"Voice: {voice.name} (ID: {voice.id})")
                    
                    # Prefer female voices by name
                    if any(name in voice_name for name in ['zira', 'hazel', 'female', 'woman', 'cortana']):
                        selected_voice = voice
                        logger.info(f"Selected female voice: {voice.name}")
                        break
                
                # Second pass: Avoid male voices, pick first remaining
                if not selected_voice:
                    for voice in voices:
                        voice_name = voice.name.lower()
                        # Avoid obviously male voices
                        if not any(name in voice_name for name in ['david', 'mark', 'male', 'man', 'george']):
                            selected_voice = voice
                            logger.info(f"Selected non-male voice: {voice.name}")
                            break
                
                # Set the selected voice
                if selected_voice:
                    engine.setProperty('voice', selected_voice.id)
                else:
                    logger.warning("No suitable female voice found, using default")
            
            # Create temporary WAV file
            temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
            temp_path = temp_file.name
            temp_file.close()
            
            try:
                # Save speech to file
                engine.save_to_file(text, temp_path)
                engine.runAndWait()
                
                # Read the generated WAV file
                with open(temp_path, 'rb') as f:
                    audio_bytes = f.read()
                
                return audio_bytes
                
            finally:
                # Clean up
                engine.stop()
                try:
                    os.unlink(temp_path)
                except:
                    pass
                    
        except ImportError:
            raise Exception("pyttsx3 not available (install with: pip install pyttsx3)")
        except Exception as e:
            raise Exception(f"pyttsx3 synthesis failed: {e}")
    
    def _generate_fallback_audio(self, text: str) -> bytes:
        """Generate a simple tone as fallback when TTS fails"""
        try:
            # Generate a pleasant tone sequence based on text length
            sample_rate = 22050
            duration = min(len(text) * 0.1, 3.0)  # Max 3 seconds
            
            t = np.linspace(0, duration, int(sample_rate * duration), False)
            
            # Create a pleasant chord (C major)
            freq1 = 261.63  # C4
            freq2 = 329.63  # E4
            freq3 = 392.00  # G4
            
            # Generate tones with fade in/out
            tone1 = np.sin(2 * np.pi * freq1 * t) * 0.2
            tone2 = np.sin(2 * np.pi * freq2 * t) * 0.15
            tone3 = np.sin(2 * np.pi * freq3 * t) * 0.1
            
            # Combine tones
            audio = tone1 + tone2 + tone3
            
            # Apply fade in/out
            fade_samples = int(sample_rate * 0.1)  # 0.1 second fade
            if len(audio) > fade_samples * 2:
                # Fade in
                audio[:fade_samples] *= np.linspace(0, 1, fade_samples)
                # Fade out
                audio[-fade_samples:] *= np.linspace(1, 0, fade_samples)
            
            # Convert to WAV bytes
            audio_stream = io.BytesIO()
            sf.write(audio_stream, audio, sample_rate, format='WAV')
            audio_bytes = audio_stream.getvalue()
            audio_stream.close()
            
            logger.info(f"Generated fallback tone audio: {len(audio_bytes)} bytes")
            return audio_bytes
            
        except Exception as e:
            logger.error(f"Fallback audio generation failed: {e}")
            return b''
    
    def validate_audio_input(self, audio_data: bytes) -> bool:
        """
        Validate audio input size and format
        
        Args:
            audio_data: Raw audio bytes
            
        Returns:
            True if valid, raises exception if invalid
        """
        try:
            # Check file size
            size_mb = len(audio_data) / (1024 * 1024)
            if size_mb > self.max_audio_size_mb:
                raise VoiceProcessingError(
                    f"Audio file too large: {size_mb:.1f}MB (max: {self.max_audio_size_mb}MB)"
                )
            
            # Basic format validation
            if len(audio_data) < 1000:  # Minimum reasonable audio size
                raise VoiceProcessingError("Audio file too small or corrupted")
            
            return True
            
        except VoiceProcessingError:
            raise
        except Exception as e:
            raise VoiceProcessingError(f"Audio validation failed: {e}")
    
    async def cleanup_models(self):
        """Clean up loaded models to free memory"""
        try:
            if self.whisper_model is not None:
                del self.whisper_model
                self.whisper_model = None
                self._model_loaded = False
            
            if self.piper_voice is not None:
                del self.piper_voice
                self.piper_voice = None
                self._voice_loaded = False
            
            # Force garbage collection
            gc.collect()
            
            logger.info("Voice models cleaned up successfully")
            
        except Exception as e:
            logger.error(f"Model cleanup failed: {e}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current status of voice module"""
        return {
            "whisper_loaded": self._model_loaded,
            "piper_loaded": self._voice_loaded,
            "sample_rate": self.sample_rate,
            "max_audio_size_mb": self.max_audio_size_mb,
            "chunk_duration": self.chunk_duration
        }

# Global voice module instance
voice_module = VoiceModule()
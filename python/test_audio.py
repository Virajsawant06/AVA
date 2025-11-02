#!/usr/bin/env python3
"""
Simple script to test voice processing endpoints
"""
import base64
import requests
import json
import numpy as np
import soundfile as sf
import io

def create_test_audio():
    """Create a simple test audio file (sine wave)"""
    sample_rate = 16000
    duration = 2.0  # 2 seconds
    frequency = 440  # A4 note
    
    # Generate sine wave
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    audio_data = np.sin(2 * np.pi * frequency * t) * 0.3  # Lower amplitude
    
    # Convert to WAV bytes
    audio_stream = io.BytesIO()
    sf.write(audio_stream, audio_data, sample_rate, format='WAV')
    audio_bytes = audio_stream.getvalue()
    audio_stream.close()
    
    return audio_bytes

def test_transcription():
    """Test the transcription endpoint"""
    print("Creating test audio...")
    audio_bytes = create_test_audio()
    
    # Encode as base64
    audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
    
    print("Testing transcription endpoint...")
    response = requests.post(
        "http://localhost:8000/api/voice/transcribe",
        json={"audio_data": audio_base64},
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"Transcription successful!")
        print(f"Result: {result}")
    else:
        print(f"Transcription failed: {response.status_code}")
        print(f"Error: {response.text}")

def test_synthesis():
    """Test the synthesis endpoint"""
    print("Testing synthesis endpoint...")
    response = requests.post(
        "http://localhost:8000/api/voice/synthesize",
        json={"text": "Hello, this is a test of the AVA voice assistant."},
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"Synthesis successful!")
        print(f"Processing time: {result.get('processing_time_seconds', 'N/A')}s")
        print(f"Audio data length: {len(result.get('audio_data', ''))} characters")
    else:
        print(f"Synthesis failed: {response.status_code}")
        print(f"Error: {response.text}")

if __name__ == "__main__":
    print("Testing AVA Voice Processing Endpoints")
    print("=" * 40)
    
    test_synthesis()
    print()
    test_transcription()
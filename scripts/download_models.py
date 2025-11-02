#!/usr/bin/env python3
"""
Model Download Script for AVA Voice Assistant
Downloads required models for local LLM and TTS functionality
"""

import os
import sys
import requests
from pathlib import Path
import json

def download_file(url, filepath):
    """Download a file with progress bar"""
    print(f"📥 Downloading {filepath.name}...")
    
    response = requests.get(url, stream=True)
    response.raise_for_status()
    
    total_size = int(response.headers.get('content-length', 0))
    downloaded = 0
    
    with open(filepath, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                if total_size > 0:
                    percent = (downloaded / total_size) * 100
                    print(f"\r📊 Progress: {percent:.1f}% ({downloaded}/{total_size} bytes)", end='')
    
    print(f"\n✅ Downloaded {filepath.name}")

def download_piper_models():
    """Download Piper TTS models"""
    print("🎤 Downloading Piper TTS models...")
    
    piper_dir = Path("piper_models")
    piper_dir.mkdir(exist_ok=True)
    
    models = [
        {
            "name": "en_US-lessac-medium",
            "onnx_url": "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx",
            "json_url": "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json"
        }
    ]
    
    for model in models:
        onnx_path = piper_dir / f"{model['name']}.onnx"
        json_path = piper_dir / f"{model['name']}.onnx.json"
        
        if not onnx_path.exists():
            download_file(model['onnx_url'], onnx_path)
        else:
            print(f"⏭️  {onnx_path.name} already exists, skipping")
            
        if not json_path.exists():
            download_file(model['json_url'], json_path)
        else:
            print(f"⏭️  {json_path.name} already exists, skipping")

def download_llama_model():
    """Download Llama model files"""
    print("🦙 Downloading Llama 3.2 1B model...")
    print("⚠️  Note: This requires Hugging Face authentication for Llama models")
    print("📝 Please use: huggingface-cli login")
    print("🔗 Then run: huggingface-cli download meta-llama/Llama-3.2-1B-Instruct --local-dir Llama-3.2-1B-Instruct")
    
    # Create directory
    llama_dir = Path("Llama-3.2-1B-Instruct")
    llama_dir.mkdir(exist_ok=True)
    
    print(f"📁 Created directory: {llama_dir}")
    print("🔑 Manual download required due to Llama license requirements")

def main():
    """Main download function"""
    print("🚀 AVA Voice Assistant - Model Downloader")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path("requirements.txt").exists():
        print("❌ Please run this script from the AVA project root directory")
        sys.exit(1)
    
    print("📋 Available downloads:")
    print("1. Piper TTS models (~60MB each)")
    print("2. Llama 3.2 1B model (~1GB) - Manual download")
    print("3. Both")
    print("4. Skip (use Gemini API instead)")
    
    choice = input("\n🔢 Enter your choice (1-4): ").strip()
    
    if choice == "1":
        download_piper_models()
    elif choice == "2":
        download_llama_model()
    elif choice == "3":
        download_piper_models()
        download_llama_model()
    elif choice == "4":
        print("⏭️  Skipping model downloads")
        print("💡 Make sure to set USE_GEMINI=true in your .env file")
    else:
        print("❌ Invalid choice")
        sys.exit(1)
    
    print("\n✅ Model download process completed!")
    print("🔧 Next steps:")
    print("   1. Configure your .env file")
    print("   2. Run: conda activate ava-env")
    print("   3. Run: npm start")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️  Download cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
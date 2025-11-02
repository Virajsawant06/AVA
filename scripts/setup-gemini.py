#!/usr/bin/env python3
"""
Setup script for Google Gemini integration
Run this to enable Gemini AI for demonstration purposes
"""

import subprocess
import sys
import os
from pathlib import Path

def install_gemini():
    """Install Google Generative AI library"""
    print("🔧 Installing Google Generative AI library...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "google-generativeai>=0.3.0"])
        print("✅ Google Generative AI library installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install Google Generative AI: {e}")
        return False

def setup_environment():
    """Setup environment variables for Gemini"""
    env_file = Path(".env")
    
    if not env_file.exists():
        print("📝 Creating .env file from template...")
        template_file = Path(".env.template")
        if template_file.exists():
            import shutil
            shutil.copy(template_file, env_file)
        else:
            print("❌ .env.template not found")
            return False
    
    # Read current .env content
    with open(env_file, 'r') as f:
        content = f.read()
    
    # Check if Gemini settings are already configured
    if "USE_GEMINI=true" in content:
        print("✅ Gemini is already enabled in .env")
        return True
    
    print("\n🔑 Gemini API Key Setup:")
    print("1. Go to https://makersuite.google.com/app/apikey")
    print("2. Create a new API key")
    print("3. Copy the API key")
    
    api_key = input("\nEnter your Gemini API key (or press Enter to skip): ").strip()
    
    if api_key:
        # Update .env file
        lines = content.split('\n')
        updated_lines = []
        
        for line in lines:
            if line.startswith("GEMINI_API_KEY="):
                updated_lines.append(f"GEMINI_API_KEY={api_key}")
            elif line.startswith("USE_GEMINI="):
                updated_lines.append("USE_GEMINI=true")
            else:
                updated_lines.append(line)
        
        # If USE_GEMINI wasn't found, add it
        if not any(line.startswith("USE_GEMINI=") for line in lines):
            updated_lines.append("USE_GEMINI=true")
        
        with open(env_file, 'w') as f:
            f.write('\n'.join(updated_lines))
        
        print("✅ Environment configured for Gemini")
        return True
    else:
        print("⚠️  Skipping API key setup. You can configure it later in .env")
        return False

def main():
    print("🚀 AVA Voice Assistant - Gemini Setup")
    print("=====================================\n")
    
    # Install library
    if not install_gemini():
        print("❌ Setup failed: Could not install required library")
        return 1
    
    # Setup environment
    if setup_environment():
        print("\n🎉 Gemini setup complete!")
        print("\nNext steps:")
        print("1. Make sure your GEMINI_API_KEY is set in .env")
        print("2. Set USE_GEMINI=true in .env")
        print("3. Restart AVA: npm start")
        print("\n💡 To switch back to local LLM, set USE_GEMINI=false in .env")
    else:
        print("\n⚠️  Partial setup complete. Please configure your API key in .env manually.")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
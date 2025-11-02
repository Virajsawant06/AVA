#!/usr/bin/env python3
"""
AVA Demo Startup Script
Starts both backend API and frontend server
"""

import subprocess
import threading
import time
import webbrowser
import os
import sys
import signal

def start_backend():
    """Start the simple backend"""
    print("🚀 Starting AVA Demo Backend...")
    try:
        subprocess.run([sys.executable, "simple-backend.py"], cwd=os.path.dirname(__file__))
    except KeyboardInterrupt:
        print("\n🛑 Backend stopped")

def start_frontend():
    """Start the frontend server"""
    print("🌐 Starting Frontend Server...")
    try:
        subprocess.run([sys.executable, "server.py"], cwd=os.path.dirname(__file__))
    except KeyboardInterrupt:
        print("\n🛑 Frontend stopped")

def main():
    print("🎤 AVA Voice Assistant Demo")
    print("=" * 50)
    print("🔧 Starting services...")
    
    # Start backend in a separate thread
    backend_thread = threading.Thread(target=start_backend, daemon=True)
    backend_thread.start()
    
    # Wait a moment for backend to start
    time.sleep(3)
    
    # Start frontend in a separate thread
    frontend_thread = threading.Thread(target=start_frontend, daemon=True)
    frontend_thread.start()
    
    # Wait a moment for frontend to start
    time.sleep(2)
    
    print("\n✅ Services started successfully!")
    print("📱 Frontend: http://localhost:8080")
    print("🔗 Backend API: http://localhost:8001")
    print("📧 Email functionality: Enabled")
    print("📅 Calendar functionality: Enabled")
    print("\n🎯 Demo Features:")
    print("  • Click 'New Agent' to add Mock Interview")
    print("  • Select Email Agent for email functionality")
    print("  • Click microphone to start voice conversation")
    print("  • Real email sending with actual SMTP")
    print("  • Calendar scheduling with meeting invites")
    print("\n⏹️  Press Ctrl+C to stop all services")
    
    # Open browser
    try:
        webbrowser.open('http://localhost:8080')
    except:
        pass
    
    try:
        # Keep main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Shutting down AVA Demo...")
        print("👋 Thanks for using AVA!")

if __name__ == "__main__":
    main()
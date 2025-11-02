#!/usr/bin/env python3
"""
Simple HTTP server for AVA Demo Frontend
Run with: python server.py
"""

import http.server
import socketserver
import webbrowser
import os
import sys

PORT = 8082

class CustomHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        super().end_headers()

def main():
    # Change to the demo-frontend directory
    demo_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(demo_dir)
    
    # Create server
    with socketserver.TCPServer(("", PORT), CustomHTTPRequestHandler) as httpd:
        print(f"🚀 AVA Demo Server starting...")
        print(f"📱 Server running at: http://localhost:{PORT}")
        print(f"📂 Serving from: {demo_dir}")
        print(f"🌐 Opening browser...")
        print(f"⏹️  Press Ctrl+C to stop")
        
        # Open browser
        webbrowser.open(f'http://localhost:{PORT}')
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print(f"\n🛑 Server stopped")
            sys.exit(0)

if __name__ == "__main__":
    main()
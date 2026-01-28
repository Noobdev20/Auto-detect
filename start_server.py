#!/usr/bin/env python3
"""
Startup script to run both the API server and optionally a web server
This makes it easy to run everything with one command.
"""

import subprocess
import sys
import time
import webbrowser
import os
from pathlib import Path

def check_port(port):
    """Check if a port is already in use"""
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('127.0.0.1', port))
    sock.close()
    return result == 0

def main():
    print("=" * 60)
    print("Chain Confusion Resolver - Server Startup")
    print("=" * 60)
    print()
    
    # Check if API server port is available
    if check_port(5000):
        print("⚠️  Port 5000 is already in use.")
        print("   Another process might be running the API server.")
        response = input("   Continue anyway? (y/n): ").strip().lower()
        if response != 'y':
            print("Exiting...")
            return
    else:
        print("✓ Port 5000 is available for API server")
    
    print()
    print("Starting API server on http://127.0.0.1:5000")
    print("Press Ctrl+C to stop all servers")
    print()
    print("-" * 60)
    
    # Start API server
    try:
        api_process = subprocess.Popen(
            [sys.executable, 'api_server.py'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Wait a moment for server to start
        time.sleep(2)
        
        # Check if process is still running
        if api_process.poll() is not None:
            print("❌ API server failed to start!")
            stdout, stderr = api_process.communicate()
            print("Error output:", stderr)
            return
        
        print("✅ API server started successfully!")
        print()
        print("📝 Next steps:")
        print("   1. Open web_ui.html in your browser")
        print("   2. Or use VS Code's Live Server extension")
        print("   3. The API will be available at http://127.0.0.1:5000")
        print()
        print("💡 Tip: You can open web_ui.html directly - it will connect to the API")
        print()
        print("-" * 60)
        print("API server is running. Press Ctrl+C to stop.")
        print("-" * 60)
        
        # Keep the script running
        try:
            api_process.wait()
        except KeyboardInterrupt:
            print("\n\nStopping API server...")
            api_process.terminate()
            api_process.wait()
            print("✅ Server stopped.")
            
    except FileNotFoundError:
        print("❌ Error: api_server.py not found!")
        print("   Make sure you're running this from the correct directory.")
    except Exception as e:
        print(f"❌ Error starting server: {e}")

if __name__ == '__main__':
    main()

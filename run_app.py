#!/usr/bin/env python3
"""
Startup script for the Student Simulator web application.
"""

import os
import webbrowser
import threading
import time
from app import app

def open_browser():
    """Open the browser after a short delay."""
    time.sleep(2)  # Wait for Flask to start
    # Open a new tab with a cache-busting query to avoid 304 caching issues
    url = f"http://localhost:5000/?t={int(time.time())}"
    webbrowser.open_new(url)

def main():
    """Start the Flask application and open the browser."""
    print("=" * 60)
    print("STUDENT SIMULATOR WEB APPLICATION")
    print("=" * 60)
    print("Starting Flask backend...")
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        print("\n⚠️  WARNING: .env file not found!")
        print("Please create a .env file with your OpenAI API key:")
        print("OPENAI_API_KEY=your_api_key_here")
        print("\nThe application will still start, but you'll need to set up the API key to use it.")
        print("-" * 60)
    
    # Start browser in a separate thread
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    print("Backend starting at: http://localhost:5000")
    print("Frontend will open at: http://localhost:5000")
    print("Press Ctrl+C to stop the server")
    print("=" * 60)
    
    try:
        app.run(debug=True, port=5000, use_reloader=False)
    except KeyboardInterrupt:
        print("\nShutting down server...")

if __name__ == '__main__':
    main()

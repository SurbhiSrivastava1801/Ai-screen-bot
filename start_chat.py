"""
Simple launcher for the Web Scraping Agent Chat GUI
"""

import sys
import os

def main():
    """Launch the chat GUI."""
    
    print("🤖 Starting Web Scraping Agent Chat...")
    print("=" * 50)
    
    try:
        # Check if tkinter is available
        import tkinter as tk
        print("✅ GUI library (tkinter) is available")
        
        # Import and run the GUI
        from scraper_gui import main as run_gui
        print("✅ Chat interface loaded")
        print("🚀 Opening chat window...")
        
        # Run the GUI
        run_gui()
        
    except ImportError as e:
        print(f"❌ Error: {e}")
        print("\n🔧 To fix this:")
        print("1. Make sure you have Python with tkinter installed")
        print("2. On Linux: sudo apt-get install python3-tk")
        print("3. On macOS: tkinter should be included with Python")
        print("4. On Windows: tkinter should be included with Python")
        print("\n💡 Alternative: Use the command line interface:")
        print("   python scraper_cli.py")
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        print("\n💡 Try the command line interface instead:")
        print("   python scraper_cli.py")


if __name__ == "__main__":
    main()

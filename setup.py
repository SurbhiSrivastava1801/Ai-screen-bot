"""
Setup script for AI Screen Bot.

This script helps set up the environment and dependencies for the AI Screen Bot.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path


def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        return False
    
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True


def install_dependencies():
    """Install required dependencies."""
    print("\n📦 Installing dependencies...")
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False


def setup_environment():
    """Set up environment file."""
    print("\n🔧 Setting up environment...")
    
    env_file = Path(".env")
    env_example = Path("env.example")
    
    if env_file.exists():
        print("✅ .env file already exists")
        return True
    
    if not env_example.exists():
        print("❌ env.example file not found")
        return False
    
    # Copy env.example to .env
    shutil.copy(env_example, env_file)
    print("✅ Created .env file from env.example")
    
    print("\n⚠️  IMPORTANT: Edit .env file and add your OpenAI API key")
    print("   Get your API key from: https://platform.openai.com/api-keys")
    
    return True


def create_directories():
    """Create necessary directories."""
    print("\n📁 Creating directories...")
    
    directories = ["logs", "example_plans", "tests"]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")
    
    return True


def check_tesseract():
    """Check if Tesseract OCR is available."""
    print("\n🔍 Checking Tesseract OCR...")
    
    try:
        import pytesseract
        # Try to get version
        version = pytesseract.get_tesseract_version()
        print(f"✅ Tesseract OCR found: {version}")
        return True
    except Exception as e:
        print("⚠️  Tesseract OCR not found or not configured")
        print("   The bot will work without it, but text recognition will be limited")
        print("   Install instructions:")
        print("   - Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki")
        print("   - macOS: brew install tesseract")
        print("   - Linux: sudo apt-get install tesseract-ocr")
        return False


def run_basic_test():
    """Run basic functionality test."""
    print("\n🧪 Running basic test...")
    
    try:
        result = subprocess.run([sys.executable, "test_bot.py"], 
                              capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            print("✅ Basic test passed")
            return True
        else:
            print("❌ Basic test failed")
            print("Error output:", result.stderr)
            return False
            
    except subprocess.TimeoutExpired:
        print("⏰ Test timed out")
        return False
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False


def main():
    """Main setup function."""
    print("🤖 AI Screen Bot Setup")
    print("=" * 30)
    
    steps = [
        ("Python Version", check_python_version),
        ("Dependencies", install_dependencies),
        ("Environment", setup_environment),
        ("Directories", create_directories),
        ("Tesseract OCR", check_tesseract),
        ("Basic Test", run_basic_test)
    ]
    
    passed = 0
    total = len(steps)
    
    for step_name, step_func in steps:
        print(f"\n{passed + 1}/{total} - {step_name}")
        if step_func():
            passed += 1
        else:
            print(f"❌ {step_name} failed")
    
    print(f"\n📊 Setup Results: {passed}/{total} steps completed")
    
    if passed == total:
        print("\n🎉 Setup completed successfully!")
        print("\nNext steps:")
        print("1. Edit .env file and add your OpenAI API key")
        print("2. Run: python ai_screen_bot.py --interactive")
        print("3. Try: python ai_screen_bot.py 'open notepad'")
    else:
        print(f"\n⚠️  Setup completed with {total - passed} issues")
        print("Please resolve the issues above before using the bot")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

# AI Screen Bot 🤖

An intelligent screen automation tool that uses AI to understand user instructions and automatically perform tasks on your computer screen.

## ✨ Features

- **🧠 AI-Powered Planning**: Uses OpenAI GPT to break down natural language instructions into actionable steps
- **📸 Smart Screen Analysis**: Captures and analyzes screen content using OCR and computer vision
- **🛡️ Safety First**: Built-in safety mechanisms, validation, and confirmation prompts
- **🔍 Cross-Platform**: Works on Windows, macOS, and Linux
- **📝 Comprehensive Logging**: Detailed logs of all actions and decisions
- **⚡ Real-time Execution**: Executes plans step-by-step with user confirmation

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download the project
cd ai-screen-bot

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp env.example .env
# Edit .env and add your OpenAI API key
```

### 2. Basic Test

```bash
# Test basic functionality (no API key required)
python test_bot.py
```

### 3. Run the Bot

```bash
# Interactive mode
python ai_screen_bot.py --interactive

# Single command
python ai_screen_bot.py "open notepad and type hello world"

# Dry run (plan but don't execute)
python ai_screen_bot.py "open calculator" --dry-run
```

## 📋 Requirements

### System Requirements
- Python 3.8+
- Windows 10+, macOS 10.14+, or Linux
- Screen resolution: 1024x768 or higher

### Dependencies
- `pyautogui` - Screen automation
- `opencv-python` - Computer vision
- `pytesseract` - OCR text recognition
- `openai` - AI planning
- `pydantic` - Data validation
- `pillow` - Image processing

### Optional Setup
- **Tesseract OCR**: For better text recognition
  - Windows: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
  - macOS: `brew install tesseract`
  - Linux: `sudo apt-get install tesseract-ocr`

## 🎯 Usage Examples

### Interactive Mode
```bash
python ai_screen_bot.py --interactive
```
Then enter instructions like:
- "Open notepad and type a shopping list"
- "Take a screenshot of my desktop"
- "Open calculator and calculate 15 * 23"

### Command Line Mode
```bash
# Simple tasks
python ai_screen_bot.py "open notepad"
python ai_screen_bot.py "take a screenshot"

# Complex tasks
python ai_screen_bot.py "open browser, go to google.com, search for python tutorials"

# With options
python ai_screen_bot.py "open calculator" --dry-run --no-confirm
```

### Programmatic Usage
```python
from ai_screen_bot import AIScreenBot

bot = AIScreenBot()
result = bot.execute_task("open notepad and type hello world")
print(result)
```

## 🛡️ Safety Features

### Built-in Protections
- **Failsafe**: Move mouse to top-left corner to emergency stop
- **Action Validation**: All plans validated against safety rules
- **Confirmation Prompts**: Ask before executing each action
- **Whitelisted Actions**: Only safe actions allowed
- **Coordinate Validation**: Ensures clicks are within screen bounds
- **Comprehensive Logging**: All actions logged for review

### Safety Configuration
```python
# Disable confirmations (use with caution)
python ai_screen_bot.py "task" --no-confirm

# Dry run mode (safe testing)
python ai_screen_bot.py "task" --dry-run
```

## 📁 Project Structure

```
ai-screen-bot/
├── ai_screen_bot.py      # Main application
├── screen_analyzer.py    # Screen capture and analysis
├── ai_planner.py         # AI task planning
├── action_executor.py    # Action execution
├── safety.py            # Safety and logging
├── validator.py         # Plan validation
├── utils.py             # Utility functions
├── test_bot.py          # Test script
├── requirements.txt     # Dependencies
├── env.example          # Environment template
└── logs/                # Log files and screenshots
```

## 🔧 Configuration

### Environment Variables (.env)
```bash
# Required for AI functionality
OPENAI_API_KEY=your_api_key_here

# Optional settings
OPENAI_MODEL=gpt-4
OPENAI_MAX_TOKENS=2000
```

### Allowed Actions
The bot can perform these safe actions:
- `open_app` - Open applications (notepad, calculator, browser, etc.)
- `click` - Click at specific coordinates
- `type` - Type text
- `hotkey` - Press key combinations (Ctrl+S, Alt+Tab, etc.)
- `wait` - Wait for specified time
- `screenshot` - Take screenshots

### Allowed Applications
- notepad, calculator, browser
- textedit, gedit (text editors)
- chrome, firefox, safari, edge (browsers)

## 🐛 Troubleshooting

### Common Issues

**"Tesseract not found"**
- Install Tesseract OCR for your operating system
- The bot will work without it, but text recognition will be limited

**"OpenAI API key not set"**
- Copy `env.example` to `.env`
- Add your OpenAI API key to the `.env` file

**"Permission denied" errors**
- On macOS/Linux, you may need to grant screen recording permissions
- On Windows, run as administrator if needed

**Actions not working**
- Check if the target application is running
- Verify coordinates are within screen bounds
- Try dry-run mode first to see the plan

### Debug Mode
```bash
# Enable detailed logging
python ai_screen_bot.py "task" --dry-run
# Check logs/ directory for detailed information
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚠️ Disclaimer

This tool automates screen interactions and should be used responsibly. Always:
- Test with dry-run mode first
- Review plans before execution
- Use in safe environments
- Keep backups of important data
- Follow your organization's automation policies

## 🆘 Support

If you encounter issues:
1. Check the troubleshooting section
2. Run `python test_bot.py` to verify setup
3. Check the logs in the `logs/` directory
4. Open an issue with detailed error information

---

**Happy Automating! 🤖✨**
# AI Screen Bot

A safe, beginner-friendly desktop automation tool that uses AI to convert natural language instructions into structured automation plans. Built with safety-first principles and comprehensive dry-run capabilities.

## 🚨 Safety First

**⚠️ IMPORTANT: This tool can control your computer. Always follow these safety guidelines:**

1. **Test in a VM or secondary account first**
2. **Always use `--dry-run` to preview actions before execution**
3. **Keep your mouse near the top-left corner to trigger failsafe**
4. **Review all actions before confirming execution**
5. **Never run untrusted plans or instructions**

## ✨ Features

- 🤖 **AI-Powered Planning**: Convert natural language to automation plans using OpenAI
- 🔒 **Safety by Default**: Dry-run mode, failsafe, user confirmations, and action logging
- 🖥️ **Cross-Platform**: Auto-detects Windows, macOS, and Linux
- 📋 **Structured Plans**: JSON-based plans with schema validation
- 🧪 **Testable**: Comprehensive test suite that runs in dry-run mode
- 📝 **Well-Documented**: Extensive documentation and examples

## 🛡️ Safety Features

- **Failsafe**: Move mouse to top-left corner to abort execution
- **Dry-Run Mode**: Preview all actions before execution (default)
- **Action Logging**: All actions logged to `logs/actions.log`
- **User Confirmations**: Confirm each action before execution
- **Whitelisted Actions**: Only safe actions allowed (no file deletion, shell commands, etc.)
- **Coordinate Validation**: Ensures clicks are within screen bounds
- **Plan Validation**: JSON schema validation for all plans

## 📦 Installation

### Prerequisites

- Python 3.10 or higher
- pip package manager

### Quick Setup

1. **Clone or download the project**
   ```bash
   git clone <repository-url>
   cd ai-screen-bot
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env and add your OpenAI API key
   ```

4. **Test the installation**
   ```bash
   python main.py --schema-example
   ```

## 🔧 Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
# Required for LLM planning
OPENAI_API_KEY=your_openai_api_key_here

# Optional settings
OPENAI_MODEL=gpt-3.5-turbo
OPENAI_MAX_TOKENS=1000
```

### Getting an OpenAI API Key

1. Visit [OpenAI API Keys](https://platform.openai.com/api-keys)
2. Sign up or log in to your account
3. Create a new API key
4. Copy the key to your `.env` file

## 🚀 Usage

### Basic Commands

```bash
# Show help
python main.py --help

# Preview a natural language instruction (dry run)
python main.py --instruction "Open notepad and type Hello World"

# Execute a plan file (dry run)
python main.py --plan-file example_plans/open_notepad.json

# Execute with real actions (be careful!)
python main.py --plan-file my_plan.json --no-dry-run

# Save a generated plan to file
python main.py --instruction "Take a screenshot" --save-plan my_plan.json
```

### Natural Language Examples

```bash
# Simple typing
python main.py --instruction "Type Hello World"

# Application control
python main.py --instruction "Open notepad and type my document"

# Screenshots
python main.py --instruction "Take a screenshot and save as test.png"

# Complex workflows
python main.py --instruction "Open calculator, wait 2 seconds, click at 400,500, then take screenshot"
```

### Plan File Examples

```bash
# Use provided examples
python main.py --plan-file example_plans/open_notepad.json
python main.py --plan-file example_plans/calculator_test.json
python main.py --plan-file example_plans/simple_typing.json
```

## 📋 Plan Schema

Plans are JSON files with the following structure:

```json
{
  "actions": [
    {
      "action": "open_app",
      "app": "notepad"
    },
    {
      "action": "wait",
      "seconds": 1.0
    },
    {
      "action": "type",
      "text": "Hello, World!"
    },
    {
      "action": "hotkey",
      "keys": ["ctrl", "s"]
    },
    {
      "action": "screenshot",
      "filename": "my_screenshot.png"
    }
  ],
  "metadata": {
    "description": "Brief description of what this plan does",
    "created_by": "ai_screen_bot"
  }
}
```

### Supported Actions

| Action | Parameters | Description |
|--------|------------|-------------|
| `open_app` | `app` | Open an application |
| `click` | `x`, `y` | Click at coordinates |
| `type` | `text` | Type text |
| `hotkey` | `keys` | Press key combination |
| `wait` | `seconds` | Wait for specified time |
| `screenshot` | `filename` (optional) | Take screenshot |

## 🧪 Testing

Run the test suite to verify everything works correctly:

```bash
# Run all tests (in dry-run mode)
python -m pytest tests/ -v

# Run specific test file
python -m pytest tests/test_executor.py -v

# Run tests with coverage
python -m pytest tests/ --cov=. --cov-report=html
```

## 📁 Project Structure

```
ai-screen-bot/
├── main.py                 # CLI entry point
├── executor.py             # Safe action execution
├── planner.py              # LLM-based planning
├── validator.py            # Plan validation
├── safety.py               # Safety mechanisms
├── utils.py                # Utility functions
├── requirements.txt        # Dependencies
├── env.example            # Environment template
├── .gitignore             # Git ignore rules
├── README.md              # This file
├── logs/                  # Action logs
├── screenshots/           # Screenshot output
├── example_plans/         # Example JSON plans
│   ├── open_notepad.json
│   ├── calculator_test.json
│   └── simple_typing.json
└── tests/                 # Test suite
    ├── __init__.py
    └── test_executor.py
```

## 🔧 Customization

### Adding New Applications

Edit `utils.py` and modify the `get_app_launch_command()` function:

```python
app_commands = {
    "my_app": {
        "windows": "start my_app.exe",
        "mac": "open -a MyApp",
        "linux": "my_app"
    }
}
```

### Customizing Safety Settings

Edit `safety.py` to modify:

- Maximum retry attempts
- Confirmation requirements
- Logging levels
- Failsafe behavior

### Adding New Actions

1. Add action to validator schema in `validator.py`
2. Implement safe wrapper in `executor.py`
3. Update LLM prompt in `planner.py`
4. Add tests in `tests/test_executor.py`

## 🐛 Troubleshooting

### Common Issues

**"OpenAI API key not found"**
- Ensure `.env` file exists with `OPENAI_API_KEY=your_key`
- Check that the key is valid and has sufficient credits

**"pyautogui not available"**
- Install dependencies: `pip install -r requirements.txt`
- On Linux, you may need: `sudo apt-get install python3-tk python3-dev`

**"Coordinates out of bounds"**
- Check your screen resolution
- Use smaller coordinate values
- Test with `--dry-run` first

**"App not found"**
- Customize app launch commands in `utils.py`
- Use full paths for applications
- Check that the app is installed

### Getting Help

1. Check the logs in `logs/actions.log`
2. Run with `--verbose` flag for detailed output
3. Test with `--dry-run` to preview actions
4. Review the example plans in `example_plans/`

## 🔒 Security Considerations

- **API Keys**: Never commit API keys to version control
- **Screenshots**: Screenshots may contain sensitive information
- **Network**: LLM requests are sent to OpenAI's servers
- **Permissions**: The tool needs screen access permissions
- **Testing**: Always test in isolated environments first

## 📝 License

This project is provided as-is for educational and automation purposes. Use at your own risk and always follow safety guidelines.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📚 Additional Resources

- [PyAutoGUI Documentation](https://pyautogui.readthedocs.io/)
- [OpenAI API Documentation](https://platform.openai.com/docs)
- [Pydantic Documentation](https://pydantic-docs.helpmanual.io/)
- [Python Logging Guide](https://docs.python.org/3/library/logging.html)

---

**Remember: Always test in a safe environment first! 🛡️**

# 💬 Web Scraping Agent Chat Interface

A user-friendly GUI chat interface for the Generalized Web Scraping Agent.

## 🚀 Quick Start

### Option 1: GUI Chat Interface (Recommended)
```bash
python start_chat.py
```
Or double-click `start_chat.bat` on Windows.

### Option 2: Command Line Interface
```bash
python scraper_cli.py
```

### Option 3: Direct Command
```bash
python web_scraper_agent.py "your scraping command"
```

## 🎯 Features

### 💬 Chat Interface
- **Real-time Chat** - Interactive conversation with the AI agent
- **Message History** - See all your commands and responses
- **Status Updates** - Real-time progress updates
- **Error Handling** - Clear error messages and suggestions

### 🎨 User-Friendly Design
- **Clean Interface** - Simple and intuitive design
- **Color-coded Messages** - Different colors for user, system, and error messages
- **Progress Bar** - Visual feedback during processing
- **Auto-scroll** - Automatically scrolls to latest messages

### 🛠️ Built-in Tools
- **Clear Chat** - Reset the conversation
- **Open Results Folder** - Quick access to your scraped data
- **Status Display** - Shows current processing status
- **Keyboard Shortcuts** - Press Enter to send messages

## 📝 How to Use

### 1. Start the Chat
```bash
python start_chat.py
```

### 2. Type Your Commands
Just type natural language commands like:
- `scrape product manager jobs from LinkedIn in Germany`
- `scrape software engineer jobs from Indeed in Berlin`
- `scrape product listings from Amazon`

### 3. Watch the Magic
The agent will:
- Parse your command
- Show what it understood
- Execute the scraping
- Provide status updates
- Save results to files

### 4. Access Your Data
Click "Open Results Folder" to see your CSV and JSON files.

## 🎨 Interface Elements

### Chat Display
- **Blue text** - Your messages
- **Green text** - Agent responses
- **Red text** - Error messages
- **Timestamps** - All messages are timestamped

### Control Buttons
- **Send** - Send your message (or press Enter)
- **Clear Chat** - Reset the conversation
- **Open Results Folder** - View your scraped data

### Status Bar
- **Ready** - Ready for new commands
- **Processing...** - Currently scraping
- **Progress Bar** - Visual progress indicator

## 💡 Tips for Best Results

### 1. Be Specific
```
✅ Good: "scrape product manager jobs from LinkedIn in Germany"
❌ Vague: "scrape jobs"
```

### 2. Include Location
```
✅ Good: "scrape software engineer jobs from Indeed in Berlin"
❌ Generic: "scrape software engineer jobs from Indeed"
```

### 3. Use Supported Websites
```
✅ Supported: LinkedIn, Indeed, Glassdoor, Monster, ZipRecruiter
❌ Limited: Custom websites (may work but with basic support)
```

### 4. Check Results
- Always check the "Open Results Folder" after scraping
- Review the generated CSV and JSON files
- Look at the screenshots to verify data extraction

## 🔧 Troubleshooting

### GUI Won't Start
```bash
# Try command line instead
python scraper_cli.py

# Or direct command
python web_scraper_agent.py "your command"
```

### No Data Extracted
1. Check if the website loaded correctly
2. Try different search terms
3. Verify the website is supported
4. Check the screenshots in the results folder

### Browser Issues
1. Make sure Comet browser is installed
2. Try a different browser by modifying the configuration
3. Check if the website is accessible

## 📁 File Structure

```
ai-screen-bot/
├── scraper_gui.py          # Main GUI chat interface
├── start_chat.py           # GUI launcher
├── start_chat.bat          # Windows batch file
├── scraper_cli.py          # Command line interface
├── web_scraper_agent.py    # Core scraping agent
├── demo_scraper.py         # Demo script
└── CHAT_README.md          # This file
```

## 🎉 Example Session

```
[15:30:15] 🤖 Agent: Hi! I'm your web scraping assistant. Just tell me what you want to scrape!

[15:30:20] You: scrape product manager jobs from LinkedIn in Germany

[15:30:20] 🤖 Agent: 🔄 Processing your request...

[15:30:20] 🤖 Agent: 🌐 Website: linkedin
[15:30:20] 🤖 Agent: 📊 Data Type: job_listings
[15:30:20] 🤖 Agent: 🔍 Search Terms: ['product manager', 'germany']
[15:30:20] 🤖 Agent: 📍 Location: linkedin

[15:30:20] 🤖 Agent: 🚀 Starting web scraping...

[15:32:45] 🤖 Agent: ✅ Scraping completed successfully!
[15:32:45] 🤖 Agent: 📊 Check the results folder for your data files!
```

## 🚀 Ready to Scrape!

Your web scraping agent is now ready with a beautiful chat interface! Just run `python start_chat.py` and start chatting with your AI scraping assistant! 🎉

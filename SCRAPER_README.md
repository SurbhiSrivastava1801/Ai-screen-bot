# 🤖 Generalized Web Scraping Agent

A powerful AI-powered web scraping agent that can extract data from any website using natural language commands and export to spreadsheets.

## ✨ Features

- **🗣️ Natural Language Commands** - Just tell it what you want to scrape
- **🌐 Multi-Website Support** - LinkedIn, Indeed, Glassdoor, Amazon, and more
- **📊 Smart Data Extraction** - Automatically recognizes job listings, products, news, etc.
- **📋 Spreadsheet Export** - Saves data in CSV and JSON formats
- **🔄 Multi-Page Collection** - Automatically scrolls and captures multiple pages
- **🎯 Comet Browser Integration** - Uses your preferred browser
- **🛡️ Safety First** - Built on the robust AI Screen Bot safety system

## 🚀 Quick Start

### 1. Basic Usage
```bash
python web_scraper_agent.py "scrape product manager jobs from LinkedIn in Germany"
```

### 2. Interactive Mode
```bash
python scraper_cli.py
```

### 3. See Demo
```bash
python demo_scraper.py
```

## 📝 Command Examples

### Job Scraping
```bash
# LinkedIn jobs
python web_scraper_agent.py "scrape product manager jobs from LinkedIn in Germany"
python web_scraper_agent.py "scrape software engineer jobs from LinkedIn in Berlin"

# Indeed jobs
python web_scraper_agent.py "scrape data scientist jobs from Indeed"
python web_scraper_agent.py "scrape remote jobs from Indeed in Munich"

# Glassdoor jobs
python web_scraper_agent.py "scrape marketing manager jobs from Glassdoor"
```

### Product Scraping
```bash
python web_scraper_agent.py "scrape product listings from Amazon"
python web_scraper_agent.py "scrape electronics from Best Buy"
```

### News Scraping
```bash
python web_scraper_agent.py "scrape news articles from BBC"
python web_scraper_agent.py "scrape tech news from TechCrunch"
```

## 🎯 Supported Websites

| Website | Job Listings | Products | News | Status |
|---------|-------------|----------|------|--------|
| LinkedIn | ✅ | ❌ | ❌ | Full Support |
| Indeed | ✅ | ❌ | ❌ | Full Support |
| Glassdoor | ✅ | ❌ | ❌ | Full Support |
| Monster | ✅ | ❌ | ❌ | Full Support |
| ZipRecruiter | ✅ | ❌ | ❌ | Full Support |
| Amazon | ❌ | ✅ | ❌ | Basic Support |
| eBay | ❌ | ✅ | ❌ | Basic Support |
| BBC | ❌ | ❌ | ✅ | Basic Support |
| Any Website | ✅ | ✅ | ✅ | Generic Support |

## 📊 Data Extraction

### Job Listings
- **Title** - Job position name
- **Company** - Company name
- **Location** - Job location
- **Posted** - When the job was posted
- **Description** - Job description

### Product Listings
- **Title** - Product name
- **Price** - Product price
- **Rating** - Product rating
- **Description** - Product description

### News Articles
- **Title** - Article headline
- **Author** - Article author
- **Date** - Publication date
- **Summary** - Article summary

## 📁 Output Files

The agent creates two files for each scraping session:

### CSV File
```csv
title,company,location,posted,description
"Product Manager","Tech Corp","Berlin","2 days ago","We are looking for..."
```

### JSON File
```json
{
  "timestamp": "2025-09-17T15:33:04.297000",
  "total_items": 25,
  "extraction_method": "OCR + AI",
  "data": [
    {
      "title": "Product Manager",
      "company": "Tech Corp",
      "location": "Berlin",
      "posted": "2 days ago",
      "description": "We are looking for..."
    }
  ]
}
```

## 🔧 Configuration

### Environment Variables
```bash
# .env file
OPENAI_API_KEY=your_openrouter_api_key
OPENAI_API_BASE=https://openrouter.ai/api/v1
OPENAI_MODEL=anthropic/claude-3.5-sonnet
```

### Browser Settings
The agent uses Comet browser by default. To change:
1. Edit `utils.py` in the `get_app_launch_command` function
2. Add your preferred browser to the allowed apps in `validator.py`

## 🛠️ Advanced Usage

### Custom Data Types
You can extend the agent to support new data types by modifying the `extraction_patterns` in `web_scraper_agent.py`:

```python
'custom_data_type': {
    'title_patterns': [r'your_pattern'],
    'custom_indicators': ['indicator1', 'indicator2'],
    'field_indicators': ['field1', 'field2']
}
```

### Custom Websites
Add new websites to the `website_patterns` dictionary:

```python
'your_website': {
    'url': 'https://your-website.com',
    'jobs_url': 'https://your-website.com/jobs',
    'search_selectors': ['search', 'find']
}
```

## 🚨 Troubleshooting

### OCR Not Working
If you see "tesseract is not installed" errors:
1. Install Tesseract OCR for your OS
2. The agent will still work but with limited text extraction

### Browser Issues
If Comet browser doesn't open:
1. Check if Comet is installed
2. Try using a different browser by modifying the configuration

### No Data Extracted
If no data is extracted:
1. Check if the website loaded correctly
2. Verify the search terms and filters
3. Try a different website or data type

## 📈 Performance Tips

1. **Use Specific Commands** - More specific commands yield better results
2. **Include Location** - Adding location helps with targeted searches
3. **Check Screenshots** - Review the generated screenshots to verify data
4. **Multiple Attempts** - Try different search terms if first attempt fails

## 🔒 Safety Features

- **Failsafe Enabled** - Move mouse to top-left corner to emergency stop
- **Action Validation** - All actions are validated before execution
- **Comprehensive Logging** - All actions are logged for review
- **Dry Run Mode** - Test commands without executing them

## 🤝 Contributing

To add new features:
1. Extend the `extraction_patterns` for new data types
2. Add new websites to `website_patterns`
3. Improve the command parsing logic
4. Add new export formats

## 📄 License

This project is part of the AI Screen Bot system and follows the same license terms.

---

**Happy Scraping! 🎉**

For more information, see the main [README.md](README.md) file.

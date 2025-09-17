"""
Demo script showing the Generalized Web Scraping Agent capabilities
"""

from web_scraper_agent import WebScrapingAgent


def demo_commands():
    """Show example commands and their parsing."""
    
    agent = WebScrapingAgent()
    
    demo_commands = [
        "scrape product manager jobs from LinkedIn in Germany",
        "scrape software engineer jobs from Indeed in Berlin",
        "scrape data scientist jobs from Glassdoor",
        "scrape product listings from Amazon",
        "scrape news articles from BBC",
        "scrape remote jobs from Monster"
    ]
    
    print("🤖 Generalized Web Scraping Agent - Demo")
    print("=" * 60)
    print("Here's how the agent parses different commands:\n")
    
    for i, command in enumerate(demo_commands, 1):
        print(f"{i}. Command: '{command}'")
        params = agent.parse_scraping_command(command)
        print(f"   🌐 Website: {params.get('website', 'auto-detect')}")
        print(f"   📊 Data Type: {params.get('data_type', 'general')}")
        print(f"   🔍 Search Terms: {params.get('search_terms', [])}")
        print(f"   📍 Location: {params.get('location', 'N/A')}")
        print()
    
    print("=" * 60)
    print("🎯 Key Features:")
    print("✅ Natural language command parsing")
    print("✅ Automatic website detection")
    print("✅ Smart data type recognition")
    print("✅ Location and search term extraction")
    print("✅ Multi-page data collection")
    print("✅ OCR-based data extraction")
    print("✅ CSV and JSON export")
    print("✅ Duplicate removal")
    print("✅ Comet browser integration")
    print()
    print("🚀 Ready to scrape any website!")


if __name__ == "__main__":
    demo_commands()

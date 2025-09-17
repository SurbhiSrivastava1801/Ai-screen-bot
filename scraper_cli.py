"""
Simple CLI for the Generalized Web Scraping Agent
"""

from web_scraper_agent import WebScrapingAgent


def main():
    """Interactive CLI for web scraping."""
    
    print("🤖 Generalized Web Scraping Agent")
    print("=" * 50)
    print("Enter your scraping commands in natural language!")
    print("Examples:")
    print("  - 'scrape product manager jobs from LinkedIn in Germany'")
    print("  - 'scrape software engineer jobs from Indeed'")
    print("  - 'scrape product listings from Amazon'")
    print("  - 'scrape news articles from BBC'")
    print("\nType 'quit' to exit")
    print("=" * 50)
    
    agent = WebScrapingAgent()
    
    while True:
        try:
            command = input("\n🔍 Enter scraping command: ").strip()
            
            if command.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
            
            if not command:
                print("Please enter a command")
                continue
            
            print(f"\n🚀 Processing: {command}")
            success = agent.scrape_website(command)
            
            if success:
                print("✅ Scraping completed successfully!")
            else:
                print("❌ Scraping failed. Please try again.")
                
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


if __name__ == "__main__":
    main()

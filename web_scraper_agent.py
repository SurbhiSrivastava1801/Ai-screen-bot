"""
Generalized Web Scraping Agent

A flexible AI-powered web scraper that can extract data from any website
based on natural language commands and export to spreadsheets.
"""

import time
import pyautogui
import json
import csv
import re
from datetime import datetime
from typing import List, Dict, Any, Optional
from action_executor import action_executor
from validator import validate_plan
from screen_analyzer import screen_analyzer
from ai_planner import ai_planner


class WebScrapingAgent:
    """Generalized web scraping agent for any website."""
    
    def __init__(self):
        self.ai_planner = ai_planner
        self.screen_analyzer = screen_analyzer
        self.action_executor = action_executor
        
        # Common website patterns
        self.website_patterns = {
            'linkedin': {
                'url': 'https://www.linkedin.com',
                'jobs_url': 'https://www.linkedin.com/jobs/search/',
                'search_selectors': ['search', 'jobs', 'careers']
            },
            'indeed': {
                'url': 'https://www.indeed.com',
                'jobs_url': 'https://www.indeed.com/jobs',
                'search_selectors': ['search', 'jobs', 'find jobs']
            },
            'glassdoor': {
                'url': 'https://www.glassdoor.com',
                'jobs_url': 'https://www.glassdoor.com/Job/index.htm',
                'search_selectors': ['search', 'jobs', 'careers']
            },
            'monster': {
                'url': 'https://www.monster.com',
                'jobs_url': 'https://www.monster.com/jobs/search/',
                'search_selectors': ['search', 'jobs', 'find jobs']
            },
            'ziprecruiter': {
                'url': 'https://www.ziprecruiter.com',
                'jobs_url': 'https://www.ziprecruiter.com/jobs',
                'search_selectors': ['search', 'jobs', 'find jobs']
            }
        }
        
        # Data extraction patterns
        self.extraction_patterns = {
            'job_listings': {
                'title_patterns': [
                    r'product manager', r'senior product', r'lead product',
                    r'head of product', r'product owner', r'product specialist',
                    r'software engineer', r'developer', r'data scientist',
                    r'marketing manager', r'sales manager', r'project manager'
                ],
                'company_indicators': ['gmbh', 'ag', 'inc', 'ltd', 'corp', 'company', 'technologies', 'solutions'],
                'location_indicators': ['germany', 'berlin', 'munich', 'hamburg', 'frankfurt', 'cologne', 'stuttgart'],
                'time_indicators': ['ago', 'day', 'week', 'month', 'hour', 'minute', 'recently'],
                'link_indicators': ['apply', 'application', 'linkedin.com/jobs', 'easy apply', 'quick apply', 'view job']
            },
            'product_listings': {
                'title_patterns': [r'product', r'item', r'goods', r'service'],
                'price_indicators': ['$', '€', '£', 'price', 'cost', 'amount'],
                'rating_indicators': ['star', 'rating', 'review', 'score']
            },
            'news_articles': {
                'title_patterns': [r'breaking', r'news', r'update', r'report'],
                'date_indicators': ['today', 'yesterday', 'ago', 'date', 'time'],
                'author_indicators': ['by', 'author', 'writer', 'reporter']
            }
        }
    
    def parse_scraping_command(self, command: str) -> Dict[str, Any]:
        """Parse natural language command to extract scraping parameters."""
        
        command_lower = command.lower()
        
        # Extract website
        website = None
        for site in self.website_patterns.keys():
            if site in command_lower:
                website = site
                break
        
        # Extract data type
        data_type = 'general'
        if any(word in command_lower for word in ['job', 'jobs', 'career', 'careers', 'employment']):
            data_type = 'job_listings'
        elif any(word in command_lower for word in ['product', 'products', 'item', 'items', 'goods']):
            data_type = 'product_listings'
        elif any(word in command_lower for word in ['news', 'article', 'articles', 'story', 'stories']):
            data_type = 'news_articles'
        
        # Extract search terms
        search_terms = []
        if 'product manager' in command_lower:
            search_terms.append('product manager')
        if 'germany' in command_lower:
            search_terms.append('germany')
        if 'remote' in command_lower:
            search_terms.append('remote')
        
        # Extract location
        location = None
        location_keywords = ['in ', 'at ', 'from ', 'location']
        for keyword in location_keywords:
            if keyword in command_lower:
                parts = command_lower.split(keyword)
                if len(parts) > 1 and parts[1].strip():
                    location_parts = parts[1].split()
                    if location_parts:
                        location = location_parts[0]  # First word after keyword
                    break
        
        return {
            'website': website,
            'data_type': data_type,
            'search_terms': search_terms,
            'location': location,
            'original_command': command
        }
    
    def create_scraping_plan(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a scraping plan based on parsed parameters."""
        
        website = params.get('website', 'general')
        data_type = params.get('data_type', 'general')
        search_terms = params.get('search_terms', [])
        location = params.get('location')
        
        # Build URL
        if website in self.website_patterns:
            base_url = self.website_patterns[website]['url']
            if data_type == 'job_listings':
                base_url = self.website_patterns[website]['jobs_url']
        else:
            # Generic approach - try to extract URL from command
            base_url = "https://www.google.com"  # Fallback
        
        # Create search URL with parameters
        if website == 'linkedin' and data_type == 'job_listings':
            search_url = f"https://www.linkedin.com/jobs/search/?keywords={'%20'.join(search_terms)}"
            if location:
                search_url += f"&location={location}"
            search_url += "&sortBy=DD"
        elif website == 'indeed' and data_type == 'job_listings':
            search_url = f"https://www.indeed.com/jobs?q={'+'.join(search_terms)}"
            if location:
                search_url += f"&l={location}"
        else:
            search_url = base_url
        
        # Create action plan
        actions = [
            {
                "action": "open_app",
                "app": "comet"
            },
            {
                "action": "wait",
                "seconds": 3.0
            },
            {
                "action": "hotkey",
                "keys": ["ctrl", "l"]
            },
            {
                "action": "wait",
                "seconds": 1.0
            },
            {
                "action": "type",
                "text": search_url
            },
            {
                "action": "wait",
                "seconds": 1.0
            },
            {
                "action": "hotkey",
                "keys": ["enter"]
            },
            {
                "action": "wait",
                "seconds": 8.0
            },
            {
                "action": "screenshot",
                "filename": f"scrape_page1_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            }
        ]
        
        # Add scrolling and more screenshots for data collection
        for i in range(3):
            actions.extend([
                {
                    "action": "wait",
                    "seconds": 2.0
                },
                {
                    "action": "hotkey",
                    "keys": ["page_down"]
                },
                {
                    "action": "wait",
                    "seconds": 3.0
                },
                {
                    "action": "screenshot",
                    "filename": f"scrape_page{i+2}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                }
            ])
        
        return {
            "actions": actions,
            "metadata": {
                "description": f"Scrape {data_type} from {website}",
                "created_by": "web_scraping_agent",
                "website": website,
                "data_type": data_type,
                "search_url": search_url,
                "search_terms": search_terms,
                "location": location
            }
        }
    
    def extract_data_from_screenshots(self, data_type: str) -> List[Dict[str, Any]]:
        """Extract data from screenshots based on data type."""
        
        import glob
        screenshot_files = glob.glob("scrape_page*.png")
        screenshot_files.sort()
        
        all_data = []
        patterns = self.extraction_patterns.get(data_type, self.extraction_patterns['job_listings'])
        
        for screenshot_file in screenshot_files:
            try:
                print(f"📸 Analyzing {screenshot_file}...")
                
                from PIL import Image
                image = Image.open(screenshot_file)
                text_content = self.screen_analyzer.extract_text(image)
                
                if text_content:
                    extracted_data = self._parse_text_for_data(text_content, patterns, data_type)
                    all_data.extend(extracted_data)
                    
            except Exception as e:
                print(f"   ❌ Error analyzing {screenshot_file}: {e}")
        
        # Remove duplicates
        unique_data = self._remove_duplicates(all_data)
        return unique_data
    
    def _parse_text_for_data(self, text: str, patterns: Dict[str, List[str]], data_type: str) -> List[Dict[str, Any]]:
        """Parse text content to extract structured data."""
        
        data_items = []
        lines = text.split('\n')
        
        current_item = {}
        title_patterns = patterns.get('title_patterns', [])
        
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
            
            # Check if this line contains a title/heading
            is_title = any(re.search(pattern, line.lower()) for pattern in title_patterns)
            
            if is_title:
                # Save previous item if exists
                if current_item and current_item.get('title'):
                    data_items.append(current_item)
                
                # Start new item
                current_item = {
                    'title': line,
                    'source_line': i,
                    'extracted_at': datetime.now().isoformat()
                }
                
                # Add data type specific fields
                if data_type == 'job_listings':
                    current_item.update({
                        'company': '',
                        'location': '',
                        'posted': '',
                        'description': '',
                        'application_link': ''
                    })
                elif data_type == 'product_listings':
                    current_item.update({
                        'price': '',
                        'rating': '',
                        'description': ''
                    })
                elif data_type == 'news_articles':
                    current_item.update({
                        'author': '',
                        'date': '',
                        'summary': ''
                    })
            
            # Fill in additional fields based on data type
            if current_item:
                if data_type == 'job_listings':
                    self._fill_job_fields(current_item, line, patterns)
                elif data_type == 'product_listings':
                    self._fill_product_fields(current_item, line, patterns)
                elif data_type == 'news_articles':
                    self._fill_news_fields(current_item, line, patterns)
        
        # Add the last item if exists
        if current_item and current_item.get('title'):
            data_items.append(current_item)
        
        return data_items
    
    def _fill_job_fields(self, item: Dict[str, Any], line: str, patterns: Dict[str, List[str]]):
        """Fill job-specific fields."""
        if not item.get('company'):
            if any(indicator in line.lower() for indicator in patterns.get('company_indicators', [])):
                item['company'] = line
        
        if not item.get('location'):
            if any(indicator in line.lower() for indicator in patterns.get('location_indicators', [])):
                item['location'] = line
        
        if not item.get('posted'):
            if any(word in line.lower() for word in patterns.get('time_indicators', [])):
                item['posted'] = line
        
        if not item.get('application_link'):
            if any(indicator in line.lower() for indicator in patterns.get('link_indicators', [])):
                item['application_link'] = line
            # Also check for URL patterns
            elif 'linkedin.com/jobs' in line.lower() or 'http' in line.lower():
                item['application_link'] = line
        
        if len(line) > 30:
            if not item.get('description'):
                item['description'] = line
            else:
                item['description'] += ' ' + line
    
    def _fill_product_fields(self, item: Dict[str, Any], line: str, patterns: Dict[str, List[str]]):
        """Fill product-specific fields."""
        if not item.get('price'):
            if any(indicator in line.lower() for indicator in patterns.get('price_indicators', [])):
                item['price'] = line
        
        if not item.get('rating'):
            if any(indicator in line.lower() for indicator in patterns.get('rating_indicators', [])):
                item['rating'] = line
        
        if len(line) > 30:
            if not item.get('description'):
                item['description'] = line
    
    def _fill_news_fields(self, item: Dict[str, Any], line: str, patterns: Dict[str, List[str]]):
        """Fill news-specific fields."""
        if not item.get('author'):
            if any(indicator in line.lower() for indicator in patterns.get('author_indicators', [])):
                item['author'] = line
        
        if not item.get('date'):
            if any(indicator in line.lower() for indicator in patterns.get('date_indicators', [])):
                item['date'] = line
        
        if len(line) > 30:
            if not item.get('summary'):
                item['summary'] = line
    
    def _remove_duplicates(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate data items."""
        unique_items = []
        seen_items = set()
        
        for item in data:
            # Create a key based on title and first few words of description
            key = f"{item.get('title', '')}_{item.get('description', '')[:50]}"
            if key not in seen_items:
                seen_items.add(key)
                unique_items.append(item)
        
        return unique_items
    
    def save_to_spreadsheet(self, data: List[Dict[str, Any]], filename_prefix: str = "scraped_data") -> tuple:
        """Save data to CSV and JSON formats."""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save as CSV
        csv_filename = f"{filename_prefix}_{timestamp}.csv"
        if data:
            with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(data)
        
        # Save as JSON
        json_filename = f"{filename_prefix}_{timestamp}.json"
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump({
                'timestamp': datetime.now().isoformat(),
                'total_items': len(data),
                'extraction_method': 'OCR + AI',
                'data': data
            }, f, indent=2, ensure_ascii=False)
        
        return csv_filename, json_filename
    
    def scrape_website(self, command: str) -> bool:
        """Main method to scrape website based on natural language command."""
        
        print("🤖 Generalized Web Scraping Agent")
        print("=" * 50)
        print(f"📝 Command: {command}")
        print("=" * 50)
        
        # Parse the command
        params = self.parse_scraping_command(command)
        print(f"🌐 Website: {params.get('website', 'auto-detect')}")
        print(f"📊 Data Type: {params.get('data_type', 'general')}")
        print(f"🔍 Search Terms: {params.get('search_terms', [])}")
        print(f"📍 Location: {params.get('location', 'N/A')}")
        
        # Create scraping plan
        plan = self.create_scraping_plan(params)
        print(f"\n📋 Plan created with {len(plan['actions'])} actions")
        print(f"🔗 Target URL: {plan['metadata']['search_url']}")
        
        # Validate and execute plan
        validation_result = validate_plan(plan)
        if not validation_result['valid']:
            print("❌ Plan validation failed!")
            return False
        
        print("✅ Plan validated successfully")
        print("\n🚀 Executing scraping...")
        
        # Execute the plan
        execution_result = self.action_executor.execute_plan(plan, dry_run=False, confirm_each_action=False)
        
        print(f"\n📊 Execution Results:")
        print(f"   ✅ Successful: {execution_result.get('successful_actions', 0)}")
        print(f"   ❌ Failed: {execution_result.get('failed_actions', 0)}")
        
        if execution_result.get('successful_actions', 0) == 0:
            print("\n❌ Scraping failed")
            return False
        
        # Extract data from screenshots
        print(f"\n🔍 Extracting data from screenshots...")
        data = self.extract_data_from_screenshots(params['data_type'])
        
        if not data:
            print("⚠️  No data extracted")
            return False
        
        print(f"✅ Extracted {len(data)} items")
        
        # Save to spreadsheet
        print(f"\n💾 Saving to spreadsheet...")
        csv_file, json_file = self.save_to_spreadsheet(data, f"scraped_{params['data_type']}")
        
        print(f"✅ Data saved successfully!")
        print(f"📊 CSV file: {csv_file}")
        print(f"📄 JSON file: {json_file}")
        
        # Display sample data
        print(f"\n📋 Sample Data:")
        for i, item in enumerate(data[:3]):
            print(f"\n{i+1}. {item.get('title', 'N/A')}")
            for key, value in item.items():
                if key not in ['title', 'source_line', 'extracted_at'] and value:
                    print(f"   {key.title()}: {value}")
        
        if len(data) > 3:
            print(f"\n... and {len(data) - 3} more items")
        
        print(f"\n🎉 Scraping completed successfully!")
        print(f"📊 Total items collected: {len(data)}")
        
        return True


def main():
    """Main function for command-line usage."""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python web_scraper_agent.py '<scraping command>'")
        print("\nExamples:")
        print("  python web_scraper_agent.py 'scrape product manager jobs from LinkedIn in Germany'")
        print("  python web_scraper_agent.py 'scrape software engineer jobs from Indeed'")
        print("  python web_scraper_agent.py 'scrape product listings from Amazon'")
        return
    
    command = ' '.join(sys.argv[1:])
    agent = WebScrapingAgent()
    agent.scrape_website(command)


if __name__ == "__main__":
    main()

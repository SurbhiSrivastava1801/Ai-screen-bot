"""
LinkedIn Job Data Collector using OCR and Screen Analysis.
"""

import time
import pyautogui
import json
import csv
from datetime import datetime
from action_executor import action_executor
from validator import validate_plan
from screen_analyzer import screen_analyzer
import re


def create_enhanced_search_plan():
    """Create a plan to search LinkedIn with enhanced data collection."""
    
    # LinkedIn jobs URL with comprehensive filters
    linkedin_url = "https://www.linkedin.com/jobs/search/?currentJobId=0&f_TPR=r604800&f_WT=2&geoId=101282230&keywords=product%20manager&location=Germany&origin=JOB_SEARCH_PAGE_JOB_FILTER&refresh=true&sortBy=DD"
    
    plan = {
        "actions": [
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
                "text": linkedin_url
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
                "seconds": 10.0
            },
            {
                "action": "screenshot",
                "filename": "linkedin_jobs_page1.png"
            },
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
                "filename": "linkedin_jobs_page2.png"
            },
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
                "filename": "linkedin_jobs_page3.png"
            },
            {
                "action": "wait",
                "seconds": 2.0
            },
            {
                "action": "hotkey",
                "keys": ["end"]
            },
            {
                "action": "wait",
                "seconds": 3.0
            },
            {
                "action": "screenshot",
                "filename": "linkedin_jobs_final.png"
            }
        ],
        "metadata": {
            "description": "Enhanced LinkedIn job search with OCR data collection",
            "created_by": "ocr_collector_script",
            "search_url": linkedin_url,
            "filters": {
                "keywords": "product manager",
                "location": "Germany",
                "time_posted": "past week",
                "work_type": "remote",
                "sort_by": "most recent"
            }
        }
    }
    
    return plan


def extract_jobs_from_text(text_content):
    """Extract job information from OCR text content."""
    job_data = []
    
    # Split text into lines and process
    lines = text_content.split('\n')
    
    current_job = {}
    job_patterns = [
        r'product manager',
        r'senior product manager',
        r'lead product manager',
        r'head of product',
        r'product owner',
        r'product specialist'
    ]
    
    for i, line in enumerate(lines):
        line = line.strip()
        if not line:
            continue
        
        # Check if this line contains a job title
        is_job_title = any(re.search(pattern, line.lower()) for pattern in job_patterns)
        
        if is_job_title:
            # Save previous job if exists
            if current_job and current_job.get('title'):
                job_data.append(current_job)
            
            # Start new job
            current_job = {
                'title': line,
                'company': '',
                'location': '',
                'posted': '',
                'description': '',
                'source_line': i
            }
        
        # Look for company and location info
        elif current_job and not current_job.get('company'):
            # Check if line contains company info
            if any(indicator in line.lower() for indicator in ['gmbh', 'ag', 'inc', 'ltd', 'corp', 'company', 'technologies', 'solutions']):
                current_job['company'] = line
            # Check if line contains location info
            elif any(indicator in line.lower() for indicator in ['germany', 'berlin', 'munich', 'hamburg', 'frankfurt', 'cologne', 'stuttgart', 'düsseldorf']):
                current_job['location'] = line
        
        # Look for time posted
        elif current_job and not current_job.get('posted'):
            if any(word in line.lower() for word in ['ago', 'day', 'week', 'month', 'hour', 'minute']):
                current_job['posted'] = line
        
        # Collect description (longer text)
        elif current_job and len(line) > 30:
            if not current_job.get('description'):
                current_job['description'] = line
            else:
                current_job['description'] += ' ' + line
    
    # Add the last job if exists
    if current_job and current_job.get('title'):
        job_data.append(current_job)
    
    return job_data


def analyze_screenshots_for_jobs():
    """Analyze screenshots to extract job data using OCR."""
    print("🔍 Analyzing screenshots for job data...")
    
    all_job_data = []
    screenshot_files = [
        "linkedin_jobs_page1.png",
        "linkedin_jobs_page2.png", 
        "linkedin_jobs_page3.png",
        "linkedin_jobs_final.png"
    ]
    
    for screenshot_file in screenshot_files:
        try:
            print(f"📸 Analyzing {screenshot_file}...")
            
            # Load the screenshot
            from PIL import Image
            image = Image.open(screenshot_file)
            
            # Extract text using OCR
            text_content = screen_analyzer.extract_text(image)
            
            if text_content:
                print(f"   📝 Extracted {len(text_content)} characters of text")
                
                # Extract job data from text
                job_data = extract_jobs_from_text(text_content)
                
                if job_data:
                    print(f"   ✅ Found {len(job_data)} jobs in this screenshot")
                    all_job_data.extend(job_data)
                else:
                    print(f"   ⚠️  No job data found in this screenshot")
            else:
                print(f"   ⚠️  No text extracted from {screenshot_file}")
                
        except Exception as e:
            print(f"   ❌ Error analyzing {screenshot_file}: {e}")
    
    # Remove duplicates based on title and company
    unique_jobs = []
    seen_jobs = set()
    
    for job in all_job_data:
        job_key = f"{job.get('title', '')}_{job.get('company', '')}"
        if job_key not in seen_jobs:
            seen_jobs.add(job_key)
            unique_jobs.append(job)
    
    print(f"📊 Total unique jobs found: {len(unique_jobs)}")
    return unique_jobs


def save_job_data(job_data, filename_prefix="linkedin_jobs_ocr"):
    """Save job data to JSON and CSV files."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save as JSON
    json_filename = f"{filename_prefix}_{timestamp}.json"
    with open(json_filename, 'w', encoding='utf-8') as f:
        json.dump({
            'timestamp': datetime.now().isoformat(),
            'total_jobs': len(job_data),
            'extraction_method': 'OCR',
            'jobs': job_data
        }, f, indent=2, ensure_ascii=False)
    
    # Save as CSV
    csv_filename = f"{filename_prefix}_{timestamp}.csv"
    if job_data:
        with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=job_data[0].keys())
            writer.writeheader()
            writer.writerows(job_data)
    
    return json_filename, csv_filename


def collect_linkedin_job_data_ocr():
    """Main function to collect LinkedIn job data using OCR."""
    
    print("🔍 LinkedIn Job Data Collector (OCR Version)")
    print("=" * 60)
    print("🎯 Target: Product Manager jobs in Germany")
    print("🌐 Browser: Comet")
    print("📊 Data Collection: OCR + Screen Analysis")
    print("=" * 60)
    
    # Create the search plan
    plan = create_enhanced_search_plan()
    
    print(f"📋 Plan created with {len(plan['actions'])} actions")
    print(f"🔗 Search URL: {plan['metadata']['search_url']}")
    print(f"🎛️  Filters: {plan['metadata']['filters']}")
    
    # Validate the plan
    validation_result = validate_plan(plan)
    if not validation_result['valid']:
        print("❌ Plan validation failed!")
        for error in validation_result.get('errors', []):
            print(f"   • {error}")
        return False
    
    print("✅ Plan validated successfully")
    print("\n🚀 Executing enhanced data collection...")
    
    # Execute the plan
    execution_result = action_executor.execute_plan(plan, dry_run=False, confirm_each_action=False)
    
    # Display execution results
    print(f"\n📊 Execution Results:")
    print(f"   ✅ Successful: {execution_result.get('successful_actions', 0)}")
    print(f"   ❌ Failed: {execution_result.get('failed_actions', 0)}")
    print(f"   ⏭️  Skipped: {execution_result.get('skipped_actions', 0)}")
    print(f"   📊 Total: {execution_result.get('total_actions', 0)}")
    
    if execution_result.get('successful_actions', 0) == 0:
        print("\n❌ Data collection failed")
        return False
    
    # Analyze screenshots for job data
    job_data = analyze_screenshots_for_jobs()
    
    if not job_data:
        print("⚠️  No job data extracted from screenshots")
        print("💡 This might be due to LinkedIn's page structure or OCR limitations")
        return False
    
    # Save the data
    print("\n💾 Saving job data...")
    json_file, csv_file = save_job_data(job_data)
    
    print(f"✅ Data saved successfully!")
    print(f"📄 JSON file: {json_file}")
    print(f"📊 CSV file: {csv_file}")
    
    # Display sample data
    print(f"\n📋 Sample Job Data:")
    for i, job in enumerate(job_data[:5]):  # Show first 5 jobs
        print(f"\n{i+1}. {job.get('title', 'N/A')}")
        print(f"   Company: {job.get('company', 'N/A')}")
        print(f"   Location: {job.get('location', 'N/A')}")
        print(f"   Posted: {job.get('posted', 'N/A')}")
        if job.get('description'):
            desc = job['description'][:100] + "..." if len(job['description']) > 100 else job['description']
            print(f"   Description: {desc}")
    
    if len(job_data) > 5:
        print(f"\n... and {len(job_data) - 5} more jobs")
    
    print(f"\n🎉 Data collection completed successfully!")
    print(f"📊 Total jobs collected: {len(job_data)}")
    
    return True


if __name__ == "__main__":
    collect_linkedin_job_data_ocr()

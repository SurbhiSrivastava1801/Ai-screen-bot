"""
LinkedIn Job Data Collector - Comprehensive job search and data extraction.
"""

import time
import pyautogui
import json
import csv
from datetime import datetime
from action_executor import action_executor
from validator import validate_plan
from screen_analyzer import screen_analyzer


def create_comprehensive_search_plan():
    """Create a plan to search LinkedIn with comprehensive filters."""
    
    # LinkedIn jobs URL with comprehensive filters for Product Manager jobs in Germany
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
                "seconds": 8.0
            },
            {
                "action": "screenshot",
                "filename": "linkedin_jobs_initial.png"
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
                "filename": "linkedin_jobs_scrolled.png"
            },
            {
                "action": "wait",
                "seconds": 2.0
            },
            {
                "action": "hotkey",
                "keys": ["ctrl", "a"]
            },
            {
                "action": "wait",
                "seconds": 1.0
            },
            {
                "action": "hotkey",
                "keys": ["ctrl", "c"]
            },
            {
                "action": "wait",
                "seconds": 1.0
            },
            {
                "action": "screenshot",
                "filename": "linkedin_jobs_final.png"
            }
        ],
        "metadata": {
            "description": "Comprehensive LinkedIn job search with data collection",
            "created_by": "data_collector_script",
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


def extract_job_data_from_clipboard():
    """Extract job data from clipboard content."""
    try:
        import pyperclip
        clipboard_content = pyperclip.paste()
        
        # Parse the clipboard content to extract job information
        job_data = []
        lines = clipboard_content.split('\n')
        
        current_job = {}
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Look for job titles (usually in caps or title case)
            if any(keyword in line.lower() for keyword in ['product manager', 'senior product', 'lead product', 'head of product']):
                if current_job:
                    job_data.append(current_job)
                current_job = {
                    'title': line,
                    'company': '',
                    'location': '',
                    'posted': '',
                    'description': ''
                }
            
            # Look for company names (often followed by location)
            elif '·' in line and any(word in line.lower() for word in ['gmbh', 'ag', 'inc', 'ltd', 'corp']):
                if current_job:
                    parts = line.split('·')
                    if len(parts) >= 2:
                        current_job['company'] = parts[0].strip()
                        current_job['location'] = parts[1].strip()
            
            # Look for time posted
            elif any(word in line.lower() for word in ['ago', 'day', 'week', 'month', 'hour']):
                if current_job:
                    current_job['posted'] = line
            
            # Look for job descriptions
            elif len(line) > 50 and current_job:
                current_job['description'] += line + ' '
        
        # Add the last job if exists
        if current_job:
            job_data.append(current_job)
        
        return job_data
        
    except Exception as e:
        print(f"Error extracting job data: {e}")
        return []


def save_job_data(job_data, filename_prefix="linkedin_jobs"):
    """Save job data to JSON and CSV files."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save as JSON
    json_filename = f"{filename_prefix}_{timestamp}.json"
    with open(json_filename, 'w', encoding='utf-8') as f:
        json.dump({
            'timestamp': datetime.now().isoformat(),
            'total_jobs': len(job_data),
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


def collect_linkedin_job_data():
    """Main function to collect LinkedIn job data."""
    
    print("🔍 LinkedIn Job Data Collector")
    print("=" * 50)
    print("🎯 Target: Product Manager jobs in Germany")
    print("🌐 Browser: Comet")
    print("📊 Data Collection: Comprehensive")
    print("=" * 50)
    
    # Create the search plan
    plan = create_comprehensive_search_plan()
    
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
    print("\n🚀 Executing data collection...")
    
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
    
    print("\n📋 Extracting job data from clipboard...")
    
    # Extract job data from clipboard
    job_data = extract_job_data_from_clipboard()
    
    if not job_data:
        print("⚠️  No job data extracted from clipboard")
        print("💡 This might be due to LinkedIn's page structure or clipboard permissions")
        return False
    
    print(f"✅ Extracted {len(job_data)} job listings")
    
    # Save the data
    print("\n💾 Saving job data...")
    json_file, csv_file = save_job_data(job_data)
    
    print(f"✅ Data saved successfully!")
    print(f"📄 JSON file: {json_file}")
    print(f"📊 CSV file: {csv_file}")
    
    # Display sample data
    print(f"\n📋 Sample Job Data:")
    for i, job in enumerate(job_data[:3]):  # Show first 3 jobs
        print(f"\n{i+1}. {job.get('title', 'N/A')}")
        print(f"   Company: {job.get('company', 'N/A')}")
        print(f"   Location: {job.get('location', 'N/A')}")
        print(f"   Posted: {job.get('posted', 'N/A')}")
        if job.get('description'):
            desc = job['description'][:100] + "..." if len(job['description']) > 100 else job['description']
            print(f"   Description: {desc}")
    
    if len(job_data) > 3:
        print(f"\n... and {len(job_data) - 3} more jobs")
    
    print(f"\n🎉 Data collection completed successfully!")
    print(f"📊 Total jobs collected: {len(job_data)}")
    
    return True


if __name__ == "__main__":
    collect_linkedin_job_data()

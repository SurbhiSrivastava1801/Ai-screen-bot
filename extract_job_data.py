"""
Extract job data from LinkedIn screenshots and save to document
"""

import os
import glob
from datetime import datetime
from PIL import Image
import pytesseract
import re


def extract_text_from_image(image_path):
    """Extract text from an image using OCR."""
    try:
        # Open the image
        image = Image.open(image_path)
        
        # Use pytesseract to extract text
        text = pytesseract.image_to_string(image, lang='eng')
        
        return text
    except Exception as e:
        print(f"Error extracting text from {image_path}: {e}")
        return ""


def parse_job_data(text):
    """Parse job data from extracted text."""
    
    jobs = []
    lines = text.split('\n')
    
    current_job = {}
    job_indicators = [
        'product manager', 'senior product', 'lead product', 'head of product',
        'product owner', 'product specialist', 'software engineer', 'developer',
        'data scientist', 'marketing manager', 'sales manager', 'project manager'
    ]
    
    company_indicators = ['gmbh', 'ag', 'inc', 'ltd', 'corp', 'company', 'technologies', 'solutions']
    location_indicators = ['germany', 'berlin', 'munich', 'hamburg', 'frankfurt', 'cologne', 'stuttgart']
    time_indicators = ['ago', 'day', 'week', 'month', 'hour', 'minute', 'recently']
    
    for i, line in enumerate(lines):
        line = line.strip()
        if not line:
            continue
        
        # Check if this line contains a job title
        is_job_title = any(indicator in line.lower() for indicator in job_indicators)
        
        if is_job_title and len(line) > 10:
            # Save previous job if exists
            if current_job and current_job.get('title'):
                jobs.append(current_job)
            
            # Start new job
            current_job = {
                'title': line,
                'company': '',
                'location': '',
                'posted': '',
                'description': ''
            }
        
        # Fill in additional fields
        if current_job:
            # Company
            if not current_job['company']:
                if any(indicator in line.lower() for indicator in company_indicators):
                    current_job['company'] = line
            
            # Location
            if not current_job['location']:
                if any(indicator in line.lower() for indicator in location_indicators):
                    current_job['location'] = line
            
            # Posted time
            if not current_job['posted']:
                if any(word in line.lower() for word in time_indicators):
                    current_job['posted'] = line
            
            # Description (longer text)
            if len(line) > 30:
                if not current_job['description']:
                    current_job['description'] = line
                else:
                    current_job['description'] += ' ' + line
    
    # Add the last job if exists
    if current_job and current_job.get('title'):
        jobs.append(current_job)
    
    return jobs


def save_to_document(jobs, filename="linkedin_jobs_data.txt"):
    """Save job data to a text document."""
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("LINKEDIN JOB LISTINGS DATA\n")
        f.write("=" * 50 + "\n")
        f.write(f"Extracted on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total jobs found: {len(jobs)}\n")
        f.write("=" * 50 + "\n\n")
        
        for i, job in enumerate(jobs, 1):
            f.write(f"JOB #{i}\n")
            f.write("-" * 30 + "\n")
            f.write(f"Title: {job.get('title', 'N/A')}\n")
            f.write(f"Company: {job.get('company', 'N/A')}\n")
            f.write(f"Location: {job.get('location', 'N/A')}\n")
            f.write(f"Posted: {job.get('posted', 'N/A')}\n")
            f.write(f"Description: {job.get('description', 'N/A')}\n")
            f.write("\n")
        
        f.write("\n" + "=" * 50 + "\n")
        f.write("END OF DATA\n")


def main():
    """Main function to extract job data from screenshots."""
    
    print("🔍 LinkedIn Job Data Extractor")
    print("=" * 40)
    
    # Find all screenshot files
    screenshot_files = glob.glob("scrape_page*.png")
    screenshot_files.sort()
    
    if not screenshot_files:
        print("❌ No screenshot files found!")
        print("Please run the scraping agent first to capture screenshots.")
        return
    
    print(f"📸 Found {len(screenshot_files)} screenshot files:")
    for file in screenshot_files:
        print(f"   - {file}")
    
    print("\n🔍 Extracting text from screenshots...")
    
    all_jobs = []
    
    for screenshot_file in screenshot_files:
        print(f"📸 Processing {screenshot_file}...")
        
        # Extract text from image
        text = extract_text_from_image(screenshot_file)
        
        if text:
            # Parse job data from text
            jobs = parse_job_data(text)
            all_jobs.extend(jobs)
            print(f"   ✅ Found {len(jobs)} jobs")
        else:
            print(f"   ⚠️  No text extracted")
    
    # Remove duplicates
    unique_jobs = []
    seen_titles = set()
    
    for job in all_jobs:
        title = job.get('title', '')
        if title and title not in seen_titles:
            seen_titles.add(title)
            unique_jobs.append(job)
    
    print(f"\n📊 Total unique jobs found: {len(unique_jobs)}")
    
    if unique_jobs:
        # Save to document
        filename = f"linkedin_jobs_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        save_to_document(unique_jobs, filename)
        
        print(f"✅ Job data saved to: {filename}")
        
        # Display sample data
        print(f"\n📋 Sample Job Data:")
        for i, job in enumerate(unique_jobs[:3]):
            print(f"\n{i+1}. {job.get('title', 'N/A')}")
            print(f"   Company: {job.get('company', 'N/A')}")
            print(f"   Location: {job.get('location', 'N/A')}")
            print(f"   Posted: {job.get('posted', 'N/A')}")
        
        if len(unique_jobs) > 3:
            print(f"\n... and {len(unique_jobs) - 3} more jobs")
        
        print(f"\n🎉 Data extraction completed!")
        print(f"📄 Check the file: {filename}")
        
    else:
        print("❌ No job data found in screenshots")
        print("This might be due to:")
        print("- OCR not working properly")
        print("- Screenshots not containing job listings")
        print("- Text not being recognized")


if __name__ == "__main__":
    main()

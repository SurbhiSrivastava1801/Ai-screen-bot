"""
Manual Data Extractor - Help you create a document from LinkedIn screenshots
"""

import os
from datetime import datetime


def create_data_template():
    """Create a template document for manual data entry."""
    
    filename = f"linkedin_jobs_manual_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("LINKEDIN JOB LISTINGS - MANUAL DATA EXTRACTION\n")
        f.write("=" * 60 + "\n")
        f.write(f"Extraction Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("Search: Product Manager Jobs in Germany\n")
        f.write("Source: LinkedIn Jobs Search\n")
        f.write("=" * 60 + "\n\n")
        
        f.write("INSTRUCTIONS:\n")
        f.write("-" * 20 + "\n")
        f.write("1. Open the screenshot files in an image viewer\n")
        f.write("2. Look for job listings on each page\n")
        f.write("3. Copy the job information below\n")
        f.write("4. Fill in the details for each job\n")
        f.write("5. Save this document when complete\n\n")
        
        f.write("SCREENSHOT FILES TO REVIEW:\n")
        f.write("-" * 30 + "\n")
        
        # List all screenshot files
        screenshot_files = [
            "scrape_page1_20250917_153221.png",
            "scrape_page1_20250917_154150.png", 
            "scrape_page2_20250917_153221.png",
            "scrape_page2_20250917_154150.png",
            "scrape_page3_20250917_153221.png",
            "scrape_page3_20250917_154150.png",
            "scrape_page4_20250917_153221.png",
            "scrape_page4_20250917_154150.png"
        ]
        
        for i, file in enumerate(screenshot_files, 1):
            f.write(f"{i}. {file}\n")
        
        f.write("\n" + "=" * 60 + "\n")
        f.write("JOB LISTINGS DATA\n")
        f.write("=" * 60 + "\n\n")
        
        # Create template for 20 jobs
        for i in range(1, 21):
            f.write(f"JOB #{i}\n")
            f.write("-" * 20 + "\n")
            f.write(f"Title: \n")
            f.write(f"Company: \n")
            f.write(f"Location: \n")
            f.write(f"Posted: \n")
            f.write(f"Description: \n")
            f.write(f"Application Link: \n")
            f.write(f"Source Screenshot: \n")
            f.write(f"Notes: \n")
            f.write("\n")
        
        f.write("=" * 60 + "\n")
        f.write("END OF TEMPLATE\n")
        f.write("=" * 60 + "\n")
    
    return filename


def open_screenshots():
    """Open all screenshot files for viewing."""
    
    screenshot_files = [
        "scrape_page1_20250917_153221.png",
        "scrape_page1_20250917_154150.png", 
        "scrape_page2_20250917_153221.png",
        "scrape_page2_20250917_154150.png",
        "scrape_page3_20250917_153221.png",
        "scrape_page3_20250917_154150.png",
        "scrape_page4_20250917_153221.png",
        "scrape_page4_20250917_154150.png"
    ]
    
    print("📸 Opening screenshot files...")
    
    for i, file in enumerate(screenshot_files, 1):
        if os.path.exists(file):
            try:
                if os.name == 'nt':  # Windows
                    os.startfile(file)
                elif os.name == 'posix':  # macOS and Linux
                    os.system(f'open "{file}"')
                print(f"✅ Opened {i}/8: {file}")
            except Exception as e:
                print(f"❌ Error opening {file}: {e}")
        else:
            print(f"⚠️  File not found: {file}")


def main():
    """Main function."""
    
    print("📋 Manual Data Extractor for LinkedIn Jobs")
    print("=" * 50)
    
    # Create template document
    filename = create_data_template()
    print(f"✅ Created template document: {filename}")
    
    # Open the template document
    try:
        if os.name == 'nt':  # Windows
            os.startfile(filename)
        elif os.name == 'posix':  # macOS and Linux
            os.system(f'open "{filename}"')
        print(f"✅ Opened template document for editing")
    except Exception as e:
        print(f"❌ Error opening template: {e}")
    
    # Ask if user wants to open screenshots
    print(f"\n📸 Would you like to open all screenshot files? (y/n): ", end="")
    response = input().lower().strip()
    
    if response in ['y', 'yes']:
        open_screenshots()
    
    print(f"\n🎯 Instructions:")
    print(f"1. The template document is now open for editing")
    print(f"2. Open the screenshot files to view job listings")
    print(f"3. Copy job information from screenshots to the template")
    print(f"4. Fill in details for each job you find")
    print(f"5. Save the document when complete")
    
    print(f"\n📁 Files created:")
    print(f"   📄 Template: {filename}")
    print(f"   📸 Screenshots: 8 PNG files")
    
    print(f"\n✅ Ready for manual data extraction!")


if __name__ == "__main__":
    main()

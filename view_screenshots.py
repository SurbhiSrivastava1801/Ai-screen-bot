"""
View and analyze LinkedIn screenshots without OCR
"""

import os
import glob
from datetime import datetime
from PIL import Image


def analyze_screenshots():
    """Analyze the captured screenshots."""
    
    print("📸 LinkedIn Screenshot Analyzer")
    print("=" * 40)
    
    # Find all screenshot files
    screenshot_files = glob.glob("scrape_page*.png")
    screenshot_files.sort()
    
    if not screenshot_files:
        print("❌ No screenshot files found!")
        print("Please run the scraping agent first to capture screenshots.")
        return
    
    print(f"📸 Found {len(screenshot_files)} screenshot files:")
    
    # Create a summary document
    filename = f"screenshot_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("LINKEDIN SCREENSHOT ANALYSIS\n")
        f.write("=" * 50 + "\n")
        f.write(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total Screenshots: {len(screenshot_files)}\n")
        f.write("=" * 50 + "\n\n")
        
        for i, screenshot_file in enumerate(screenshot_files, 1):
            print(f"\n📸 Screenshot {i}: {screenshot_file}")
            
            try:
                # Get image info
                image = Image.open(screenshot_file)
                width, height = image.size
                file_size = os.path.getsize(screenshot_file)
                
                print(f"   📏 Size: {width}x{height} pixels")
                print(f"   💾 File Size: {file_size:,} bytes")
                print(f"   📁 Location: {os.path.abspath(screenshot_file)}")
                
                # Write to document
                f.write(f"SCREENSHOT #{i}\n")
                f.write("-" * 30 + "\n")
                f.write(f"Filename: {screenshot_file}\n")
                f.write(f"Dimensions: {width}x{height} pixels\n")
                f.write(f"File Size: {file_size:,} bytes\n")
                f.write(f"Full Path: {os.path.abspath(screenshot_file)}\n")
                f.write(f"Status: ✅ Successfully captured\n")
                f.write("\n")
                
            except Exception as e:
                print(f"   ❌ Error: {e}")
                f.write(f"SCREENSHOT #{i}\n")
                f.write("-" * 30 + "\n")
                f.write(f"Filename: {screenshot_file}\n")
                f.write(f"Status: ❌ Error - {e}\n")
                f.write("\n")
        
        f.write("\n" + "=" * 50 + "\n")
        f.write("ANALYSIS COMPLETE\n")
        f.write("\nTo extract text data from these screenshots:\n")
        f.write("1. Install Tesseract OCR\n")
        f.write("2. Run: python extract_job_data.py\n")
        f.write("\nTo view the screenshots:\n")
        f.write("1. Open the PNG files in any image viewer\n")
        f.write("2. Look for job listings, company names, locations\n")
        f.write("3. Manually copy the data you need\n")
    
    print(f"\n✅ Analysis saved to: {filename}")
    print(f"\n📋 Summary:")
    print(f"   📸 Total Screenshots: {len(screenshot_files)}")
    print(f"   📄 Analysis Document: {filename}")
    print(f"   📁 Screenshot Location: {os.path.abspath('.')}")
    
    print(f"\n💡 Next Steps:")
    print(f"   1. Open the PNG files to view the job listings")
    print(f"   2. Manually copy the data you need")
    print(f"   3. Or install Tesseract OCR for automatic text extraction")
    
    # List the files for easy access
    print(f"\n📁 Screenshot Files:")
    for file in screenshot_files:
        full_path = os.path.abspath(file)
        print(f"   📸 {file} -> {full_path}")


def main():
    """Main function."""
    analyze_screenshots()


if __name__ == "__main__":
    main()

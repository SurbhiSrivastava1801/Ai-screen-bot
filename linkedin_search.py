"""
Direct LinkedIn job search script using Comet browser.
"""

import time
import pyautogui
from action_executor import action_executor
from validator import validate_plan

def search_linkedin_jobs():
    """Search for product manager jobs in Germany on LinkedIn using Comet browser."""
    
    # Create a custom plan for Comet browser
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
                "action": "type",
                "text": "linkedin.com"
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
                "seconds": 5.0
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
                "text": "linkedin.com/jobs/search/?keywords=product%20manager&location=Germany"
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
                "seconds": 5.0
            },
            {
                "action": "screenshot",
                "filename": "linkedin_jobs_germany.png"
            }
        ],
        "metadata": {
            "description": "Search for product manager jobs in Germany on LinkedIn using Comet browser",
            "created_by": "custom_script"
        }
    }
    
    print("🔍 Searching for Product Manager jobs in Germany on LinkedIn...")
    print("🌐 Using Comet browser")
    print("=" * 60)
    
    # Validate the plan
    validation_result = validate_plan(plan)
    if not validation_result['valid']:
        print("❌ Plan validation failed!")
        for error in validation_result.get('errors', []):
            print(f"   • {error}")
        return False
    
    print("✅ Plan validated successfully")
    print(f"📋 Executing {len(plan['actions'])} actions...")
    
    # Execute the plan
    execution_result = action_executor.execute_plan(plan, dry_run=False, confirm_each_action=False)
    
    # Display results
    print(f"\n📊 Execution Results:")
    print(f"   ✅ Successful: {execution_result.get('successful_actions', 0)}")
    print(f"   ❌ Failed: {execution_result.get('failed_actions', 0)}")
    print(f"   ⏭️  Skipped: {execution_result.get('skipped_actions', 0)}")
    print(f"   📊 Total: {execution_result.get('total_actions', 0)}")
    
    if execution_result.get('successful_actions', 0) > 0:
        print("\n🎉 LinkedIn job search completed successfully!")
        print("📸 Screenshot saved as: linkedin_jobs_germany.png")
        return True
    else:
        print("\n❌ Job search failed")
        return False

if __name__ == "__main__":
    search_linkedin_jobs()

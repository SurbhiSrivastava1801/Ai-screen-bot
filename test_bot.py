"""
Simple test script for AI Screen Bot.

This script tests the basic functionality of the AI Screen Bot
without requiring OpenAI API access.
"""

import os
import sys
from datetime import datetime
from utils import load_env, ensure_logs_dir
from safety import setup_safety, safety_manager
from screen_analyzer import screen_analyzer
from validator import validate_plan, get_schema_example
from action_executor import action_executor


def test_basic_functionality():
    """Test basic functionality without AI."""
    print("Testing AI Screen Bot Basic Functionality")
    print("=" * 50)
    
    # Test 1: Environment setup
    print("1. Testing environment setup...")
    try:
        load_env()
        logs_dir = ensure_logs_dir()
        print(f"   [OK] Environment loaded, logs dir: {logs_dir}")
    except Exception as e:
        print(f"   [FAIL] Environment setup failed: {e}")
        return False
    
    # Test 2: Safety system
    print("2. Testing safety system...")
    try:
        setup_safety()
        safety_summary = safety_manager.get_safety_summary()
        print(f"   [OK] Safety system initialized")
        print(f"   [INFO] Failsafe enabled: {safety_summary.get('failsafe_enabled', False)}")
    except Exception as e:
        print(f"   [FAIL] Safety system failed: {e}")
        return False
    
    # Test 3: Screen analyzer
    print("3. Testing screen analyzer...")
    try:
        screen_info = screen_analyzer.get_screen_info()
        print(f"   [OK] Screen analyzer working")
        print(f"   [INFO] Screen size: {screen_info.get('screen_size', 'Unknown')}")
        print(f"   [INFO] OS: {screen_info.get('os', 'Unknown')}")
    except Exception as e:
        print(f"   [FAIL] Screen analyzer failed: {e}")
        return False
    
    # Test 4: Plan validation
    print("4. Testing plan validation...")
    try:
        example_plan = get_schema_example()
        validation_result = validate_plan(example_plan)
        if validation_result['valid']:
            print(f"   [OK] Plan validation working")
            print(f"   [INFO] Example plan has {validation_result.get('action_count', 0)} actions")
        else:
            print(f"   [FAIL] Plan validation failed: {validation_result.get('errors', [])}")
            return False
    except Exception as e:
        print(f"   [FAIL] Plan validation failed: {e}")
        return False
    
    # Test 5: Action executor (dry run)
    print("5. Testing action executor (dry run)...")
    try:
        test_plan = {
            "actions": [
                {"action": "wait", "seconds": 0.1},
                {"action": "screenshot", "filename": "test_screenshot.png"}
            ],
            "metadata": {"description": "Test plan"}
        }
        
        execution_result = action_executor.execute_plan(test_plan, dry_run=True)
        if execution_result.get('total_actions', 0) > 0:
            print(f"   [OK] Action executor working (dry run)")
            print(f"   [INFO] Executed {execution_result.get('total_actions', 0)} actions")
        else:
            print(f"   [FAIL] Action executor failed")
            return False
    except Exception as e:
        print(f"   [FAIL] Action executor failed: {e}")
        return False
    
    print("\n[SUCCESS] All basic tests passed!")
    return True


def test_screen_analysis():
    """Test screen analysis functionality."""
    print("\nTesting Screen Analysis")
    print("=" * 30)
    
    try:
        print("Capturing and analyzing screen...")
        analysis = screen_analyzer.analyze_screen()
        
        print(f"[OK] Screen analysis completed")
        print(f"[INFO] Text extracted: {len(analysis.get('text_content', ''))} characters")
        print(f"[INFO] Elements found: {len(analysis.get('elements', []))}")
        
        # Show some sample text
        text_content = analysis.get('text_content', '')
        if text_content:
            sample_text = text_content[:100] + "..." if len(text_content) > 100 else text_content
            print(f"[INFO] Sample text: '{sample_text}'")
        
        return True
        
    except Exception as e:
        print(f"[FAIL] Screen analysis failed: {e}")
        return False


def test_manual_plan():
    """Test with a manual plan (no AI required)."""
    print("\nTesting Manual Plan Execution")
    print("=" * 35)
    
    # Create a simple manual plan
    manual_plan = {
        "actions": [
            {
                "action": "screenshot",
                "filename": f"manual_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            },
            {
                "action": "wait",
                "seconds": 1.0
            }
        ],
        "metadata": {
            "description": "Manual test plan - take screenshot and wait",
            "created_by": "test_script"
        }
    }
    
    try:
        # Validate the plan
        validation_result = validate_plan(manual_plan)
        if not validation_result['valid']:
            print(f"[FAIL] Plan validation failed: {validation_result.get('errors', [])}")
            return False
        
        print("[OK] Plan validated successfully")
        
        # Ask user if they want to execute
        response = input("Execute this test plan? (y/N): ").lower().strip()
        if response.startswith('y'):
            print("[EXEC] Executing manual plan...")
            execution_result = action_executor.execute_plan(manual_plan, dry_run=False, confirm_each_action=False)
            
            if execution_result.get('successful_actions', 0) > 0:
                print("[SUCCESS] Manual plan executed successfully!")
                return True
            else:
                print("[FAIL] Manual plan execution failed")
                return False
        else:
            print("[SKIP] Skipping manual plan execution")
            return True
            
    except Exception as e:
        print(f"[FAIL] Manual plan test failed: {e}")
        return False


def main():
    """Run all tests."""
    print("AI Screen Bot - Test Suite")
    print("=" * 40)
    print("This script tests the basic functionality without requiring OpenAI API.")
    print("Make sure you have all dependencies installed first.\n")
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        print("[WARN] .env file not found. Create one from env.example")
        print("   For full AI functionality, you'll need to set OPENAI_API_KEY")
        print("   But basic tests can run without it.\n")
    
    # Run tests
    tests_passed = 0
    total_tests = 3
    
    # Test 1: Basic functionality
    if test_basic_functionality():
        tests_passed += 1
    
    # Test 2: Screen analysis
    if test_screen_analysis():
        tests_passed += 1
    
    # Test 3: Manual plan execution
    if test_manual_plan():
        tests_passed += 1
    
    # Summary
    print(f"\n[RESULTS] Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print("[SUCCESS] All tests passed! Your AI Screen Bot is ready to use.")
        print("\nNext steps:")
        print("1. Copy env.example to .env and set your OPENAI_API_KEY")
        print("2. Run: python ai_screen_bot.py --interactive")
        print("3. Try: python ai_screen_bot.py 'open notepad and type hello'")
    else:
        print("[FAIL] Some tests failed. Please check the errors above.")
        print("Make sure all dependencies are installed: pip install -r requirements.txt")


if __name__ == "__main__":
    main()

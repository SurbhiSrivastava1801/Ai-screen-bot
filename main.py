"""
Main CLI interface for AI Screen Bot.

This module provides the command-line interface for the automation tool,
supporting both natural language instructions and JSON plan files.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, Any

from safety import setup_safety, safety_manager
from validator import validate_plan, get_schema_example
from executor import execute_plan
from planner import plan_from_instruction, check_api_key, get_planning_help
from utils import detect_os, load_env


def print_banner():
    """Print the application banner."""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                    AI Screen Bot v1.0                       ║
║              Safe Desktop Automation Tool                   ║
╚══════════════════════════════════════════════════════════════╝
""")


def print_safety_warning():
    """Print safety warning and recommendations."""
    print("""
⚠️  SAFETY WARNING ⚠️
===================

This tool can control your computer. Please follow these safety guidelines:

1. ALWAYS test in a virtual machine or secondary account first
2. Use --dry-run flag to preview actions before execution
3. Keep your mouse near the top-left corner to trigger failsafe
4. Review all actions before confirming execution
5. Never run untrusted plans or instructions

The tool is configured with these safety features:
- Failsafe enabled (move mouse to top-left to abort)
- Dry-run mode by default
- Action logging to logs/actions.log
- User confirmation for each action
- Whitelisted actions only
""")


def load_plan_from_file(filepath: str) -> Dict[str, Any]:
    """
    Load a plan from a JSON file.
    
    Args:
        filepath: Path to the JSON plan file
        
    Returns:
        Dict containing the plan
        
    Raises:
        SystemExit: If file cannot be loaded or parsed
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            plan = json.load(f)
        return plan
    except FileNotFoundError:
        print(f"❌ Error: Plan file '{filepath}' not found")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"❌ Error: Invalid JSON in plan file '{filepath}': {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error loading plan file '{filepath}': {e}")
        sys.exit(1)


def save_plan_to_file(plan: Dict[str, Any], filepath: str) -> None:
    """
    Save a plan to a JSON file.
    
    Args:
        plan: Plan dictionary to save
        filepath: Path where to save the plan
    """
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(plan, f, indent=2, ensure_ascii=False)
        print(f"✅ Plan saved to: {filepath}")
    except Exception as e:
        print(f"❌ Error saving plan to '{filepath}': {e}")


def print_plan_summary(plan: Dict[str, Any], validation_result: Dict[str, Any]) -> None:
    """Print a summary of the plan and validation results."""
    print(f"\n📋 Plan Summary:")
    print(f"   Actions: {validation_result['action_count']}")
    print(f"   Estimated Duration: {validation_result['estimated_duration']:.1f} seconds")
    print(f"   Valid: {'✅ Yes' if validation_result['valid'] else '❌ No'}")
    
    if validation_result['errors']:
        print(f"\n❌ Validation Errors:")
        for error in validation_result['errors']:
            print(f"   - {error}")
    
    print(f"\n📝 Actions to be performed:")
    for i, action in enumerate(plan['actions'], 1):
        action_type = action['action']
        details = []
        
        if action_type == 'open_app':
            details.append(f"app: {action['app']}")
        elif action_type == 'click':
            details.append(f"position: ({action['x']}, {action['y']})")
        elif action_type == 'type':
            text = action['text']
            if len(text) > 30:
                text = text[:30] + "..."
            details.append(f"text: '{text}'")
        elif action_type == 'hotkey':
            keys = action['keys']
            if isinstance(keys, list):
                keys = '+'.join(keys)
            details.append(f"keys: {keys}")
        elif action_type == 'wait':
            details.append(f"duration: {action['seconds']}s")
        elif action_type == 'screenshot':
            filename = action.get('filename', 'auto-generated')
            details.append(f"filename: {filename}")
        
        print(f"   {i}. {action_type}({', '.join(details)})")


def print_execution_results(results: Dict[str, Any]) -> None:
    """Print execution results summary."""
    print(f"\n📊 Execution Results:")
    print(f"   Success: {'✅ Yes' if results['success'] else '❌ No'}")
    print(f"   Actions Executed: {results['actions_executed']}")
    print(f"   Actions Failed: {results['actions_failed']}")
    print(f"   Mode: {'DRY RUN' if results['dry_run'] else 'LIVE EXECUTION'}")
    
    if results['errors']:
        print(f"\n❌ Errors:")
        for error in results['errors']:
            print(f"   - {error}")
    
    if results['dry_run']:
        print(f"\n💡 This was a dry run. Use --no-dry-run to execute actions.")
    else:
        print(f"\n✅ Plan executed successfully!")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="AI Screen Bot - Safe Desktop Automation Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Create plan from natural language (dry run)
  python main.py --instruction "Open notepad and type Hello World"
  
  # Execute a plan file (dry run)
  python main.py --plan-file example_plans/open_notepad.json
  
  # Execute with real actions (be careful!)
  python main.py --plan-file my_plan.json --no-dry-run
  
  # Save a generated plan to file
  python main.py --instruction "Take a screenshot" --save-plan my_plan.json
  
  # Get help with LLM planning
  python main.py --planning-help

Safety:
  - Always use --dry-run first to preview actions
  - Test in a VM or secondary account
  - Keep mouse near top-left corner for failsafe
        """
    )
    
    # Input options (mutually exclusive)
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        '--instruction', '-i',
        help='Natural language instruction to convert to automation plan'
    )
    input_group.add_argument(
        '--plan-file', '-f',
        help='JSON plan file to execute'
    )
    input_group.add_argument(
        '--planning-help',
        action='store_true',
        help='Show help for LLM planning feature'
    )
    input_group.add_argument(
        '--schema-example',
        action='store_true',
        help='Show example plan schema'
    )
    
    # Execution options
    parser.add_argument(
        '--dry-run',
        action='store_true',
        default=True,
        help='Preview actions without executing (default)'
    )
    parser.add_argument(
        '--no-dry-run',
        action='store_true',
        help='Execute actions for real (use with caution!)'
    )
    
    # Output options
    parser.add_argument(
        '--save-plan',
        help='Save generated plan to JSON file'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Show detailed output'
    )
    
    args = parser.parse_args()
    
    # Handle special commands
    if args.planning_help:
        print_banner()
        print(get_planning_help())
        return
    
    if args.schema_example:
        print_banner()
        print("📋 Example Plan Schema:")
        example = get_schema_example()
        print(json.dumps(example, indent=2))
        return
    
    # Determine execution mode
    dry_run = args.dry_run and not args.no_dry_run
    
    # Print banner and safety warning
    print_banner()
    print_safety_warning()
    
    # Load environment variables
    load_env()
    
    # Setup safety mechanisms
    setup_safety()
    
    # Show system info
    print(f"🖥️  System: {detect_os()}")
    print(f"🔒 Mode: {'DRY RUN' if dry_run else 'LIVE EXECUTION'}")
    
    try:
        plan = None
        
        # Handle instruction input
        if args.instruction:
            print(f"\n🤖 Converting instruction to plan...")
            print(f"   Instruction: {args.instruction}")
            
            # Check API key
            if not check_api_key():
                print("❌ Error: OpenAI API key not configured.")
                print("   Please set OPENAI_API_KEY in your .env file")
                print("   Get your API key from: https://platform.openai.com/api-keys")
                sys.exit(1)
            
            try:
                plan = plan_from_instruction(args.instruction)
                print("✅ Plan generated successfully!")
            except Exception as e:
                print(f"❌ Error generating plan: {e}")
                sys.exit(1)
        
        # Handle plan file input
        elif args.plan_file:
            print(f"\n📁 Loading plan from file...")
            print(f"   File: {args.plan_file}")
            plan = load_plan_from_file(args.plan_file)
            print("✅ Plan loaded successfully!")
        
        # Validate the plan
        if plan:
            print(f"\n🔍 Validating plan...")
            validation_result = validate_plan(plan)
            
            if not validation_result['valid']:
                print("❌ Plan validation failed!")
                print_execution_results({
                    'success': False,
                    'actions_executed': 0,
                    'actions_failed': 0,
                    'errors': validation_result['errors'],
                    'dry_run': dry_run
                })
                sys.exit(1)
            
            print("✅ Plan validation passed!")
            
            # Show plan summary
            print_plan_summary(plan, validation_result)
            
            # Save plan if requested
            if args.save_plan:
                save_plan_to_file(plan, args.save_plan)
            
            # Execute the plan
            if not dry_run:
                print(f"\n⚠️  About to execute {len(plan['actions'])} actions...")
                confirm = input("Continue? (y/N): ").lower().strip()
                if confirm not in ['y', 'yes']:
                    print("❌ Execution cancelled by user")
                    sys.exit(0)
            
            print(f"\n🚀 Executing plan...")
            results = execute_plan(plan, dry_run=dry_run)
            print_execution_results(results)
            
            # Show safety summary
            if args.verbose:
                safety_summary = safety_manager.get_safety_summary()
                print(f"\n🔒 Safety Summary:")
                print(f"   Failsafe: {'✅ Enabled' if safety_summary['failsafe_enabled'] else '❌ Disabled'}")
                print(f"   Confirmations: {'✅ Required' if safety_summary['confirmation_required'] else '❌ Disabled'}")
                print(f"   Actions Logged: {safety_summary['total_actions_logged']}")
    
    except KeyboardInterrupt:
        print(f"\n\n⚠️  Execution interrupted by user")
        safety_manager.emergency_stop()
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

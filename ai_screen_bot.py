"""
AI Screen Bot - Main Application

This is the main entry point for the AI Screen Bot application.
It orchestrates screen analysis, task planning, and action execution.
"""

import argparse
import json
import time
import sys
from typing import Optional, Dict, Any
from screen_analyzer import screen_analyzer
from ai_planner import ai_planner
from action_executor import action_executor
from utils import load_env, ensure_logs_dir
from safety import setup_safety, safety_manager, log_action
from validator import validate_plan
import os
from datetime import datetime


class AIScreenBot:
    """Main controller for the AI Screen Bot system."""
    
    def __init__(self):
        # Load environment variables
        load_env()
        
        # Initialize safety mechanisms
        setup_safety()
        
        # Set up logging directory
        self.logs_dir = ensure_logs_dir()
        
        # Initialize components
        self.screen_analyzer = screen_analyzer
        self.ai_planner = ai_planner
        self.action_executor = action_executor
        
        # Application state
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        log_action("ai_screen_bot_init", {
            "session_id": self.session_id,
            "logs_dir": self.logs_dir
        }, dry_run=True)
        
        print("🤖 AI Screen Bot initialized successfully!")
        print(f"📁 Logs directory: {self.logs_dir}")
        print(f"🆔 Session ID: {self.session_id}")
        print("⚠️  Safety features enabled - move mouse to top-left corner to emergency stop")
    
    def execute_task(self, instruction: str, 
                    region: Optional[tuple] = None, 
                    dry_run: bool = False,
                    confirm_each_action: bool = True,
                    auto_execute: bool = True) -> Dict[str, Any]:
        """
        Execute a task based on user instruction.
        
        Args:
            instruction: What the user wants to accomplish
            region: Optional screen region to focus on (x, y, width, height)
            dry_run: If True, create plan but don't execute it
            confirm_each_action: If True, ask for confirmation before each action
            auto_execute: If True, execute the plan automatically
            
        Returns:
            Dictionary with execution results
        """
        try:
            print(f"\n🎯 Task: {instruction}")
            print("=" * 60)
            
            # Step 1: Analyze current screen
            print("📸 Analyzing screen...")
            screen_analysis = self.screen_analyzer.analyze_screen(region)
            print(f"✅ Found {len(screen_analysis.get('elements', []))} elements")
            print(f"📝 Extracted {len(screen_analysis.get('text_content', ''))} characters of text")
            
            # Step 2: Create task plan using AI
            print("🧠 Creating task plan with AI...")
            plan_result = self.ai_planner.create_plan(instruction, screen_analysis)
            
            if not plan_result.get('validation', {}).get('valid', False):
                print("❌ Plan validation failed!")
                errors = plan_result.get('validation', {}).get('errors', [])
                for error in errors:
                    print(f"   • {error}")
                return plan_result
            
            plan = plan_result.get('plan', {})
            actions = plan.get('actions', [])
            print(f"✅ Plan created with {len(actions)} actions")
            
            # Display the plan
            self._display_plan(plan)
            
            # Step 3: Execute the plan (if requested)
            execution_results = None
            if auto_execute and not dry_run:
                print(f"\n🚀 Executing plan...")
                execution_results = self.action_executor.execute_plan(
                    plan, 
                    dry_run=dry_run,
                    confirm_each_action=confirm_each_action
                )
                
                # Display execution results
                self._display_execution_results(execution_results)
            elif dry_run:
                print(f"\n🔍 Dry run mode - plan created but not executed")
                execution_results = {
                    'dry_run': True,
                    'message': 'Plan created but not executed (dry run mode)'
                }
            else:
                print(f"\n⏸️  Plan created but not executed (auto_execute=False)")
            
            # Save results
            results = {
                'session_id': self.session_id,
                'instruction': instruction,
                'screen_analysis': screen_analysis,
                'plan_result': plan_result,
                'execution_results': execution_results,
                'timestamp': datetime.now().isoformat()
            }
            
            self._save_session_results(results)
            
            return results
            
        except KeyboardInterrupt:
            print("\n⚠️  Execution interrupted by user")
            safety_manager.emergency_stop()
            return {
                'session_id': self.session_id,
                'instruction': instruction,
                'error': 'Interrupted by user',
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"❌ Error executing task: {e}")
            log_action("task_execution_error", {
                "instruction": instruction,
                "error": str(e)
            }, dry_run=True)
            
            return {
                'session_id': self.session_id,
                'instruction': instruction,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def _display_plan(self, plan: Dict[str, Any]):
        """Display the task plan in a readable format."""
        metadata = plan.get('metadata', {})
        actions = plan.get('actions', [])
        
        print(f"\n📋 Task Plan")
        print(f"📝 Description: {metadata.get('description', 'No description')}")
        print(f"👤 Created by: {metadata.get('created_by', 'Unknown')}")
        print(f"🔢 Total actions: {len(actions)}")
        
        print(f"\n📝 Action Details:")
        for i, action in enumerate(actions, 1):
            action_type = action.get('action', 'unknown')
            print(f"   {i}. {action_type.upper()}")
            
            # Display action-specific details
            if action_type == 'open_app':
                print(f"      App: {action.get('app', 'Unknown')}")
            elif action_type == 'click':
                print(f"      Coordinates: ({action.get('x', 0)}, {action.get('y', 0)})")
            elif action_type == 'type':
                text = action.get('text', '')
                display_text = text[:50] + "..." if len(text) > 50 else text
                print(f"      Text: '{display_text}'")
            elif action_type == 'hotkey':
                keys = action.get('keys', [])
                print(f"      Keys: {'+'.join(keys) if isinstance(keys, list) else keys}")
            elif action_type == 'wait':
                print(f"      Duration: {action.get('seconds', 0)} seconds")
            elif action_type == 'screenshot':
                filename = action.get('filename', 'auto-generated')
                print(f"      Filename: {filename}")
    
    def _display_execution_results(self, results: Dict[str, Any]):
        """Display execution results in a readable format."""
        if not results:
            print("No execution results to display")
            return
        
        if results.get('dry_run'):
            print("🔍 Dry run completed - no actual actions performed")
            return
        
        total = results.get('total_actions', 0)
        successful = results.get('successful_actions', 0)
        failed = results.get('failed_actions', 0)
        skipped = results.get('skipped_actions', 0)
        
        print(f"\n📊 Execution Results:")
        print(f"   ✅ Successful: {successful}")
        print(f"   ❌ Failed: {failed}")
        print(f"   ⏭️  Skipped: {skipped}")
        print(f"   📊 Total: {total}")
        
        if failed > 0:
            print(f"\n❌ Failed Actions:")
            for result in results.get('results', []):
                if not result.get('success', True) and not result.get('skipped', False):
                    action_num = result.get('action_number', '?')
                    action_type = result.get('action', {}).get('action', 'unknown')
                    error = result.get('error', 'Unknown error')
                    print(f"   {action_num}. {action_type}: {error}")
    
    def _save_session_results(self, results: Dict[str, Any]):
        """Save session results to a file."""
        try:
            filename = f"session_{self.session_id}.json"
            filepath = os.path.join(self.logs_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            
            print(f"💾 Session results saved to: {filename}")
            
        except Exception as e:
            print(f"⚠️  Could not save session results: {e}")
    
    def interactive_mode(self):
        """Run the bot in interactive mode."""
        print("\n🎮 Interactive Mode")
        print("=" * 60)
        print("Enter your instructions (or 'quit' to exit):")
        
        while True:
            try:
                instruction = input("\n🤖 Your instruction: ").strip()
                
                if instruction.lower() in ['quit', 'exit', 'q']:
                    print("👋 Goodbye!")
                    break
                
                if not instruction:
                    print("Please enter an instruction")
                    continue
                
                # Ask for execution preferences
                print("\n⚙️  Execution Options:")
                dry_run = input("Dry run? (y/N): ").lower().startswith('y')
                confirm_each = input("Confirm each action? (Y/n): ").lower() != 'n'
                
                # Execute the task
                self.execute_task(
                    instruction=instruction,
                    dry_run=dry_run,
                    confirm_each_action=confirm_each,
                    auto_execute=True
                )
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get current system status."""
        return {
            'session_id': self.session_id,
            'logs_dir': self.logs_dir,
            'safety_status': safety_manager.get_safety_summary(),
            'executor_stats': self.action_executor.get_execution_stats(),
            'screen_info': self.screen_analyzer.get_screen_info(),
            'timestamp': datetime.now().isoformat()
        }


def main():
    """Main entry point for the application."""
    parser = argparse.ArgumentParser(description='AI Screen Bot - Automate tasks using AI')
    parser.add_argument('instruction', nargs='?', help='Task instruction to execute')
    parser.add_argument('--interactive', '-i', action='store_true', help='Run in interactive mode')
    parser.add_argument('--dry-run', '-d', action='store_true', help='Create plan but don\'t execute')
    parser.add_argument('--no-confirm', action='store_true', help='Don\'t ask for confirmation')
    parser.add_argument('--region', help='Screen region (x,y,width,height)')
    parser.add_argument('--status', action='store_true', help='Show system status')
    
    args = parser.parse_args()
    
    try:
        # Initialize the bot
        bot = AIScreenBot()
        
        # Show status if requested
        if args.status:
            status = bot.get_system_status()
            print("\n📊 System Status:")
            print(json.dumps(status, indent=2))
            return
        
        # Interactive mode
        if args.interactive or not args.instruction:
            bot.interactive_mode()
            return
        
        # Single task execution
        region = None
        if args.region:
            try:
                region = tuple(map(int, args.region.split(',')))
                if len(region) != 4:
                    raise ValueError("Region must have 4 values: x,y,width,height")
            except ValueError as e:
                print(f"❌ Invalid region format: {e}")
                return
        
        bot.execute_task(
            instruction=args.instruction,
            region=region,
            dry_run=args.dry_run,
            confirm_each_action=not args.no_confirm,
            auto_execute=True
        )
        
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

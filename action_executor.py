"""
Action Executor for AI Screen Bot.

This module executes validated action plans safely, with proper error handling,
logging, and integration with the safety system.
"""

import pyautogui
import time
import subprocess
import os
from typing import Dict, Any, List, Optional
from utils import detect_os, get_app_launch_command, validate_coordinates
from safety import log_action, confirm_action, safety_manager
from validator import ActionModel
import logging
from datetime import datetime


class ActionExecutor:
    """Executes validated action plans safely."""
    
    def __init__(self):
        # Configure pyautogui with safety settings
        pyautogui.FAILSAFE = True  # Move mouse to corner to stop
        pyautogui.PAUSE = 0.5  # Pause between actions
        
        # Set up logging
        self.logger = logging.getLogger(__name__)
        self.os_type = detect_os()
        
        # Action handlers
        self.action_handlers = {
            'open_app': self._handle_open_app,
            'click': self._handle_click,
            'type': self._handle_type,
            'hotkey': self._handle_hotkey,
            'wait': self._handle_wait,
            'screenshot': self._handle_screenshot
        }
        
        # Initialize safety
        safety_manager.setup_failsafe()
        
        log_action("action_executor_init", {
            "os": self.os_type,
            "failsafe_enabled": pyautogui.FAILSAFE
        }, dry_run=True)
    
    def execute_plan(self, plan_data: Dict[str, Any], 
                    dry_run: bool = False, 
                    confirm_each_action: bool = True) -> Dict[str, Any]:
        """
        Execute a complete action plan.
        
        Args:
            plan_data: Validated plan data from validator
            dry_run: If True, log actions but don't execute them
            confirm_each_action: If True, ask for confirmation before each action
            
        Returns:
            Dictionary with execution results
        """
        try:
            actions = plan_data.get('actions', [])
            metadata = plan_data.get('metadata', {})
            
            log_action("plan_execution_start", {
                "action_count": len(actions),
                "dry_run": dry_run,
                "confirm_each": confirm_each_action,
                "metadata": metadata
            }, dry_run=dry_run)
            
            results = []
            successful_actions = 0
            failed_actions = 0
            
            for i, action_data in enumerate(actions):
                action_num = i + 1
                total_actions = len(actions)
                
                self.logger.info(f"Executing action {action_num}/{total_actions}: {action_data.get('action', 'unknown')}")
                
                # Ask for confirmation if requested
                if confirm_each_action and not dry_run:
                    if not confirm_action(
                        f"Action {action_num}/{total_actions}: {action_data.get('action', 'unknown')}",
                        action_data
                    ):
                        self.logger.info(f"Skipping action {action_num} - user declined")
                        results.append({
                            'action_number': action_num,
                            'action': action_data,
                            'success': False,
                            'skipped': True,
                            'reason': 'user_declined'
                        })
                        continue
                
                # Execute the action
                result = self.execute_action(action_data, dry_run)
                result['action_number'] = action_num
                results.append(result)
                
                if result.get('success', False):
                    successful_actions += 1
                else:
                    failed_actions += 1
                
                # Log the result
                log_action("action_executed", {
                    "action_number": action_num,
                    "action_type": action_data.get('action'),
                    "success": result.get('success', False),
                    "error": result.get('error')
                }, dry_run=dry_run)
                
                # Small delay between actions (except for the last one)
                if i < len(actions) - 1:
                    time.sleep(0.5)
            
            # Summary
            execution_summary = {
                'total_actions': len(actions),
                'successful_actions': successful_actions,
                'failed_actions': failed_actions,
                'skipped_actions': len([r for r in results if r.get('skipped', False)]),
                'dry_run': dry_run,
                'timestamp': datetime.now().isoformat(),
                'results': results
            }
            
            log_action("plan_execution_complete", {
                "successful": successful_actions,
                "failed": failed_actions,
                "total": len(actions)
            }, dry_run=dry_run)
            
            return execution_summary
            
        except Exception as e:
            log_action("plan_execution_error", {"error": str(e)}, dry_run=dry_run)
            return {
                'total_actions': 0,
                'successful_actions': 0,
                'failed_actions': 0,
                'skipped_actions': 0,
                'dry_run': dry_run,
                'error': str(e),
                'timestamp': datetime.now().isoformat(),
                'results': []
            }
    
    def execute_action(self, action_data: Dict[str, Any], dry_run: bool = False) -> Dict[str, Any]:
        """
        Execute a single action.
        
        Args:
            action_data: Action data from validated plan
            dry_run: If True, log action but don't execute it
            
        Returns:
            Dictionary with execution result
        """
        try:
            action_type = action_data.get('action')
            
            if not action_type:
                return {
                    'success': False,
                    'error': 'No action type specified',
                    'action': action_data
                }
            
            # Check if we have a handler for this action type
            if action_type not in self.action_handlers:
                return {
                    'success': False,
                    'error': f"Unknown action type: {action_type}",
                    'action': action_data
                }
            
            # Log the action
            log_action("action_start", {
                "action_type": action_type,
                "action_data": action_data
            }, dry_run=dry_run)
            
            # Execute the action (or simulate if dry run)
            if dry_run:
                result = {
                    'success': True,
                    'dry_run': True,
                    'action': action_data,
                    'message': f"Would execute: {action_type}"
                }
            else:
                result = self.action_handlers[action_type](action_data)
                result['action'] = action_data
            
            result['timestamp'] = datetime.now().isoformat()
            
            return result
            
        except Exception as e:
            log_action("action_execution_error", {
                "action": action_data,
                "error": str(e)
            }, dry_run=dry_run)
            
            return {
                'success': False,
                'error': str(e),
                'action': action_data,
                'timestamp': datetime.now().isoformat()
            }
    
    def _handle_open_app(self, action_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle opening applications."""
        try:
            app_name = action_data.get('app')
            if not app_name:
                return {'success': False, 'error': 'No app name specified'}
            
            # Get the appropriate command for the OS
            command = get_app_launch_command(app_name)
            
            # Execute the command
            if self.os_type == "windows":
                subprocess.Popen(command, shell=True)
            else:
                subprocess.Popen(command.split())
            
            # Wait a moment for the app to start
            time.sleep(1.0)
            
            return {
                'success': True,
                'app': app_name,
                'command': command
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _handle_click(self, action_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle click actions."""
        try:
            x = action_data.get('x')
            y = action_data.get('y')
            
            if x is None or y is None:
                return {'success': False, 'error': 'Click coordinates not specified'}
            
            # Validate coordinates
            if not validate_coordinates(x, y):
                return {'success': False, 'error': f'Invalid coordinates: ({x}, {y})'}
            
            # Perform the click
            pyautogui.click(x, y)
            
            return {
                'success': True,
                'coordinates': (x, y)
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _handle_type(self, action_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle typing actions."""
        try:
            text = action_data.get('text')
            if not text:
                return {'success': False, 'error': 'No text to type specified'}
            
            # Type the text
            pyautogui.typewrite(text)
            
            return {
                'success': True,
                'text_typed': text,
                'text_length': len(text)
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _handle_hotkey(self, action_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle hotkey actions."""
        try:
            keys = action_data.get('keys')
            if not keys:
                return {'success': False, 'error': 'No keys specified for hotkey'}
            
            # Ensure keys is a list
            if isinstance(keys, str):
                keys = [keys]
            
            # Press the hotkey combination
            pyautogui.hotkey(*keys)
            
            return {
                'success': True,
                'keys_pressed': keys
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _handle_wait(self, action_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle wait actions."""
        try:
            seconds = action_data.get('seconds')
            if seconds is None:
                return {'success': False, 'error': 'Wait time not specified'}
            
            # Validate wait time
            if seconds < 0 or seconds > 300:  # Max 5 minutes
                return {'success': False, 'error': f'Invalid wait time: {seconds} seconds'}
            
            # Wait
            time.sleep(seconds)
            
            return {
                'success': True,
                'waited_seconds': seconds
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _handle_screenshot(self, action_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle screenshot actions."""
        try:
            filename = action_data.get('filename')
            
            # Generate filename if not provided
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{timestamp}.png"
            
            # Take screenshot
            screenshot = pyautogui.screenshot()
            screenshot.save(filename)
            
            return {
                'success': True,
                'filename': filename,
                'file_size': os.path.getsize(filename) if os.path.exists(filename) else 0
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def emergency_stop(self):
        """Emergency stop function."""
        log_action("emergency_stop", {"reason": "user_triggered"}, dry_run=False)
        safety_manager.emergency_stop()
    
    def get_execution_stats(self) -> Dict[str, Any]:
        """Get statistics about recent executions."""
        # This could be enhanced to track more detailed stats
        return {
            'failsafe_enabled': pyautogui.FAILSAFE,
            'os': self.os_type,
            'timestamp': datetime.now().isoformat()
        }


# Global action executor instance
action_executor = ActionExecutor()

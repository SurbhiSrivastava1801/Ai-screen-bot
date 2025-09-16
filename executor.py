"""
Safe execution engine for AI Screen Bot.

This module provides safe wrappers around pyautogui functions and
executes validated automation plans with comprehensive safety checks.
"""

import os
import subprocess
import time
from datetime import datetime
from typing import Any, Dict, List, Optional, Union
from safety import safety_manager, log_action, confirm_action
from utils import detect_os, get_app_launch_command, validate_coordinates, safe_filename


class ActionExecutor:
    """Executes automation actions with safety checks and logging."""
    
    def __init__(self):
        self.dry_run = True  # Default to dry run for safety
        self.max_retries = 3
        self.retry_delay = 1.0
        self.screenshots_dir = "screenshots"
        self._ensure_screenshots_dir()
    
    def _ensure_screenshots_dir(self) -> None:
        """Ensure screenshots directory exists."""
        os.makedirs(self.screenshots_dir, exist_ok=True)
    
    def set_dry_run(self, dry_run: bool) -> None:
        """Set whether to run in dry-run mode."""
        self.dry_run = dry_run
        log_action("executor_mode_changed", {
            "dry_run": dry_run
        }, dry_run=True)
    
    def safe_click(self, x: int, y: int, dry_run: Optional[bool] = None) -> bool:
        """
        Safely click at specified coordinates.
        
        Args:
            x: X coordinate
            y: Y coordinate
            dry_run: Override global dry_run setting
            
        Returns:
            bool: True if successful
        """
        dry_run = dry_run if dry_run is not None else self.dry_run
        
        # Validate coordinates
        if not validate_coordinates(x, y):
            log_action("click_failed", {
                "reason": "invalid_coordinates",
                "x": x, "y": y
            }, dry_run=dry_run)
            return False
        
        # Confirm action if not in dry run
        if not dry_run and not confirm_action("click", {"x": x, "y": y}):
            log_action("click_cancelled", {"x": x, "y": y}, dry_run=dry_run)
            return False
        
        if dry_run:
            log_action("click", {"x": x, "y": y}, dry_run=True)
            print(f"  [DRY RUN] Would click at ({x}, {y})")
            return True
        
        try:
            import pyautogui
            pyautogui.click(x, y)
            log_action("click", {"x": x, "y": y}, dry_run=False)
            return True
            
        except Exception as e:
            log_action("click_failed", {
                "reason": "execution_error",
                "error": str(e),
                "x": x, "y": y
            }, dry_run=dry_run)
            return False
    
    def safe_type(self, text: str, dry_run: Optional[bool] = None) -> bool:
        """
        Safely type text.
        
        Args:
            text: Text to type
            dry_run: Override global dry_run setting
            
        Returns:
            bool: True if successful
        """
        dry_run = dry_run if dry_run is not None else self.dry_run
        
        # Validate text length
        if len(text) > 10000:
            log_action("type_failed", {
                "reason": "text_too_long",
                "length": len(text)
            }, dry_run=dry_run)
            return False
        
        # Confirm action if not in dry run
        if not dry_run and not confirm_action("type", {"text": text[:100] + "..." if len(text) > 100 else text}):
            log_action("type_cancelled", {"text_length": len(text)}, dry_run=dry_run)
            return False
        
        if dry_run:
            log_action("type", {"text": text, "length": len(text)}, dry_run=True)
            print(f"  [DRY RUN] Would type: {text[:50]}{'...' if len(text) > 50 else ''}")
            return True
        
        try:
            import pyautogui
            pyautogui.typewrite(text)
            log_action("type", {"text": text, "length": len(text)}, dry_run=False)
            return True
            
        except Exception as e:
            log_action("type_failed", {
                "reason": "execution_error",
                "error": str(e),
                "text_length": len(text)
            }, dry_run=dry_run)
            return False
    
    def safe_hotkey(self, keys: Union[str, List[str]], dry_run: Optional[bool] = None) -> bool:
        """
        Safely press hotkey combination.
        
        Args:
            keys: Key or list of keys to press
            dry_run: Override global dry_run setting
            
        Returns:
            bool: True if successful
        """
        dry_run = dry_run if dry_run is not None else self.dry_run
        
        # Normalize keys to list
        if isinstance(keys, str):
            keys = [keys]
        
        # Validate keys
        allowed_keys = {
            'ctrl', 'alt', 'shift', 'cmd', 'win', 'tab', 'enter', 'space',
            'esc', 'backspace', 'delete', 'up', 'down', 'left', 'right',
            'home', 'end', 'pageup', 'pagedown', 'f1', 'f2', 'f3', 'f4',
            'f5', 'f6', 'f7', 'f8', 'f9', 'f10', 'f11', 'f12',
            'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l',
            'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x',
            'y', 'z'
        }
        
        for key in keys:
            if key.lower() not in allowed_keys:
                log_action("hotkey_failed", {
                    "reason": "invalid_key",
                    "key": key
                }, dry_run=dry_run)
                return False
        
        # Confirm action if not in dry run
        if not dry_run and not confirm_action("hotkey", {"keys": keys}):
            log_action("hotkey_cancelled", {"keys": keys}, dry_run=dry_run)
            return False
        
        if dry_run:
            log_action("hotkey", {"keys": keys}, dry_run=True)
            print(f"  [DRY RUN] Would press: {'+'.join(keys)}")
            return True
        
        try:
            import pyautogui
            pyautogui.hotkey(*keys)
            log_action("hotkey", {"keys": keys}, dry_run=False)
            return True
            
        except Exception as e:
            log_action("hotkey_failed", {
                "reason": "execution_error",
                "error": str(e),
                "keys": keys
            }, dry_run=dry_run)
            return False
    
    def safe_open_app(self, app: str, dry_run: Optional[bool] = None) -> bool:
        """
        Safely open an application.
        
        Args:
            app: Application name
            dry_run: Override global dry_run setting
            
        Returns:
            bool: True if successful
        """
        dry_run = dry_run if dry_run is not None else self.dry_run
        
        # Get launch command for the app
        command = get_app_launch_command(app)
        
        # Confirm action if not in dry run
        if not dry_run and not confirm_action("open_app", {"app": app, "command": command}):
            log_action("open_app_cancelled", {"app": app}, dry_run=dry_run)
            return False
        
        if dry_run:
            log_action("open_app", {"app": app, "command": command}, dry_run=True)
            print(f"  [DRY RUN] Would open app: {app} (command: {command})")
            return True
        
        try:
            # Use subprocess to launch the app
            subprocess.Popen(command, shell=True)
            log_action("open_app", {"app": app, "command": command}, dry_run=False)
            return True
            
        except Exception as e:
            log_action("open_app_failed", {
                "reason": "execution_error",
                "error": str(e),
                "app": app,
                "command": command
            }, dry_run=dry_run)
            return False
    
    def safe_wait(self, seconds: float, dry_run: Optional[bool] = None) -> bool:
        """
        Safely wait for specified time.
        
        Args:
            seconds: Time to wait in seconds
            dry_run: Override global dry_run setting
            
        Returns:
            bool: True if successful
        """
        dry_run = dry_run if dry_run is not None else self.dry_run
        
        # Validate wait time
        if seconds < 0 or seconds > 300:  # Max 5 minutes
            log_action("wait_failed", {
                "reason": "invalid_duration",
                "seconds": seconds
            }, dry_run=dry_run)
            return False
        
        log_action("wait", {"seconds": seconds}, dry_run=dry_run)
        
        if dry_run:
            print(f"  [DRY RUN] Would wait for {seconds} seconds")
            return True
        
        try:
            time.sleep(seconds)
            return True
            
        except Exception as e:
            log_action("wait_failed", {
                "reason": "execution_error",
                "error": str(e),
                "seconds": seconds
            }, dry_run=dry_run)
            return False
    
    def safe_screenshot(self, filename: Optional[str] = None, dry_run: Optional[bool] = None) -> bool:
        """
        Safely take a screenshot.
        
        Args:
            filename: Optional filename for screenshot
            dry_run: Override global dry_run setting
            
        Returns:
            bool: True if successful
        """
        dry_run = dry_run if dry_run is not None else self.dry_run
        
        # Generate filename if not provided
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"
        
        # Ensure filename is safe
        filename = safe_filename(filename)
        if not filename.endswith('.png'):
            filename += '.png'
        
        filepath = os.path.join(self.screenshots_dir, filename)
        
        # Confirm action if not in dry run
        if not dry_run and not confirm_action("screenshot", {"filename": filename}):
            log_action("screenshot_cancelled", {"filename": filename}, dry_run=dry_run)
            return False
        
        if dry_run:
            log_action("screenshot", {"filename": filename, "filepath": filepath}, dry_run=True)
            print(f"  [DRY RUN] Would take screenshot: {filepath}")
            return True
        
        try:
            import pyautogui
            screenshot = pyautogui.screenshot()
            screenshot.save(filepath)
            log_action("screenshot", {"filename": filename, "filepath": filepath}, dry_run=False)
            return True
            
        except Exception as e:
            log_action("screenshot_failed", {
                "reason": "execution_error",
                "error": str(e),
                "filename": filename
            }, dry_run=dry_run)
            return False
    
    def execute_plan(self, plan: Dict[str, Any], dry_run: Optional[bool] = None) -> Dict[str, Any]:
        """
        Execute a complete automation plan.
        
        Args:
            plan: Validated plan dictionary
            dry_run: Override global dry_run setting
            
        Returns:
            Dict containing execution results
        """
        dry_run = dry_run if dry_run is not None else self.dry_run
        
        log_action("plan_execution_started", {
            "action_count": len(plan.get('actions', [])),
            "dry_run": dry_run
        }, dry_run=dry_run)
        
        results = {
            'success': True,
            'actions_executed': 0,
            'actions_failed': 0,
            'errors': [],
            'start_time': datetime.now().isoformat(),
            'dry_run': dry_run
        }
        
        actions = plan.get('actions', [])
        
        for i, action in enumerate(actions):
            action_type = action.get('action')
            
            try:
                success = False
                
                if action_type == 'open_app':
                    success = self.safe_open_app(action.get('app'), dry_run)
                
                elif action_type == 'click':
                    success = self.safe_click(action.get('x'), action.get('y'), dry_run)
                
                elif action_type == 'type':
                    success = self.safe_type(action.get('text'), dry_run)
                
                elif action_type == 'hotkey':
                    success = self.safe_hotkey(action.get('keys'), dry_run)
                
                elif action_type == 'wait':
                    success = self.safe_wait(action.get('seconds'), dry_run)
                
                elif action_type == 'screenshot':
                    success = self.safe_screenshot(action.get('filename'), dry_run)
                
                else:
                    error_msg = f"Unknown action type: {action_type}"
                    results['errors'].append(error_msg)
                    log_action("action_failed", {
                        "action_index": i,
                        "action_type": action_type,
                        "error": error_msg
                    }, dry_run=dry_run)
                
                if success:
                    results['actions_executed'] += 1
                else:
                    results['actions_failed'] += 1
                    results['success'] = False
                
            except Exception as e:
                error_msg = f"Action {i} failed: {str(e)}"
                results['errors'].append(error_msg)
                results['actions_failed'] += 1
                results['success'] = False
                
                log_action("action_exception", {
                    "action_index": i,
                    "action": action,
                    "error": str(e)
                }, dry_run=dry_run)
        
        results['end_time'] = datetime.now().isoformat()
        
        log_action("plan_execution_completed", {
            "success": results['success'],
            "actions_executed": results['actions_executed'],
            "actions_failed": results['actions_failed'],
            "error_count": len(results['errors'])
        }, dry_run=dry_run)
        
        return results


# Global executor instance
action_executor = ActionExecutor()


def execute_plan(plan: Dict[str, Any], dry_run: bool = True) -> Dict[str, Any]:
    """
    Convenience function to execute a plan.
    
    Args:
        plan: Validated plan dictionary
        dry_run: Whether to run in dry-run mode
        
    Returns:
        Dict containing execution results
    """
    action_executor.set_dry_run(dry_run)
    return action_executor.execute_plan(plan, dry_run)

"""
Safety and logging utilities for AI Screen Bot.

This module provides safety mechanisms, logging, and confirmation prompts
to ensure safe execution of automation tasks.
"""

import logging
import os
import time
from datetime import datetime
from typing import Any, Dict, List, Optional
from utils import ensure_logs_dir, detect_os


class SafetyManager:
    """Manages safety features and logging for the automation bot."""
    
    def __init__(self):
        self.logger = self._setup_logger()
        self.action_log: List[Dict[str, Any]] = []
        self.failsafe_enabled = True
        self.max_retries = 3
        self.confirmation_required = True
        
    def _setup_logger(self) -> logging.Logger:
        """Set up the main logger for the application."""
        logger = logging.getLogger('ai_screen_bot')
        logger.setLevel(logging.INFO)
        
        # Remove existing handlers to avoid duplicates
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
        
        # Create logs directory if it doesn't exist
        logs_dir = ensure_logs_dir()
        log_file = os.path.join(logs_dir, 'actions.log')
        
        # File handler for persistent logging
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.INFO)
        
        # Console handler for immediate feedback
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
        return logger
    
    def log_action(self, action: str, details: Dict[str, Any], 
                   dry_run: bool = True) -> None:
        """
        Log an action with details.
        
        Args:
            action: The action being performed
            details: Additional details about the action
            dry_run: Whether this is a dry run
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action': action,
            'details': details,
            'dry_run': dry_run,
            'os': detect_os()
        }
        
        self.action_log.append(log_entry)
        
        status = "DRY RUN" if dry_run else "EXECUTED"
        self.logger.info(f"{status}: {action} - {details}")
    
    def setup_failsafe(self) -> None:
        """Set up pyautogui failsafe mechanism."""
        try:
            import pyautogui
            
            if self.failsafe_enabled:
                pyautogui.FAILSAFE = True
                self.logger.info("Failsafe enabled - move mouse to top-left corner to abort")
            else:
                pyautogui.FAILSAFE = False
                self.logger.warning("Failsafe disabled - use with caution!")
                
        except ImportError:
            self.logger.warning("pyautogui not available - failsafe not configured")
    
    def confirm_action(self, action: str, details: Dict[str, Any]) -> bool:
        """
        Ask for user confirmation before performing an action.
        
        Args:
            action: The action to confirm
            details: Details about the action
            
        Returns:
            bool: True if confirmed, False otherwise
        """
        if not self.confirmation_required:
            return True
            
        print(f"\n⚠️  About to perform: {action}")
        print(f"   Details: {details}")
        
        while True:
            response = input("Continue? (y/n/s to skip all confirmations): ").lower().strip()
            if response in ['y', 'yes']:
                return True
            elif response in ['n', 'no']:
                return False
            elif response in ['s', 'skip']:
                self.confirmation_required = False
                self.logger.info("User disabled confirmations for remaining actions")
                return True
            else:
                print("Please enter 'y' for yes, 'n' for no, or 's' to skip all confirmations")
    
    def validate_screen_bounds(self, x: int, y: int) -> bool:
        """
        Validate that coordinates are within screen bounds.
        
        Args:
            x: X coordinate
            y: Y coordinate
            
        Returns:
            bool: True if coordinates are valid
        """
        try:
            import pyautogui
            width, height = pyautogui.size()
            
            if not (0 <= x <= width and 0 <= y <= height):
                self.logger.error(f"Coordinates ({x}, {y}) are outside screen bounds ({width}x{height})")
                return False
                
            return True
            
        except ImportError:
            self.logger.warning("pyautogui not available - cannot validate screen bounds")
            return True
        except Exception as e:
            self.logger.error(f"Error validating screen bounds: {e}")
            return False
    
    def check_system_resources(self) -> bool:
        """
        Check if system has sufficient resources for automation.
        
        Returns:
            bool: True if system is ready for automation
        """
        try:
            # Check if we can access the screen
            import pyautogui
            pyautogui.size()
            
            # Check available memory (basic check)
            import psutil
            memory = psutil.virtual_memory()
            if memory.percent > 90:
                self.logger.warning(f"High memory usage: {memory.percent}%")
                return False
                
            return True
            
        except ImportError as e:
            self.logger.warning(f"Required library not available: {e}")
            return False
        except Exception as e:
            self.logger.error(f"System resource check failed: {e}")
            return False
    
    def get_safety_summary(self) -> Dict[str, Any]:
        """
        Get a summary of safety settings and recent actions.
        
        Returns:
            Dict containing safety summary
        """
        return {
            'failsafe_enabled': self.failsafe_enabled,
            'confirmation_required': self.confirmation_required,
            'max_retries': self.max_retries,
            'total_actions_logged': len(self.action_log),
            'recent_actions': self.action_log[-5:] if self.action_log else [],
            'os': detect_os()
        }
    
    def emergency_stop(self) -> None:
        """Emergency stop function - logs the event and provides instructions."""
        self.logger.critical("EMERGENCY STOP TRIGGERED")
        print("\n🚨 EMERGENCY STOP ACTIVATED 🚨")
        print("All automation has been halted.")
        print("If pyautogui failsafe is enabled, move your mouse to the top-left corner.")
        print("Press Ctrl+C to exit the program safely.")
        
        # Log emergency stop
        self.log_action("emergency_stop", {
            "reason": "user_triggered",
            "timestamp": datetime.now().isoformat()
        }, dry_run=False)


# Global safety manager instance
safety_manager = SafetyManager()


def log_action(action: str, details: Dict[str, Any], dry_run: bool = True) -> None:
    """
    Convenience function to log an action.
    
    Args:
        action: The action being performed
        details: Additional details about the action
        dry_run: Whether this is a dry run
    """
    safety_manager.log_action(action, details, dry_run)


def confirm_action(action: str, details: Dict[str, Any]) -> bool:
    """
    Convenience function to confirm an action.
    
    Args:
        action: The action to confirm
        details: Details about the action
        
    Returns:
        bool: True if confirmed, False otherwise
    """
    return safety_manager.confirm_action(action, details)


def setup_safety() -> None:
    """Set up all safety mechanisms."""
    safety_manager.setup_failsafe()
    
    # Check system resources
    if not safety_manager.check_system_resources():
        safety_manager.logger.warning("System resource check failed - proceed with caution")
    
    safety_manager.logger.info("Safety mechanisms initialized")
    safety_manager.log_action("safety_init", {
        "failsafe_enabled": safety_manager.failsafe_enabled,
        "confirmation_required": safety_manager.confirmation_required
    }, dry_run=True)

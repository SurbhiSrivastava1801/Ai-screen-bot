"""
Utility functions for AI Screen Bot.

This module provides helper functions for OS detection, environment loading,
and other common utilities used throughout the application.
"""

import os
import platform
import sys
from typing import Tuple, Optional
from dotenv import load_dotenv


def detect_os() -> str:
    """
    Detect the current operating system.
    
    Returns:
        str: One of "windows", "mac", or "linux"
    """
    system = platform.system().lower()
    
    if system == "windows":
        return "windows"
    elif system == "darwin":
        return "mac"
    elif system == "linux":
        return "linux"
    else:
        # Default to linux for other Unix-like systems
        return "linux"


def screen_size() -> Tuple[int, int]:
    """
    Get the current screen size.
    
    Returns:
        Tuple[int, int]: (width, height) of the primary screen
    """
    try:
        import pyautogui
        return pyautogui.size()
    except ImportError:
        # Fallback for when pyautogui is not available
        # This is a reasonable default for most modern screens
        return (1920, 1080)


def load_env() -> None:
    """
    Load environment variables from .env file if it exists.
    """
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    if os.path.exists(env_path):
        load_dotenv(env_path)
    else:
        # Try loading from current directory
        load_dotenv()


def get_env_var(key: str, default: Optional[str] = None) -> Optional[str]:
    """
    Get an environment variable with optional default.
    
    Args:
        key: Environment variable name
        default: Default value if key is not found
        
    Returns:
        Environment variable value or default
    """
    return os.getenv(key, default)


def ensure_logs_dir() -> str:
    """
    Ensure the logs directory exists and return its path.
    
    Returns:
        str: Path to the logs directory
    """
    logs_dir = os.path.join(os.path.dirname(__file__), 'logs')
    os.makedirs(logs_dir, exist_ok=True)
    return logs_dir


def get_app_launch_command(app_name: str) -> str:
    """
    Get the appropriate command to launch an application based on OS.
    
    Args:
        app_name: Name of the application to launch
        
    Returns:
        str: Command to launch the application
        
    Note:
        This is a basic implementation. Users should customize this
        function based on their specific applications and OS setup.
    """
    os_type = detect_os()
    
    # Common application mappings
    app_commands = {
        "notepad": {
            "windows": "notepad",
            "mac": "open -a TextEdit",
            "linux": "gedit"
        },
        "calculator": {
            "windows": "calc",
            "mac": "open -a Calculator",
            "linux": "gnome-calculator"
        },
        "browser": {
            "windows": "start chrome",
            "mac": "open -a Safari",
            "linux": "google-chrome"
        },
        "comet": {
            "windows": "start comet",
            "mac": "open -a Comet",
            "linux": "comet"
        }
    }
    
    if app_name.lower() in app_commands:
        return app_commands[app_name.lower()].get(os_type, app_name)
    
    # Default fallback
    if os_type == "windows":
        return f"start {app_name}"
    elif os_type == "mac":
        return f"open -a {app_name}"
    else:  # linux
        return app_name


def validate_coordinates(x: int, y: int) -> bool:
    """
    Validate that coordinates are within screen bounds.
    
    Args:
        x: X coordinate
        y: Y coordinate
        
    Returns:
        bool: True if coordinates are valid, False otherwise
    """
    try:
        width, height = screen_size()
        return 0 <= x <= width and 0 <= y <= height
    except Exception:
        # If we can't get screen size, assume coordinates are valid
        return True


def safe_filename(filename: str) -> str:
    """
    Create a safe filename by removing invalid characters.
    
    Args:
        filename: Original filename
        
    Returns:
        str: Safe filename
    """
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    return filename


def format_duration(seconds: float) -> str:
    """
    Format duration in a human-readable way.
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        str: Formatted duration string
    """
    if seconds < 1:
        return f"{int(seconds * 1000)}ms"
    elif seconds < 60:
        return f"{seconds:.1f}s"
    else:
        minutes = int(seconds // 60)
        remaining_seconds = seconds % 60
        return f"{minutes}m {remaining_seconds:.1f}s"

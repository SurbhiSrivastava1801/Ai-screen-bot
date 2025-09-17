"""
Plan validation for AI Screen Bot.

This module provides validation for automation plans using JSON schema
to ensure only safe, whitelisted actions are executed.
"""

import json
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field, validator
from safety import log_action


class ActionModel(BaseModel):
    """Pydantic model for individual actions in a plan."""
    
    action: str = Field(..., description="The action to perform")
    
    # Optional parameters for different action types
    app: Optional[str] = Field(None, description="Application name for open_app action")
    x: Optional[int] = Field(None, description="X coordinate for click action")
    y: Optional[int] = Field(None, description="Y coordinate for click action")
    text: Optional[str] = Field(None, description="Text to type for type action")
    keys: Optional[Union[str, List[str]]] = Field(None, description="Keys for hotkey action")
    seconds: Optional[float] = Field(None, description="Wait time in seconds")
    filename: Optional[str] = Field(None, description="Filename for screenshot action")
    
    @validator('action')
    def validate_action(cls, v):
        """Validate that the action is in the whitelist."""
        allowed_actions = {
            'open_app', 'click', 'type', 'hotkey', 'wait', 'screenshot'
        }
        if v not in allowed_actions:
            raise ValueError(f"Action '{v}' is not allowed. Allowed actions: {allowed_actions}")
        return v
    
    @validator('x', 'y')
    def validate_coordinates(cls, v, values):
        """Validate coordinates are reasonable."""
        if v is not None:
            if v < 0 or v > 10000:  # Reasonable screen size limit
                raise ValueError(f"Coordinate {v} is out of reasonable range (0-10000)")
        return v
    
    @validator('seconds')
    def validate_wait_time(cls, v):
        """Validate wait time is reasonable."""
        if v is not None:
            if v < 0 or v > 300:  # Max 5 minutes wait
                raise ValueError(f"Wait time {v} is out of reasonable range (0-300 seconds)")
        return v
    
    @validator('text')
    def validate_text_length(cls, v):
        """Validate text length is reasonable."""
        if v is not None and len(v) > 10000:  # Max 10k characters
            raise ValueError(f"Text length {len(v)} exceeds maximum (10000 characters)")
        return v


class PlanModel(BaseModel):
    """Pydantic model for the complete automation plan."""
    
    actions: List[ActionModel] = Field(..., description="List of actions to perform")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Optional metadata")
    
    @validator('actions')
    def validate_actions_not_empty(cls, v):
        """Validate that there is at least one action."""
        if not v:
            raise ValueError("Plan must contain at least one action")
        return v
    
    @validator('actions')
    def validate_action_parameters(cls, v):
        """Validate that each action has the required parameters."""
        for i, action in enumerate(v):
            action_dict = action.dict()
            action_type = action_dict['action']
            
            # Check required parameters for each action type
            if action_type == 'open_app' and not action_dict.get('app'):
                raise ValueError(f"Action {i}: 'open_app' requires 'app' parameter")
            
            elif action_type == 'click':
                if action_dict.get('x') is None or action_dict.get('y') is None:
                    raise ValueError(f"Action {i}: 'click' requires 'x' and 'y' parameters")
            
            elif action_type == 'type' and not action_dict.get('text'):
                raise ValueError(f"Action {i}: 'type' requires 'text' parameter")
            
            elif action_type == 'hotkey' and not action_dict.get('keys'):
                raise ValueError(f"Action {i}: 'hotkey' requires 'keys' parameter")
            
            elif action_type == 'wait' and action_dict.get('seconds') is None:
                raise ValueError(f"Action {i}: 'wait' requires 'seconds' parameter")
            
            elif action_type == 'screenshot':
                # Screenshot filename is optional, will use timestamp if not provided
                pass
        
        return v


class PlanValidator:
    """Validates automation plans against schema and safety rules."""
    
    def __init__(self):
        self.allowed_apps = {
            'notepad', 'calculator', 'browser', 'textedit', 'gedit',
            'chrome', 'firefox', 'safari', 'edge', 'comet'
        }
        self.max_actions = 50  # Prevent extremely long plans
        self.max_plan_duration = 1800  # 30 minutes max
    
    def validate_plan(self, plan_data: Union[Dict[str, Any], str]) -> Dict[str, Any]:
        """
        Validate a plan against schema and safety rules.
        
        Args:
            plan_data: Plan data as dict or JSON string
            
        Returns:
            Dict containing validation result and any errors
            
        Raises:
            ValueError: If plan validation fails
        """
        try:
            # Parse JSON string if needed
            if isinstance(plan_data, str):
                plan_data = json.loads(plan_data)
            
            # Validate with Pydantic
            plan = PlanModel(**plan_data)
            
            # Additional safety validations
            self._validate_safety_rules(plan)
            
            # Calculate estimated duration
            estimated_duration = self._calculate_duration(plan)
            
            validation_result = {
                'valid': True,
                'plan': plan.dict(),
                'estimated_duration': estimated_duration,
                'action_count': len(plan.actions),
                'errors': []
            }
            
            log_action("plan_validated", {
                "action_count": len(plan.actions),
                "estimated_duration": estimated_duration,
                "valid": True
            }, dry_run=True)
            
            return validation_result
            
        except Exception as e:
            error_msg = f"Plan validation failed: {str(e)}"
            log_action("plan_validation_failed", {
                "error": str(e),
                "valid": False
            }, dry_run=True)
            
            return {
                'valid': False,
                'plan': None,
                'estimated_duration': 0,
                'action_count': 0,
                'errors': [error_msg]
            }
    
    def _validate_safety_rules(self, plan: PlanModel) -> None:
        """Validate additional safety rules beyond schema validation."""
        
        # Check action count
        if len(plan.actions) > self.max_actions:
            raise ValueError(f"Plan has {len(plan.actions)} actions, maximum allowed is {self.max_actions}")
        
        # Check for dangerous patterns
        for i, action in enumerate(plan.actions):
            action_dict = action.dict()
            
            # Validate app names for open_app actions
            if action_dict['action'] == 'open_app':
                app_name = action_dict.get('app', '').lower()
                if app_name not in self.allowed_apps:
                    raise ValueError(f"Action {i}: App '{app_name}' is not in allowed apps list")
            
            # Check for rapid-fire actions (potential infinite loops)
            if i > 0:
                prev_action = plan.actions[i-1].dict()
                if (action_dict['action'] == 'click' and 
                    prev_action['action'] == 'click' and
                    action_dict.get('x') == prev_action.get('x') and
                    action_dict.get('y') == prev_action.get('y')):
                    raise ValueError(f"Action {i}: Repeated click at same coordinates may indicate infinite loop")
    
    def _calculate_duration(self, plan: PlanModel) -> float:
        """Calculate estimated total duration of the plan."""
        total_duration = 0.0
        
        for action in plan.actions:
            action_dict = action.dict()
            
            # Base time for each action
            text = action_dict.get('text') or ''
            seconds = action_dict.get('seconds') or 0
            
            base_time = {
                'open_app': 2.0,
                'click': 0.5,
                'type': 0.1 * len(text),
                'hotkey': 0.3,
                'wait': seconds,
                'screenshot': 1.0
            }
            
            total_duration += base_time.get(action_dict['action'], 0.5)
        
        return total_duration
    
    def get_schema_example(self) -> Dict[str, Any]:
        """Get an example of a valid plan schema."""
        return {
            "actions": [
                {
                    "action": "open_app",
                    "app": "notepad"
                },
                {
                    "action": "wait",
                    "seconds": 1.0
                },
                {
                    "action": "type",
                    "text": "Hello, World!"
                },
                {
                    "action": "hotkey",
                    "keys": ["ctrl", "s"]
                },
                {
                    "action": "wait",
                    "seconds": 0.5
                },
                {
                    "action": "screenshot",
                    "filename": "notepad_screenshot.png"
                }
            ],
            "metadata": {
                "description": "Open notepad, type text, save, and take screenshot",
                "created_by": "ai_screen_bot"
            }
        }


# Global validator instance
plan_validator = PlanValidator()


def validate_plan(plan_data: Union[Dict[str, Any], str]) -> Dict[str, Any]:
    """
    Convenience function to validate a plan.
    
    Args:
        plan_data: Plan data as dict or JSON string
        
    Returns:
        Dict containing validation result
    """
    return plan_validator.validate_plan(plan_data)


def get_schema_example() -> Dict[str, Any]:
    """
    Get an example of a valid plan schema.
    
    Returns:
        Dict containing example plan
    """
    return plan_validator.get_schema_example()

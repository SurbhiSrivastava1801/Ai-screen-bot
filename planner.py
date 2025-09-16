"""
LLM-based planning module for AI Screen Bot.

This module converts natural language instructions into structured
automation plans using OpenAI's API. It does NOT include API keys
and requires users to set OPENAI_API_KEY in their .env file.
"""

import json
import os
from typing import Dict, Any, Optional
from safety import log_action
from utils import load_env, get_env_var


class LLMPlanner:
    """Converts natural language instructions to automation plans using LLM."""
    
    def __init__(self):
        load_env()
        self.api_key = get_env_var('OPENAI_API_KEY')
        self.model = get_env_var('OPENAI_MODEL', 'gpt-3.5-turbo')
        self.max_tokens = int(get_env_var('OPENAI_MAX_TOKENS', '1000'))
        
        if not self.api_key or self.api_key == 'REPLACE_ME':
            raise ValueError(
                "OpenAI API key not found. Please set OPENAI_API_KEY in your .env file. "
                "Get your API key from: https://platform.openai.com/api-keys"
            )
    
    def plan_from_instruction(self, instruction: str) -> Dict[str, Any]:
        """
        Convert natural language instruction to automation plan.
        
        Args:
            instruction: Natural language instruction
            
        Returns:
            Dict containing the automation plan
            
        Raises:
            ValueError: If instruction cannot be converted to a valid plan
        """
        log_action("llm_planning_started", {
            "instruction": instruction,
            "model": self.model
        }, dry_run=True)
        
        try:
            # Create the prompt for the LLM
            prompt = self._create_planning_prompt(instruction)
            
            # Call OpenAI API
            response = self._call_openai_api(prompt)
            
            # Parse the response
            plan = self._parse_llm_response(response)
            
            # Validate the plan
            self._validate_generated_plan(plan, instruction)
            
            log_action("llm_planning_completed", {
                "instruction": instruction,
                "action_count": len(plan.get('actions', [])),
                "success": True
            }, dry_run=True)
            
            return plan
            
        except Exception as e:
            log_action("llm_planning_failed", {
                "instruction": instruction,
                "error": str(e)
            }, dry_run=True)
            raise ValueError(f"Failed to create plan from instruction: {str(e)}")
    
    def _create_planning_prompt(self, instruction: str) -> str:
        """Create a prompt for the LLM to generate an automation plan."""
        
        return f"""You are an AI assistant that converts natural language instructions into safe desktop automation plans.

IMPORTANT SAFETY RULES:
- Only use these whitelisted actions: open_app, click, type, hotkey, wait, screenshot
- For open_app: use simple app names like "notepad", "calculator", "browser"
- For click: provide x,y coordinates (assume reasonable screen positions)
- For type: provide the exact text to type
- For hotkey: use standard key names like ["ctrl", "s"] for Ctrl+S
- For wait: provide seconds as decimal (e.g., 1.5)
- For screenshot: provide optional filename
- Keep plans simple and safe
- Add appropriate wait times between actions
- Maximum 10 actions per plan

USER INSTRUCTION: "{instruction}"

Convert this instruction into a JSON plan with this exact structure:
{{
  "actions": [
    {{"action": "action_type", "param1": "value1", "param2": "value2"}},
    ...
  ],
  "metadata": {{
    "description": "Brief description of what this plan does",
    "created_by": "ai_screen_bot"
  }}
}}

Respond with ONLY the JSON, no other text."""

    def _call_openai_api(self, prompt: str) -> str:
        """Call OpenAI API with the given prompt."""
        try:
            from openai import OpenAI
            
            client = OpenAI(api_key=self.api_key)
            
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant that creates safe desktop automation plans. Always respond with valid JSON only."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=self.max_tokens,
                temperature=0.1  # Low temperature for consistent output
            )
            
            return response.choices[0].message.content.strip()
            
        except ImportError:
            raise ValueError("OpenAI library not installed. Run: pip install openai")
        except Exception as e:
            raise ValueError(f"OpenAI API call failed: {str(e)}")
    
    def _parse_llm_response(self, response: str) -> Dict[str, Any]:
        """Parse the LLM response into a plan dictionary."""
        try:
            # Clean the response (remove any markdown formatting)
            response = response.strip()
            if response.startswith('```json'):
                response = response[7:]
            if response.endswith('```'):
                response = response[:-3]
            response = response.strip()
            
            # Parse JSON
            plan = json.loads(response)
            
            # Ensure required structure
            if 'actions' not in plan:
                raise ValueError("Plan must contain 'actions' field")
            
            if not isinstance(plan['actions'], list):
                raise ValueError("Actions must be a list")
            
            return plan
            
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON response from LLM: {str(e)}")
        except Exception as e:
            raise ValueError(f"Failed to parse LLM response: {str(e)}")
    
    def _validate_generated_plan(self, plan: Dict[str, Any], original_instruction: str) -> None:
        """Validate that the generated plan is safe and reasonable."""
        
        # Check action count
        if len(plan['actions']) > 10:
            raise ValueError("Generated plan has too many actions (max 10)")
        
        if len(plan['actions']) == 0:
            raise ValueError("Generated plan has no actions")
        
        # Check for allowed actions only
        allowed_actions = {'open_app', 'click', 'type', 'hotkey', 'wait', 'screenshot'}
        
        for i, action in enumerate(plan['actions']):
            if not isinstance(action, dict):
                raise ValueError(f"Action {i} must be a dictionary")
            
            if 'action' not in action:
                raise ValueError(f"Action {i} missing 'action' field")
            
            if action['action'] not in allowed_actions:
                raise ValueError(f"Action {i} uses disallowed action: {action['action']}")
        
        # Check for reasonable wait times
        total_wait_time = 0
        for action in plan['actions']:
            if action['action'] == 'wait':
                wait_time = action.get('seconds', 0)
                if wait_time > 30:  # Max 30 seconds per wait
                    raise ValueError(f"Wait time too long: {wait_time} seconds")
                total_wait_time += wait_time
        
        if total_wait_time > 120:  # Max 2 minutes total wait
            raise ValueError(f"Total wait time too long: {total_wait_time} seconds")
    
    def get_supported_instructions(self) -> Dict[str, str]:
        """Get examples of supported instruction types."""
        return {
            "open_app": "Open notepad and type 'Hello World'",
            "click_and_type": "Click at position 500,300 and type 'test'",
            "hotkey_combination": "Press Ctrl+S to save",
            "screenshot": "Take a screenshot and save it as 'my_screen.png'",
            "complex_workflow": "Open calculator, wait 2 seconds, click at 400,500, then take screenshot",
            "text_editing": "Open notepad, type 'My document', press Ctrl+S, wait 1 second, then close with Alt+F4"
        }


def plan_from_instruction(instruction: str) -> Dict[str, Any]:
    """
    Convenience function to create a plan from natural language instruction.
    
    Args:
        instruction: Natural language instruction
        
    Returns:
        Dict containing the automation plan
        
    Raises:
        ValueError: If instruction cannot be converted to a valid plan
    """
    planner = LLMPlanner()
    return planner.plan_from_instruction(instruction)


def check_api_key() -> bool:
    """
    Check if OpenAI API key is properly configured.
    
    Returns:
        bool: True if API key is configured, False otherwise
    """
    try:
        load_env()
        api_key = get_env_var('OPENAI_API_KEY')
        return api_key and api_key != 'REPLACE_ME'
    except Exception:
        return False


def get_planning_help() -> str:
    """Get help text for using the planning feature."""
    return """
LLM Planning Help
=================

The planner converts natural language instructions into automation plans using OpenAI's API.

Setup:
1. Get an API key from: https://platform.openai.com/api-keys
2. Copy env.example to .env
3. Set OPENAI_API_KEY=your_key_here in .env

Example instructions:
- "Open notepad and type Hello World"
- "Click at position 500,300 and type test"
- "Press Ctrl+S to save"
- "Take a screenshot and save as my_screen.png"

Privacy Note:
- Instructions are sent to OpenAI's API
- Screenshots are NOT sent unless you explicitly consent
- API usage is subject to OpenAI's terms of service
- Consider using a VM or test account for safety

Safety Features:
- Only whitelisted actions are allowed
- Plans are validated before execution
- Default dry-run mode prevents accidental execution
- All actions are logged for audit trail
"""

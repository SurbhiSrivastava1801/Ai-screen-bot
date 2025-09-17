"""
AI Task Planner for AI Screen Bot.

This module uses AI to break down user instructions into actionable steps
and creates plans that are compatible with the existing validation system.
"""

import openai
import json
from typing import List, Dict, Any, Optional
from utils import get_env_var, load_env
from safety import log_action, safety_manager
from validator import validate_plan, PlanValidator
import os
from datetime import datetime


class AITaskPlanner:
    """Plans tasks by breaking them down into actionable steps using AI."""
    
    def __init__(self):
        load_env()
        api_key = get_env_var('OPENAI_API_KEY')
        if not api_key or api_key == 'REPLACE_ME':
            raise ValueError("Please set your OPENAI_API_KEY in the .env file")
        
        # Store API configuration for later use
        self.api_key = api_key
        self.api_base = get_env_var('OPENAI_API_BASE')
        
        if self.api_base:
            log_action("openrouter_configured", {"api_base": self.api_base}, dry_run=True)
        
        self.model = get_env_var('OPENAI_MODEL', 'anthropic/claude-3.5-sonnet')
        self.max_tokens = int(get_env_var('OPENAI_MAX_TOKENS', '2000'))
        self.validator = PlanValidator()
        
        log_action("ai_planner_init", {
            "model": self.model,
            "max_tokens": self.max_tokens
        }, dry_run=True)
    
    def create_plan(self, user_instruction: str, screen_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a task plan based on user instruction and current screen state.
        
        Args:
            user_instruction: What the user wants to accomplish
            screen_analysis: Current screen analysis from ScreenAnalyzer
            
        Returns:
            Dictionary with validated plan and metadata
        """
        try:
            log_action("plan_creation_start", {
                "instruction": user_instruction,
                "screen_elements": len(screen_analysis.get('elements', []))
            }, dry_run=True)
            
            # Prepare context for the AI
            context = self._prepare_context(user_instruction, screen_analysis)
            
            # Get plan from AI
            plan_json = self._get_ai_plan(context)
            
            # Parse the AI response
            plan_data = self._parse_ai_response(plan_json)
            
            # Validate the plan using existing validator
            validation_result = validate_plan(plan_data)
            
            if not validation_result['valid']:
                log_action("plan_validation_failed", {
                    "errors": validation_result['errors']
                }, dry_run=True)
                
                # Try to create a simpler fallback plan
                fallback_plan = self._create_fallback_plan(user_instruction)
                validation_result = validate_plan(fallback_plan)
            
            # Add metadata
            result = {
                'instruction': user_instruction,
                'plan': validation_result['plan'],
                'validation': validation_result,
                'timestamp': datetime.now().isoformat(),
                'ai_generated': True
            }
            
            log_action("plan_creation_success", {
                "action_count": validation_result.get('action_count', 0),
                "estimated_duration": validation_result.get('estimated_duration', 0),
                "valid": validation_result['valid']
            }, dry_run=True)
            
            return result
            
        except Exception as e:
            log_action("plan_creation_error", {"error": str(e)}, dry_run=True)
            
            # Return a basic fallback plan
            fallback_plan = self._create_fallback_plan(user_instruction)
            validation_result = validate_plan(fallback_plan)
            
            return {
                'instruction': user_instruction,
                'plan': validation_result['plan'],
                'validation': validation_result,
                'timestamp': datetime.now().isoformat(),
                'ai_generated': False,
                'error': str(e)
            }
    
    def _prepare_context(self, instruction: str, screen_analysis: Dict[str, Any]) -> str:
        """Prepare context string for AI planning."""
        
        # Get screen text content (limit length for API)
        text_content = screen_analysis.get('text_content', 'No text detected')
        if len(text_content) > 1000:
            text_content = text_content[:1000] + "..."
        
        # Get available elements
        elements = screen_analysis.get('elements', [])
        elements_info = []
        
        for i, element in enumerate(elements[:15]):  # Limit to first 15 elements
            if element.get('type') == 'text':
                elements_info.append(f"- Text: '{element.get('text', '')}' at ({element.get('center_x', 0)}, {element.get('center_y', 0)})")
            elif element.get('type') == 'button':
                elements_info.append(f"- Button at ({element.get('center_x', 0)}, {element.get('center_y', 0)}) size {element.get('width', 0)}x{element.get('height', 0)}")
        
        elements_text = "\n".join(elements_info) if elements_info else "No clickable elements detected"
        
        context = f"""
User Instruction: {instruction}

Current Screen Analysis:
- Screen Size: {screen_analysis.get('screen_size', 'Unknown')}
- OS: {screen_analysis.get('os', 'Unknown')}
- Text Content: {text_content}
- Available Elements: {len(elements)} elements found

Available Elements:
{elements_text}

Please create a detailed task plan that breaks down the user instruction into specific, actionable steps.
You must use ONLY these allowed action types:
- open_app: Open an application (requires 'app' parameter)
- click: Click at coordinates (requires 'x' and 'y' parameters)
- type: Type text (requires 'text' parameter)
- hotkey: Press key combination (requires 'keys' parameter as array)
- wait: Wait for time (requires 'seconds' parameter)
- screenshot: Take screenshot (optional 'filename' parameter)

IMPORTANT RULES:
1. Use only the allowed action types listed above
2. Each action must have all required parameters
3. Coordinates must be within screen bounds
4. App names must be from: notepad, calculator, browser, textedit, gedit, chrome, firefox, safari, edge
5. Keep plans reasonable (max 20 actions)
6. Include appropriate wait times between actions

Return the plan as JSON in this exact format:
{{
  "actions": [
    {{
      "action": "open_app",
      "app": "notepad"
    }},
    {{
      "action": "wait",
      "seconds": 2.0
    }},
    {{
      "action": "type",
      "text": "Hello World"
    }},
    {{
      "action": "hotkey",
      "keys": ["ctrl", "s"]
    }},
    {{
      "action": "screenshot",
      "filename": "result.png"
    }}
  ],
  "metadata": {{
    "description": "Brief description of what this plan does",
    "created_by": "ai_screen_bot"
  }}
}}
"""
        return context
    
    def _get_ai_plan(self, context: str) -> str:
        """Get task plan from OpenAI API."""
        try:
            log_action("ai_api_call_start", {"context_length": len(context)}, dry_run=True)
            
            # Use the new OpenAI client API
            from openai import OpenAI
            
            client = OpenAI(
                api_key=self.api_key,
                base_url=self.api_base
            )
            
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": """You are an expert at breaking down computer tasks into specific, actionable steps for screen automation. 
                        You understand user interfaces and can create precise plans for interacting with them safely.
                        Always follow the exact JSON format requested and use only the allowed action types."""
                    },
                    {
                        "role": "user",
                        "content": context
                    }
                ],
                max_tokens=self.max_tokens,
                temperature=0.3
            )
            
            result = response.choices[0].message.content.strip()
            
            log_action("ai_api_call_success", {
                "response_length": len(result),
                "tokens_used": response.usage.total_tokens if response.usage else 'unknown'
            }, dry_run=True)
            
            return result
            
        except Exception as e:
            log_action("ai_api_call_error", {"error": str(e)}, dry_run=True)
            raise
    
    def _parse_ai_response(self, response: str) -> Dict[str, Any]:
        """Parse AI response and extract JSON plan."""
        try:
            # Try to find JSON in the response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx == -1 or end_idx == 0:
                raise ValueError("No JSON found in AI response")
            
            json_str = response[start_idx:end_idx]
            plan_data = json.loads(json_str)
            
            log_action("ai_response_parsed", {
                "has_actions": 'actions' in plan_data,
                "action_count": len(plan_data.get('actions', []))
            }, dry_run=True)
            
            return plan_data
            
        except Exception as e:
            log_action("ai_response_parse_error", {"error": str(e)}, dry_run=True)
            raise
    
    def _create_fallback_plan(self, instruction: str) -> Dict[str, Any]:
        """Create a simple fallback plan when AI planning fails."""
        log_action("fallback_plan_created", {"instruction": instruction}, dry_run=True)
        
        # Simple fallback based on common instructions
        instruction_lower = instruction.lower()
        
        if 'notepad' in instruction_lower or 'text' in instruction_lower:
            return {
                "actions": [
                    {"action": "open_app", "app": "notepad"},
                    {"action": "wait", "seconds": 2.0},
                    {"action": "type", "text": "Hello from AI Screen Bot!"},
                    {"action": "screenshot", "filename": "notepad_result.png"}
                ],
                "metadata": {
                    "description": "Fallback plan: Open notepad and type text",
                    "created_by": "ai_screen_bot_fallback"
                }
            }
        
        elif 'calculator' in instruction_lower or 'calc' in instruction_lower:
            return {
                "actions": [
                    {"action": "open_app", "app": "calculator"},
                    {"action": "wait", "seconds": 2.0},
                    {"action": "screenshot", "filename": "calculator_result.png"}
                ],
                "metadata": {
                    "description": "Fallback plan: Open calculator",
                    "created_by": "ai_screen_bot_fallback"
                }
            }
        
        else:
            # Generic fallback
            return {
                "actions": [
                    {"action": "screenshot", "filename": "screen_capture.png"},
                    {"action": "wait", "seconds": 1.0}
                ],
                "metadata": {
                    "description": "Fallback plan: Take screenshot",
                    "created_by": "ai_screen_bot_fallback"
                }
            }
    
    def refine_plan(self, plan_data: Dict[str, Any], feedback: str) -> Dict[str, Any]:
        """
        Refine an existing plan based on feedback.
        
        Args:
            plan_data: Current plan data
            feedback: Feedback about what went wrong or needs adjustment
            
        Returns:
            Refined plan with validation
        """
        try:
            log_action("plan_refinement_start", {"feedback": feedback}, dry_run=True)
            
            context = f"""
Original Plan:
{json.dumps(plan_data, indent=2)}

Feedback: {feedback}

Please refine the plan based on the feedback. Return the updated plan in the same JSON format.
Follow all the same rules as before.
"""
            
            refined_json = self._get_ai_plan(context)
            refined_data = self._parse_ai_response(refined_json)
            
            # Validate the refined plan
            validation_result = validate_plan(refined_data)
            
            result = {
                'original_plan': plan_data,
                'refined_plan': validation_result['plan'],
                'validation': validation_result,
                'feedback': feedback,
                'timestamp': datetime.now().isoformat()
            }
            
            log_action("plan_refinement_success", {
                "valid": validation_result['valid'],
                "action_count": validation_result.get('action_count', 0)
            }, dry_run=True)
            
            return result
            
        except Exception as e:
            log_action("plan_refinement_error", {"error": str(e)}, dry_run=True)
            return {
                'original_plan': plan_data,
                'refined_plan': plan_data,  # Return original on error
                'validation': {'valid': False, 'errors': [str(e)]},
                'feedback': feedback,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def get_plan_example(self) -> Dict[str, Any]:
        """Get an example of a valid plan for reference."""
        return self.validator.get_schema_example()


# Global AI planner instance
ai_planner = AITaskPlanner()

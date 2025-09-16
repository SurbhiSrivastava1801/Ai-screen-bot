"""
Tests for the executor module.

These tests run in dry-run mode to ensure safe testing.
"""

import pytest
import json
import tempfile
import os
from unittest.mock import patch, MagicMock

from executor import ActionExecutor, execute_plan
from validator import validate_plan


class TestActionExecutor:
    """Test cases for ActionExecutor class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.executor = ActionExecutor()
        self.executor.set_dry_run(True)  # Always use dry run for tests
    
    def test_safe_click_valid_coordinates(self):
        """Test clicking with valid coordinates."""
        result = self.executor.safe_click(100, 200)
        assert result is True
    
    def test_safe_click_invalid_coordinates(self):
        """Test clicking with invalid coordinates."""
        result = self.executor.safe_click(-1, 200)
        assert result is False
        
        result = self.executor.safe_click(100, -1)
        assert result is False
    
    def test_safe_type_valid_text(self):
        """Test typing valid text."""
        result = self.executor.safe_type("Hello, World!")
        assert result is True
    
    def test_safe_type_empty_text(self):
        """Test typing empty text."""
        result = self.executor.safe_type("")
        assert result is True
    
    def test_safe_type_too_long_text(self):
        """Test typing text that's too long."""
        long_text = "x" * 10001  # Over the 10k limit
        result = self.executor.safe_type(long_text)
        assert result is False
    
    def test_safe_hotkey_single_key(self):
        """Test pressing a single key."""
        result = self.executor.safe_hotkey("ctrl")
        assert result is True
    
    def test_safe_hotkey_key_combination(self):
        """Test pressing key combination."""
        result = self.executor.safe_hotkey(["ctrl", "s"])
        assert result is True
    
    def test_safe_hotkey_invalid_key(self):
        """Test pressing invalid key."""
        result = self.executor.safe_hotkey("invalid_key")
        assert result is False
    
    def test_safe_wait_valid_time(self):
        """Test waiting for valid time."""
        result = self.executor.safe_wait(1.5)
        assert result is True
    
    def test_safe_wait_invalid_time(self):
        """Test waiting for invalid time."""
        result = self.executor.safe_wait(-1)
        assert result is False
        
        result = self.executor.safe_wait(301)  # Over 5 minute limit
        assert result is False
    
    def test_safe_open_app(self):
        """Test opening an application."""
        result = self.executor.safe_open_app("notepad")
        assert result is True
    
    def test_safe_screenshot_with_filename(self):
        """Test taking screenshot with filename."""
        result = self.executor.safe_screenshot("test.png")
        assert result is True
    
    def test_safe_screenshot_without_filename(self):
        """Test taking screenshot without filename."""
        result = self.executor.safe_screenshot()
        assert result is True


class TestPlanExecution:
    """Test cases for plan execution."""
    
    def test_execute_simple_plan(self):
        """Test executing a simple plan."""
        plan = {
            "actions": [
                {"action": "type", "text": "Hello"},
                {"action": "wait", "seconds": 0.5},
                {"action": "hotkey", "keys": ["enter"]}
            ]
        }
        
        # Validate plan first
        validation = validate_plan(plan)
        assert validation['valid'] is True
        
        # Execute plan
        results = execute_plan(plan, dry_run=True)
        assert results['success'] is True
        assert results['actions_executed'] == 3
        assert results['actions_failed'] == 0
        assert results['dry_run'] is True
    
    def test_execute_plan_with_invalid_action(self):
        """Test executing a plan with invalid action."""
        plan = {
            "actions": [
                {"action": "type", "text": "Hello"},
                {"action": "invalid_action", "param": "value"},
                {"action": "wait", "seconds": 1.0}
            ]
        }
        
        # This should fail validation
        validation = validate_plan(plan)
        assert validation['valid'] is False
    
    def test_execute_plan_with_missing_parameters(self):
        """Test executing a plan with missing required parameters."""
        plan = {
            "actions": [
                {"action": "click"},  # Missing x, y coordinates
                {"action": "type"},   # Missing text
                {"action": "wait"}    # Missing seconds
            ]
        }
        
        # This should fail validation
        validation = validate_plan(plan)
        assert validation['valid'] is False
    
    def test_execute_complex_plan(self):
        """Test executing a more complex plan."""
        plan = {
            "actions": [
                {"action": "open_app", "app": "notepad"},
                {"action": "wait", "seconds": 1.0},
                {"action": "type", "text": "Test document"},
                {"action": "hotkey", "keys": ["ctrl", "s"]},
                {"action": "wait", "seconds": 0.5},
                {"action": "screenshot", "filename": "test.png"}
            ],
            "metadata": {
                "description": "Complex test plan"
            }
        }
        
        # Validate plan
        validation = validate_plan(plan)
        assert validation['valid'] is True
        
        # Execute plan
        results = execute_plan(plan, dry_run=True)
        assert results['success'] is True
        assert results['actions_executed'] == 6
        assert results['actions_failed'] == 0


class TestPlanValidation:
    """Test cases for plan validation."""
    
    def test_validate_valid_plan(self):
        """Test validating a valid plan."""
        plan = {
            "actions": [
                {"action": "type", "text": "Hello"},
                {"action": "wait", "seconds": 1.0}
            ]
        }
        
        result = validate_plan(plan)
        assert result['valid'] is True
        assert result['action_count'] == 2
        assert len(result['errors']) == 0
    
    def test_validate_empty_plan(self):
        """Test validating an empty plan."""
        plan = {"actions": []}
        
        result = validate_plan(plan)
        assert result['valid'] is False
        assert len(result['errors']) > 0
    
    def test_validate_plan_with_invalid_action(self):
        """Test validating a plan with invalid action."""
        plan = {
            "actions": [
                {"action": "type", "text": "Hello"},
                {"action": "dangerous_action", "param": "value"}
            ]
        }
        
        result = validate_plan(plan)
        assert result['valid'] is False
        assert len(result['errors']) > 0
    
    def test_validate_plan_from_json_string(self):
        """Test validating a plan from JSON string."""
        plan_json = json.dumps({
            "actions": [
                {"action": "type", "text": "Hello"},
                {"action": "wait", "seconds": 1.0}
            ]
        })
        
        result = validate_plan(plan_json)
        assert result['valid'] is True
        assert result['action_count'] == 2


if __name__ == "__main__":
    # Run tests if executed directly
    pytest.main([__file__, "-v"])

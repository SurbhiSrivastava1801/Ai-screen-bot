"""
Screen Analyzer for AI Screen Bot.

This module handles screen capture, OCR, and visual analysis to understand
what's currently displayed on the user's screen. Integrates with the existing
safety and validation systems.
"""

import cv2
import numpy as np
import pyautogui
import pytesseract
from PIL import Image
from typing import Dict, List, Tuple, Optional, Any
import json
import base64
from io import BytesIO
import os
from datetime import datetime
from utils import ensure_logs_dir, safe_filename, detect_os
from safety import log_action, safety_manager


class ScreenAnalyzer:
    """Analyzes screen content using computer vision and OCR."""
    
    def __init__(self):
        self.logs_dir = ensure_logs_dir()
        self.os_type = detect_os()
        
        # Configure tesseract path based on OS
        self._setup_tesseract()
        
        # Log initialization
        log_action("screen_analyzer_init", {
            "os": self.os_type,
            "logs_dir": self.logs_dir
        }, dry_run=True)
    
    def _setup_tesseract(self):
        """Set up tesseract OCR based on operating system."""
        try:
            if self.os_type == "windows":
                # Common Windows tesseract paths
                possible_paths = [
                    r'C:\Program Files\Tesseract-OCR\tesseract.exe',
                    r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
                    r'C:\Users\{}\AppData\Local\Tesseract-OCR\tesseract.exe'.format(os.getenv('USERNAME', '')),
                ]
                
                for path in possible_paths:
                    if os.path.exists(path):
                        pytesseract.pytesseract.tesseract_cmd = path
                        log_action("tesseract_configured", {"path": path}, dry_run=True)
                        return
                
                log_action("tesseract_path_warning", {
                    "message": "Tesseract not found in common Windows locations. OCR may not work."
                }, dry_run=True)
            
            elif self.os_type == "mac":
                # On macOS, tesseract is usually in PATH after brew install
                log_action("tesseract_configured", {"os": "mac", "note": "Using system PATH"}, dry_run=True)
            
            else:  # Linux
                # On Linux, tesseract is usually in PATH
                log_action("tesseract_configured", {"os": "linux", "note": "Using system PATH"}, dry_run=True)
                
        except Exception as e:
            log_action("tesseract_setup_error", {"error": str(e)}, dry_run=True)
    
    def capture_screen(self, region: Optional[Tuple[int, int, int, int]] = None) -> Image.Image:
        """
        Capture the current screen or a specific region.
        
        Args:
            region: Optional (x, y, width, height) tuple for partial screen capture
            
        Returns:
            PIL Image of the captured screen
        """
        try:
            log_action("screen_capture_start", {
                "region": region,
                "full_screen": region is None
            }, dry_run=True)
            
            if region:
                screenshot = pyautogui.screenshot(region=region)
            else:
                screenshot = pyautogui.screenshot()
            
            # Save screenshot for debugging and analysis
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = safe_filename(f"screenshot_{timestamp}.png")
            screenshot_path = os.path.join(self.logs_dir, filename)
            screenshot.save(screenshot_path)
            
            log_action("screen_capture_success", {
                "filename": filename,
                "size": screenshot.size,
                "region": region
            }, dry_run=True)
            
            return screenshot
            
        except Exception as e:
            log_action("screen_capture_error", {"error": str(e)}, dry_run=True)
            raise
    
    def extract_text(self, image: Image.Image) -> str:
        """
        Extract text from an image using OCR.
        
        Args:
            image: PIL Image to extract text from
            
        Returns:
            Extracted text string
        """
        try:
            log_action("ocr_start", {"image_size": image.size}, dry_run=True)
            
            # Convert PIL image to format tesseract expects
            text = pytesseract.image_to_string(image)
            cleaned_text = text.strip()
            
            log_action("ocr_success", {
                "text_length": len(cleaned_text),
                "characters_extracted": len(cleaned_text)
            }, dry_run=True)
            
            return cleaned_text
            
        except Exception as e:
            log_action("ocr_error", {"error": str(e)}, dry_run=True)
            return ""
    
    def find_clickable_elements(self, image: Image.Image) -> List[Dict[str, Any]]:
        """
        Find potential clickable elements on the screen using computer vision.
        
        Args:
            image: PIL Image to analyze
            
        Returns:
            List of dictionaries containing element information
        """
        try:
            log_action("element_detection_start", {"image_size": image.size}, dry_run=True)
            
            # Convert PIL to OpenCV format
            cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # Find buttons (rectangular elements with text)
            buttons = self._find_buttons(cv_image)
            
            # Find text elements
            text_elements = self._find_text_elements(cv_image)
            
            # Combine and return
            elements = buttons + text_elements
            
            log_action("element_detection_success", {
                "buttons_found": len(buttons),
                "text_elements_found": len(text_elements),
                "total_elements": len(elements)
            }, dry_run=True)
            
            return elements
            
        except Exception as e:
            log_action("element_detection_error", {"error": str(e)}, dry_run=True)
            return []
    
    def _find_buttons(self, cv_image: np.ndarray) -> List[Dict[str, Any]]:
        """Find button-like elements using edge detection."""
        try:
            gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
            edges = cv2.Canny(gray, 50, 150)
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            buttons = []
            for contour in contours:
                # Filter by area and aspect ratio
                area = cv2.contourArea(contour)
                if area > 500:  # Minimum button size
                    x, y, w, h = cv2.boundingRect(contour)
                    aspect_ratio = w / h
                    
                    # Buttons typically have reasonable aspect ratios
                    if 0.2 < aspect_ratio < 5.0:
                        buttons.append({
                            'type': 'button',
                            'x': int(x),
                            'y': int(y),
                            'width': int(w),
                            'height': int(h),
                            'center_x': int(x + w // 2),
                            'center_y': int(y + h // 2),
                            'area': int(area)
                        })
            
            return buttons
            
        except Exception as e:
            log_action("button_detection_error", {"error": str(e)}, dry_run=True)
            return []
    
    def _find_text_elements(self, cv_image: np.ndarray) -> List[Dict[str, Any]]:
        """Find text elements using OCR with bounding boxes."""
        try:
            # Get text with bounding boxes
            data = pytesseract.image_to_data(cv_image, output_type=pytesseract.Output.DICT)
            
            text_elements = []
            n_boxes = len(data['text'])
            
            for i in range(n_boxes):
                text = data['text'][i].strip()
                if text and int(data['conf'][i]) > 30:  # Confidence threshold
                    x, y, w, h = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
                    
                    text_elements.append({
                        'type': 'text',
                        'text': text,
                        'x': int(x),
                        'y': int(y),
                        'width': int(w),
                        'height': int(h),
                        'center_x': int(x + w // 2),
                        'center_y': int(y + h // 2),
                        'confidence': int(data['conf'][i])
                    })
            
            return text_elements
            
        except Exception as e:
            log_action("text_detection_error", {"error": str(e)}, dry_run=True)
            return []
    
    def analyze_screen(self, region: Optional[Tuple[int, int, int, int]] = None) -> Dict[str, Any]:
        """
        Perform comprehensive screen analysis.
        
        Args:
            region: Optional region to analyze
            
        Returns:
            Dictionary containing screen analysis results
        """
        try:
            log_action("screen_analysis_start", {"region": region}, dry_run=True)
            
            # Capture screen
            screenshot = self.capture_screen(region)
            
            # Extract text
            text_content = self.extract_text(screenshot)
            
            # Find clickable elements
            elements = self.find_clickable_elements(screenshot)
            
            # Create analysis result
            analysis = {
                'timestamp': datetime.now().isoformat(),
                'text_content': text_content,
                'elements': elements,
                'screen_size': screenshot.size,
                'region': region,
                'os': self.os_type
            }
            
            # Save analysis for debugging
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = safe_filename(f"analysis_{timestamp}.json")
            analysis_path = os.path.join(self.logs_dir, filename)
            
            with open(analysis_path, 'w', encoding='utf-8') as f:
                json.dump(analysis, f, indent=2, ensure_ascii=False)
            
            log_action("screen_analysis_success", {
                "elements_found": len(elements),
                "text_length": len(text_content),
                "analysis_file": filename
            }, dry_run=True)
            
            return analysis
            
        except Exception as e:
            log_action("screen_analysis_error", {"error": str(e)}, dry_run=True)
            return {
                'timestamp': datetime.now().isoformat(),
                'text_content': '',
                'elements': [],
                'screen_size': (0, 0),
                'region': region,
                'os': self.os_type,
                'error': str(e)
            }
    
    def image_to_base64(self, image: Image.Image) -> str:
        """Convert PIL Image to base64 string for API transmission."""
        try:
            buffer = BytesIO()
            image.save(buffer, format='PNG')
            img_str = base64.b64encode(buffer.getvalue()).decode()
            
            log_action("image_to_base64", {
                "image_size": image.size,
                "base64_length": len(img_str)
            }, dry_run=True)
            
            return img_str
            
        except Exception as e:
            log_action("image_to_base64_error", {"error": str(e)}, dry_run=True)
            return ""
    
    def get_screen_info(self) -> Dict[str, Any]:
        """Get basic information about the current screen setup."""
        try:
            screen_size = pyautogui.size()
            
            info = {
                'screen_size': screen_size,
                'os': self.os_type,
                'timestamp': datetime.now().isoformat()
            }
            
            log_action("screen_info_retrieved", info, dry_run=True)
            return info
            
        except Exception as e:
            log_action("screen_info_error", {"error": str(e)}, dry_run=True)
            return {
                'screen_size': (1920, 1080),  # Default fallback
                'os': self.os_type,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }


# Global screen analyzer instance
screen_analyzer = ScreenAnalyzer()

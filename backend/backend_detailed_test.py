#!/usr/bin/env python3
"""
Detailed Backend Testing Script for FlowState
Tests each component separately and logs all data at each step
"""

import sys
import os
import json
import time
import uuid
import base64
from datetime import datetime, timezone
from io import BytesIO
from PIL import Image
import logging
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.'))

# Import our modules
from ocr.main.engine import OCREngine
from processor.main.engine import OptimizedLLMEngine
from snapshot.main.capture import ScreenshotCapture
from main.config_loader import get_config
from main.logger import get_logger

# Set up logging for testing
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = get_logger(__name__)

class BackendDetailedTester:
    """Detailed backend tester that logs each pipeline step."""
    
    def __init__(self):
        """Initialize the testing environment."""
        self.config = get_config()
        self.test_session_id = str(uuid.uuid4())[:8]
        self.test_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create test directories
        self.base_dir = Path("backend-test-logs")
        self.session_dir = self.base_dir / f"test_session_{self.test_timestamp}_{self.test_session_id}"
        
        # Create subdirectories for each step
        self.dirs = {
            'screenshots': self.session_dir / "01_screenshots",
            'ocr_data': self.session_dir / "02_ocr_data", 
            'llm_prompts': self.session_dir / "03_llm_prompts",
            'llm_responses': self.session_dir / "04_llm_responses",
            'final_activities': self.session_dir / "05_final_activities"
        }
        
        for dir_path in self.dirs.values():
            dir_path.mkdir(parents=True, exist_ok=True)
            
        # Initialize components
        self.screen_capture = ScreenshotCapture()
        self.ocr_engine = None
        self.llm_engine = None
        
        logger.info(f"Backend detailed tester initialized for session: {self.test_session_id}")
        logger.info(f"Test artifacts will be saved to: {self.session_dir}")
    
    def log_step(self, step_name: str, data: dict, save_to_file: bool = True):
        """Log a step with detailed information."""
        timestamp = datetime.now().isoformat()
        log_entry = {
            'timestamp': timestamp,
            'session_id': self.test_session_id,
            'step': step_name,
            'data': data
        }
        
        logger.info(f"STEP [{step_name}]: {json.dumps(data, indent=2)}")
        
        if save_to_file:
            # Save to step-specific file
            step_file = self.session_dir / f"step_{step_name.lower().replace(' ', '_')}.json"
            with open(step_file, 'w') as f:
                json.dump(log_entry, f, indent=2)
        
        return log_entry
    
    def step_1_screenshot_capture(self, app_name: str = None) -> dict:
        """Step 1: Capture screenshot and save raw image data."""
        logger.info("=== STEP 1: SCREENSHOT CAPTURE ===")
        
        try:
            start_time = time.time()
            
            # Capture screenshot
            screenshot_result = self.screen_capture.capture_screen_manual()
            
            if screenshot_result is None:
                error_data = {'error': 'Screenshot capture failed - returned None'}
                self.log_step("1_screenshot_error", error_data)
                return error_data
            
            # Get image from result and convert to base64
            pil_image = screenshot_result['image']
            
            # Convert PIL image to base64
            buffer = BytesIO()
            pil_image.save(buffer, format='PNG')
            image_bytes = buffer.getvalue()
            image_data = base64.b64encode(image_bytes).decode('utf-8')
            image_size = len(image_bytes)
            
            # Save raw screenshot
            screenshot_path = self.dirs['screenshots'] / f"screenshot_{self.test_timestamp}.png"
            
            # Save PIL image directly
            pil_image.save(screenshot_path)
                
            # Get image dimensions
            width, height = pil_image.size
            
            capture_time = time.time() - start_time
            
            # Log step data
            step_data = {
                'success': True,
                'screenshot_path': str(screenshot_path),
                'image_size_bytes': image_size,
                'image_dimensions': {'width': width, 'height': height},
                'base64_size': len(image_data),
                'capture_time_ms': round(capture_time * 1000, 2),
                'app_name': app_name or 'auto_detected'
            }
            
            self.log_step("1_screenshot_capture", step_data)
            
            # Save base64 data separately for next step
            base64_file = self.dirs['screenshots'] / f"screenshot_{self.test_timestamp}_base64.txt"
            with open(base64_file, 'w') as f:
                f.write(image_data)
            
            return step_data
            
        except Exception as e:
            error_data = {'error': str(e), 'traceback': str(e.__traceback__)}
            self.log_step("1_screenshot_error", error_data)
            return error_data
    
    def step_2_ocr_extraction(self, image_data: str) -> dict:
        """Step 2: Extract text using OCR and log raw results."""
        logger.info("=== STEP 2: OCR TEXT EXTRACTION ===")
        
        try:
            start_time = time.time()
            
            # Initialize OCR engine if not done
            if self.ocr_engine is None:
                logger.info("Initializing OCR engine...")
                self.ocr_engine = OCREngine()
                logger.info("OCR engine initialized successfully")
            
            # Decode image
            image_bytes = base64.b64decode(image_data)
            img = Image.open(BytesIO(image_bytes))
            
            # Run OCR
            logger.info("Running OCR text extraction...")
            ocr_result = self.ocr_engine.extract_text_from_image(img)
            
            extraction_time = time.time() - start_time
            
            # Extract detailed OCR data
            extracted_text = ocr_result.get('text', '')
            confidence = ocr_result.get('confidence', 0)
            
            # Log step data (convert OCR result to JSON-safe format)
            def make_json_safe(obj):
                if isinstance(obj, dict):
                    return {k: make_json_safe(v) for k, v in obj.items()}
                elif isinstance(obj, list):
                    return [make_json_safe(item) for item in obj]
                elif isinstance(obj, (str, int, float, bool)) or obj is None:
                    return obj
                else:
                    return str(obj)
            
            json_safe_ocr_result = make_json_safe(ocr_result)
            
            step_data = {
                'success': True,
                'extracted_text': extracted_text,
                'text_length': len(extracted_text),
                'confidence_score': confidence,
                'extraction_time_ms': round(extraction_time * 1000, 2),
                'raw_ocr_result': json_safe_ocr_result
            }
            
            self.log_step("2_ocr_extraction", step_data)
            
            # Save raw OCR text
            ocr_text_file = self.dirs['ocr_data'] / f"ocr_text_{self.test_timestamp}.txt"
            with open(ocr_text_file, 'w', encoding='utf-8') as f:
                f.write(extracted_text)
            
            # Save detailed OCR results
            ocr_details_file = self.dirs['ocr_data'] / f"ocr_details_{self.test_timestamp}.json"
            with open(ocr_details_file, 'w') as f:
                json.dump(ocr_result, f, indent=2)
            
            return step_data
            
        except Exception as e:
            error_data = {'error': str(e), 'traceback': str(e.__traceback__)}
            self.log_step("2_ocr_error", error_data)
            return error_data
    
    def step_3_llm_prompt_generation(self, text: str, app_name: str = "unknown") -> dict:
        """Step 3: Generate LLM prompt and log complete prompt."""
        logger.info("=== STEP 3: LLM PROMPT GENERATION ===")
        
        try:
            start_time = time.time()
            
            # Initialize LLM engine if not done
            if self.llm_engine is None:
                logger.info("Initializing LLM engine...")
                self.llm_engine = OptimizedLLMEngine()
                logger.info("LLM engine initialized successfully")
            
            # Generate the prompt using the engine's method
            # Looking at the engine code, we need to create the prompt manually
            window_title = f"{app_name} Window"
            
            # Create the full prompt (based on engine's _build_context_prompt method)
            prompt = f"""You are FlowState, an AI that analyzes computer activity to categorize what users are doing.

CONTEXT:
- Application: {app_name}
- Window Title: {window_title}
- Timestamp: {datetime.now().isoformat()}

TEXT CONTENT:
{text[:2000]}  # Truncate for safety

TASK:
Analyze this screen content and categorize the user's activity.

CATEGORIES:
- learning: Acquiring new knowledge or skills
- viewing: Consuming content or information
- achieving: Making progress on goals or tasks  
- solving: Problem-solving or debugging
- other: Activities that don't fit above categories

SUBCATEGORIES:
For learning: research, tutorial, course, documentation
For viewing: browsing, reading, media, social
For achieving: writing, creating, building, organizing
For solving: debugging, troubleshooting, coding, analysis
For other: communication, entertainment, maintenance, planning

RESPONSE FORMAT (JSON):
{{
  "category": "one of: learning, viewing, achieving, solving, other",
  "subcategory": "specific subcategory from above",
  "confidence": 0.85,
  "reasoning": "Brief explanation of categorization",
  "topics": ["topic1", "topic2"],
  "summary": "Brief activity summary (max 100 chars)"
}}

IMPORTANT: Respond ONLY with valid JSON. No explanations or additional text."""

            prompt_generation_time = time.time() - start_time
            
            # Log step data
            step_data = {
                'success': True,
                'app_name': app_name,
                'window_title': window_title,
                'text_length': len(text),
                'prompt_length': len(prompt),
                'prompt_generation_time_ms': round(prompt_generation_time * 1000, 2),
                'full_prompt': prompt
            }
            
            self.log_step("3_llm_prompt_generation", step_data)
            
            # Save full prompt
            prompt_file = self.dirs['llm_prompts'] / f"prompt_{self.test_timestamp}.txt"
            with open(prompt_file, 'w', encoding='utf-8') as f:
                f.write(prompt)
            
            # Save prompt metadata
            prompt_meta_file = self.dirs['llm_prompts'] / f"prompt_meta_{self.test_timestamp}.json"
            with open(prompt_meta_file, 'w') as f:
                json.dump({
                    'app_name': app_name,
                    'window_title': window_title,
                    'text_length': len(text),
                    'prompt_length': len(prompt),
                    'generation_time_ms': round(prompt_generation_time * 1000, 2)
                }, f, indent=2)
            
            return step_data
            
        except Exception as e:
            error_data = {'error': str(e), 'traceback': str(e.__traceback__)}
            self.log_step("3_prompt_error", error_data)
            return error_data
    
    def step_4_llm_response(self, prompt: str) -> dict:
        """Step 4: Send prompt to LLM and log complete response."""
        logger.info("=== STEP 4: LLM PROCESSING ===")
        
        try:
            start_time = time.time()
            
            # Send to LLM using the engine
            logger.info("Sending prompt to LLM...")
            response = self.llm_engine.analyze_activity("", "", prompt)  # Using raw prompt
            
            llm_time = time.time() - start_time
            
            # Log step data
            step_data = {
                'success': True,
                'llm_response': response,
                'llm_processing_time_ms': round(llm_time * 1000, 2),
                'model_used': self.llm_engine.model,
                'response_type': type(response).__name__
            }
            
            self.log_step("4_llm_response", step_data)
            
            # Save raw LLM response
            response_file = self.dirs['llm_responses'] / f"llm_response_{self.test_timestamp}.json"
            with open(response_file, 'w') as f:
                json.dump(response, f, indent=2)
            
            return step_data
            
        except Exception as e:
            error_data = {'error': str(e), 'traceback': str(e.__traceback__)}
            self.log_step("4_llm_error", error_data)
            return error_data
    
    def step_5_final_activity(self, llm_response: dict, app_name: str, window_title: str = "") -> dict:
        """Step 5: Generate final activity object and log complete result."""
        logger.info("=== STEP 5: FINAL ACTIVITY GENERATION ===")
        
        try:
            start_time = time.time()
            
            # Create final activity object (matching Tauri ActivityLog structure)
            activity = {
                "id": str(uuid.uuid4()),
                "title": f"Activity in {app_name}",
                "category": llm_response.get('category', 'other'),
                "subcategory": llm_response.get('subcategory', 'general'),
                "applicationName": app_name,
                "windowTitle": window_title or app_name,
                "createdAt": datetime.now(timezone.utc).isoformat(),
                "updatedAt": datetime.now(timezone.utc).isoformat(),
                "confidenceScore": llm_response.get('confidence', 0.5),
                "summary": llm_response.get('summary', f"Activity detected in {app_name}"),
                "tags": llm_response.get('topics', []),
                "rawText": "",  # Would normally contain OCR text
                "processingTimeMs": round((time.time() - start_time) * 1000, 2)
            }
            
            final_time = time.time() - start_time
            
            # Log step data
            step_data = {
                'success': True,
                'final_activity': activity,
                'generation_time_ms': round(final_time * 1000, 2)
            }
            
            self.log_step("5_final_activity", step_data)
            
            # Save final activity
            activity_file = self.dirs['final_activities'] / f"activity_{self.test_timestamp}.json"
            with open(activity_file, 'w') as f:
                json.dump(activity, f, indent=2)
            
            return step_data
            
        except Exception as e:
            error_data = {'error': str(e), 'traceback': str(e.__traceback__)}
            self.log_step("5_final_error", error_data)
            return error_data
    
    def run_complete_test(self, app_name: str = None) -> dict:
        """Run complete backend test with all steps."""
        logger.info(f"Starting complete backend test session: {self.test_session_id}")
        
        total_start = time.time()
        test_results = {
            'session_id': self.test_session_id,
            'timestamp': self.test_timestamp,
            'steps': {}
        }
        
        try:
            # Step 1: Screenshot
            step1 = self.step_1_screenshot_capture(app_name)
            test_results['steps']['screenshot'] = step1
            
            if not step1.get('success'):
                return test_results
            
            # Get screenshot data for next steps
            base64_file = self.dirs['screenshots'] / f"screenshot_{self.test_timestamp}_base64.txt"
            with open(base64_file, 'r') as f:
                image_data = f.read()
            
            # Step 2: OCR
            step2 = self.step_2_ocr_extraction(image_data)
            test_results['steps']['ocr'] = step2
            
            if not step2.get('success'):
                return test_results
            
            # Step 3: LLM Prompt
            extracted_text = step2['extracted_text']
            detected_app = app_name or "unknown"
            step3 = self.step_3_llm_prompt_generation(extracted_text, detected_app)
            test_results['steps']['prompt'] = step3
            
            if not step3.get('success'):
                return test_results
            
            # Step 4: LLM Response
            prompt = step3['full_prompt']
            step4 = self.step_4_llm_response(prompt)
            test_results['steps']['llm'] = step4
            
            if not step4.get('success'):
                return test_results
            
            # Step 5: Final Activity
            llm_response = step4['llm_response']
            step5 = self.step_5_final_activity(llm_response, detected_app)
            test_results['steps']['final'] = step5
            
            total_time = time.time() - total_start
            test_results['total_time_ms'] = round(total_time * 1000, 2)
            test_results['success'] = True
            
            logger.info(f"Complete test finished in {total_time:.2f}s")
            
        except Exception as e:
            test_results['error'] = str(e)
            test_results['success'] = False
            logger.error(f"Test failed: {e}")
        
        # Save complete test results
        results_file = self.session_dir / "complete_test_results.json"
        with open(results_file, 'w') as f:
            json.dump(test_results, f, indent=2)
        
        return test_results


def main():
    """Main testing function."""
    print("=== FlowState Backend Detailed Testing ===")
    print(f"Timestamp: {datetime.now().isoformat()}")
    print()
    
    # Create tester
    tester = BackendDetailedTester()
    
    # Run complete test
    print("Running complete backend test...")
    results = tester.run_complete_test("Cursor")  # Test with Cursor as the app
    
    print(f"\nTest completed! Session ID: {results['session_id']}")
    print(f"Success: {results.get('success', False)}")
    print(f"Total time: {results.get('total_time_ms', 0)}ms")
    print(f"Results saved to: {tester.session_dir}")
    
    return results


if __name__ == "__main__":
    main()

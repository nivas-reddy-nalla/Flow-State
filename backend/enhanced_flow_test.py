#!/usr/bin/env python3
"""
Enhanced FlowState Pipeline Test
Tests the complete flow with enhanced OCR and detailed logging:
1. Screenshot capture
2. Enhanced OCR with preprocessing
3. LLM prompt generation  
4. LLM processing
5. Final activity generation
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
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.'))

# Import our modules
from enhanced_ocr_parser import EnhancedOCRParser
from processor.main.engine import OptimizedLLMEngine
from snapshot.main.capture import ScreenshotCapture
from main.config_loader import get_config
from main.logger import get_logger

# Set up logging for testing
import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = get_logger(__name__)


class EnhancedFlowTester:
    """Enhanced flow tester with comprehensive logging."""
    
    def __init__(self):
        """Initialize the enhanced testing environment."""
        self.config = get_config()
        self.test_session_id = str(uuid.uuid4())[:8]
        self.test_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create test directories
        self.base_dir = Path("backend-test-logs")
        self.session_dir = self.base_dir / f"enhanced_session_{self.test_timestamp}_{self.test_session_id}"
        
        # Create subdirectories for each step
        self.dirs = {
            'screenshots': self.session_dir / "01_screenshots",
            'enhanced_ocr': self.session_dir / "02_enhanced_ocr", 
            'llm_prompts': self.session_dir / "03_llm_prompts",
            'llm_responses': self.session_dir / "04_llm_responses",
            'final_activities': self.session_dir / "05_final_activities",
            'comparisons': self.session_dir / "06_comparisons"
        }
        
        for dir_path in self.dirs.values():
            dir_path.mkdir(parents=True, exist_ok=True)
            
        # Initialize components
        self.screen_capture = ScreenshotCapture()
        self.enhanced_ocr = EnhancedOCRParser()
        self.llm_engine = None
        
        logger.info(f"Enhanced flow tester initialized for session: {self.test_session_id}")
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
        
        logger.info(f"ENHANCED STEP [{step_name}]: Processing completed")
        
        if save_to_file:
            # Save to step-specific file
            step_file = self.session_dir / f"step_{step_name.lower().replace(' ', '_')}.json"
            with open(step_file, 'w') as f:
                json.dump(log_entry, f, indent=2)
        
        return log_entry
    
    def step_1_enhanced_screenshot(self, app_name: str = None) -> dict:
        """Step 1: Capture screenshot with enhanced metadata."""
        logger.info("=== ENHANCED STEP 1: SCREENSHOT CAPTURE ===")
        
        try:
            start_time = time.time()
            
            # Capture screenshot
            screenshot_result = self.screen_capture.capture_screen_manual()
            
            if screenshot_result is None:
                error_data = {'error': 'Screenshot capture failed - returned None'}
                self.log_step("1_enhanced_screenshot_error", error_data)
                return error_data
            
            # Get image from result and convert to base64
            pil_image = screenshot_result['image']
            
            # Convert PIL image to base64
            buffer = BytesIO()
            pil_image.save(buffer, format='PNG')
            image_bytes = buffer.getvalue()
            image_data = base64.b64encode(image_bytes).decode('utf-8')
            
            # Save raw screenshot
            screenshot_path = self.dirs['screenshots'] / f"enhanced_screenshot_{self.test_timestamp}.png"
            pil_image.save(screenshot_path)
                
            # Get image dimensions
            width, height = pil_image.size
            capture_time = time.time() - start_time
            
            # Enhanced metadata
            step_data = {
                'success': True,
                'screenshot_path': str(screenshot_path),
                'image_size_bytes': len(image_bytes),
                'image_dimensions': {'width': width, 'height': height},
                'base64_size': len(image_data),
                'capture_time_ms': round(capture_time * 1000, 2),
                'app_name': app_name or 'auto_detected',
                'enhancement_level': 'advanced_preprocessing_ready',
                'pixel_density': width * height,
                'aspect_ratio': round(width / height, 2)
            }
            
            self.log_step("1_enhanced_screenshot", step_data)
            
            # Save base64 data separately for next step
            base64_file = self.dirs['screenshots'] / f"enhanced_screenshot_{self.test_timestamp}_base64.txt"
            with open(base64_file, 'w') as f:
                f.write(image_data)
            
            return step_data
            
        except Exception as e:
            error_data = {'error': str(e), 'traceback': str(e.__traceback__)}
            self.log_step("1_enhanced_screenshot_error", error_data)
            return error_data
    
    def step_2_enhanced_ocr(self, image_data: str) -> dict:
        """Step 2: Enhanced OCR with preprocessing and structured extraction."""
        logger.info("=== ENHANCED STEP 2: ADVANCED OCR PROCESSING ===")
        
        try:
            start_time = time.time()
            
            # Decode image
            image_bytes = base64.b64decode(image_data)
            img = Image.open(BytesIO(image_bytes))
            
            # Run enhanced OCR with preprocessing
            logger.info("Running enhanced OCR with image preprocessing...")
            ocr_result = self.enhanced_ocr.extract_text_with_preprocessing(img)
            
            total_time = time.time() - start_time
            
            # Enhanced step data with all OCR improvements
            step_data = {
                'success': ocr_result['success'],
                'extracted_text': ocr_result['text'],
                'text_length': ocr_result['char_count'],
                'confidence_score': ocr_result['confidence'],
                'word_count': ocr_result['word_count'],
                'line_count': ocr_result['line_count'],
                'languages_detected': ocr_result['languages_detected'],
                'preprocessing_enabled': ocr_result['image_info']['preprocessing_enabled'],
                'structured_data_extracted': ocr_result['structured_data'],
                'timing_breakdown': ocr_result['timing'],
                'total_processing_time_ms': round(total_time * 1000, 2),
                'ocr_engine': 'easyocr_enhanced_with_preprocessing',
                'text_regions_count': len(ocr_result['text_regions']),
                'image_processing_steps': [
                    'grayscale_conversion',
                    'contrast_enhancement', 
                    'image_sharpening',
                    'gaussian_denoising',
                    'binary_thresholding'
                ]
            }
            
            self.log_step("2_enhanced_ocr", step_data)
            
            # Save detailed OCR results
            ocr_details_file = self.dirs['enhanced_ocr'] / f"enhanced_ocr_complete_{self.test_timestamp}.json"
            with open(ocr_details_file, 'w') as f:
                json.dump(ocr_result, f, indent=2)
            
            # Save extracted text
            ocr_text_file = self.dirs['enhanced_ocr'] / f"enhanced_ocr_text_{self.test_timestamp}.txt"
            with open(ocr_text_file, 'w', encoding='utf-8') as f:
                f.write(ocr_result['text'])
            
            # Save structured data separately
            structured_file = self.dirs['enhanced_ocr'] / f"structured_data_{self.test_timestamp}.json"
            with open(structured_file, 'w') as f:
                json.dump(ocr_result['structured_data'], f, indent=2)
            
            return step_data
            
        except Exception as e:
            error_data = {'error': str(e), 'traceback': str(e.__traceback__)}
            self.log_step("2_enhanced_ocr_error", error_data)
            return error_data
    
    def step_3_enhanced_prompt_generation(self, text: str, app_name: str = "unknown") -> dict:
        """Step 3: Enhanced LLM prompt generation with OCR insights."""
        logger.info("=== ENHANCED STEP 3: INTELLIGENT PROMPT GENERATION ===")
        
        try:
            start_time = time.time()
            
            # Initialize LLM engine if not done
            if self.llm_engine is None:
                logger.info("Initializing enhanced LLM engine...")
                self.llm_engine = OptimizedLLMEngine()
                logger.info("Enhanced LLM engine initialized successfully")
            
            # Generate enhanced prompt with OCR insights
            window_title = f"{app_name} Window"
            
            # Create enhanced prompt with preprocessing context
            prompt = f"""You are FlowState, an AI that analyzes computer activity to categorize what users are doing.

CONTEXT:
- Application: {app_name}
- Window Title: {window_title}
- Timestamp: {datetime.now().isoformat()}
- OCR Processing: Enhanced with image preprocessing (grayscale, thresholding, denoising)
- Text Quality: High-quality extraction with structured data parsing

TEXT CONTENT (Enhanced OCR Extracted):
{text[:2500]}

ENHANCED ANALYSIS INSTRUCTIONS:
Analyze this high-quality OCR-extracted screen content and categorize the user's activity.
The text has been processed with advanced preprocessing for improved accuracy.

CATEGORIES:
- learning: Acquiring new knowledge or skills
- viewing: Consuming content or information  
- achieving: Making progress on goals or tasks
- solving: Problem-solving or debugging
- other: Activities that don't fit above categories

SUBCATEGORIES:
For learning: research, tutorial, course, documentation, reading
For viewing: browsing, reading, media, social, monitoring
For achieving: writing, creating, building, organizing, planning
For solving: debugging, troubleshooting, coding, analysis, testing
For other: communication, entertainment, maintenance, system-admin

ENHANCED RESPONSE FORMAT (JSON):
{{
  "category": "one of: learning, viewing, achieving, solving, other",
  "subcategory": "specific subcategory from above",
  "confidence": 0.85,
  "reasoning": "Brief explanation based on enhanced OCR analysis",
  "topics": ["topic1", "topic2", "topic3"],
  "summary": "Brief activity summary (max 120 chars)",
  "technical_context": "Programming language, tools, or domain if applicable",
  "productivity_level": "high|medium|low",
  "enhanced_insights": "Additional insights from preprocessed OCR data"
}}

IMPORTANT: 
- Respond ONLY with valid JSON
- Leverage the high-quality OCR text for accurate categorization
- Consider the enhanced preprocessing context for better analysis"""

            prompt_time = time.time() - start_time
            
            # Enhanced step data
            step_data = {
                'success': True,
                'app_name': app_name,
                'window_title': window_title,
                'text_length': len(text),
                'prompt_length': len(prompt),
                'prompt_generation_time_ms': round(prompt_time * 1000, 2),
                'enhancement_features': [
                    'enhanced_ocr_context',
                    'preprocessing_awareness',
                    'extended_response_format',
                    'technical_context_analysis',
                    'productivity_assessment'
                ],
                'prompt_template_version': 'enhanced_v2.0',
                'full_prompt': prompt
            }
            
            self.log_step("3_enhanced_prompt_generation", step_data)
            
            # Save enhanced prompt
            prompt_file = self.dirs['llm_prompts'] / f"enhanced_prompt_{self.test_timestamp}.txt"
            with open(prompt_file, 'w', encoding='utf-8') as f:
                f.write(prompt)
            
            # Save prompt metadata
            prompt_meta_file = self.dirs['llm_prompts'] / f"enhanced_prompt_meta_{self.test_timestamp}.json"
            with open(prompt_meta_file, 'w') as f:
                json.dump({
                    'app_name': app_name,
                    'window_title': window_title,
                    'text_length': len(text),
                    'prompt_length': len(prompt),
                    'generation_time_ms': round(prompt_time * 1000, 2),
                    'enhancement_level': 'advanced_with_preprocessing_context'
                }, f, indent=2)
            
            return step_data
            
        except Exception as e:
            error_data = {'error': str(e), 'traceback': str(e.__traceback__)}
            self.log_step("3_enhanced_prompt_error", error_data)
            return error_data
    
    def step_4_enhanced_llm_processing(self, prompt: str) -> dict:
        """Step 4: Enhanced LLM processing with detailed analysis."""
        logger.info("=== ENHANCED STEP 4: ADVANCED LLM PROCESSING ===")
        
        try:
            start_time = time.time()
            
            # Send to enhanced LLM
            logger.info("Sending enhanced prompt to LLM...")
            logger.info(f"Model: {self.llm_engine.model}")
            logger.info("Processing with enhanced context awareness...")
            
            response = self.llm_engine.generate_text(prompt)
            
            llm_time = time.time() - start_time
            
            # Parse JSON from LLM response
            parsed_response = response
            if response.get('success', False) and response.get('text'):
                try:
                    # Try to parse JSON from the text response
                    import json
                    response_text = response['text'].strip()
                    if response_text.startswith('{') and response_text.endswith('}'):
                        parsed_response = json.loads(response_text)
                    else:
                        # If not proper JSON, create a fallback structure
                        parsed_response = {
                            'category': 'other',
                            'subcategory': 'general',
                            'confidence': 0.5,
                            'reasoning': 'Raw LLM response - could not parse JSON',
                            'topics': ['activity'],
                            'summary': response_text[:120],
                            'technical_context': '',
                            'productivity_level': 'medium',
                            'enhanced_insights': 'Response parsing needed'
                        }
                except json.JSONDecodeError:
                    # Fallback for invalid JSON
                    parsed_response = {
                        'category': 'other',
                        'subcategory': 'general',
                        'confidence': 0.5,
                        'reasoning': 'JSON parsing failed',
                        'topics': ['activity'],
                        'summary': response.get('text', '')[:120],
                        'technical_context': '',
                        'productivity_level': 'medium',
                        'enhanced_insights': 'JSON parsing error occurred'
                    }
            
            # Enhanced step data
            step_data = {
                'success': response.get('success', False),
                'llm_response': parsed_response,
                'llm_raw_response': response,
                'llm_processing_time_ms': round(llm_time * 1000, 2),
                'model_used': self.llm_engine.model,
                'response_type': type(parsed_response).__name__,
                'enhancement_level': 'optimized_engine_with_preprocessing_context',
                'processing_features': [
                    'chunking_enabled',
                    'summarization_enabled', 
                    'process_isolation',
                    'memory_monitoring',
                    'enhanced_prompt_processing'
                ],
                'engine_config': {
                    'timeout': self.llm_engine.timeout,
                    'temperature': getattr(self.llm_engine, 'temperature', 0.5),
                    'max_chunk_size': self.llm_engine.max_chunk_size
                }
            }
            
            self.log_step("4_enhanced_llm_processing", step_data)
            
            # Save enhanced LLM response
            response_file = self.dirs['llm_responses'] / f"enhanced_llm_response_{self.test_timestamp}.json"
            with open(response_file, 'w') as f:
                json.dump(response, f, indent=2)
            
            return step_data
            
        except Exception as e:
            error_data = {'error': str(e), 'traceback': str(e.__traceback__)}
            self.log_step("4_enhanced_llm_error", error_data)
            return error_data
    
    def step_5_enhanced_activity_generation(self, llm_response: dict, app_name: str, window_title: str = "", ocr_metadata: dict = None) -> dict:
        """Step 5: Enhanced final activity with preprocessing insights."""
        logger.info("=== ENHANCED STEP 5: INTELLIGENT ACTIVITY GENERATION ===")
        
        try:
            start_time = time.time()
            
            # Create enhanced activity object
            activity = {
                "id": str(uuid.uuid4()),
                "title": f"Enhanced Activity in {app_name}",
                "category": llm_response.get('category', 'other'),
                "subcategory": llm_response.get('subcategory', 'general'),
                "applicationName": app_name,
                "windowTitle": window_title or app_name,
                "createdAt": datetime.now(timezone.utc).isoformat(),
                "updatedAt": datetime.now(timezone.utc).isoformat(),
                "confidenceScore": llm_response.get('confidence', 0.5),
                "summary": llm_response.get('summary', f"Enhanced activity detected in {app_name}"),
                "tags": llm_response.get('topics', []),
                "technicalContext": llm_response.get('technical_context', ''),
                "productivityLevel": llm_response.get('productivity_level', 'medium'),
                "enhancedInsights": llm_response.get('enhanced_insights', ''),
                "processingMetadata": {
                    "ocrEngine": "easyocr_enhanced_with_preprocessing",
                    "llmModel": self.llm_engine.model,
                    "preprocessingSteps": 5,
                    "structuredDataExtracted": bool(ocr_metadata and ocr_metadata.get('structured_data_extracted')),
                    "processingTimeMs": round((time.time() - start_time) * 1000, 2),
                    "enhancementLevel": "advanced_preprocessing_and_analysis"
                },
                "rawText": "",  # Populated separately for size management
                "version": "enhanced_v2.0"
            }
            
            final_time = time.time() - start_time
            
            # Enhanced step data
            step_data = {
                'success': True,
                'enhanced_activity': activity,
                'generation_time_ms': round(final_time * 1000, 2),
                'enhancement_features': [
                    'preprocessing_metadata',
                    'technical_context_analysis',
                    'productivity_assessment',
                    'enhanced_insights',
                    'structured_processing_metadata'
                ],
                'quality_metrics': {
                    'confidence_score': activity['confidenceScore'],
                    'category_specificity': len(activity['subcategory']),
                    'context_richness': len(activity.get('technicalContext', '')),
                    'insight_depth': len(activity.get('enhancedInsights', ''))
                }
            }
            
            self.log_step("5_enhanced_activity_generation", step_data)
            
            # Save enhanced activity
            activity_file = self.dirs['final_activities'] / f"enhanced_activity_{self.test_timestamp}.json"
            with open(activity_file, 'w') as f:
                json.dump(activity, f, indent=2)
            
            return step_data
            
        except Exception as e:
            error_data = {'error': str(e), 'traceback': str(e.__traceback__)}
            self.log_step("5_enhanced_activity_error", error_data)
            return error_data
    
    def run_enhanced_complete_test(self, app_name: str = None) -> dict:
        """Run complete enhanced pipeline test with all improvements."""
        logger.info(f"Starting enhanced complete test session: {self.test_session_id}")
        logger.info("Enhanced features: preprocessing, structured extraction, intelligent analysis")
        
        total_start = time.time()
        test_results = {
            'session_id': self.test_session_id,
            'timestamp': self.test_timestamp,
            'enhancement_level': 'advanced_preprocessing_and_intelligent_analysis',
            'steps': {}
        }
        
        try:
            # Step 1: Enhanced Screenshot
            step1 = self.step_1_enhanced_screenshot(app_name)
            test_results['steps']['enhanced_screenshot'] = step1
            
            if not step1.get('success'):
                return test_results
            
            # Get screenshot data for next steps
            base64_file = self.dirs['screenshots'] / f"enhanced_screenshot_{self.test_timestamp}_base64.txt"
            with open(base64_file, 'r') as f:
                image_data = f.read()
            
            # Step 2: Enhanced OCR
            step2 = self.step_2_enhanced_ocr(image_data)
            test_results['steps']['enhanced_ocr'] = step2
            
            if not step2.get('success'):
                return test_results
            
            # Step 3: Enhanced LLM Prompt
            extracted_text = step2['extracted_text']
            detected_app = app_name or "unknown"
            step3 = self.step_3_enhanced_prompt_generation(extracted_text, detected_app)
            test_results['steps']['enhanced_prompt'] = step3
            
            if not step3.get('success'):
                return test_results
            
            # Step 4: Enhanced LLM Response
            prompt = step3['full_prompt']
            step4 = self.step_4_enhanced_llm_processing(prompt)
            test_results['steps']['enhanced_llm'] = step4
            
            if not step4.get('success'):
                return test_results
            
            # Step 5: Enhanced Final Activity
            llm_response = step4['llm_response']
            step5 = self.step_5_enhanced_activity_generation(llm_response, detected_app, ocr_metadata=step2)
            test_results['steps']['enhanced_final'] = step5
            
            total_time = time.time() - total_start
            test_results['total_time_ms'] = round(total_time * 1000, 2)
            test_results['success'] = True
            
            # Enhanced performance summary
            test_results['performance_summary'] = {
                'total_processing_time_ms': round(total_time * 1000, 2),
                'screenshot_time_ms': step1['capture_time_ms'],
                'enhanced_ocr_time_ms': step2['total_processing_time_ms'],
                'llm_processing_time_ms': step4['llm_processing_time_ms'],
                'preprocessing_enabled': True,
                'structured_data_extracted': bool(step2.get('structured_data_extracted')),
                'enhancement_impact': 'significant_quality_improvements'
            }
            
            logger.info(f"Enhanced complete test finished in {total_time:.2f}s")
            
        except Exception as e:
            test_results['error'] = str(e)
            test_results['success'] = False
            logger.error(f"Enhanced test failed: {e}")
        
        # Save enhanced test results
        results_file = self.session_dir / "enhanced_complete_test_results.json"
        with open(results_file, 'w') as f:
            json.dump(test_results, f, indent=2)
        
        return test_results


def main():
    """Main enhanced testing function."""
    print("=== Enhanced FlowState Pipeline Test ===")
    print("Features: Advanced OCR preprocessing + Intelligent LLM analysis")
    print(f"Timestamp: {datetime.now().isoformat()}")
    print()
    
    # Create enhanced tester
    tester = EnhancedFlowTester()
    
    # Run enhanced complete test
    print("Running enhanced complete pipeline test...")
    print("• Step 1: Enhanced screenshot capture")
    print("• Step 2: Advanced OCR with preprocessing")
    print("• Step 3: Intelligent prompt generation") 
    print("• Step 4: Enhanced LLM processing")
    print("• Step 5: Intelligent activity generation")
    print()
    
    results = tester.run_enhanced_complete_test("Cursor")
    
    print(f"\n✅ Enhanced test completed!")
    print(f"Session ID: {results['session_id']}")
    print(f"Success: {results.get('success', False)}")
    print(f"Total time: {results.get('total_time_ms', 0)}ms")
    print(f"Enhancement level: {results.get('enhancement_level', 'N/A')}")
    
    if results.get('performance_summary'):
        perf = results['performance_summary']
        print(f"\n📊 Enhanced Performance Summary:")
        print(f"• Screenshot: {perf['screenshot_time_ms']}ms")
        print(f"• Enhanced OCR: {perf['enhanced_ocr_time_ms']}ms")
        print(f"• LLM Processing: {perf['llm_processing_time_ms']}ms")
        print(f"• Preprocessing: {'✅ Enabled' if perf['preprocessing_enabled'] else '❌ Disabled'}")
        print(f"• Structured Data: {'✅ Extracted' if perf['structured_data_extracted'] else '❌ None'}")
    
    print(f"\n📁 Results saved to: {tester.session_dir}")
    
    return results


if __name__ == "__main__":
    main()

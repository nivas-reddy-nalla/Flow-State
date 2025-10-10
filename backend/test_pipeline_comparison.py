#!/usr/bin/env python3
"""
Pipeline Comparison Test: PaddleOCR+GPT-OSS vs Gemma3 Vision
Tests both pipelines and saves all intermediate data for analysis
"""

import os
import sys
import json
import time
import base64
import subprocess
import logging
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
from PIL import Image
import io

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import our modules
from capture.macos_capture import MacOSCaptureEngine
from ocr.engines.docker_paddle_engine import DockerPaddleOCREngine
from ocr.main.engine import OCREngine

# Import for Ollama LLM interaction
import requests


class PipelineComparison:
    """Compare PaddleOCR+GPT-OSS vs Gemma3 Vision pipelines"""
    
    def __init__(self, test_dir: str = "pipeline_tests"):
        """Initialize pipeline comparison test"""
        self.test_dir = Path(test_dir)
        self.test_dir.mkdir(exist_ok=True)
        
        # Create timestamped test run directory
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.run_dir = self.test_dir / f"run_{timestamp}"
        self.run_dir.mkdir(exist_ok=True)
        
        # Initialize components
        self.capture_engine = MacOSCaptureEngine()
        self.paddle_engine = DockerPaddleOCREngine()
        self.easyocr_engine = OCREngine()  # Fallback
        
        # Ollama configuration
        self.ollama_base_url = "http://localhost:11434"
        self.gpt_model = "gpt-oss:20b"
        self.gemma_model = "gemma3:27b"  # Primary Gemma3 model
        self.vision_model = "llava:7b"  # Alternative vision model if needed
        
        logger.info(f"Pipeline comparison initialized. Test directory: {self.run_dir}")
    
    def capture_screenshot(self, mode: str = "full") -> Dict[str, Any]:
        """Capture a screenshot using macOS native capture"""
        logger.info(f"Capturing screenshot in {mode} mode...")
        
        start_time = time.time()
        
        # Run async capture methods
        if mode == "full":
            result = asyncio.run(self.capture_engine.capture_full_screen())
        elif mode == "window":
            result = asyncio.run(self.capture_engine.capture_window())
        elif mode == "selection":
            result = asyncio.run(self.capture_engine.capture_selection())
        else:
            logger.error(f"Invalid capture mode: {mode}")
            return None
        
        capture_time = time.time() - start_time
        
        # Convert CaptureResult object to dict
        if result.success:
            logger.info(f"Screenshot captured successfully in {capture_time:.2f}s")
            
            # Convert to dict format
            result_dict = {
                'success': result.success,
                'file_path': result.file_path,
                'file_size': result.file_size,
                'capture_time_ms': result.capture_time_ms,
                'capture_time': capture_time,
                'capture_mode': mode,
                'timestamp': datetime.now().isoformat()
            }
            
            return result_dict
        else:
            logger.error(f"Screenshot capture failed: {result.error_message}")
            return None
    
    def test_paddle_gpt_pipeline(self, screenshot_path: str, test_name: str) -> Dict[str, Any]:
        """Test Pipeline 1: Screenshot → PaddleOCR → GPT-OSS"""
        logger.info("=" * 50)
        logger.info("Testing Pipeline 1: PaddleOCR + GPT-OSS")
        logger.info("=" * 50)
        
        # Create pipeline directory
        pipeline_dir = self.run_dir / f"{test_name}_paddle_gpt"
        pipeline_dir.mkdir(exist_ok=True)
        
        results = {
            'pipeline': 'PaddleOCR + GPT-OSS',
            'test_name': test_name,
            'timestamp': datetime.now().isoformat(),
            'steps': {}
        }
        
        # Step 1: Load and save screenshot
        logger.info("Step 1: Loading screenshot...")
        with Image.open(screenshot_path) as img:
            # Save copy in pipeline directory
            screenshot_copy = pipeline_dir / "1_screenshot.png"
            img.save(screenshot_copy)
            
            # Convert to base64 for processing
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            image_base64 = base64.b64encode(buffer.getvalue()).decode()
            
            results['steps']['screenshot'] = {
                'path': str(screenshot_copy),
                'size': img.size,
                'format': img.format
            }
        
        # Step 2: PaddleOCR processing
        logger.info("Step 2: Running PaddleOCR...")
        ocr_start = time.time()
        
        # Check if Docker PaddleOCR is available
        health = self.paddle_engine.check_service_health()
        
        if health['status'] == 'healthy':
            logger.info("Using Docker PaddleOCR service")
            ocr_result = self.paddle_engine.process_image_file(screenshot_path)
            ocr_engine_used = "PaddleOCR (Docker)"
        else:
            logger.info("Docker PaddleOCR not available, falling back to EasyOCR")
            with Image.open(screenshot_path) as img:
                ocr_result = self.easyocr_engine.extract_text_from_image(img)
                ocr_result = {
                    'success': True,
                    'text': ocr_result.get('text', ''),
                    'processing_time': time.time() - ocr_start,
                    'engine': 'EasyOCR'
                }
            ocr_engine_used = "EasyOCR (Fallback)"
        
        ocr_time = time.time() - ocr_start
        
        # Save OCR results
        ocr_output_file = pipeline_dir / "2_ocr_output.json"
        with open(ocr_output_file, 'w') as f:
            json.dump(ocr_result, f, indent=2)
        
        # Save extracted text
        extracted_text = ocr_result.get('text', '') if ocr_result.get('success') else ''
        text_file = pipeline_dir / "3_extracted_text.txt"
        with open(text_file, 'w') as f:
            f.write(extracted_text)
        
        results['steps']['ocr'] = {
            'engine': ocr_engine_used,
            'success': ocr_result.get('success', False),
            'processing_time': ocr_time,
            'text_length': len(extracted_text),
            'output_file': str(ocr_output_file),
            'text_file': str(text_file)
        }
        
        logger.info(f"OCR completed in {ocr_time:.2f}s, extracted {len(extracted_text)} characters")
        
        # Step 3: GPT-OSS Analysis
        logger.info("Step 3: Running GPT-OSS analysis...")
        
        # Create prompt for analysis
        prompt = f"""Analyze this extracted text from a screenshot and provide structured insights.

Extracted Text:
{extracted_text[:3000]}  # Limit to 3000 chars for prompt

Please provide:
1. SUMMARY: Brief summary of the content (2-3 sentences)
2. CATEGORY: Main category (work/learning/communication/entertainment/other)
3. SUBCATEGORY: Specific subcategory
4. KEY_TOPICS: List of main topics (3-5 items)
5. ACTIVITY_TYPE: What the user was doing
6. INSIGHTS: Any actionable insights or important information
7. CONFIDENCE: Your confidence level (0-1) in this analysis

Format your response as JSON."""

        # Save prompt
        prompt_file = pipeline_dir / "4_llm_prompt.txt"
        with open(prompt_file, 'w') as f:
            f.write(prompt)
        
        # Call GPT-OSS via Ollama
        llm_start = time.time()
        llm_response = self._call_ollama_llm(prompt, self.gpt_model)
        llm_time = time.time() - llm_start
        
        # Save LLM response
        llm_response_file = pipeline_dir / "5_llm_response.json"
        with open(llm_response_file, 'w') as f:
            json.dump(llm_response, f, indent=2)
        
        results['steps']['llm_analysis'] = {
            'model': self.gpt_model,
            'prompt_length': len(prompt),
            'processing_time': llm_time,
            'success': llm_response.get('success', False),
            'prompt_file': str(prompt_file),
            'response_file': str(llm_response_file)
        }
        
        logger.info(f"LLM analysis completed in {llm_time:.2f}s")
        
        # Calculate total pipeline time
        total_time = ocr_time + llm_time
        results['total_processing_time'] = total_time
        
        # Save complete results
        results_file = pipeline_dir / "pipeline_results.json"
        with open(results_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        logger.info(f"Pipeline 1 completed in {total_time:.2f}s total")
        
        return results
    
    def test_gemma_vision_pipeline(self, screenshot_path: str, test_name: str) -> Dict[str, Any]:
        """Test Pipeline 2: Screenshot → Gemma3 Analysis with image context"""
        logger.info("=" * 50)
        logger.info("Testing Pipeline 2: Gemma3:27b with Screenshot Context")
        logger.info("=" * 50)
        
        # Create pipeline directory
        pipeline_dir = self.run_dir / f"{test_name}_gemma3"
        pipeline_dir.mkdir(exist_ok=True)
        
        results = {
            'pipeline': 'Gemma3 Analysis',
            'test_name': test_name,
            'timestamp': datetime.now().isoformat(),
            'steps': {}
        }
        
        # Step 1: Load and prepare screenshot
        logger.info("Step 1: Loading screenshot and extracting basic info...")
        with Image.open(screenshot_path) as img:
            # Save copy in pipeline directory
            screenshot_copy = pipeline_dir / "1_screenshot.png"
            img.save(screenshot_copy)
            
            # Get image metadata
            img_width, img_height = img.size
            img_mode = img.mode
            
            results['steps']['screenshot'] = {
                'path': str(screenshot_copy),
                'absolute_path': str(Path(screenshot_path).absolute()),
                'size': img.size,
                'format': img.format,
                'mode': img_mode
            }
        
        # Step 2: Quick OCR for text extraction (optional context)
        logger.info("Step 2: Running quick OCR for text context...")
        ocr_start = time.time()
        
        try:
            with Image.open(screenshot_path) as img:
                ocr_result = self.easyocr_engine.extract_text_from_image(img)
                extracted_text = ocr_result.get('text', '')[:1000]  # First 1000 chars for context
        except Exception as e:
            logger.warning(f"Quick OCR failed: {e}")
            extracted_text = "OCR text extraction failed"
        
        ocr_time = time.time() - ocr_start
        
        # Step 3: Gemma3 Analysis with image context
        logger.info("Step 3: Running Gemma3:27b analysis with image context...")
        
        # Create comprehensive prompt with image path and context
        analysis_prompt = f"""I have a screenshot saved at: {Path(screenshot_path).absolute()}

Screenshot Information:
- Resolution: {img_width}x{img_height} pixels
- Format: PNG
- Mode: {img_mode}
- Location: {screenshot_copy}

Text detected in the screenshot (first 1000 characters):
{extracted_text}

Based on this screenshot context, please analyze what the user is doing and provide:

1. CONTENT_DESCRIPTION: Based on the detected text and image metadata, describe what content is likely visible
2. USER_ACTIVITY: What the user appears to be doing based on the text content
3. APPLICATION: What application(s) are likely being used (infer from text patterns)
4. TEXT_SUMMARY: Summarize the key text content detected
5. CATEGORY: Main category (work/learning/communication/entertainment/other)
6. SUBCATEGORY: Specific subcategory based on content
7. KEY_TOPICS: List of main topics or themes from the text (3-5 items)
8. INSIGHTS: Any actionable insights based on the detected content
9. CONFIDENCE: Your confidence level (0-1) in this analysis

Format your response as JSON with these exact keys."""

        # Save prompt
        prompt_file = pipeline_dir / "2_gemma_prompt.txt"
        with open(prompt_file, 'w') as f:
            f.write(analysis_prompt)
        
        # Call Gemma3:27b model
        analysis_start = time.time()
        
        # Use Gemma3:27b for analysis
        gemma_response = self._call_ollama_llm(analysis_prompt, self.gemma_model)
        
        analysis_time = time.time() - analysis_start
        
        # Save Gemma response
        gemma_response_file = pipeline_dir / "3_gemma_response.json"
        with open(gemma_response_file, 'w') as f:
            json.dump(gemma_response, f, indent=2)
        
        results['steps']['gemma_analysis'] = {
            'model': self.gemma_model,
            'ocr_extraction_time': ocr_time,
            'prompt_length': len(analysis_prompt),
            'processing_time': analysis_time,
            'total_time': ocr_time + analysis_time,
            'success': gemma_response.get('success', False),
            'prompt_file': str(prompt_file),
            'response_file': str(gemma_response_file)
        }
        
        logger.info(f"Gemma3 analysis completed in {analysis_time:.2f}s (OCR: {ocr_time:.2f}s)")
        
        # Calculate total pipeline time (OCR + Analysis)
        results['total_processing_time'] = ocr_time + analysis_time
        
        # Save complete results
        results_file = pipeline_dir / "pipeline_results.json"
        with open(results_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        logger.info(f"Pipeline 2 completed in {results['total_processing_time']:.2f}s total")
        
        return results
    
    def _call_ollama_llm(self, prompt: str, model: str) -> Dict[str, Any]:
        """Call Ollama LLM API"""
        try:
            # Use longer timeout for larger models like Gemma3:27b
            timeout = 180 if "27b" in model else 120
            logger.info(f"Calling {model} with timeout={timeout}s")
            
            response = requests.post(
                f"{self.ollama_base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.5,
                        "top_p": 0.9
                    }
                },
                timeout=timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'success': True,
                    'response': data.get('response', ''),
                    'model': model,
                    'total_duration': data.get('total_duration'),
                    'load_duration': data.get('load_duration'),
                    'eval_duration': data.get('eval_duration')
                }
            else:
                return {
                    'success': False,
                    'error': f"HTTP {response.status_code}: {response.text}",
                    'model': model
                }
                
        except Exception as e:
            logger.error(f"Error calling Ollama LLM: {e}")
            return {
                'success': False,
                'error': str(e),
                'model': model
            }
    
    def _call_ollama_vision(self, prompt: str, image_base64: str, model: str) -> Dict[str, Any]:
        """Call Ollama Vision model API"""
        try:
            # Ollama vision models expect images in a specific format
            response = requests.post(
                f"{self.ollama_base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "images": [image_base64],
                    "stream": False,
                    "options": {
                        "temperature": 0.5,
                        "top_p": 0.9
                    }
                },
                timeout=120  # Vision models may take longer
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'success': True,
                    'response': data.get('response', ''),
                    'model': model,
                    'total_duration': data.get('total_duration'),
                    'load_duration': data.get('load_duration'),
                    'eval_duration': data.get('eval_duration')
                }
            else:
                return {
                    'success': False,
                    'error': f"HTTP {response.status_code}: {response.text}",
                    'model': model
                }
                
        except Exception as e:
            logger.error(f"Error calling Ollama Vision: {e}")
            return {
                'success': False,
                'error': str(e),
                'model': model
            }
    
    def run_comparison_test(self, capture_mode: str = "full", test_name: str = "test"):
        """Run complete comparison test of both pipelines"""
        logger.info("=" * 70)
        logger.info("STARTING PIPELINE COMPARISON TEST")
        logger.info("=" * 70)
        
        # Step 1: Capture screenshot
        capture_result = self.capture_screenshot(capture_mode)
        
        if not capture_result or not capture_result.get('success'):
            logger.error("Failed to capture screenshot")
            return None
        
        screenshot_path = capture_result['file_path']
        logger.info(f"Screenshot saved: {screenshot_path}")
        
        # Save capture metadata
        capture_meta_file = self.run_dir / "capture_metadata.json"
        with open(capture_meta_file, 'w') as f:
            json.dump(capture_result, f, indent=2)
        
        # Test both pipelines
        results = {
            'test_name': test_name,
            'capture_mode': capture_mode,
            'screenshot_path': screenshot_path,
            'capture_time': capture_result['capture_time'],
            'timestamp': datetime.now().isoformat(),
            'pipelines': {}
        }
        
        # Pipeline 1: PaddleOCR + GPT-OSS
        paddle_results = self.test_paddle_gpt_pipeline(screenshot_path, test_name)
        results['pipelines']['paddle_gpt'] = paddle_results
        
        # Pipeline 2: Gemma3 Analysis
        gemma_results = self.test_gemma_vision_pipeline(screenshot_path, test_name)
        results['pipelines']['gemma3'] = gemma_results
        
        # Compare results
        comparison = self.compare_pipelines(paddle_results, gemma_results)
        results['comparison'] = comparison
        
        # Save final comparison results
        comparison_file = self.run_dir / "comparison_results.json"
        with open(comparison_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        # Generate summary report
        self.generate_summary_report(results)
        
        logger.info("=" * 70)
        logger.info("PIPELINE COMPARISON TEST COMPLETED")
        logger.info(f"Results saved in: {self.run_dir}")
        logger.info("=" * 70)
        
        return results
    
    def compare_pipelines(self, paddle_results: Dict, gemma_results: Dict) -> Dict[str, Any]:
        """Compare the results from both pipelines"""
        comparison = {
            'performance': {
                'paddle_gpt_time': paddle_results['total_processing_time'],
                'gemma3_time': gemma_results['total_processing_time'],
                'time_difference': paddle_results['total_processing_time'] - gemma_results['total_processing_time'],
                'faster_pipeline': 'Gemma3' if gemma_results['total_processing_time'] < paddle_results['total_processing_time'] else 'PaddleOCR + GPT-OSS',
                'speed_improvement_percent': abs((paddle_results['total_processing_time'] - gemma_results['total_processing_time']) / paddle_results['total_processing_time'] * 100)
            },
            'success_rates': {
                'paddle_gpt': {
                    'ocr_success': paddle_results['steps']['ocr']['success'],
                    'llm_success': paddle_results['steps']['llm_analysis']['success']
                },
                'gemma3': {
                    'analysis_success': gemma_results['steps']['gemma_analysis']['success'],
                    'ocr_time': gemma_results['steps']['gemma_analysis'].get('ocr_extraction_time', 0)
                }
            }
        }
        
        return comparison
    
    def generate_summary_report(self, results: Dict):
        """Generate a human-readable summary report"""
        report_file = self.run_dir / "SUMMARY_REPORT.md"
        
        with open(report_file, 'w') as f:
            f.write("# Pipeline Comparison Test Report\n\n")
            f.write(f"**Test Date:** {results['timestamp']}\n")
            f.write(f"**Test Name:** {results['test_name']}\n")
            f.write(f"**Capture Mode:** {results['capture_mode']}\n\n")
            
            f.write("## Performance Summary\n\n")
            comp = results['comparison']['performance']
            f.write(f"- **PaddleOCR + GPT-OSS:** {comp['paddle_gpt_time']:.2f} seconds\n")
            f.write(f"- **Gemma3:27b:** {comp['gemma3_time']:.2f} seconds\n")
            f.write(f"- **Faster Pipeline:** {comp['faster_pipeline']}\n")
            f.write(f"- **Speed Improvement:** {comp['speed_improvement_percent']:.1f}%\n\n")
            
            f.write("## Pipeline 1: PaddleOCR + GPT-OSS\n\n")
            paddle = results['pipelines']['paddle_gpt']
            f.write(f"- **OCR Engine:** {paddle['steps']['ocr']['engine']}\n")
            f.write(f"- **OCR Time:** {paddle['steps']['ocr']['processing_time']:.2f}s\n")
            f.write(f"- **Text Extracted:** {paddle['steps']['ocr']['text_length']} characters\n")
            f.write(f"- **LLM Model:** {paddle['steps']['llm_analysis']['model']}\n")
            f.write(f"- **LLM Time:** {paddle['steps']['llm_analysis']['processing_time']:.2f}s\n\n")
            
            f.write("## Pipeline 2: Gemma3:27b with Context\n\n")
            gemma = results['pipelines']['gemma3']
            f.write(f"- **Model:** {gemma['steps']['gemma_analysis']['model']}\n")
            f.write(f"- **OCR Time:** {gemma['steps']['gemma_analysis']['ocr_extraction_time']:.2f}s\n")
            f.write(f"- **Analysis Time:** {gemma['steps']['gemma_analysis']['processing_time']:.2f}s\n")
            f.write(f"- **Total Time:** {gemma['steps']['gemma_analysis']['total_time']:.2f}s\n\n")
            
            f.write("## Files Generated\n\n")
            f.write(f"All test files are saved in: `{self.run_dir}`\n\n")
            f.write("- `capture_metadata.json` - Screenshot capture details\n")
            f.write("- `comparison_results.json` - Complete test results\n")
            f.write("- `[test_name]_paddle_gpt/` - PaddleOCR + GPT-OSS pipeline files\n")
            f.write("- `[test_name]_gemma3/` - Gemma3:27b analysis pipeline files\n")
        
        logger.info(f"Summary report saved: {report_file}")


def main():
    """Main test execution"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Compare OCR+LLM vs Vision pipelines")
    parser.add_argument('--mode', choices=['full', 'window', 'selection'], 
                       default='full', help='Screenshot capture mode')
    parser.add_argument('--name', default='test', help='Test name for organization')
    parser.add_argument('--docker-check', action='store_true', 
                       help='Check if Docker PaddleOCR is available')
    
    args = parser.parse_args()
    
    # Initialize comparison
    comparison = PipelineComparison()
    
    # Check Docker PaddleOCR availability if requested
    if args.docker_check:
        logger.info("Checking Docker PaddleOCR service...")
        health = comparison.paddle_engine.check_service_health()
        logger.info(f"Docker PaddleOCR status: {health}")
        
        if health['status'] != 'healthy':
            logger.warning("Docker PaddleOCR not available. Will use EasyOCR as fallback.")
            logger.info("To enable Docker PaddleOCR:")
            logger.info("1. cd backend/docker/paddleocr")
            logger.info("2. ./build_and_run.sh")
    
    # Run comparison test
    logger.info(f"Starting pipeline comparison test: {args.name}")
    results = comparison.run_comparison_test(
        capture_mode=args.mode,
        test_name=args.name
    )
    
    if results:
        logger.info("Test completed successfully!")
        logger.info(f"Results directory: {comparison.run_dir}")
    else:
        logger.error("Test failed!")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

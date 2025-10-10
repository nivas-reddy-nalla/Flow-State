#!/usr/bin/env python3
"""
OCR Engine Comparison Test: EasyOCR Baseline
Testing framework for OCR engines with GPT-OSS analysis
Note: PaddleOCR support removed - use dots.ocr instead
"""

import os
import sys
import json
import time
import base64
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
from ocr.main.engine import OCREngine
import requests


class OCRComparison:
    """Compare OCR engine performance with GPT-OSS analysis"""
    
    def __init__(self, test_dir: str = "pipeline_tests"):
        """Initialize OCR comparison test"""
        self.test_dir = Path(test_dir)
        self.test_dir.mkdir(exist_ok=True)
        
        # Create timestamped test run directory
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.run_dir = self.test_dir / f"ocr_comparison_{timestamp}"
        self.run_dir.mkdir(exist_ok=True)
        
        # Initialize components
        self.capture_engine = MacOSCaptureEngine()
        self.easyocr_engine = OCREngine()
        
        # Ollama configuration
        self.ollama_base_url = "http://localhost:11434"
        self.gpt_model = "gpt-oss:20b"
        
        logger.info(f"OCR comparison initialized. Test directory: {self.run_dir}")
    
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
    
    # PaddleOCR support removed - use dots.ocr instead
    # See Phase 2 of the modernization plan for dots.ocr integration
    
    def test_easyocr_pipeline(self, screenshot_path: str, test_name: str) -> Dict[str, Any]:
        """Test EasyOCR + GPT-OSS pipeline"""
        logger.info("=" * 50)
        logger.info("Testing EasyOCR + GPT-OSS Pipeline")
        logger.info("=" * 50)
        
        # Create pipeline directory
        pipeline_dir = self.run_dir / f"{test_name}_easyocr_gpt"
        pipeline_dir.mkdir(exist_ok=True)
        
        results = {
            'pipeline': 'EasyOCR + GPT-OSS',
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
            
            results['steps']['screenshot'] = {
                'path': str(screenshot_copy.relative_to(self.test_dir)),
                'size': img.size,
                'format': img.format
            }
        
        # Step 2: EasyOCR processing
        logger.info("Step 2: Running EasyOCR...")
        ocr_start = time.time()
        
        with Image.open(screenshot_path) as img:
            ocr_result = self.easyocr_engine.extract_text_from_image(img)
            ocr_result = {
                'success': True,
                'text': ocr_result.get('text', ''),
                'processing_time': time.time() - ocr_start,
                'engine': 'EasyOCR'
            }
        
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
            'engine': 'EasyOCR',
            'success': ocr_result.get('success', False),
            'processing_time': ocr_time,
            'text_length': len(extracted_text),
            'output_file': str(ocr_output_file.relative_to(self.test_dir)),
            'text_file': str(text_file.relative_to(self.test_dir))
        }
        
        logger.info(f"OCR completed in {ocr_time:.2f}s, extracted {len(extracted_text)} characters")
        
        # Step 3: GPT-OSS Analysis (same as PaddleOCR pipeline for fair comparison)
        logger.info("Step 3: Running GPT-OSS analysis...")
        
        # Create prompt for analysis
        prompt = self._create_analysis_prompt(extracted_text)
        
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
            'prompt_file': str(prompt_file.relative_to(self.test_dir)),
            'response_file': str(llm_response_file.relative_to(self.test_dir))
        }
        
        logger.info(f"LLM analysis completed in {llm_time:.2f}s")
        
        # Calculate total pipeline time
        total_time = ocr_time + llm_time
        results['total_processing_time'] = total_time
        
        # Save complete results
        results_file = pipeline_dir / "pipeline_results.json"
        with open(results_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        logger.info(f"Pipeline completed in {total_time:.2f}s total")
        
        return results
    
    def _create_analysis_prompt(self, extracted_text: str) -> str:
        """Create a standardized prompt for GPT-OSS analysis"""
        return f"""Analyze this extracted text from a screenshot and provide structured insights.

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
    
    def _call_ollama_llm(self, prompt: str, model: str) -> Dict[str, Any]:
        """Call Ollama LLM API"""
        try:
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
                timeout=120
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
    
    def run_comparison_test(self, capture_mode: str = "full", test_name: str = "test"):
        """Run complete comparison test of both OCR engines"""
        logger.info("=" * 70)
        logger.info("STARTING OCR ENGINE COMPARISON TEST")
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
        paddle_results = self.test_paddleocr_pipeline(screenshot_path, test_name)
        results['pipelines']['paddle_gpt'] = paddle_results
        
        # Pipeline 2: EasyOCR + GPT-OSS
        easyocr_results = self.test_easyocr_pipeline(screenshot_path, test_name)
        results['pipelines']['easyocr_gpt'] = easyocr_results
        
        # Compare results
        comparison = self.compare_pipelines(paddle_results, easyocr_results)
        results['comparison'] = comparison
        
        # Save final comparison results
        comparison_file = self.run_dir / "comparison_results.json"
        with open(comparison_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        # Generate summary report
        self.generate_summary_report(results)
        
        logger.info("=" * 70)
        logger.info("OCR COMPARISON TEST COMPLETED")
        logger.info(f"Results saved in: {self.run_dir}")
        logger.info("=" * 70)
        
        return results
    
    def compare_pipelines(self, paddle_results: Dict, easyocr_results: Dict) -> Dict[str, Any]:
        """Compare the results from both OCR pipelines"""
        comparison = {
            'performance': {
                'paddle_total_time': paddle_results['total_processing_time'],
                'easyocr_total_time': easyocr_results['total_processing_time'],
                'paddle_ocr_time': paddle_results['steps']['ocr']['processing_time'],
                'easyocr_ocr_time': easyocr_results['steps']['ocr']['processing_time'],
                'time_difference': paddle_results['total_processing_time'] - easyocr_results['total_processing_time'],
                'faster_pipeline': 'PaddleOCR' if paddle_results['total_processing_time'] < easyocr_results['total_processing_time'] else 'EasyOCR',
                'ocr_speed_improvement': abs((paddle_results['steps']['ocr']['processing_time'] - easyocr_results['steps']['ocr']['processing_time']) / easyocr_results['steps']['ocr']['processing_time'] * 100)
            },
            'text_extraction': {
                'paddle_text_length': paddle_results['steps']['ocr']['text_length'],
                'easyocr_text_length': easyocr_results['steps']['ocr']['text_length'],
                'text_difference': abs(paddle_results['steps']['ocr']['text_length'] - easyocr_results['steps']['ocr']['text_length'])
            },
            'engine_used': {
                'paddle': paddle_results['steps']['ocr']['engine'],
                'easyocr': easyocr_results['steps']['ocr']['engine']
            }
        }
        
        return comparison
    
    def generate_summary_report(self, results: Dict):
        """Generate a human-readable summary report"""
        report_file = self.run_dir / "SUMMARY_REPORT.md"
        
        with open(report_file, 'w') as f:
            f.write("# OCR Engine Comparison Test Report\n\n")
            f.write(f"**Test Date:** {results['timestamp']}\n")
            f.write(f"**Test Name:** {results['test_name']}\n")
            f.write(f"**Capture Mode:** {results['capture_mode']}\n")
            f.write(f"**Capture Time:** {results['capture_time']:.3f}s\n\n")
            
            f.write("## Performance Summary\n\n")
            comp = results['comparison']['performance']
            f.write(f"### Total Pipeline Time\n")
            f.write(f"- **PaddleOCR + GPT-OSS:** {comp['paddle_total_time']:.2f} seconds\n")
            f.write(f"- **EasyOCR + GPT-OSS:** {comp['easyocr_total_time']:.2f} seconds\n")
            f.write(f"- **Faster Pipeline:** {comp['faster_pipeline']}\n")
            f.write(f"- **Time Difference:** {abs(comp['time_difference']):.2f} seconds\n\n")
            
            f.write(f"### OCR Processing Time\n")
            f.write(f"- **PaddleOCR:** {comp['paddle_ocr_time']:.2f} seconds\n")
            f.write(f"- **EasyOCR:** {comp['easyocr_ocr_time']:.2f} seconds\n")
            f.write(f"- **OCR Speed Improvement:** {comp['ocr_speed_improvement']:.1f}%\n\n")
            
            f.write("## Text Extraction Comparison\n\n")
            text_comp = results['comparison']['text_extraction']
            f.write(f"- **PaddleOCR Text Length:** {text_comp['paddle_text_length']} characters\n")
            f.write(f"- **EasyOCR Text Length:** {text_comp['easyocr_text_length']} characters\n")
            f.write(f"- **Text Difference:** {text_comp['text_difference']} characters\n\n")
            
            f.write("## Engine Configuration\n\n")
            engines = results['comparison']['engine_used']
            f.write(f"- **PaddleOCR:** {engines['paddle']}\n")
            f.write(f"- **EasyOCR:** {engines['easyocr']}\n\n")
            
            # Pipeline details
            f.write("## Pipeline 1: PaddleOCR + GPT-OSS\n\n")
            paddle = results['pipelines']['paddle_gpt']
            f.write(f"- **OCR Engine:** {paddle['steps']['ocr']['engine']}\n")
            f.write(f"- **OCR Time:** {paddle['steps']['ocr']['processing_time']:.2f}s\n")
            f.write(f"- **Text Extracted:** {paddle['steps']['ocr']['text_length']} characters\n")
            f.write(f"- **LLM Model:** {paddle['steps']['llm_analysis']['model']}\n")
            f.write(f"- **LLM Time:** {paddle['steps']['llm_analysis']['processing_time']:.2f}s\n")
            f.write(f"- **Total Time:** {paddle['total_processing_time']:.2f}s\n\n")
            
            f.write("## Pipeline 2: EasyOCR + GPT-OSS\n\n")
            easyocr = results['pipelines']['easyocr_gpt']
            f.write(f"- **OCR Engine:** {easyocr['steps']['ocr']['engine']}\n")
            f.write(f"- **OCR Time:** {easyocr['steps']['ocr']['processing_time']:.2f}s\n")
            f.write(f"- **Text Extracted:** {easyocr['steps']['ocr']['text_length']} characters\n")
            f.write(f"- **LLM Model:** {easyocr['steps']['llm_analysis']['model']}\n")
            f.write(f"- **LLM Time:** {easyocr['steps']['llm_analysis']['processing_time']:.2f}s\n")
            f.write(f"- **Total Time:** {easyocr['total_processing_time']:.2f}s\n\n")
            
            f.write("## Files Generated\n\n")
            f.write(f"All test files are saved in: `{self.run_dir}`\n\n")
            f.write("- `capture_metadata.json` - Screenshot capture details\n")
            f.write("- `comparison_results.json` - Complete test results\n")
            f.write("- `[test_name]_paddle_gpt/` - PaddleOCR + GPT-OSS pipeline files\n")
            f.write("- `[test_name]_easyocr_gpt/` - EasyOCR + GPT-OSS pipeline files\n\n")
            
            f.write("## Recommendations\n\n")
            if comp['faster_pipeline'] == 'PaddleOCR':
                f.write("✅ **PaddleOCR is faster** - Consider using Docker PaddleOCR for production\n")
                f.write("- To enable: `cd backend/docker/paddleocr && ./build_and_run.sh`\n")
            else:
                f.write("⚠️ **EasyOCR is currently faster** - Check if Docker PaddleOCR is running\n")
                f.write("- PaddleOCR may be falling back to EasyOCR if Docker service is not available\n")
        
        logger.info(f"Summary report saved: {report_file}")


def main():
    """Main test execution"""
    import argparse
    
    parser = argparse.ArgumentParser(description="EasyOCR baseline test with GPT-OSS")
    parser.add_argument('--mode', choices=['full', 'window', 'selection'], 
                       default='full', help='Screenshot capture mode')
    parser.add_argument('--name', default='ocr_test', help='Test name for organization')
    
    args = parser.parse_args()
    
    # Initialize test
    comparison = OCRComparison()
    
    # Run test
    logger.info(f"Starting EasyOCR baseline test: {args.name}")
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

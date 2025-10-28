#!/usr/bin/env python3
"""
EasyOCR + BitNet.cpp Integration Test

Tests the complete pipeline:
1. macOS native screenshot capture
2. EasyOCR text extraction
3. BitNet.cpp categorization (primary) or Ollama fallback
4. BitNet.cpp insight generation or Ollama fallback
5. Performance benchmarking
"""

import sys
import time
import asyncio
import json
from pathlib import Path
from typing import Dict, Any
from datetime import datetime
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))

from capture.macos_capture import MacOSCaptureEngine
from ocr.main.engine import OCREngine
from processor.engines.bitnet_cpp_engine import BitNetCppEngine

class BitNetEasyOCRTest:
    """Complete pipeline test for EasyOCR + BitNet integration"""
    
    def __init__(self):
        print("Initializing test components...")
        self.capture = MacOSCaptureEngine()
        self.easyocr = OCREngine()
        self.bitnet = BitNetCppEngine()
        self.results = []
    
    def run_complete_test(self, num_iterations: int = 1) -> Dict[str, Any]:
        """Run complete pipeline test"""
        print(f"\n{'=' * 80}")
        print("FlowState EasyOCR + BitNet Integration Test")
        print(f"{'=' * 80}\n")
        
        # Display engine status
        health = self.bitnet.check_health()
        print(f"BitNet Status: {'✅ Available' if health['bitnet_available'] else '⚠️  Fallback Mode'}")
        print(f"Model: {health['model_path'] if health['bitnet_available'] else health['fallback_model']}")
        print(f"\n{'─' * 80}\n")
        
        for i in range(num_iterations):
            if num_iterations > 1:
                print(f"\nIteration {i+1}/{num_iterations}")
                print(f"{'─' * 80}\n")
            
            result = self._run_single_iteration()
            self.results.append(result)
            
            # Display results
            self._display_iteration_results(result)
            
            if num_iterations > 1 and i < num_iterations - 1:
                time.sleep(2)  # Brief pause between iterations
        
        # Display summary
        if num_iterations > 1:
            self._display_summary()
        
        return self._generate_report()
    
    def _run_single_iteration(self) -> Dict[str, Any]:
        """Run a single test iteration"""
        result = {
            'timestamp': datetime.now().isoformat(),
            'success': False,
            'timings': {},
            'errors': []
        }
        
        try:
            # 1. Capture screenshot
            print("📸 Capturing screenshot...")
            capture_start = time.time()
            capture_result = asyncio.run(self.capture.capture_full_screen())
            result['timings']['capture'] = time.time() - capture_start
            
            if not capture_result.success:
                result['errors'].append(f"Capture failed: {capture_result.error}")
                return result
            
            print(f"   ✓ Captured in {result['timings']['capture']:.3f}s")
            result['screenshot_path'] = capture_result.file_path
            
            # 2. Extract text with EasyOCR
            print("\n🔍 Extracting text with EasyOCR...")
            ocr_start = time.time()
            # Load image from file path
            image = Image.open(capture_result.file_path)
            ocr_result = self.easyocr.extract_text_from_image(image)
            result['timings']['ocr'] = time.time() - ocr_start
            
            # Check for OCR errors (OCR engine returns 'error' key on failure, not 'success' key)
            if 'error' in ocr_result:
                result['errors'].append(f"OCR failed: {ocr_result.get('error')}")
                return result
            
            text = ocr_result.get('text', '')
            result['text_length'] = len(text)
            result['text_sample'] = text[:200] if text else "No text extracted"
            
            print(f"   ✓ Extracted {len(text)} characters in {result['timings']['ocr']:.3f}s")
            print(f"   Sample: {result['text_sample'][:80]}...")
            
            # 3. Categorize with BitNet/Ollama
            print("\n⚡ Categorizing activity...")
            cat_start = time.time()
            cat_result = self.bitnet.categorize_activity(text)
            result['timings']['categorization'] = cat_result.get('processing_time', time.time() - cat_start)
            
            result['category'] = cat_result.get('category', 'unknown')
            result['confidence'] = cat_result.get('confidence', 0.0)
            result['categorization_engine'] = cat_result.get('engine', 'unknown')
            
            print(f"   ✓ Category: {result['category']} ({result['confidence']:.2f} confidence)")
            print(f"   ✓ Time: {result['timings']['categorization']:.3f}s")
            print(f"   ✓ Engine: {result['categorization_engine']}")
            
            # 4. Generate insights with BitNet/Ollama
            print("\n💡 Generating insights...")
            insight_start = time.time()
            insight_result = self.bitnet.generate_insights(text)
            result['timings']['insights'] = insight_result.get('processing_time', time.time() - insight_start)
            
            if insight_result.get('success'):
                result['insights'] = insight_result.get('analysis', '')
                result['insights_engine'] = insight_result.get('engine', 'unknown')
                
                print(f"   ✓ Generated {len(result['insights'])} characters")
                print(f"   ✓ Time: {result['timings']['insights']:.3f}s")
                print(f"   ✓ Engine: {result['insights_engine']}")
                print(f"\n   Preview: {result['insights'][:150]}...")
            else:
                result['errors'].append(f"Insight generation failed: {insight_result.get('error')}")
                print(f"   ✗ Failed: {insight_result.get('error')}")
            
            # Calculate total time
            result['timings']['total'] = sum([
                result['timings'].get('capture', 0),
                result['timings'].get('ocr', 0),
                result['timings'].get('categorization', 0),
                result['timings'].get('insights', 0)
            ])
            
            result['success'] = True
            
        except Exception as e:
            result['errors'].append(f"Test failed: {str(e)}")
            print(f"\n❌ Error: {str(e)}")
        
        return result
    
    def _display_iteration_results(self, result: Dict[str, Any]):
        """Display results for a single iteration"""
        print(f"\n{'─' * 80}")
        print("⏱️  TIMING SUMMARY")
        print(f"{'─' * 80}")
        
        timings = result.get('timings', {})
        print(f"  Capture:        {timings.get('capture', 0):.3f}s")
        print(f"  OCR (EasyOCR):  {timings.get('ocr', 0):.3f}s")
        print(f"  Categorization: {timings.get('categorization', 0):.3f}s")
        print(f"  Insights:       {timings.get('insights', 0):.3f}s")
        print(f"  {'─' * 38}")
        print(f"  TOTAL:          {timings.get('total', 0):.3f}s")
        
        if result.get('errors'):
            print(f"\n⚠️  ERRORS:")
            for error in result['errors']:
                print(f"  - {error}")
    
    def _display_summary(self):
        """Display summary of all iterations"""
        successful = [r for r in self.results if r.get('success')]
        
        if not successful:
            print("\n❌ No successful iterations")
            return
        
        print(f"\n{'=' * 80}")
        print(f"📊 SUMMARY ({len(successful)} successful iterations)")
        print(f"{'=' * 80}\n")
        
        # Calculate averages
        avg_capture = sum(r['timings']['capture'] for r in successful) / len(successful)
        avg_ocr = sum(r['timings']['ocr'] for r in successful) / len(successful)
        avg_cat = sum(r['timings']['categorization'] for r in successful) / len(successful)
        avg_insights = sum(r['timings']['insights'] for r in successful) / len(successful)
        avg_total = sum(r['timings']['total'] for r in successful) / len(successful)
        
        print(f"Average Timings:")
        print(f"  Capture:        {avg_capture:.3f}s")
        print(f"  OCR (EasyOCR):  {avg_ocr:.3f}s")
        print(f"  Categorization: {avg_cat:.3f}s")
        print(f"  Insights:       {avg_insights:.3f}s")
        print(f"  {'─' * 38}")
        print(f"  TOTAL:          {avg_total:.3f}s")
    
    def _generate_report(self) -> Dict[str, Any]:
        """Generate final report"""
        successful = [r for r in self.results if r.get('success')]
        
        return {
            'test_name': 'EasyOCR + BitNet Integration',
            'timestamp': datetime.now().isoformat(),
            'total_iterations': len(self.results),
            'successful_iterations': len(successful),
            'engine_info': self.bitnet.check_health(),
            'results': self.results,
            'summary': {
                'avg_capture_time': sum(r['timings']['capture'] for r in successful) / len(successful) if successful else 0,
                'avg_ocr_time': sum(r['timings']['ocr'] for r in successful) / len(successful) if successful else 0,
                'avg_categorization_time': sum(r['timings']['categorization'] for r in successful) / len(successful) if successful else 0,
                'avg_insights_time': sum(r['timings']['insights'] for r in successful) / len(successful) if successful else 0,
                'avg_total_time': sum(r['timings']['total'] for r in successful) / len(successful) if successful else 0,
            }
        }
    
    def save_report(self, filename: str = None):
        """Save test report to file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"/Users/nivasreddy.n/Desktop/FlowState/backend/tests/bitnet_easyocr_test_{timestamp}.json"
        
        report = self._generate_report()
        
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n📄 Report saved to: {filename}")
        return filename

def main():
    """Main test execution"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Test EasyOCR + BitNet integration')
    parser.add_argument('-n', '--iterations', type=int, default=1, help='Number of test iterations')
    parser.add_argument('--save', action='store_true', help='Save report to file')
    
    args = parser.parse_args()
    
    test = BitNetEasyOCRTest()
    test.run_complete_test(num_iterations=args.iterations)
    
    if args.save:
        test.save_report()
    
    print(f"\n{'=' * 80}")
    print("✅ Test complete!")
    print(f"{'=' * 80}\n")

if __name__ == "__main__":
    main()


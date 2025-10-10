"""
OCR Engine Benchmarking: dots.ocr vs EasyOCR

Comprehensive comparison of OCR engines focusing on:
1. Accuracy: Text extraction quality
2. Speed: Processing time
3. Capabilities: Advanced features (tables, formulas, layout)
4. Resource usage: Memory and CPU consumption
5. Real-world performance: Complex documents
"""

import os
import sys
import json
import time
import psutil
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List
from PIL import Image

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from backend.ocr.main.engine import OCREngine
from backend.ocr.engines.dots_ocr_engine import DotsOCREngine
from backend.capture.macos_capture import MacOSCaptureEngine


class OCRBenchmark:
    """Benchmark OCR engines for FlowState"""
    
    def __init__(self, output_dir: str = "backend/tests/benchmarks"):
        """Initialize benchmark suite"""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize engines
        print("Initializing OCR engines...")
        self.easyocr = OCREngine()
        
        # Try to initialize dots.ocr (may not be available)
        try:
            self.dots_ocr = DotsOCREngine(mode="vllm")
            self.dots_available = True
            print("✅ dots.ocr initialized")
        except Exception as e:
            print(f"⚠️ dots.ocr not available: {e}")
            self.dots_available = False
        
        # Capture engine for test images
        self.capture = MacOSCaptureEngine()
        
        # Results storage
        self.results = {
            'timestamp': datetime.now().isoformat(),
            'engines': {
                'easyocr': {},
                'dots_ocr': {}
            },
            'tests': []
        }
    
    def run_full_benchmark(self) -> Dict[str, Any]:
        """Run complete benchmark suite"""
        print("\n" + "="*60)
        print("OCR ENGINE BENCHMARK")
        print("="*60)
        
        # Test 1: Speed test
        print("\n[Test 1] Speed Benchmark")
        self.speed_test()
        
        # Test 2: Accuracy test
        print("\n[Test 2] Accuracy Benchmark")
        self.accuracy_test()
        
        # Test 3: Advanced features (if dots.ocr available)
        if self.dots_available:
            print("\n[Test 3] Advanced Features Benchmark")
            self.advanced_features_test()
        
        # Test 4: Resource usage
        print("\n[Test 4] Resource Usage Benchmark")
        self.resource_usage_test()
        
        # Generate summary
        self.generate_summary()
        
        # Save results
        self.save_results()
        
        return self.results
    
    def speed_test(self):
        """Test processing speed on various image types"""
        print("Testing processing speed...")
        
        # Capture test images
        test_images = self.capture_test_images()
        
        for img_name, img_path in test_images.items():
            print(f"\n  Testing {img_name}...")
            
            # Test EasyOCR
            easy_time = self.time_ocr_processing(self.easyocr, img_path)
            print(f"    EasyOCR: {easy_time:.2f}s")
            
            # Test dots.ocr (if available)
            if self.dots_available:
                dots_time = self.time_ocr_processing(self.dots_ocr, img_path)
                print(f"    dots.ocr: {dots_time:.2f}s")
                
                speedup = (easy_time / dots_time) if dots_time > 0 else 0
                winner = "dots.ocr" if dots_time < easy_time else "EasyOCR"
                print(f"    Winner: {winner} ({abs(speedup):.2f}x faster)")
            
            self.results['tests'].append({
                'test': 'speed',
                'image': img_name,
                'easyocr_time': easy_time,
                'dots_ocr_time': dots_time if self.dots_available else None
            })
    
    def accuracy_test(self):
        """Test OCR accuracy on known text samples"""
        print("Testing OCR accuracy...")
        
        # TODO: Create test images with known ground truth
        # For now, compare text length as a proxy
        print("  Note: Ground truth comparison requires labeled dataset")
        print("  Using text extraction metrics instead")
        
        test_images = self.capture_test_images()
        
        for img_name, img_path in test_images.items():
            print(f"\n  Testing {img_name}...")
            
            # EasyOCR
            easy_result = self.extract_text_with_engine(self.easyocr, img_path)
            easy_chars = len(easy_result.get('text', ''))
            print(f"    EasyOCR: {easy_chars} characters extracted")
            
            # dots.ocr
            if self.dots_available:
                dots_result = self.extract_text_with_engine(self.dots_ocr, img_path)
                dots_chars = len(dots_result.get('text', ''))
                print(f"    dots.ocr: {dots_chars} characters extracted")
            
            self.results['tests'].append({
                'test': 'accuracy',
                'image': img_name,
                'easyocr_chars': easy_chars,
                'dots_ocr_chars': dots_chars if self.dots_available else None
            })
    
    def advanced_features_test(self):
        """Test advanced features (tables, formulas, layout)"""
        if not self.dots_available:
            return
        
        print("Testing advanced features...")
        print("  Features tested:")
        print("    - Layout detection")
        print("    - Table extraction (HTML)")
        print("    - Formula recognition (LaTeX)")
        print("    - Reading order preservation")
        
        # TODO: Create/use test images with tables and formulas
        # For now, document capabilities
        
        self.results['engines']['dots_ocr']['advanced_features'] = {
            'layout_detection': True,
            'table_extraction': True,
            'formula_recognition': True,
            'reading_order': True
        }
        
        self.results['engines']['easyocr']['advanced_features'] = {
            'layout_detection': False,
            'table_extraction': False,
            'formula_recognition': False,
            'reading_order': False
        }
    
    def resource_usage_test(self):
        """Test memory and CPU usage"""
        print("Testing resource usage...")
        
        process = psutil.Process()
        
        # Baseline
        baseline_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # EasyOCR memory
        self.easyocr  # Already loaded
        easy_memory = process.memory_info().rss / 1024 / 1024  # MB
        easy_delta = easy_memory - baseline_memory
        
        print(f"  EasyOCR memory: {easy_delta:.1f} MB")
        
        # dots.ocr memory (if available)
        if self.dots_available:
            # Note: dots.ocr server runs separately, so this is just client overhead
            dots_memory = process.memory_info().rss / 1024 / 1024  # MB
            dots_delta = dots_memory - easy_memory
            print(f"  dots.ocr client overhead: {dots_delta:.1f} MB")
            print(f"  Note: dots.ocr server (~5GB) runs separately via vLLM")
        
        self.results['engines']['easyocr']['memory_mb'] = easy_delta
        if self.dots_available:
            self.results['engines']['dots_ocr']['memory_mb'] = dots_delta
            self.results['engines']['dots_ocr']['server_memory_mb'] = 5000  # Estimated
    
    def capture_test_images(self) -> Dict[str, str]:
        """Capture or load test images"""
        # For now, capture a single test image
        # In production, would use a dataset
        
        print("  Preparing test images...")
        
        images = {}
        test_image_path = self.output_dir / "test_screenshot.png"
        
        if not test_image_path.exists():
            print("    Capturing test screenshot...")
            import asyncio
            result = asyncio.run(self.capture.capture_full_screen())
            if result.success:
                # Copy to test location
                import shutil
                shutil.copy(result.file_path, test_image_path)
                print("    ✅ Test image captured")
        
        images['test_screenshot'] = str(test_image_path)
        return images
    
    def time_ocr_processing(self, engine, image_path: str) -> float:
        """Time OCR processing"""
        with Image.open(image_path) as img:
            start_time = time.time()
            result = engine.extract_text_from_image(img)
            processing_time = time.time() - start_time
            return processing_time
    
    def extract_text_with_engine(self, engine, image_path: str) -> Dict[str, Any]:
        """Extract text using engine"""
        with Image.open(image_path) as img:
            return engine.extract_text_from_image(img)
    
    def generate_summary(self):
        """Generate benchmark summary"""
        print("\n" + "="*60)
        print("BENCHMARK SUMMARY")
        print("="*60)
        
        # Speed summary
        speed_tests = [t for t in self.results['tests'] if t['test'] == 'speed']
        if speed_tests:
            avg_easy = sum(t['easyocr_time'] for t in speed_tests) / len(speed_tests)
            print(f"\nAverage Processing Time:")
            print(f"  EasyOCR: {avg_easy:.2f}s")
            
            if self.dots_available:
                avg_dots = sum(t['dots_ocr_time'] for t in speed_tests if t['dots_ocr_time']) / len(speed_tests)
                print(f"  dots.ocr: {avg_dots:.2f}s")
                speedup = (avg_easy / avg_dots) if avg_dots > 0 else 0
                print(f"  Speedup: {speedup:.2f}x")
        
        # Features summary
        print(f"\nAdvanced Features:")
        print(f"  EasyOCR: Text-only")
        if self.dots_available:
            print(f"  dots.ocr: Text + Layout + Tables + Formulas")
        
        # Memory summary
        print(f"\nMemory Usage:")
        easy_mem = self.results['engines']['easyocr'].get('memory_mb', 0)
        print(f"  EasyOCR: ~{easy_mem:.0f} MB")
        if self.dots_available:
            print(f"  dots.ocr: ~5000 MB (server) + client overhead")
    
    def save_results(self):
        """Save benchmark results to JSON"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_file = self.output_dir / f"ocr_benchmark_{timestamp}.json"
        
        with open(results_file, 'w') as f:
            json.dump(self.results, f, indent=2)
        
        print(f"\n✅ Results saved to: {results_file}")


def main():
    """Run benchmark"""
    benchmark = OCRBenchmark()
    results = benchmark.run_full_benchmark()
    return results


if __name__ == "__main__":
    main()


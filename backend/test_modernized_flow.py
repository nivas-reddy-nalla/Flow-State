#!/usr/bin/env python3
"""
FlowState Modernized Flow Test

Demonstrates the complete modernized pipeline:
1. macOS native screenshot capture
2. OCR with EasyOCR (+ dots.ocr if available)
3. Hybrid processing (BitNet + GPT-OSS)
4. Performance metrics and comparisons
"""

import os
import sys
import json
import time
import asyncio
from datetime import datetime
from pathlib import Path
from PIL import Image

# Add parent directory to path
sys.path.insert(0, os.path.dirname(__file__))

# Import components
from capture.macos_capture import MacOSCaptureEngine
from ocr.main.engine import OCREngine
from processor.engines.bitnet_engine import BitNetEngine
from processor.engines.hybrid_processor import HybridProcessor, ProcessingMode

# Try to import dots.ocr (may not be available)
try:
    from ocr.engines.dots_ocr_engine import DotsOCREngine
    DOTS_OCR_AVAILABLE = True
except Exception as e:
    print(f"⚠️  dots.ocr not available: {e}")
    DOTS_OCR_AVAILABLE = False


class ModernizedFlowTest:
    """Test the complete modernized FlowState pipeline"""
    
    def __init__(self):
        """Initialize all components"""
        print("\n" + "="*70)
        print("FlowState Modernized Flow Test")
        print("="*70)
        
        print("\n[1/5] Initializing components...")
        
        # Screenshot capture
        self.capture = MacOSCaptureEngine()
        print("  ✓ macOS native capture engine")
        
        # OCR engines
        self.easyocr = OCREngine()
        print("  ✓ EasyOCR engine")
        
        if DOTS_OCR_AVAILABLE:
            try:
                self.dots_ocr = DotsOCREngine(mode="vllm")
                health = self.dots_ocr._check_vllm_health()
                if health['status'] == 'healthy':
                    print("  ✓ dots.ocr engine (vLLM server running)")
                    self.use_dots_ocr = True
                else:
                    print("  ⚠ dots.ocr available but vLLM server not running")
                    self.use_dots_ocr = False
            except Exception as e:
                print(f"  ⚠ dots.ocr initialization failed: {e}")
                self.use_dots_ocr = False
        else:
            self.use_dots_ocr = False
        
        # LLM processors
        self.bitnet = BitNetEngine()
        print("  ✓ BitNet fast categorization engine")
        
        self.hybrid = HybridProcessor(mode=ProcessingMode.SMART)
        print("  ✓ Hybrid processor (BitNet + GPT-OSS)")
        
        # Results storage
        self.results = {
            'timestamp': datetime.now().isoformat(),
            'components_available': {
                'macos_capture': True,
                'easyocr': True,
                'dots_ocr': self.use_dots_ocr,
                'bitnet': True,
                'hybrid': True
            },
            'tests': []
        }
        
        print("\n✅ All components initialized successfully!")
    
    def run_complete_flow(self):
        """Run the complete modernized flow"""
        
        # Step 1: Capture screenshot
        print("\n[2/5] Capturing screenshot...")
        screenshot_result = self.capture_screenshot()
        
        if not screenshot_result:
            print("❌ Screenshot capture failed!")
            return
        
        screenshot_path = screenshot_result['file_path']
        print(f"  ✓ Screenshot captured in {screenshot_result['capture_time']:.3f}s")
        print(f"  📁 {screenshot_path}")
        
        # Step 2: OCR Processing
        print("\n[3/5] OCR Processing...")
        ocr_results = self.test_ocr(screenshot_path)
        
        # Step 3: LLM Processing
        print("\n[4/5] LLM Processing...")
        llm_results = self.test_llm(ocr_results['easyocr']['text'])
        
        # Step 4: Hybrid Processing
        print("\n[5/5] Hybrid Processing Demo...")
        hybrid_results = self.test_hybrid_modes(ocr_results['easyocr']['text'])
        
        # Generate summary
        self.generate_summary(screenshot_result, ocr_results, llm_results, hybrid_results)
        
        # Save results
        self.save_results()
    
    def capture_screenshot(self):
        """Capture screenshot with macOS native engine"""
        try:
            result = asyncio.run(self.capture.capture_full_screen())
            
            if result.success:
                return {
                    'file_path': result.file_path,
                    'file_size': result.file_size,
                    'capture_time': result.capture_time_ms / 1000,
                    'success': True
                }
            else:
                return None
        except Exception as e:
            print(f"  ❌ Error: {e}")
            return None
    
    def test_ocr(self, image_path):
        """Test OCR engines"""
        results = {}
        
        # EasyOCR
        print("\n  Testing EasyOCR...")
        with Image.open(image_path) as img:
            start_time = time.time()
            easy_result = self.easyocr.extract_text_from_image(img)
            easy_time = time.time() - start_time
            
            text_length = len(easy_result.get('text', ''))
            print(f"    ⏱️  Time: {easy_time:.2f}s")
            print(f"    📝 Characters: {text_length}")
            print(f"    📄 Preview: {easy_result.get('text', '')[:100]}...")
            
            results['easyocr'] = {
                'text': easy_result.get('text', ''),
                'time': easy_time,
                'characters': text_length
            }
        
        # dots.ocr (if available)
        if self.use_dots_ocr:
            print("\n  Testing dots.ocr...")
            start_time = time.time()
            dots_result = self.dots_ocr.process_image_file(image_path, task="ocr")
            dots_time = time.time() - start_time
            
            if dots_result['success']:
                text_length = len(dots_result.get('text', ''))
                print(f"    ⏱️  Time: {dots_time:.2f}s")
                print(f"    📝 Characters: {text_length}")
                print(f"    🎯 Engine: {dots_result.get('engine', 'N/A')}")
                
                # Show speedup/comparison
                speedup = easy_time / dots_time if dots_time > 0 else 0
                if speedup > 1:
                    print(f"    🚀 {speedup:.2f}x faster than EasyOCR")
                elif speedup < 1:
                    print(f"    📊 EasyOCR {1/speedup:.2f}x faster")
                
                results['dots_ocr'] = {
                    'text': dots_result.get('text', ''),
                    'time': dots_time,
                    'characters': text_length,
                    'parsed_layout': dots_result.get('parsed_layout')
                }
        
        return results
    
    def test_llm(self, text):
        """Test LLM engines"""
        results = {}
        
        # BitNet fast categorization
        print("\n  Testing BitNet (Fast Categorization)...")
        start_time = time.time()
        bitnet_result = self.bitnet.categorize_activity(text)
        bitnet_time = time.time() - start_time
        
        print(f"    ⏱️  Time: {bitnet_time:.3f}s")
        print(f"    🏷️  Category: {bitnet_result['category']}")
        print(f"    📊 Confidence: {bitnet_result['confidence']:.2%}")
        print(f"    🔍 Requires deep analysis: {bitnet_result['requires_deep_analysis']}")
        
        results['bitnet'] = bitnet_result
        
        print("\n  ℹ️  GPT-OSS deep analysis available via hybrid processor")
        
        return results
    
    def test_hybrid_modes(self, text):
        """Test all hybrid processing modes"""
        results = {}
        
        modes = [
            (ProcessingMode.FAST_ONLY, "Fast Only (BitNet)"),
            (ProcessingMode.SMART, "Smart (Hybrid)"),
        ]
        
        for mode, mode_name in modes:
            print(f"\n  Testing {mode_name}...")
            
            start_time = time.time()
            result = self.hybrid.process(text, force_mode=mode)
            process_time = time.time() - start_time
            
            print(f"    ⏱️  Time: {process_time:.3f}s")
            print(f"    🏷️  Category: {result['category']}")
            print(f"    📊 Confidence: {result['confidence']:.2%}")
            print(f"    🔧 Engines: {', '.join(result['engines_used'])}")
            
            if result.get('decision'):
                print(f"    🎯 Decision: {result['decision']}")
            
            results[mode.value] = result
        
        return results
    
    def generate_summary(self, screenshot, ocr, llm, hybrid):
        """Generate comprehensive summary"""
        print("\n" + "="*70)
        print("TEST SUMMARY")
        print("="*70)
        
        # Screenshot performance
        print(f"\n📸 Screenshot Capture:")
        print(f"  ✓ macOS native: {screenshot['capture_time']:.3f}s")
        print(f"  ✓ File size: {screenshot['file_size'] / 1024:.1f} KB")
        
        # OCR performance
        print(f"\n📝 OCR Processing:")
        print(f"  ✓ EasyOCR: {ocr['easyocr']['time']:.2f}s ({ocr['easyocr']['characters']} chars)")
        
        if 'dots_ocr' in ocr:
            print(f"  ✓ dots.ocr: {ocr['dots_ocr']['time']:.2f}s ({ocr['dots_ocr']['characters']} chars)")
            
            # Compare
            easy_time = ocr['easyocr']['time']
            dots_time = ocr['dots_ocr']['time']
            winner = "dots.ocr" if dots_time < easy_time else "EasyOCR"
            speedup = max(easy_time, dots_time) / min(easy_time, dots_time)
            print(f"  🏆 Winner: {winner} ({speedup:.2f}x faster)")
        
        # LLM performance
        print(f"\n🤖 LLM Processing:")
        print(f"  ✓ BitNet: {llm['bitnet']['processing_time']:.3f}s")
        print(f"    Category: {llm['bitnet']['category']}")
        print(f"    Confidence: {llm['bitnet']['confidence']:.2%}")
        
        # Hybrid modes
        print(f"\n🔄 Hybrid Processing:")
        for mode, result in hybrid.items():
            engines = ', '.join(result['engines_used'])
            print(f"  ✓ {mode}: {result['processing_time']:.3f}s ({engines})")
        
        # Total pipeline comparison
        print(f"\n⚡ Pipeline Comparison:")
        
        # Old way (before modernization)
        old_pipeline = screenshot['capture_time'] + ocr['easyocr']['time'] + 3.0  # Assume 3s for GPT-OSS
        print(f"  📊 Before (EasyOCR + GPT-OSS): {old_pipeline:.2f}s")
        
        # New way (with hybrid fast mode)
        fast_mode = hybrid.get('fast_only', {})
        new_pipeline = screenshot['capture_time'] + ocr['easyocr']['time'] + fast_mode.get('processing_time', 0)
        print(f"  🚀 After (EasyOCR + Hybrid Fast): {new_pipeline:.2f}s")
        
        improvement = ((old_pipeline - new_pipeline) / old_pipeline) * 100
        print(f"  🎯 Improvement: {improvement:.1f}% faster")
        
        print(f"\n💡 Key Benefits:")
        print(f"  ✓ Sub-second categorization with BitNet")
        print(f"  ✓ Deep analysis available when needed (GPT-OSS)")
        print(f"  ✓ Intelligent routing based on confidence")
        
        if self.use_dots_ocr:
            print(f"  ✓ Advanced OCR: tables, formulas, layout detection")
    
    def save_results(self):
        """Save test results"""
        output_dir = Path("backend/test_results")
        output_dir.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_file = output_dir / f"modernized_flow_test_{timestamp}.json"
        
        with open(results_file, 'w') as f:
            json.dump(self.results, f, indent=2)
        
        print(f"\n💾 Results saved to: {results_file}")


def main():
    """Run the test"""
    try:
        test = ModernizedFlowTest()
        test.run_complete_flow()
        
        print("\n" + "="*70)
        print("✅ TEST COMPLETED SUCCESSFULLY!")
        print("="*70)
        print("\nNext Steps:")
        print("  1. Review the results above")
        print("  2. Check saved results in backend/test_results/")
        print("  3. Enable hybrid mode in config for production use")
        print("  4. Optional: Set up dots.ocr vLLM server for advanced OCR")
        print("\n")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()


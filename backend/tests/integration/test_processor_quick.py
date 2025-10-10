#!/usr/bin/env python3
"""Quick test script for FlowState Processor Module - focuses on core functionality."""

import os
import sys
import time

# Set PYTHONPATH for imports
sys.path.insert(0, os.path.dirname(__file__))

from processor.main.service import get_processor_service
from processor.main.engine import get_llm_engine
from main.logger import get_logger

logger = get_logger(__name__)


def test_processor_quick():
    """Quick test of processor module core functionality."""
    
    print("🧠 FlowState Processor Quick Test")
    print("=" * 40)
    print("Testing DeepSeek-R1 integration with 60s timeout")
    print()
    
    # Test 1: LLM Engine Status
    print("1️⃣ Testing LLM Engine Status...")
    try:
        llm_engine = get_llm_engine()
        engine_info = llm_engine.get_engine_info()
        
        status = engine_info.get('status', 'unknown')
        model = engine_info.get('model', 'unknown')
        timeout = engine_info.get('timeout', 'unknown')
        
        if status == 'ready':
            print(f"✅ LLM Engine ready: {model} (timeout: {timeout}s)")
        else:
            print(f"❌ LLM Engine not ready: {status}")
            return False
            
    except Exception as e:
        print(f"❌ LLM Engine test failed: {e}")
        return False
    
    # Test 2: Simple Text Generation
    print("\n2️⃣ Testing Simple Text Generation...")
    try:
        start_time = time.time()
        test_prompt = "What is productivity? Answer in one sentence."
        result = llm_engine.generate_text(test_prompt, max_tokens=100)
        
        if result.get('success', False):
            response_time = time.time() - start_time
            text = result.get('text', '')
            print(f"✅ Text generation successful ({response_time:.1f}s)")
            print(f"   Response: {text[:80]}...")
            
            # Performance check
            if response_time > 45:
                print("⚠️  Slow response - consider connecting power adapter")
            elif response_time > 20:
                print("⚡ Moderate response time - performance OK")
            else:
                print("🚀 Fast response - excellent performance!")
                
        else:
            print(f"❌ Text generation failed: {result.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ Text generation test failed: {e}")
        return False
    
    # Test 3: Processor Service Status
    print("\n3️⃣ Testing Processor Service...")
    try:
        processor_service = get_processor_service()
        service_status = processor_service.get_service_status()
        
        processor_info = service_status.get('processor_service', {})
        status = processor_info.get('status', 'unknown')
        
        if status == 'ready':
            print(f"✅ Processor Service ready")
            print(f"   Auto-process OCR: {processor_info.get('auto_process_ocr', False)}")
            print(f"   Min text length: {processor_info.get('min_text_length', 0)} chars")
        else:
            print(f"❌ Processor Service not ready: {status}")
            return False
            
    except Exception as e:
        print(f"❌ Processor Service test failed: {e}")
        return False
    
    # Test 4: Quick Text Analysis
    print("\n4️⃣ Testing Quick Text Analysis...")
    try:
        sample_text = "Meeting with team at 3pm to discuss project timeline and budget."
        start_time = time.time()
        
        analysis_result = llm_engine.analyze_text(sample_text, 'summary')
        
        if analysis_result.get('success', False):
            response_time = time.time() - start_time
            print(f"✅ Text analysis successful ({response_time:.1f}s)")
            
            analysis_text = analysis_result.get('text', '')
            if analysis_text:
                print(f"   Analysis: {analysis_text[:60]}...")
        else:
            print(f"❌ Text analysis failed: {analysis_result.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ Text analysis test failed: {e}")
        return False
    
    # Summary
    print("\n🎯 Quick Test Results:")
    print("✅ LLM Engine: Ready")
    print("✅ Text Generation: Working")
    print("✅ Processor Service: Ready")
    print("✅ Text Analysis: Working")
    print()
    print("🎉 Processor module is operational!")
    print("💡 Performance tips were logged during initialization")
    print()
    print("🔗 Ready for integration with UI module!")
    
    return True


if __name__ == "__main__":
    success = test_processor_quick()
    
    if success:
        print("\n✅ All quick tests passed!")
        print("🚀 Processor module ready for Phase 5 UI integration")
    else:
        print("\n❌ Some tests failed - check logs above")
        sys.exit(1) 
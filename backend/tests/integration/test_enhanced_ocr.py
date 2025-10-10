#!/usr/bin/env python3
"""Test the enhanced OCR parser with captured screenshots."""

import json
from pathlib import Path
from enhanced_ocr_parser import EnhancedOCRParser
from PIL import Image

def test_enhanced_ocr():
    """Test enhanced OCR parser with available screenshots."""
    print("=== Enhanced OCR Parser Test ===")
    print("Testing image preprocessing and elegant text parsing")
    print()
    
    # Find available screenshots
    screenshots_dir = Path("backend-test-logs")
    screenshot_files = list(screenshots_dir.glob("*/01_screenshots/*.png"))
    
    if not screenshot_files:
        print("❌ No screenshot files found for testing")
        return
    
    # Use the latest screenshot
    latest_screenshot = max(screenshot_files, key=lambda p: p.stat().st_mtime)
    print(f"📸 Testing with: {latest_screenshot}")
    
    try:
        # Initialize enhanced parser
        parser = EnhancedOCRParser()
        
        # Load and process image
        image = Image.open(latest_screenshot)
        result = parser.extract_text_with_preprocessing(image)
        
        # Display comprehensive results
        print("\n=== PROCESSING RESULTS ===")
        print(f"✅ Success: {result['success']}")
        print(f"📝 Text extracted: {result['char_count']} characters")
        print(f"🎯 Confidence: {result['confidence']:.1f}%")
        print(f"⏱️ Total processing time: {result['timing']['total_time_ms']}ms")
        
        print("\n=== TIMING BREAKDOWN ===")
        timing = result['timing']
        print(f"  • Image preprocessing: {timing['preprocessing_time_ms']}ms")
        print(f"  • OCR extraction: {timing['ocr_time_ms']}ms")
        print(f"  • Text parsing: {timing['parsing_time_ms']}ms")
        
        print("\n=== IMAGE PREPROCESSING ===")
        img_info = result['image_info']
        print(f"  • Original size: {img_info['original_size']}")
        print(f"  • Processed size: {img_info['processed_size']}")
        print(f"  • Preprocessing enabled: {img_info['preprocessing_enabled']}")
        
        print("\n=== STRUCTURED DATA EXTRACTED ===")
        structured = result['structured_data']
        for key, value in structured.items():
            if isinstance(value, dict):
                non_empty = {k: v for k, v in value.items() if v}
                if non_empty:
                    print(f"  • {key}: {non_empty}")
            elif value:
                display_value = value[:3] if len(value) > 3 else value
                count = f" ({len(value)} total)" if len(value) > 3 else ""
                print(f"  • {key}: {display_value}{count}")
        
        print(f"\n=== LANGUAGES DETECTED ===")
        print(f"  • Languages: {result['languages_detected']}")
        
        print(f"\n=== TEXT SAMPLE (first 500 characters) ===")
        text_sample = result['text'][:500]
        print(f'"{text_sample}..."')
        
        # Save complete results
        output_file = screenshots_dir / "enhanced_ocr_complete_results.json"
        with open(output_file, 'w') as f:
            json.dump(result, f, indent=2)
        
        # Save just the extracted text
        text_file = screenshots_dir / "enhanced_ocr_extracted_text.txt"
        with open(text_file, 'w') as f:
            f.write(result['text'])
        
        print(f"\n✅ COMPLETE RESULTS SAVED:")
        print(f"  • JSON data: {output_file}")
        print(f"  • Extracted text: {text_file}")
        
        # Performance comparison
        print(f"\n=== PERFORMANCE SUMMARY ===")
        print(f"  • Total time: {result['timing']['total_time_ms']}ms")
        print(f"  • Text quality: {result['confidence']:.1f}% confidence")
        print(f"  • Preprocessing benefit: Advanced image enhancement enabled")
        print(f"  • JSON serialization: ✅ All data structures are JSON-safe")
        print(f"  • Structured extraction: ✅ Regex-based elegant parsing")
        
        return result
        
    except Exception as e:
        print(f"❌ Enhanced OCR test failed: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    test_enhanced_ocr()

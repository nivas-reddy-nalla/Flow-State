#!/usr/bin/env python3
"""
Enhanced OCR Parser for FlowState
Implements best practices from web search results:
1. Image preprocessing for improved OCR accuracy
2. Elegant text parsing with regex
3. JSON-safe data structures
"""

import sys
import os
import json
import time
import re
import uuid
from typing import Dict, Any, List, Optional, Union
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter, ImageOps, ImageEnhance
import cv2
import easyocr

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.'))

from main.logger import get_logger
from main.config_loader import get_config

logger = get_logger(__name__)


class EnhancedOCRParser:
    """
    Enhanced OCR parser implementing web search best practices:
    - Image preprocessing for improved accuracy
    - Elegant regex-based text parsing  
    - JSON-safe data structures
    """
    
    def __init__(self):
        """Initialize enhanced OCR parser with preprocessing capabilities."""
        self.config = get_config()
        
        # OCR configuration
        self.languages = self.config.get('ocr.languages', ['en'])
        self.confidence_threshold = self.config.get('ocr.confidence_threshold', 60) / 100.0
        self.gpu_enabled = self.config.get('ocr.easyocr_settings.gpu', False)
        
        # Preprocessing configuration
        self.enable_preprocessing = True
        self.preprocessing_config = {
            'grayscale': True,
            'denoise': True,
            'enhance_contrast': True,
            'sharpen': True,
            'binary_threshold': True,
            'threshold_value': 127  # 0-255, adaptive if None
        }
        
        # Initialize EasyOCR reader
        try:
            logger.info("Initializing enhanced OCR parser with preprocessing")
            self.reader = easyocr.Reader(
                self.languages,
                gpu=self.gpu_enabled,
                verbose=False
            )
            logger.info("Enhanced OCR parser initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize enhanced OCR: {e}")
            raise
        
        # Compile regex patterns for efficient parsing
        self._compile_regex_patterns()
    
    def _compile_regex_patterns(self):
        """Compile regex patterns for efficient text parsing."""
        self.patterns = {
            'email': re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'),
            'url': re.compile(r'https?://[^\s]+'),
            'phone': re.compile(r'\b(?:\+?1[-.]?)?\(?\d{3}\)?[-.]?\d{3}[-.]?\d{4}\b'),
            'date': re.compile(r'\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})\b'),
            'time': re.compile(r'\b\d{1,2}:\d{2}(?::\d{2})?(?:\s*[APap][Mm])?\b'),
            'currency': re.compile(r'\$\d+(?:,\d{3})*(?:\.\d{2})?'),
            'number': re.compile(r'\b\d+(?:,\d{3})*(?:\.\d+)?\b'),
            'code_function': re.compile(r'[a-zA-Z_][a-zA-Z0-9_]*\s*\([^)]*\)'),
            'code_variable': re.compile(r'[a-zA-Z_][a-zA-Z0-9_]*\s*=\s*[^;]+'),
            'python_def': re.compile(r'def\s+[a-zA-Z_][a-zA-Z0-9_]*'),
            'python_class': re.compile(r'class\s+[a-zA-Z_][a-zA-Z0-9_]*'),
            'python_import': re.compile(r'(?:import|from)\s+[a-zA-Z_][a-zA-Z0-9_.]*'),
            'file_path': re.compile(r'[a-zA-Z]:[\\\/][^<>:"|?*]+|\/[^<>:"|?*]+'),
            'ip_address': re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b'),
            'uuid': re.compile(r'\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b', re.IGNORECASE)
        }
    
    def preprocess_image(self, image: Image.Image) -> Image.Image:
        """
        Preprocess image for improved OCR accuracy.
        Implements best practices from web search results.
        """
        if not self.enable_preprocessing:
            return image
        
        try:
            start_time = time.time()
            processed_image = image.copy()
            
            # Step 1: Convert to grayscale for noise reduction
            if self.preprocessing_config['grayscale']:
                processed_image = ImageOps.grayscale(processed_image)
                # Convert back to RGB for consistency
                processed_image = processed_image.convert('RGB')
            
            # Step 2: Enhance contrast
            if self.preprocessing_config['enhance_contrast']:
                enhancer = ImageEnhance.Contrast(processed_image)
                processed_image = enhancer.enhance(1.2)  # Increase contrast by 20%
            
            # Step 3: Sharpen image
            if self.preprocessing_config['sharpen']:
                processed_image = processed_image.filter(ImageFilter.SHARPEN)
            
            # Step 4: Denoise with Gaussian blur
            if self.preprocessing_config['denoise']:
                processed_image = processed_image.filter(ImageFilter.GaussianBlur(radius=0.5))
            
            # Step 5: Binary thresholding
            if self.preprocessing_config['binary_threshold']:
                # Convert to numpy array for OpenCV processing
                img_array = np.array(processed_image)
                
                # Convert to grayscale for thresholding
                gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
                
                # Apply adaptive threshold or fixed threshold
                threshold_value = self.preprocessing_config['threshold_value']
                if threshold_value is None:
                    # Adaptive thresholding
                    binary = cv2.adaptiveThreshold(
                        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                        cv2.THRESH_BINARY, 11, 2
                    )
                else:
                    # Fixed thresholding
                    _, binary = cv2.threshold(gray, threshold_value, 255, cv2.THRESH_BINARY)
                
                # Convert back to PIL Image
                processed_image = Image.fromarray(binary).convert('RGB')
            
            preprocessing_time = time.time() - start_time
            logger.debug(f"Image preprocessing completed in {preprocessing_time:.3f}s")
            
            return processed_image
            
        except Exception as e:
            logger.warning(f"Image preprocessing failed, using original: {e}")
            return image
    
    def extract_text_with_preprocessing(self, image: Image.Image) -> Dict[str, Any]:
        """
        Extract text from image with preprocessing and elegant parsing.
        Returns JSON-safe data structures.
        """
        try:
            total_start = time.time()
            
            # Step 1: Preprocess image
            preprocessing_start = time.time()
            processed_image = self.preprocess_image(image)
            preprocessing_time = time.time() - preprocessing_start
            
            # Step 2: OCR extraction
            ocr_start = time.time()
            image_array = np.array(processed_image)
            
            # Extract text with EasyOCR
            ocr_results = self.reader.readtext(
                image_array,
                detail=1,  # Return bbox, text, confidence
                paragraph=True,  # Use paragraph mode for better structure
                width_ths=0.7,
                height_ths=0.7
            )
            ocr_time = time.time() - ocr_start
            
            # Step 3: Parse and structure the results
            parsing_start = time.time()
            parsed_results = self._parse_ocr_results_elegantly(ocr_results)
            parsing_time = time.time() - parsing_start
            
            total_time = time.time() - total_start
            
            # Create JSON-safe result structure
            result = {
                'success': True,
                'text': parsed_results['text'],
                'raw_text': parsed_results['raw_text'],
                'confidence': float(parsed_results['confidence']),
                'word_count': parsed_results['word_count'],
                'line_count': parsed_results['line_count'],
                'char_count': parsed_results['char_count'],
                'structured_data': parsed_results['structured_data'],
                'text_regions': self._make_regions_json_safe(parsed_results['text_regions']),
                'languages_detected': parsed_results['languages_detected'],
                'image_info': {
                    'original_size': list(image.size),
                    'processed_size': list(processed_image.size),
                    'preprocessing_enabled': self.enable_preprocessing
                },
                'timing': {
                    'total_time_ms': round(total_time * 1000, 2),
                    'preprocessing_time_ms': round(preprocessing_time * 1000, 2),
                    'ocr_time_ms': round(ocr_time * 1000, 2),
                    'parsing_time_ms': round(parsing_time * 1000, 2)
                },
                'metadata': {
                    'engine': 'easyocr_enhanced',
                    'threshold': self.confidence_threshold,
                    'languages': self.languages,
                    'extraction_timestamp': datetime.now(timezone.utc).isoformat()
                }
            }
            
            logger.info(f"Enhanced OCR completed: {result['char_count']} chars, "
                       f"{result['confidence']:.1f}% confidence, {total_time:.2f}s total")
            
            return result
            
        except Exception as e:
            logger.error(f"Enhanced OCR extraction failed: {e}")
            import traceback
            logger.error(traceback.format_exc())
            
            return {
                'success': False,
                'error': str(e),
                'text': '',
                'confidence': 0.0,
                'timing': {'total_time_ms': 0},
                'metadata': {
                    'engine': 'easyocr_enhanced',
                    'extraction_timestamp': datetime.now(timezone.utc).isoformat()
                }
            }
    
    def _parse_ocr_results_elegantly(self, ocr_results: List) -> Dict[str, Any]:
        """
        Parse OCR results using elegant regex-based extraction.
        Implements structured parsing from web search best practices.
        """
        try:
            # Extract text segments and confidences
            text_segments = []
            confidences = []
            regions = []
            
            for result in ocr_results:
                if len(result) >= 2:
                    bbox, text = result[:2]
                    confidence = result[2] if len(result) > 2 else 0.85
                    
                    if text.strip():
                        text_segments.append(text.strip())
                        confidences.append(float(confidence))
                        regions.append({
                            'bbox': self._make_bbox_json_safe(bbox),
                            'text': text.strip(),
                            'confidence': float(confidence)
                        })
            
            # Combine text with intelligent spacing
            if text_segments:
                raw_text = '\n'.join(text_segments)
                cleaned_text = self._clean_text_elegantly(raw_text)
            else:
                raw_text = ''
                cleaned_text = ''
            
            # Calculate metrics
            overall_confidence = np.mean(confidences) if confidences else 0.0
            word_count = len(cleaned_text.split()) if cleaned_text else 0
            line_count = len([line for line in cleaned_text.split('\n') if line.strip()])
            char_count = len(cleaned_text)
            
            # Extract structured data using compiled regex patterns
            structured_data = self._extract_structured_data_elegantly(cleaned_text)
            
            # Detect languages
            languages_detected = self._detect_languages_elegantly(cleaned_text)
            
            return {
                'text': cleaned_text,
                'raw_text': raw_text,
                'confidence': overall_confidence,
                'word_count': word_count,
                'line_count': line_count,
                'char_count': char_count,
                'structured_data': structured_data,
                'text_regions': regions,
                'languages_detected': languages_detected
            }
            
        except Exception as e:
            logger.error(f"Elegant OCR parsing failed: {e}")
            return {
                'text': '',
                'raw_text': '',
                'confidence': 0.0,
                'word_count': 0,
                'line_count': 0,
                'char_count': 0,
                'structured_data': {},
                'text_regions': [],
                'languages_detected': ['unknown']
            }
    
    def _clean_text_elegantly(self, text: str) -> str:
        """Clean text using elegant regex patterns."""
        if not text:
            return ""
        
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove non-printable characters except basic punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)\[\]\{\}\"\'\/\@\#\$\%\&\*\+\=\<\>\|\\\n]', '', text)
        
        # Fix common OCR errors with context-aware replacements
        corrections = {
            r'\bl\b': 'I',  # Standalone 'l' to 'I'
            r'\b0\b(?=\s+[a-zA-Z])': 'O',  # '0' to 'O' before words
            r'(?<=\w)1(?=\w)': 'l',  # '1' to 'l' within words
            r'(?<=\w)5(?=\w)': 'S',  # '5' to 'S' within words  
        }
        
        for pattern, replacement in corrections.items():
            text = re.sub(pattern, replacement, text)
        
        return text.strip()
    
    def _extract_structured_data_elegantly(self, text: str) -> Dict[str, List[str]]:
        """Extract structured data using elegant compiled regex patterns."""
        structured = {
            'emails': [],
            'urls': [],
            'phone_numbers': [],
            'dates': [],
            'times': [],
            'currency': [],
            'numbers': [],
            'ip_addresses': [],
            'file_paths': [],
            'uuids': [],
            'code_elements': {
                'functions': [],
                'variables': [],
                'imports': [],
                'classes': []
            }
        }
        
        try:
            # Extract using compiled patterns for efficiency
            structured['emails'] = self.patterns['email'].findall(text)
            structured['urls'] = self.patterns['url'].findall(text)
            structured['phone_numbers'] = self.patterns['phone'].findall(text)
            structured['dates'] = self.patterns['date'].findall(text)
            structured['times'] = self.patterns['time'].findall(text)
            structured['currency'] = self.patterns['currency'].findall(text)
            structured['ip_addresses'] = self.patterns['ip_address'].findall(text)
            structured['file_paths'] = self.patterns['file_path'].findall(text)
            structured['uuids'] = self.patterns['uuid'].findall(text)
            
            # Extract numbers (limit to avoid clutter)
            numbers = self.patterns['number'].findall(text)
            structured['numbers'] = list(set(numbers))[:15]  # Unique, limited
            
            # Extract code elements
            structured['code_elements']['functions'] = self.patterns['code_function'].findall(text)[:10]
            structured['code_elements']['variables'] = self.patterns['code_variable'].findall(text)[:10]
            structured['code_elements']['imports'] = self.patterns['python_import'].findall(text)[:10]
            structured['code_elements']['classes'] = self.patterns['python_class'].findall(text)[:5]
            
            # Remove empty lists for cleaner JSON
            structured = {k: v for k, v in structured.items() if v}
            if 'code_elements' in structured:
                structured['code_elements'] = {k: v for k, v in structured['code_elements'].items() if v}
            
        except Exception as e:
            logger.warning(f"Structured data extraction failed: {e}")
        
        return structured
    
    def _detect_languages_elegantly(self, text: str) -> List[str]:
        """Elegant language detection using statistical analysis."""
        if not text or len(text) < 10:
            return ['unknown']
        
        detected = []
        text_lower = text.lower()
        
        # English detection using common words
        english_indicators = [
            'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can', 'had',
            'her', 'was', 'one', 'our', 'out', 'day', 'get', 'has', 'him', 'his',
            'how', 'man', 'new', 'now', 'old', 'see', 'two', 'way', 'who', 'boy'
        ]
        
        english_count = sum(1 for word in english_indicators if f' {word} ' in f' {text_lower} ')
        english_ratio = english_count / len(text_lower.split()) if text_lower.split() else 0
        
        if english_ratio > 0.05:  # 5% threshold
            detected.append('english')
        
        # Code detection
        code_indicators = ['def ', 'class ', 'import ', 'function', '()', '{}', '[]', '=>']
        code_count = sum(1 for indicator in code_indicators if indicator in text_lower)
        
        if code_count > 2:
            detected.append('code')
        
        return detected if detected else ['unknown']
    
    def _make_bbox_json_safe(self, bbox) -> List[List[float]]:
        """Convert bbox to JSON-safe format."""
        try:
            return [[float(point[0]), float(point[1])] for point in bbox]
        except:
            return []
    
    def _make_regions_json_safe(self, regions: List[Dict]) -> List[Dict]:
        """Ensure text regions are JSON-safe."""
        safe_regions = []
        for region in regions:
            safe_region = {
                'bbox': self._make_bbox_json_safe(region.get('bbox', [])),
                'text': str(region.get('text', '')),
                'confidence': float(region.get('confidence', 0.0))
            }
            safe_regions.append(safe_region)
        return safe_regions
    
    def test_with_sample_image(self, image_path: str) -> Dict[str, Any]:
        """Test the enhanced OCR parser with a sample image."""
        try:
            # Load image
            image = Image.open(image_path)
            
            # Process with enhanced OCR
            result = self.extract_text_with_preprocessing(image)
            
            # Save results
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            results_dir = Path("backend-test-logs")
            results_dir.mkdir(exist_ok=True)
            
            # Save enhanced result
            with open(results_dir / f"enhanced_ocr_result_{timestamp}.json", 'w') as f:
                json.dump(result, f, indent=2)
            
            # Save extracted text
            with open(results_dir / f"enhanced_ocr_text_{timestamp}.txt", 'w') as f:
                f.write(result['text'])
            
            print(f"Enhanced OCR test completed!")
            print(f"Text extracted: {len(result['text'])} characters")
            print(f"Confidence: {result['confidence']:.1f}%")
            print(f"Processing time: {result['timing']['total_time_ms']}ms")
            print(f"Results saved to: {results_dir}")
            
            return result
            
        except Exception as e:
            logger.error(f"Enhanced OCR test failed: {e}")
            return {'success': False, 'error': str(e)}


def main():
    """Test the enhanced OCR parser."""
    print("=== Enhanced OCR Parser Test ===")
    print("Based on web search best practices:")
    print("- Image preprocessing (grayscale, threshold, denoise)")
    print("- Elegant regex-based text parsing")
    print("- JSON-safe data structures")
    print()
    
    # Create enhanced parser
    parser = EnhancedOCRParser()
    
    # Test with latest screenshot if available
    screenshots_dir = Path("backend-test-logs")
    screenshot_files = list(screenshots_dir.glob("*/01_screenshots/*.png"))
    
    if screenshot_files:
        latest_screenshot = max(screenshot_files, key=lambda p: p.stat().st_mtime)
        print(f"Testing with: {latest_screenshot}")
        result = parser.test_with_sample_image(str(latest_screenshot))
        
        if result['success']:
            print("\n=== EXTRACTION RESULTS ===")
            print(f"Text: {result['text'][:200]}...")
            print(f"Structured data found: {list(result['structured_data'].keys())}")
        else:
            print(f"Test failed: {result.get('error')}")
    else:
        print("No screenshot files found for testing")


if __name__ == "__main__":
    main()

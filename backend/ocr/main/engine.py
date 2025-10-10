"""OCR engine for FlowState using EasyOCR with deep learning models."""

import time
import re
from typing import Optional, Dict, Any, List, Tuple
from pathlib import Path

import easyocr
import numpy as np
from PIL import Image

from main.logger import get_logger
from main.config_loader import get_config

logger = get_logger(__name__)


class OCREngine:
    """EasyOCR-based OCR engine for text extraction from images using deep learning."""
    
    def __init__(self):
        """Initialize OCR engine with configuration."""
        self.config = get_config()
        
        # OCR configuration
        self.languages = self.config.get('ocr.languages', ['en'])  # EasyOCR uses 'en' not 'eng'
        self.confidence_threshold = self.config.get('ocr.confidence_threshold', 60) / 100.0  # EasyOCR uses 0-1
        self.engine = self.config.get('ocr.engine', 'easyocr')
        
        # EasyOCR specific settings
        self.gpu_enabled = self.config.get('ocr.easyocr_settings.gpu', False)
        self.paragraph_mode = self.config.get('ocr.easyocr_settings.paragraph', False)
        self.width_ths = self.config.get('ocr.easyocr_settings.width_ths', 0.7)
        self.height_ths = self.config.get('ocr.easyocr_settings.height_ths', 0.7)
        
        # Text processing settings
        self.min_text_length = 3
        self.max_text_length = 10000
        
        # Initialize EasyOCR reader
        try:
            logger.info(f"Initializing EasyOCR with languages: {self.languages}")
            logger.info(f"GPU acceleration: {'enabled' if self.gpu_enabled else 'disabled'}")
            logger.info(f"Paragraph mode: {'enabled' if self.paragraph_mode else 'disabled'}")
            
            self.reader = easyocr.Reader(
                self.languages,
                gpu=self.gpu_enabled,
                verbose=False
            )
            logger.info("EasyOCR reader initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize EasyOCR: {e}")
            # Fallback to CPU if GPU fails
            if self.gpu_enabled:
                logger.warning("GPU initialization failed, falling back to CPU mode")
                try:
                    self.reader = easyocr.Reader(
                        self.languages,
                        gpu=False,
                        verbose=False
                    )
                    self.gpu_enabled = False
                    logger.info("EasyOCR reader initialized successfully (CPU fallback)")
                except Exception as fallback_error:
                    logger.error(f"CPU fallback also failed: {fallback_error}")
                    raise
            else:
                raise
        
        logger.info(f"OCR engine initialized - Languages: {self.languages}, Threshold: {self.confidence_threshold}")
    
    def extract_text_from_image(self, image: Image.Image) -> Dict[str, Any]:
        """
        Extract text from PIL Image with comprehensive analysis using EasyOCR.
        
        Args:
            image: PIL Image object to process
            
        Returns:
            Dictionary containing extracted text and metadata
        """
        try:
            start_time = time.time()
            
            # Convert PIL image to numpy array for EasyOCR
            image_array = np.array(image)
            
            # Extract text with confidence data using EasyOCR
            ocr_results = self.reader.readtext(
                image_array,
                detail=1,  # Return bounding box, text, and confidence
                paragraph=self.paragraph_mode,  # Use config setting for paragraph grouping
                width_ths=self.width_ths,  # Text box width threshold from config
                height_ths=self.height_ths  # Text box height threshold from config
            )
            
            processing_time = time.time() - start_time
            
            # Process and analyze results
            result = self._process_easyocr_results(ocr_results, processing_time)
            result['original_image_size'] = image.size
            
            logger.info(f"EasyOCR completed: {len(result['text'])} chars, confidence: {result['confidence']:.1f}%")
            return result
            
        except Exception as e:
            logger.error(f"EasyOCR extraction failed: {e}")
            return {
                'text': '',
                'confidence': 0.0,
                'processing_time': 0.0,
                'word_count': 0,
                'line_count': 0,
                'languages_detected': [],
                'error': str(e)
            }
    
    def extract_text_from_screenshot_data(self, screenshot_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract text from screenshot data structure (from Phase 3).
        
        Args:
            screenshot_data: Screenshot data from snapshot service
            
        Returns:
            OCR results with screenshot metadata included
        """
        try:
            if 'image' not in screenshot_data:
                raise ValueError("No image found in screenshot data")
            
            # Extract text from the PIL Image
            ocr_result = self.extract_text_from_image(screenshot_data['image'])
            
            # Add screenshot metadata
            ocr_result.update({
                'screenshot_hash': screenshot_data.get('hash'),
                'screenshot_timestamp': screenshot_data.get('timestamp'),
                'capture_trigger': screenshot_data.get('capture_trigger'),
                'context': screenshot_data.get('context', {})
            })
            
            return ocr_result
            
        except Exception as e:
            logger.error(f"OCR from screenshot data failed: {e}")
            return {
                'text': '',
                'confidence': 0.0,
                'processing_time': 0.0,
                'error': str(e),
                'screenshot_hash': screenshot_data.get('hash')
            }
    
    def _process_easyocr_results(self, ocr_results: List[Tuple], processing_time: float) -> Dict[str, Any]:
        """Process and analyze EasyOCR results."""
        try:
            # Debug: Log the raw results structure
            logger.info(f"Processing {len(ocr_results)} OCR results in {'paragraph' if self.paragraph_mode else 'region'} mode")
            if ocr_results:
                logger.info(f"First result structure: {type(ocr_results[0])}, length: {len(ocr_results[0])}, content: {ocr_results[0]}")
            
            # Extract text and confidences from EasyOCR results
            # Format depends on paragraph mode and detail level:
            # paragraph=False, detail=1: [bbox, text, confidence]
            # paragraph=True, detail=1: [bbox, text] (no confidence in paragraph mode)
            all_text_segments = []
            all_confidences = []
            text_regions = []
            
            for i, result in enumerate(ocr_results):
                try:
                    if self.paragraph_mode:
                        # Paragraph mode: [bbox, text] - no confidence provided
                        if len(result) == 2:
                            bbox, text = result
                            # Use a default confidence since EasyOCR doesn't provide it in paragraph mode
                            confidence = 0.85  # Assume reasonable confidence for paragraph mode
                            logger.debug(f"Paragraph result {i}: text='{text[:50]}...', confidence={confidence} (default)")
                            
                            if text.strip():  # No confidence threshold check since we don't have real confidence
                                all_text_segments.append(text.strip())
                                all_confidences.append(confidence)
                                text_regions.append({
                                    'bbox': bbox,
                                    'text': text.strip(),
                                    'confidence': confidence
                                })
                        else:
                            logger.warning(f"Unexpected paragraph result format: {len(result)} elements, content: {result}")
                    else:
                        # Non-paragraph mode: [bbox, text, confidence]
                        if len(result) == 3:
                            bbox, text, confidence = result
                            # Ensure confidence is a float
                            confidence = float(confidence) if confidence is not None else 0.0
                            logger.debug(f"Region result {i}: text='{text[:50]}...', confidence={confidence}")
                            
                            if confidence >= self.confidence_threshold and text.strip():
                                all_text_segments.append(text.strip())
                                all_confidences.append(confidence)
                                text_regions.append({
                                    'bbox': bbox,
                                    'text': text.strip(),
                                    'confidence': confidence
                                })
                        else:
                            logger.warning(f"Unexpected non-paragraph result format: {len(result)} elements, content: {result}")
                except Exception as inner_e:
                    logger.error(f"Error processing result {i}: {inner_e}, result: {result}")
                    continue
            
            logger.info(f"Processed {len(all_text_segments)} valid text segments with average confidence {np.mean(all_confidences) * 100:.1f}%" if all_confidences else "No valid text segments found")
            
            # Combine all text segments
            if all_text_segments:
                if self.paragraph_mode:
                    # In paragraph mode, join with double newlines for better structure
                    raw_text = '\n\n'.join(all_text_segments)
                else:
                    # Sort by vertical position (top to bottom, left to right) for non-paragraph mode
                    sorted_regions = self._sort_text_regions(text_regions)
                    raw_text = ' '.join([region['text'] for region in sorted_regions])
                
                cleaned_text = self._clean_text(raw_text)
            else:
                raw_text = ''
                cleaned_text = ''
            
            # Calculate overall confidence
            overall_confidence = np.mean(all_confidences) * 100 if all_confidences else 0.0
            
            # Analyze text structure
            word_count = len(cleaned_text.split()) if cleaned_text else 0
            line_count = len([line for line in cleaned_text.split('\n') if line.strip()]) if cleaned_text else 0
            
            # Detect primary language (basic heuristic)
            detected_languages = self._detect_languages(cleaned_text)
            
            # Extract structured data
            structured_data = self._extract_structured_data(cleaned_text)
            
            return {
                'text': cleaned_text,
                'raw_text': raw_text,
                'confidence': overall_confidence,
                'processing_time': processing_time,
                'word_count': word_count,
                'line_count': line_count,
                'char_count': len(cleaned_text),
                'languages_detected': detected_languages,
                'structured_data': structured_data,
                'text_regions': text_regions,  # EasyOCR specific: individual text regions with positions
                'meets_threshold': overall_confidence >= (self.confidence_threshold * 100),
                'paragraph_mode': self.paragraph_mode  # Indicate which mode was used
            }
            
        except Exception as e:
            logger.error(f"EasyOCR result processing failed: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return {
                'text': '',
                'confidence': 0.0,
                'processing_time': processing_time,
                'word_count': 0,
                'line_count': 0,
                'error': str(e)
            }
    
    def _sort_text_regions(self, text_regions: List[Dict]) -> List[Dict]:
        """Sort text regions by reading order (top to bottom, left to right)."""
        try:
            # Sort by Y coordinate (top), then by X coordinate (left)
            def get_sort_key(region):
                bbox = region['bbox']
                # Get top-left corner coordinates
                y_coords = [point[1] for point in bbox]
                x_coords = [point[0] for point in bbox]
                top_y = min(y_coords)
                left_x = min(x_coords)
                return (top_y, left_x)
            
            return sorted(text_regions, key=get_sort_key)
        except Exception as e:
            logger.warning(f"Failed to sort text regions: {e}")
            return text_regions
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize extracted text."""
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove obviously wrong characters (common OCR errors)
        # EasyOCR is generally more accurate so less aggressive cleaning
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)\[\]\{\}\"\'\/\@\#\$\%\&\*\+\=\<\>\|\\]', '', text)
        
        # Apply smart replacements (lighter touch than Tesseract)
        text = self._apply_smart_replacements(text)
        
        return text.strip()
    
    def _apply_smart_replacements(self, text: str) -> str:
        """Apply context-aware character replacements (lighter for EasyOCR)."""
        # EasyOCR is generally more accurate, so fewer corrections needed
        lines = text.split('\n')
        corrected_lines = []
        
        for line in lines:
            line = line.strip()
            if line:
                # Fix only the most common patterns
                line = re.sub(r'\bl\b', 'I', line)  # Standalone 'l' to 'I'
                corrected_lines.append(line)
        
        return '\n'.join(corrected_lines)
    
    def _detect_languages(self, text: str) -> List[str]:
        """Basic language detection (EasyOCR provides some language info)."""
        if not text or len(text) < 10:
            return ['unknown']
        
        # EasyOCR primarily works with the languages we specified
        # For more advanced language detection, we could use langdetect library
        detected = []
        
        # Check for English indicators
        english_words = ['the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can', 'had', 'her', 'was', 'one', 'our', 'out', 'day', 'get', 'has', 'him', 'his', 'how', 'man', 'new', 'now', 'old', 'see', 'two', 'way', 'who', 'boy', 'did', 'its', 'let', 'put', 'say', 'she', 'too', 'use']
        text_lower = text.lower()
        english_count = sum(1 for word in english_words if word in text_lower)
        
        if english_count > 2:
            detected.append('english')
        
        return detected if detected else ['unknown']
    
    def _extract_structured_data(self, text: str) -> Dict[str, List[str]]:
        """Extract structured data patterns from text."""
        structured = {
            'emails': [],
            'urls': [],
            'phone_numbers': [],
            'dates': [],
            'numbers': [],
            'code_snippets': []
        }
        
        try:
            # Email addresses
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            structured['emails'] = re.findall(email_pattern, text)
            
            # URLs
            url_pattern = r'https?://[^\s]+'
            structured['urls'] = re.findall(url_pattern, text)
            
            # Phone numbers (basic US format)
            phone_pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
            structured['phone_numbers'] = re.findall(phone_pattern, text)
            
            # Dates (basic formats)
            date_pattern = r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b'
            structured['dates'] = re.findall(date_pattern, text)
            
            # Numbers
            number_pattern = r'\b\d+\.?\d*\b'
            structured['numbers'] = re.findall(number_pattern, text)[:10]  # Limit to first 10
            
            # Code-like patterns (enhanced for better detection)
            code_patterns = [
                r'[a-zA-Z_][a-zA-Z0-9_]*\([^)]*\)',  # Function calls
                r'[a-zA-Z_][a-zA-Z0-9_]*\s*=\s*[^;]+',  # Assignments
                r'def\s+[a-zA-Z_][a-zA-Z0-9_]*',  # Python function definitions
                r'class\s+[a-zA-Z_][a-zA-Z0-9_]*',  # Class definitions
                r'import\s+[a-zA-Z_][a-zA-Z0-9_.]*',  # Import statements
            ]
            
            code_snippets = []
            for pattern in code_patterns:
                matches = re.findall(pattern, text)
                code_snippets.extend(matches)
            
            structured['code_snippets'] = list(set(code_snippets))[:5]  # Unique, limit to 5
            
        except Exception as e:
            logger.warning(f"Structured data extraction failed: {e}")
        
        return structured
    
    def validate_text_quality(self, ocr_result: Dict[str, Any]) -> Dict[str, Any]:
        """Validate the quality of extracted text."""
        validation = {
            'is_valid': False,
            'issues': [],
            'suggestions': []
        }
        
        try:
            text = ocr_result.get('text', '')
            confidence = ocr_result.get('confidence', 0)
            
            # Check minimum requirements
            if len(text) < self.min_text_length:
                validation['issues'].append('Text too short')
            
            if len(text) > self.max_text_length:
                validation['issues'].append('Text too long')
                validation['suggestions'].append('Consider image preprocessing')
            
            # EasyOCR threshold is different (0-100%)
            threshold_percent = self.confidence_threshold * 100
            if confidence < threshold_percent:
                validation['issues'].append(f'Low confidence: {confidence:.1f}%')
                validation['suggestions'].append('Try different OCR settings or image enhancement')
            
            # Check for obviously garbled text
            if text and len(re.findall(r'[a-zA-Z]', text)) / len(text) < 0.3:
                validation['issues'].append('High ratio of non-alphabetic characters')
                validation['suggestions'].append('Image may be too noisy or low quality')
            
            validation['is_valid'] = len(validation['issues']) == 0
            
        except Exception as e:
            validation['issues'].append(f'Validation error: {e}')
        
        return validation
    
    def get_engine_info(self) -> Dict[str, Any]:
        """Get OCR engine information and status."""
        try:
            return {
                'engine': 'easyocr',
                'version': easyocr.__version__,
                'languages': self.languages,
                'confidence_threshold': self.confidence_threshold * 100,  # Convert back to percentage
                'gpu_enabled': self.gpu_enabled,
                'paragraph_mode': self.paragraph_mode,
                'status': 'ready'
            }
        except Exception as e:
            return {
                'engine': 'easyocr',
                'status': 'error',
                'error': str(e)
            }


# Global engine instance
_ocr_engine: Optional[OCREngine] = None


def get_ocr_engine() -> OCREngine:
    """Get global OCR engine instance."""
    global _ocr_engine
    if _ocr_engine is None:
        _ocr_engine = OCREngine()
    return _ocr_engine 
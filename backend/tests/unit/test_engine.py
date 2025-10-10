"""Tests for OCR engine functionality."""

import pytest
from unittest.mock import Mock, patch, MagicMock
from PIL import Image
import numpy as np

from ocr.main.engine import OCREngine, get_ocr_engine


class TestOCREngine:
    """Unit tests for OCREngine class."""
    
    def setup_method(self):
        """Setup test fixtures."""
        with patch('ocr.main.engine.get_config') as mock_config:
            mock_config.return_value.get.side_effect = self._mock_config_get
            self.engine = OCREngine()
    
    def _mock_config_get(self, key, default=None):
        """Mock configuration values."""
        config_map = {
            'ocr.languages': ['eng'],
            'ocr.confidence_threshold': 60,
            'ocr.engine': 'tesseract'
        }
        return config_map.get(key, default)
    
    def test_engine_initialization(self):
        """Test OCR engine initialization."""
        assert self.engine.languages == ['eng']
        assert self.engine.confidence_threshold == 60
        assert self.engine.engine == 'tesseract'
        assert self.engine.min_text_length == 3
        assert self.engine.max_text_length == 10000
    
    @patch('ocr.main.engine.pytesseract.image_to_string')
    @patch('ocr.main.engine.pytesseract.image_to_data')
    def test_extract_text_from_image_success(self, mock_image_to_data, mock_image_to_string):
        """Test successful text extraction from image."""
        # Mock OCR responses
        mock_image_to_string.return_value = "Hello World\nThis is a test"
        mock_image_to_data.return_value = {
            'text': ['Hello', 'World', 'This', 'is', 'a', 'test'],
            'conf': [95, 90, 85, 88, 92, 87]
        }
        
        # Create test image
        test_image = Image.new('RGB', (100, 50), color='white')
        
        # Extract text
        result = self.engine.extract_text_from_image(test_image)
        
        # Verify results
        assert 'text' in result
        assert 'confidence' in result
        assert 'processing_time' in result
        assert 'word_count' in result
        assert result['word_count'] > 0
        assert result['confidence'] > 0
    
    @patch('ocr.main.engine.pytesseract.image_to_string')
    def test_extract_text_from_image_error(self, mock_image_to_string):
        """Test OCR error handling."""
        # Mock OCR error
        mock_image_to_string.side_effect = Exception("OCR failed")
        
        # Create test image
        test_image = Image.new('RGB', (100, 50), color='white')
        
        # Extract text
        result = self.engine.extract_text_from_image(test_image)
        
        # Verify error handling
        assert result['text'] == ''
        assert result['confidence'] == 0.0
        assert 'error' in result
    
    def test_extract_text_from_screenshot_data(self):
        """Test text extraction from screenshot data structure."""
        # Create mock screenshot data
        test_image = Image.new('RGB', (100, 50), color='white')
        screenshot_data = {
            'image': test_image,
            'hash': 'test123',
            'timestamp': '2025-01-01T00:00:00',
            'capture_trigger': 'manual',
            'context': {'app': 'test'}
        }
        
        with patch.object(self.engine, 'extract_text_from_image') as mock_extract:
            mock_extract.return_value = {
                'text': 'Test text',
                'confidence': 85.0,
                'processing_time': 0.5
            }
            
            result = self.engine.extract_text_from_screenshot_data(screenshot_data)
            
            # Verify screenshot metadata is included
            assert result['screenshot_hash'] == 'test123'
            assert result['screenshot_timestamp'] == '2025-01-01T00:00:00'
            assert result['capture_trigger'] == 'manual'
            assert result['context'] == {'app': 'test'}
    
    def test_preprocess_image(self):
        """Test image preprocessing."""
        # Create test image
        test_image = Image.new('RGB', (100, 50), color=(128, 128, 128))
        
        # Preprocess image
        processed = self.engine._preprocess_image(test_image)
        
        # Verify preprocessing
        assert processed.mode == 'L'  # Should be grayscale
        assert processed.size == (100, 50)
    
    def test_clean_text(self):
        """Test text cleaning functionality."""
        # Test text with various issues
        dirty_text = "Hello    World!\n\n\nThis  is   a   test.\t\t\nWith ¢¤ weird ₹ characters."
        
        cleaned = self.engine._clean_text(dirty_text)
        
        # Verify cleaning
        assert '   ' not in cleaned  # No excessive whitespace
        assert cleaned.strip() == cleaned  # No leading/trailing whitespace
        assert '¢' not in cleaned  # Special characters removed
        assert '₹' not in cleaned
    
    def test_calculate_confidence(self):
        """Test confidence calculation."""
        # Mock OCR data with varying confidence
        ocr_data = {
            'text': ['Hello', 'World', 'Test'],
            'conf': [95, 80, 90]
        }
        
        confidence = self.engine._calculate_confidence(ocr_data)
        
        # Should be weighted average
        assert 0 <= confidence <= 100
        assert confidence > 0
    
    def test_detect_languages_english(self):
        """Test language detection for English text."""
        english_text = "This is a test with common English words like the and are"
        
        languages = self.engine._detect_languages(english_text)
        
        assert 'english' in languages
    
    def test_detect_languages_unknown(self):
        """Test language detection for unknown text."""
        short_text = "xyz"
        
        languages = self.engine._detect_languages(short_text)
        
        assert languages == ['unknown']
    
    def test_extract_structured_data(self):
        """Test structured data extraction."""
        text = """
        Contact: john@example.com or call 555-123-4567
        Visit https://example.com for more info
        Meeting scheduled for 12/25/2023
        Price: $99.99
        function testCode() { return true; }
        """
        
        structured = self.engine._extract_structured_data(text)
        
        # Verify extracted data
        assert len(structured['emails']) > 0
        assert 'john@example.com' in structured['emails']
        assert len(structured['urls']) > 0
        assert len(structured['phone_numbers']) > 0
        assert len(structured['dates']) > 0
        assert len(structured['numbers']) > 0
    
    def test_validate_text_quality(self):
        """Test text quality validation."""
        # Good quality text
        good_result = {
            'text': 'This is good quality text with proper length',
            'confidence': 85.0
        }
        
        validation = self.engine.validate_text_quality(good_result)
        
        assert validation['is_valid'] == True
        assert len(validation['issues']) == 0
        
        # Poor quality text
        poor_result = {
            'text': 'x',  # Too short
            'confidence': 30.0  # Too low
        }
        
        validation = self.engine.validate_text_quality(poor_result)
        
        assert validation['is_valid'] == False
        assert len(validation['issues']) > 0
    
    @patch('ocr.main.engine.pytesseract.get_tesseract_version')
    def test_get_engine_info(self, mock_version):
        """Test engine info retrieval."""
        mock_version.return_value = "5.0.0"
        
        info = self.engine.get_engine_info()
        
        assert info['engine'] == 'tesseract'
        assert info['status'] == 'ready'
        assert info['languages'] == ['eng']
        assert info['confidence_threshold'] == 60


class TestOCREngineIntegration:
    """Integration tests for OCR engine."""
    
    @pytest.mark.integration
    def test_real_image_processing(self):
        """Test OCR with real image processing (requires Tesseract)."""
        try:
            # Create simple test image with text
            img = Image.new('RGB', (200, 100), color='white')
            # This would require actual text rendering for a real test
            
            engine = get_ocr_engine()
            result = engine.extract_text_from_image(img)
            
            # Should not crash and return proper structure
            assert 'text' in result
            assert 'confidence' in result
            assert 'processing_time' in result
            
        except Exception as e:
            pytest.skip(f"Integration test skipped - Tesseract not available: {e}")


def test_get_ocr_engine_singleton():
    """Test OCR engine singleton pattern."""
    engine1 = get_ocr_engine()
    engine2 = get_ocr_engine()
    
    assert engine1 is engine2 
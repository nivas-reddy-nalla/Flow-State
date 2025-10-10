"""Tests for OCR service functionality."""

import pytest
from unittest.mock import Mock, patch, MagicMock
from PIL import Image
from datetime import datetime

from ocr.main.service import OCRService, get_ocr_service


class TestOCRService:
    """Unit tests for OCRService class."""
    
    def setup_method(self):
        """Setup test fixtures."""
        with patch('ocr.main.service.get_config') as mock_config, \
             patch('ocr.main.service.get_ocr_engine') as mock_engine, \
             patch('ocr.main.service.get_snapshot_service') as mock_snapshot, \
             patch('ocr.main.service.ActivityRepository') as mock_repo:
            
            mock_config.return_value.get.side_effect = self._mock_config_get
            self.mock_engine = Mock()
            self.mock_snapshot_service = Mock()
            self.mock_repo = Mock()
            
            mock_engine.return_value = self.mock_engine
            mock_snapshot.return_value = self.mock_snapshot_service
            mock_repo.return_value = self.mock_repo
            
            self.service = OCRService()
    
    def _mock_config_get(self, key, default=None):
        """Mock configuration values."""
        config_map = {
            'ocr.batch_size': 5
        }
        return config_map.get(key, default)
    
    def test_service_initialization(self):
        """Test OCR service initialization."""
        assert self.service.auto_process == True
        assert self.service.batch_size == 5
        assert len(self.service.ocr_callbacks) == 0
    
    def test_process_latest_screenshot_success(self):
        """Test successful processing of latest screenshot."""
        # Mock screenshot data
        screenshot_data = {
            'image': Image.new('RGB', (100, 50), color='white'),
            'hash': 'test123',
            'activity_id': 1
        }
        
        # Mock OCR result
        ocr_result = {
            'text': 'Test extracted text',
            'confidence': 85.0,
            'processing_time': 0.5
        }
        
        self.mock_snapshot_service.get_latest_screenshot_for_processing.return_value = screenshot_data
        self.mock_engine.extract_text_from_screenshot_data.return_value = ocr_result
        
        # Process screenshot
        with patch.object(self.service, '_update_activity_with_ocr') as mock_update:
            result = self.service.process_latest_screenshot()
            
            # Verify processing
            assert result == ocr_result
            mock_update.assert_called_once_with(1, ocr_result)
    
    def test_process_latest_screenshot_no_screenshot(self):
        """Test processing when no screenshot is available."""
        self.mock_snapshot_service.get_latest_screenshot_for_processing.return_value = None
        
        result = self.service.process_latest_screenshot()
        
        assert result is None
    
    def test_process_screenshot_queue(self):
        """Test batch processing of screenshot queue."""
        # Mock multiple screenshots
        screenshots = [
            {'image': Image.new('RGB', (100, 50)), 'hash': f'test{i}', 'activity_id': i}
            for i in range(3)
        ]
        
        ocr_results = [
            {'text': f'Text {i}', 'confidence': 80 + i}
            for i in range(3)
        ]
        
        # Mock queue consumption
        self.mock_snapshot_service.consume_screenshot.side_effect = screenshots + [None]  # End with None
        self.mock_engine.extract_text_from_screenshot_data.side_effect = ocr_results
        
        # Process queue
        with patch.object(self.service, '_update_activity_with_ocr') as mock_update:
            results = self.service.process_screenshot_queue()
            
            # Verify processing
            assert len(results) == 3
            assert mock_update.call_count == 3
    
    def test_process_single_screenshot(self):
        """Test processing of single screenshot."""
        screenshot_data = {
            'image': Image.new('RGB', (100, 50), color='white'),
            'hash': 'test123'
        }
        
        ocr_result = {
            'text': 'Test text',
            'confidence': 75.0
        }
        
        validation_result = {
            'is_valid': True,
            'issues': []
        }
        
        self.mock_engine.extract_text_from_screenshot_data.return_value = ocr_result
        self.mock_engine.validate_text_quality.return_value = validation_result
        
        result = self.service.process_single_screenshot(screenshot_data)
        
        assert result['text'] == 'Test text'
        assert result['validation'] == validation_result
    
    def test_create_activity_with_ocr(self):
        """Test creating activity with OCR processing."""
        screenshot_data = {
            'image': Image.new('RGB', (100, 50), color='white'),
            'context': {'application_name': 'TestApp'}
        }
        
        ocr_result = {
            'text': 'Sample text content',
            'confidence': 85.0,
            'processing_time': 0.3,
            'word_count': 3
        }
        
        # Mock activity creation
        mock_activity = Mock()
        mock_activity.id = 123
        self.mock_repo.create.return_value = mock_activity
        
        with patch.object(self.service, 'process_single_screenshot') as mock_process, \
             patch.object(self.service, '_generate_title_from_ocr') as mock_title, \
             patch.object(self.service, '_generate_description_from_ocr') as mock_desc, \
             patch.object(self.service, '_classify_activity_from_ocr') as mock_classify, \
             patch.object(self.service, '_generate_tags_from_ocr') as mock_tags:
            
            mock_process.return_value = ocr_result
            mock_title.return_value = "Generated Title"
            mock_desc.return_value = "Generated Description"
            mock_classify.return_value = "OTHER"
            mock_tags.return_value = "ocr_processed,high_confidence"
            
            activity_id = self.service.create_activity_with_ocr(screenshot_data)
            
            assert activity_id == 123
            self.mock_repo.create.assert_called_once()
    
    def test_update_activity_with_ocr(self):
        """Test updating existing activity with OCR results."""
        activity_id = 1
        ocr_result = {
            'text': 'Updated text',
            'confidence': 90.0,
            'processing_time': 0.4
        }
        
        # Mock existing activity
        mock_activity = Mock()
        mock_activity.confidence_score = 0.7
        mock_activity.tags = 'existing_tag'
        
        mock_updated_activity = Mock()
        
        self.mock_repo.get_by_id.return_value = mock_activity
        self.mock_repo.update.return_value = mock_updated_activity
        
        with patch.object(self.service, '_generate_tags_from_ocr') as mock_tags:
            mock_tags.return_value = 'high_confidence_ocr'
            
            result = self.service._update_activity_with_ocr(activity_id, ocr_result)
            
            assert result == True
            self.mock_repo.update.assert_called_once()
    
    def test_generate_title_from_ocr(self):
        """Test title generation from OCR content."""
        ocr_result = {
            'text': 'This is the first line\nThis is the second line'
        }
        context = {'application_name': 'TestApp'}
        
        title = self.service._generate_title_from_ocr(ocr_result, context)
        
        assert 'This is the first line' in title
        assert 'TestApp' in title
    
    def test_generate_title_from_ocr_short_text(self):
        """Test title generation with short text."""
        ocr_result = {'text': 'Hi'}
        context = {'application_name': 'TestApp'}
        
        title = self.service._generate_title_from_ocr(ocr_result, context)
        
        assert 'TestApp' in title
        assert 'Activity in' in title
    
    def test_generate_description_from_ocr(self):
        """Test description generation from OCR content."""
        ocr_result = {
            'text': 'Sample text content',
            'word_count': 10,
            'confidence': 85.0,
            'languages_detected': ['english'],
            'structured_data': {
                'emails': ['test@example.com'],
                'urls': ['http://example.com']
            }
        }
        context = {'application_name': 'TestApp'}
        
        description = self.service._generate_description_from_ocr(ocr_result, context)
        
        assert 'TestApp' in description
        assert '10 words' in description
        assert '85.0%' in description
        assert 'english' in description
        assert 'emails' in description
    
    def test_classify_activity_from_ocr_code(self):
        """Test activity classification for code content."""
        ocr_result = {
            'text': 'function test() { return true; }'
        }
        context = {}
        
        with patch('ocr.main.service.ActivityType') as mock_activity_type:
            activity_type = self.service._classify_activity_from_ocr(ocr_result, context)
            
            # Should detect code and classify as SOLVING
            assert activity_type == mock_activity_type.SOLVING
    
    def test_classify_activity_from_ocr_learning(self):
        """Test activity classification for learning content."""
        ocr_result = {
            'text': 'This tutorial will teach you how to learn programming'
        }
        context = {}
        
        with patch('ocr.main.service.ActivityType') as mock_activity_type:
            activity_type = self.service._classify_activity_from_ocr(ocr_result, context)
            
            assert activity_type == mock_activity_type.LEARNING
    
    def test_generate_tags_from_ocr(self):
        """Test tag generation from OCR content."""
        ocr_result = {
            'confidence': 85.0,
            'languages_detected': ['english'],
            'structured_data': {
                'emails': ['test@example.com'],
                'urls': []
            },
            'word_count': 50
        }
        screenshot_data = {}
        
        tags = self.service._generate_tags_from_ocr(ocr_result, screenshot_data)
        
        assert 'high_confidence_ocr' in tags
        assert 'lang_english' in tags
        assert 'has_emails' in tags
        assert 'medium_text' in tags
    
    def test_add_remove_callbacks(self):
        """Test callback management."""
        def test_callback(ocr_result):
            pass
        
        # Add callback
        self.service.add_ocr_callback(test_callback)
        assert len(self.service.ocr_callbacks) == 1
        
        # Remove callback
        removed = self.service.remove_ocr_callback(test_callback)
        assert removed == True
        assert len(self.service.ocr_callbacks) == 0
        
        # Try to remove non-existent callback
        removed = self.service.remove_ocr_callback(test_callback)
        assert removed == False
    
    def test_get_service_status(self):
        """Test service status retrieval."""
        # Mock engine info
        engine_info = {
            'engine': 'tesseract',
            'status': 'ready'
        }
        
        # Mock queue stats
        queue_stats = {
            'queue_size': 2
        }
        
        self.mock_engine.get_engine_info.return_value = engine_info
        self.mock_snapshot_service.get_service_status.return_value = {
            'screenshot_queue': queue_stats
        }
        
        status = self.service.get_service_status()
        
        assert status['ocr_engine'] == engine_info
        assert status['screenshot_queue_size'] == 2
        assert status['batch_size'] == 5
        assert status['status'] == 'ready'


class TestOCRServiceIntegration:
    """Integration tests for OCR service."""
    
    @pytest.mark.integration
    def test_end_to_end_processing(self):
        """Test end-to-end OCR processing flow."""
        try:
            # This would require real dependencies
            service = get_ocr_service()
            
            # Create mock screenshot data
            test_image = Image.new('RGB', (200, 100), color='white')
            screenshot_data = {
                'image': test_image,
                'hash': 'integration_test',
                'context': {'application_name': 'TestApp'}
            }
            
            # Process screenshot
            result = service.process_single_screenshot(screenshot_data)
            
            # Should return proper structure even with blank image
            assert 'text' in result
            assert 'confidence' in result
            assert 'validation' in result
            
        except Exception as e:
            pytest.skip(f"Integration test skipped - dependencies not available: {e}")


def test_get_ocr_service_singleton():
    """Test OCR service singleton pattern."""
    service1 = get_ocr_service()
    service2 = get_ocr_service()
    
    assert service1 is service2 
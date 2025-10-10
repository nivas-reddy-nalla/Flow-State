"""Tests for screenshot capture functionality."""

import pytest
import tempfile
import os
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

from snapshot.main.capture import ScreenshotCapture
from main.config_loader import get_config


class TestScreenshotCapture:
    """Test ScreenshotCapture functionality."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        
        # Mock configuration
        self.mock_config = Mock()
        self.mock_config.get.side_effect = lambda key, default=None: {
            'snapshot.save_path': self.temp_dir,
            'snapshot.image_format': 'png',
            'snapshot.quality': 85,
            'snapshot.max_files': 100
        }.get(key, default)
        
        with patch('snapshot.main.capture.get_config', return_value=self.mock_config):
            self.capture = ScreenshotCapture()
    
    def teardown_method(self):
        """Clean up test fixtures."""
        # Clean up temp directory
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_initialization(self):
        """Test ScreenshotCapture initialization."""
        assert self.capture.screenshot_dir == Path(self.temp_dir)
        assert self.capture.image_format == 'png'
        assert self.capture.quality == 85
        assert self.capture.max_files == 100
        assert os.path.exists(self.temp_dir)
    
    @patch('snapshot.main.capture.CG')
    @patch('snapshot.main.capture.Image')
    def test_capture_screen_success(self, mock_image, mock_cg):
        """Test successful screen capture."""
        # Mock Core Graphics calls
        mock_cg.CGGetActiveDisplayList.return_value = (0, [12345], 1)
        mock_cg.CGDisplayCreateImage.return_value = Mock()
        mock_cg.CGImageGetWidth.return_value = 1920
        mock_cg.CGImageGetHeight.return_value = 1080
        mock_cg.CGImageGetBytesPerRow.return_value = 7680
        mock_cg.CGDataProviderCopyData.return_value = Mock()
        mock_cg.CFDataGetBytePtr.return_value = Mock()
        
        # Mock PIL Image
        mock_pil_image = Mock()
        mock_pil_image.mode = "RGB"
        mock_image.frombuffer.return_value = mock_pil_image
        
        result = self.capture.capture_screen()
        
        assert result is not None
        assert result.startswith(self.temp_dir)
        assert result.endswith('.png')
        mock_pil_image.save.assert_called_once()
    
    @patch('snapshot.main.capture.CG')
    def test_capture_screen_no_displays(self, mock_cg):
        """Test screen capture when no displays are found."""
        mock_cg.CGGetActiveDisplayList.return_value = (1, [], 0)  # Error condition
        
        result = self.capture.capture_screen()
        
        assert result is None
    
    @patch('snapshot.main.capture.CG')
    def test_capture_screen_invalid_screen_id(self, mock_cg):
        """Test screen capture with invalid screen ID."""
        mock_cg.CGGetActiveDisplayList.return_value = (0, [12345], 1)
        mock_cg.CGDisplayCreateImage.return_value = Mock()
        mock_cg.CGImageGetWidth.return_value = 1920
        mock_cg.CGImageGetHeight.return_value = 1080
        mock_cg.CGImageGetBytesPerRow.return_value = 7680
        mock_cg.CGDataProviderCopyData.return_value = Mock()
        mock_cg.CFDataGetBytePtr.return_value = Mock()
        
        with patch('snapshot.main.capture.Image') as mock_image:
            mock_pil_image = Mock()
            mock_pil_image.mode = "RGB"
            mock_image.frombuffer.return_value = mock_pil_image
            
            # Should fallback to screen 0 when invalid screen ID is provided
            result = self.capture.capture_screen(screen_id=999)
            assert result is not None
    
    @patch('snapshot.main.capture.NSWorkspace')
    def test_get_active_application_info_success(self, mock_workspace):
        """Test getting active application info successfully."""
        mock_app = {
            'NSApplicationName': 'TestApp',
            'NSApplicationBundleIdentifier': 'com.test.app',
            'NSApplicationProcessIdentifier': 1234,
            'NSApplicationPath': '/Applications/TestApp.app',
            'NSApplicationLaunchDate': '2023-07-26'
        }
        
        mock_workspace.sharedWorkspace.return_value.activeApplication.return_value = mock_app
        
        result = self.capture.get_active_application_info()
        
        assert result['name'] == 'TestApp'
        assert result['bundle_id'] == 'com.test.app'
        assert result['pid'] == 1234
        assert result['path'] == '/Applications/TestApp.app'
        assert result['launch_date'] == '2023-07-26'
    
    @patch('snapshot.main.capture.NSWorkspace')
    def test_get_active_application_info_no_app(self, mock_workspace):
        """Test getting active application info when no app is active."""
        mock_workspace.sharedWorkspace.return_value.activeApplication.return_value = None
        
        result = self.capture.get_active_application_info()
        
        assert result['name'] is None
        assert result['bundle_id'] is None
        assert result['pid'] is None
    
    @patch('snapshot.main.capture.NSScreen')
    def test_get_screen_info_success(self, mock_nsscreen):
        """Test getting screen information successfully."""
        mock_screen1 = Mock()
        mock_screen1.frame.return_value.size.width = 1920
        mock_screen1.frame.return_value.size.height = 1080
        mock_screen1.frame.return_value.origin.x = 0
        mock_screen1.frame.return_value.origin.y = 0
        
        mock_screen2 = Mock()
        mock_screen2.frame.return_value.size.width = 1680
        mock_screen2.frame.return_value.size.height = 1050
        mock_screen2.frame.return_value.origin.x = 1920
        mock_screen2.frame.return_value.origin.y = 0
        
        mock_nsscreen.screens.return_value = [mock_screen1, mock_screen2]
        mock_nsscreen.mainScreen.return_value = mock_screen1
        
        result = self.capture.get_screen_info()
        
        assert result['num_screens'] == 2
        assert len(result['screens']) == 2
        
        screen1_info = result['screens'][0]
        assert screen1_info['width'] == 1920
        assert screen1_info['height'] == 1080
        assert screen1_info['is_main'] is True
        
        screen2_info = result['screens'][1]
        assert screen2_info['width'] == 1680
        assert screen2_info['height'] == 1050
        assert screen2_info['is_main'] is False
    
    def test_cleanup_old_screenshots(self):
        """Test cleanup of old screenshots."""
        # Create test files
        test_files = []
        for i in range(5):
            file_path = Path(self.temp_dir) / f"screenshot_{i}.png"
            file_path.touch()
            test_files.append(file_path)
        
        # Set max files to 3
        self.capture.max_files = 3
        
        # Call cleanup
        self.capture._cleanup_old_screenshots()
        
        # Check that only 3 files remain
        remaining_files = list(Path(self.temp_dir).glob("screenshot_*.png"))
        assert len(remaining_files) == 3
    
    @patch('snapshot.main.capture.Image')
    def test_resize_screenshot_success(self, mock_image):
        """Test successful screenshot resizing."""
        # Create a test file
        test_file = Path(self.temp_dir) / "test_screenshot.png"
        test_file.touch()
        
        # Mock PIL Image
        mock_img = Mock()
        mock_img.size = (3840, 2160)  # 4K resolution
        mock_image.open.return_value = mock_img
        
        mock_resized = Mock()
        mock_img.resize.return_value = mock_resized
        
        result = self.capture.resize_screenshot(str(test_file), max_width=1920, max_height=1080)
        
        assert result is True
        mock_img.resize.assert_called_once()
        mock_resized.save.assert_called_once()
    
    @patch('snapshot.main.capture.Image')
    def test_resize_screenshot_no_resize_needed(self, mock_image):
        """Test resize when no resizing is needed."""
        test_file = Path(self.temp_dir) / "test_screenshot.png"
        test_file.touch()
        
        mock_img = Mock()
        mock_img.size = (1280, 720)  # Smaller than max dimensions
        mock_image.open.return_value = mock_img
        
        result = self.capture.resize_screenshot(str(test_file), max_width=1920, max_height=1080)
        
        assert result is True
        mock_img.resize.assert_not_called()
    
    def test_get_file_stats_empty_directory(self):
        """Test file statistics for empty directory."""
        result = self.capture.get_file_stats()
        
        assert result['total_files'] == 0
        assert result['total_size_bytes'] == 0
        assert result['total_size_mb'] == 0
        assert result['oldest_file'] is None
        assert result['newest_file'] is None
    
    def test_get_file_stats_with_files(self):
        """Test file statistics with existing files."""
        # Create test files
        file1 = Path(self.temp_dir) / "screenshot_1.png"
        file2 = Path(self.temp_dir) / "screenshot_2.png"
        
        file1.write_bytes(b"test data 1" * 100)  # 1100 bytes
        file2.write_bytes(b"test data 2" * 200)  # 2200 bytes
        
        result = self.capture.get_file_stats()
        
        assert result['total_files'] == 2
        assert result['total_size_bytes'] == 3300
        assert result['total_size_mb'] == 0.00  # Rounded
        assert result['oldest_file'] is not None
        assert result['newest_file'] is not None
        assert result['directory'] == self.temp_dir


class TestScreenshotCaptureIntegration:
    """Integration tests for screenshot capture."""
    
    def setup_method(self):
        """Set up integration test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
    
    def teardown_method(self):
        """Clean up integration test fixtures."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    @pytest.mark.skipif(not hasattr(os, 'uname') or os.uname().sysname != 'Darwin',
                       reason="macOS-specific functionality")
    def test_real_screen_info(self):
        """Test getting real screen information on macOS."""
        with patch('snapshot.main.capture.get_config') as mock_config_func:
            mock_config = Mock()
            mock_config.get.side_effect = lambda key, default=None: {
                'snapshot.save_path': self.temp_dir,
                'snapshot.image_format': 'png',
                'snapshot.quality': 85,
                'snapshot.max_files': 100
            }.get(key, default)
            mock_config_func.return_value = mock_config
            
            capture = ScreenshotCapture()
            screen_info = capture.get_screen_info()
            
            assert 'num_screens' in screen_info
            assert 'screens' in screen_info
            assert screen_info['num_screens'] >= 1
            
            if screen_info['num_screens'] > 0:
                main_screen = screen_info['screens'][0]
                assert 'width' in main_screen
                assert 'height' in main_screen
                assert main_screen['width'] > 0
                assert main_screen['height'] > 0


class TestScreenshotCaptureErrorHandling:
    """Test error handling in screenshot capture."""
    
    def setup_method(self):
        """Set up error handling test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        
        mock_config = Mock()
        mock_config.get.side_effect = lambda key, default=None: {
            'snapshot.save_path': self.temp_dir,
            'snapshot.image_format': 'png',
            'snapshot.quality': 85,
            'snapshot.max_files': 100
        }.get(key, default)
        
        with patch('snapshot.main.capture.get_config', return_value=mock_config):
            self.capture = ScreenshotCapture()
    
    def teardown_method(self):
        """Clean up error handling test fixtures."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    @patch('snapshot.main.capture.CG')
    def test_capture_screen_exception(self, mock_cg):
        """Test exception handling during screen capture."""
        mock_cg.CGGetActiveDisplayList.side_effect = Exception("Test exception")
        
        result = self.capture.capture_screen()
        
        assert result is None
    
    @patch('snapshot.main.capture.NSWorkspace')
    def test_get_active_app_info_exception(self, mock_workspace):
        """Test exception handling when getting app info."""
        mock_workspace.sharedWorkspace.side_effect = Exception("Test exception")
        
        result = self.capture.get_active_application_info()
        
        assert result['name'] is None
        assert result['bundle_id'] is None
        assert result['pid'] is None
    
    @patch('snapshot.main.capture.NSScreen')
    def test_get_screen_info_exception(self, mock_nsscreen):
        """Test exception handling when getting screen info."""
        mock_nsscreen.screens.side_effect = Exception("Test exception")
        
        result = self.capture.get_screen_info()
        
        assert result['num_screens'] == 0
        assert result['screens'] == [] 
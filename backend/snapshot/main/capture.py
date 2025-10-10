"""Screenshot capture functionality for FlowState using mss library."""

import time
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
import io

import mss
import mss.tools
from PIL import Image
import numpy as np

from main.logger import get_logger
from main.config_loader import get_config

logger = get_logger(__name__)


class ScreenshotCapture:
    """Memory-based screenshot capture using mss library."""
    
    def __init__(self):
        """Initialize screenshot capture with configuration."""
        self.config = get_config()
        
        # Screenshot memory cache for processing
        self.screenshot_queue: List[Dict[str, Any]] = []
        self.max_queue_size = self.config.get('snapshot.max_queue_size', 5)
        
        # Image optimization settings
        self.max_resolution = tuple(self.config.get('snapshot.max_resolution', [1920, 1080]))
        self.image_quality = self.config.get('snapshot.quality', 85)
        
        # Privacy settings
        self.privacy_mode = self.config.get('snapshot.privacy_mode', True)
        self.sensitive_patterns = [
            'password', 'passwd', 'token', 'secret', 'private',
            'credit card', 'bank', 'ssn', 'social security'
        ]
        
        # Initialize mss
        self.sct = mss.mss()
        
        logger.info("Screenshot capture initialized with mss library (memory-based)")
    
    def capture_screen_manual(self, monitor: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """
        Manually capture a screenshot and add to processing queue.
        
        Args:
            monitor: Monitor index (None for primary)
            
        Returns:
            Screenshot data dictionary or None if capture failed
        """
        try:
            # Get monitor info
            if monitor is None:
                monitor_info = self.sct.monitors[1]  # Primary monitor
            else:
                if monitor >= len(self.sct.monitors):
                    logger.warning(f"Monitor {monitor} not found, using primary")
                    monitor_info = self.sct.monitors[1]
                else:
                    monitor_info = self.sct.monitors[monitor]
            
            # Capture screenshot
            screenshot = self.sct.grab(monitor_info)
            
            # Convert to PIL Image
            pil_image = Image.frombytes(
                'RGB',
                (screenshot.width, screenshot.height),
                screenshot.rgb
            )
            
            # Optimize image for processing
            optimized_image = self._optimize_image(pil_image)
            
            # Create screenshot data
            screenshot_data = {
                'image': optimized_image,
                'timestamp': datetime.utcnow(),
                'monitor_info': {
                    'width': screenshot.width,
                    'height': screenshot.height,
                    'monitor_id': monitor or 1
                },
                'hash': self._calculate_image_hash(optimized_image),
                'size_bytes': self._estimate_image_size(optimized_image)
            }
            
            # Add to processing queue
            self._add_to_queue(screenshot_data)
            
            logger.info(f"Screenshot captured: {screenshot.width}x{screenshot.height}")
            return screenshot_data
            
        except Exception as e:
            logger.error(f"Screenshot capture failed: {e}")
            return None
    
    def capture_window_area(self, bounds: Dict[str, int]) -> Optional[Dict[str, Any]]:
        """
        Capture specific window area.
        
        Args:
            bounds: Dictionary with 'x', 'y', 'width', 'height'
            
        Returns:
            Screenshot data dictionary or None if capture failed
        """
        try:
            # Define capture area
            monitor = {
                'left': bounds.get('x', 0),
                'top': bounds.get('y', 0),
                'width': bounds.get('width', 800),
                'height': bounds.get('height', 600)
            }
            
            # Capture window area
            screenshot = self.sct.grab(monitor)
            
            # Convert to PIL Image
            pil_image = Image.frombytes(
                'RGB',
                (screenshot.width, screenshot.height),
                screenshot.rgb
            )
            
            # Optimize image for processing
            optimized_image = self._optimize_image(pil_image)
            
            # Create screenshot data
            screenshot_data = {
                'image': optimized_image,
                'timestamp': datetime.utcnow(),
                'capture_area': bounds,
                'hash': self._calculate_image_hash(optimized_image),
                'size_bytes': self._estimate_image_size(optimized_image)
            }
            
            # Add to processing queue
            self._add_to_queue(screenshot_data)
            
            logger.info(f"Window area captured: {screenshot.width}x{screenshot.height}")
            return screenshot_data
            
        except Exception as e:
            logger.error(f"Window area capture failed: {e}")
            return None
    
    def get_screen_info(self) -> Dict[str, Any]:
        """Get information about available screens."""
        try:
            monitors = self.sct.monitors
            screen_info = {
                'num_screens': len(monitors) - 1,  # First is "all monitors"
                'screens': []
            }
            
            for i, monitor in enumerate(monitors[1:], 1):  # Skip "all monitors"
                screen_data = {
                    'id': i,
                    'width': monitor['width'],
                    'height': monitor['height'],
                    'left': monitor['left'],
                    'top': monitor['top'],
                    'is_main': i == 1  # First monitor is typically main
                }
                screen_info['screens'].append(screen_data)
            
            return screen_info
            
        except Exception as e:
            logger.error(f"Failed to get screen info: {e}")
            return {'num_screens': 0, 'screens': []}
    
    def get_active_application_info(self) -> Dict[str, Any]:
        """Get information about the currently active application."""
        try:
            # Since we're using mss, we don't have direct access to app info
            # This would typically come from the UI layer that triggered the capture
            # For now, return basic info that can be enhanced by the calling code
            return {
                'name': None,
                'bundle_id': None,
                'pid': None,
                'detection_method': 'mss_placeholder'
            }
            
        except Exception as e:
            logger.error(f"Failed to get active application info: {e}")
            return {'name': None, 'bundle_id': None, 'pid': None}
    
    def get_processing_queue(self) -> List[Dict[str, Any]]:
        """Get current processing queue."""
        return self.screenshot_queue.copy()
    
    def get_latest_screenshot(self) -> Optional[Dict[str, Any]]:
        """Get the most recent screenshot from queue."""
        if self.screenshot_queue:
            return self.screenshot_queue[-1]
        return None
    
    def pop_screenshot(self) -> Optional[Dict[str, Any]]:
        """Pop the oldest screenshot from queue for processing."""
        if self.screenshot_queue:
            return self.screenshot_queue.pop(0)
        return None
    
    def clear_queue(self):
        """Clear the processing queue."""
        self.screenshot_queue.clear()
        logger.info("Screenshot queue cleared")
    
    def is_sensitive_content(self, window_title: str = "", app_name: str = "") -> bool:
        """Check if content might be sensitive based on patterns."""
        if not self.privacy_mode:
            return False
            
        combined = f"{app_name} {window_title}".lower()
        
        # Check against sensitive patterns
        for pattern in self.sensitive_patterns:
            if pattern in combined:
                logger.debug(f"Sensitive content detected: {pattern}")
                return True
        
        # Check for specific sensitive apps
        sensitive_apps = ['1password', 'lastpass', 'bitwarden', 'keychain', 'wallet']
        for app in sensitive_apps:
            if app in app_name.lower():
                logger.debug(f"Sensitive app detected: {app}")
                return True
        
        return False
    
    def get_queue_statistics(self) -> Dict[str, Any]:
        """Get statistics about the processing queue."""
        if not self.screenshot_queue:
            return {
                'queue_size': 0,
                'total_size_bytes': 0,
                'oldest_timestamp': None,
                'newest_timestamp': None
            }
        
        total_size = sum(item.get('size_bytes', 0) for item in self.screenshot_queue)
        timestamps = [item['timestamp'] for item in self.screenshot_queue]
        
        return {
            'queue_size': len(self.screenshot_queue),
            'total_size_bytes': total_size,
            'total_size_mb': round(total_size / (1024 * 1024), 2),
            'oldest_timestamp': min(timestamps).isoformat(),
            'newest_timestamp': max(timestamps).isoformat(),
            'max_queue_size': self.max_queue_size
        }
    
    def _add_to_queue(self, screenshot_data: Dict[str, Any]):
        """Add screenshot to processing queue with size management."""
        # Add new screenshot
        self.screenshot_queue.append(screenshot_data)
        
        # Remove old screenshots if queue is full
        while len(self.screenshot_queue) > self.max_queue_size:
            removed = self.screenshot_queue.pop(0)
            logger.debug(f"Removed old screenshot from queue: {removed['timestamp']}")
    
    def _optimize_image(self, image: Image.Image) -> Image.Image:
        """Optimize image for processing."""
        # Check if resizing is needed
        if image.width > self.max_resolution[0] or image.height > self.max_resolution[1]:
            # Calculate scaling factor
            scale = min(
                self.max_resolution[0] / image.width,
                self.max_resolution[1] / image.height
            )
            new_size = (int(image.width * scale), int(image.height * scale))
            
            # Resize using high-quality resampling
            optimized = image.resize(new_size, Image.Resampling.LANCZOS)
            logger.debug(f"Resized screenshot from {image.size} to {optimized.size}")
            return optimized
        
        return image
    
    def _calculate_image_hash(self, image: Image.Image, size: int = 8) -> str:
        """Calculate perceptual hash of image for change detection."""
        try:
            # Resize and convert to grayscale
            small = image.resize((size, size), Image.Resampling.LANCZOS).convert('L')
            pixels = np.array(small)
            
            # Calculate average
            avg = pixels.mean()
            
            # Create hash
            diff = pixels > avg
            return hashlib.md5(diff.tobytes()).hexdigest()
        except Exception as e:
            logger.error(f"Error calculating image hash: {e}")
            return hashlib.md5(str(time.time()).encode()).hexdigest()
    
    def _estimate_image_size(self, image: Image.Image) -> int:
        """Estimate memory size of PIL image in bytes."""
        try:
            # Estimate based on dimensions and mode
            if image.mode == 'RGB':
                return image.width * image.height * 3
            elif image.mode == 'RGBA':
                return image.width * image.height * 4
            elif image.mode == 'L':
                return image.width * image.height
            else:
                return image.width * image.height * 3  # Default estimate
        except Exception:
            return 0
    
    def cleanup(self):
        """Clean up resources."""
        try:
            self.sct.close()
            self.clear_queue()
            logger.info("Screenshot capture cleaned up")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")


# Global capture instance
_screenshot_capture: Optional[ScreenshotCapture] = None


def get_screenshot_capture() -> ScreenshotCapture:
    """Get global screenshot capture instance."""
    global _screenshot_capture
    if _screenshot_capture is None:
        _screenshot_capture = ScreenshotCapture()
    return _screenshot_capture 
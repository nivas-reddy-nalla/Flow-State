"""Snapshot service for manual screenshot capture and processing."""

from datetime import datetime
from typing import Optional, Dict, Any, Callable, List

from snapshot.main.capture import ScreenshotCapture, get_screenshot_capture
from database.main.repository import ActivityRepository
from database.main.models import ActivityType
from main.logger import get_logger
from main.config_loader import get_config

logger = get_logger(__name__)


class SnapshotService:
    """Service for manual screenshot capture and activity integration."""
    
    def __init__(self):
        """Initialize snapshot service with configuration."""
        self.config = get_config()
        self.capture = get_screenshot_capture()
        self.activity_repo = ActivityRepository()
        
        # Processing callbacks
        self.capture_callbacks: List[Callable] = []
        
        logger.info("Snapshot service initialized (manual capture mode)")
    
    def capture_for_processing(self, 
                             context: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """
        Capture screenshot manually for immediate processing.
        
        Args:
            context: Optional context information (app info, window title, etc.)
            
        Returns:
            Screenshot data dictionary or None if capture failed
        """
        try:
            # Get application context if not provided
            if not context:
                context = self._get_current_context()
            
            # Check for sensitive content
            app_name = context.get('application_name', '')
            window_title = context.get('window_title', '')
            
            if self.capture.is_sensitive_content(window_title, app_name):
                logger.warning(f"Skipping capture for sensitive content: {app_name}")
                return None
            
            # Capture screenshot
            screenshot_data = self.capture.capture_screen_manual()
            if not screenshot_data:
                logger.error("Failed to capture screenshot for processing")
                return None
            
            # Add context to screenshot data
            screenshot_data.update({
                'context': context,
                'capture_trigger': 'manual_ui'
            })
            
            # Notify callbacks
            self._notify_capture_callbacks(screenshot_data)
            
            logger.info(f"Screenshot captured for processing from {app_name}")
            return screenshot_data
            
        except Exception as e:
            logger.error(f"Failed to capture for processing: {e}")
            return None
    
    def capture_with_activity_creation(self, 
                                     title: Optional[str] = None,
                                     activity_type: Optional[ActivityType] = None,
                                     description: Optional[str] = None,
                                     context: Optional[Dict[str, Any]] = None) -> Optional[int]:
        """
        Capture screenshot and create corresponding database activity.
        NOTE: This stores metadata in database but NO files on disk.
        
        Args:
            title: Activity title (auto-generated if None)
            activity_type: Type of activity (auto-classified if None)
            description: Activity description
            context: Application/window context
            
        Returns:
            Activity ID if successful, None otherwise
        """
        try:
            # Capture screenshot
            screenshot_data = self.capture_for_processing(context)
            if not screenshot_data:
                return None
            
            # Get or create context
            if not context:
                context = self._get_current_context()
            
            # Generate title if not provided
            if not title:
                app_name = context.get('application_name', 'Unknown App')
                timestamp = datetime.now().strftime("%H:%M:%S")
                title = f"Activity in {app_name} at {timestamp}"
            
            # Classify activity type if not provided
            if not activity_type:
                activity_type = self._classify_activity_type(context)
            
            # Generate description if not provided
            if not description:
                description = f"Manual capture from {context.get('application_name', 'Unknown')} application"
            
            # Create activity record (NO screenshot_path - memory only)
            activity_data = {
                'title': title,
                'description': description,
                'activity_type': activity_type,
                'timestamp': datetime.utcnow(),
                'screenshot_path': None,  # No persistent files
                'window_title': context.get('window_title'),
                'application_name': context.get('application_name'),
                'confidence_score': 1.0,  # High confidence for manual capture
                'processing_time': 0.0,   # No processing time for direct capture
                'tags': f'manual_capture,screenshot_hash:{screenshot_data["hash"][:8]}'
            }
            
            activity = self.activity_repo.create(activity_data)
            
            # Link screenshot to activity for processing
            screenshot_data['activity_id'] = activity.id
            
            logger.info(f"Created activity {activity.id} with screenshot in memory")
            return activity.id
            
        except Exception as e:
            logger.error(f"Failed to capture and create activity: {e}")
            return None
    
    def process_screenshot_queue(self, 
                               processor_callback: Callable[[Dict[str, Any]], Any]) -> List[Any]:
        """
        Process all screenshots in the queue with a custom processor.
        
        Args:
            processor_callback: Function that processes screenshot data
            
        Returns:
            List of processing results
        """
        try:
            results = []
            queue = self.capture.get_processing_queue()
            
            logger.info(f"Processing {len(queue)} screenshots from queue")
            
            for screenshot_data in queue:
                try:
                    result = processor_callback(screenshot_data)
                    results.append(result)
                    logger.debug(f"Processed screenshot: {screenshot_data.get('hash', 'unknown')[:8]}")
                except Exception as e:
                    logger.error(f"Error processing screenshot: {e}")
                    results.append(None)
            
            return results
            
        except Exception as e:
            logger.error(f"Failed to process screenshot queue: {e}")
            return []
    
    def get_latest_screenshot_for_processing(self) -> Optional[Dict[str, Any]]:
        """Get the most recent screenshot for processing."""
        return self.capture.get_latest_screenshot()
    
    def consume_screenshot(self) -> Optional[Dict[str, Any]]:
        """Pop and return the oldest screenshot from queue for processing."""
        return self.capture.pop_screenshot()
    
    def clear_processing_queue(self):
        """Clear all screenshots from processing queue."""
        self.capture.clear_queue()
        logger.info("Screenshot processing queue cleared")
    
    def _get_current_context(self) -> Dict[str, Any]:
        """Get current application context."""
        # In a real implementation, this would get actual app info from the UI layer
        # For now, return basic context that can be enhanced by the calling code
        base_context = self.capture.get_active_application_info()
        
        return {
            'application_name': base_context.get('name'),
            'bundle_id': base_context.get('bundle_id'),
            'pid': base_context.get('pid'),
            'window_title': None,  # Would come from UI layer
            'detection_source': 'manual_trigger'
        }
    
    def _classify_activity_type(self, context: Dict[str, Any]) -> ActivityType:
        """Classify activity type based on application context."""
        app_name = context.get('application_name', '').lower()
        bundle_id = context.get('bundle_id', '').lower()
        
        # Learning applications
        if any(term in app_name for term in ['safari', 'chrome', 'firefox', 'browser']):
            return ActivityType.LEARNING
        
        if any(term in app_name for term in ['book', 'reader', 'kindle', 'pdf']):
            return ActivityType.LEARNING
        
        if any(term in bundle_id for term in ['education', 'learning', 'tutorial']):
            return ActivityType.LEARNING
        
        # Development/Problem solving
        if any(term in app_name for term in ['code', 'xcode', 'terminal', 'git']):
            return ActivityType.SOLVING
        
        if any(term in app_name for term in ['debug', 'compiler', 'ide', 'cursor']):
            return ActivityType.SOLVING
        
        # Productivity/Achievement
        if any(term in app_name for term in ['word', 'excel', 'powerpoint', 'pages']):
            return ActivityType.ACHIEVING
        
        if any(term in app_name for term in ['task', 'project', 'plan', 'calendar']):
            return ActivityType.ACHIEVING
        
        # Viewing (media, documents, etc.)
        if any(term in app_name for term in ['video', 'player', 'media', 'preview']):
            return ActivityType.VIEWING
        
        if any(term in app_name for term in ['photo', 'image', 'viewer']):
            return ActivityType.VIEWING
        
        # Default to OTHER for unknown applications
        return ActivityType.OTHER
    
    def add_capture_callback(self, callback: Callable[[Dict[str, Any]], None]) -> None:
        """Add callback function to be called when screenshots are captured."""
        self.capture_callbacks.append(callback)
        logger.debug(f"Added capture callback: {callback.__name__}")
    
    def remove_capture_callback(self, callback: Callable[[Dict[str, Any]], None]) -> bool:
        """Remove capture callback."""
        try:
            self.capture_callbacks.remove(callback)
            logger.debug(f"Removed capture callback: {callback.__name__}")
            return True
        except ValueError:
            return False
    
    def _notify_capture_callbacks(self, screenshot_data: Dict[str, Any]) -> None:
        """Notify all registered callbacks about new capture."""
        for callback in self.capture_callbacks:
            try:
                callback(screenshot_data)
            except Exception as e:
                logger.error(f"Capture callback {callback.__name__} failed: {e}")
    
    def get_service_status(self) -> Dict[str, Any]:
        """Get current service status and statistics."""
        try:
            queue_stats = self.capture.get_queue_statistics()
            
            return {
                'mode': 'manual_capture_only',
                'screenshot_queue': queue_stats,
                'active_callbacks': len(self.capture_callbacks),
                'privacy_mode': self.capture.privacy_mode,
                'max_resolution': self.capture.max_resolution,
                'service_ready': True
            }
            
        except Exception as e:
            logger.error(f"Failed to get service status: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def cleanup(self):
        """Clean up service resources."""
        try:
            self.clear_processing_queue()
            self.capture_callbacks.clear()
            self.capture.cleanup()
            logger.info("Snapshot service cleaned up")
        except Exception as e:
            logger.error(f"Service cleanup failed: {e}")


# Global service instance
_snapshot_service: Optional[SnapshotService] = None


def get_snapshot_service() -> SnapshotService:
    """Get global snapshot service instance."""
    global _snapshot_service
    if _snapshot_service is None:
        _snapshot_service = SnapshotService()
    return _snapshot_service 
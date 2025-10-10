"""OCR service for processing screenshots and integrating with database."""

from datetime import datetime
from typing import Optional, Dict, Any, List, Callable

from ocr.main.engine import OCREngine, get_ocr_engine
from snapshot.main.service import get_snapshot_service
from database.main.repository import ActivityRepository
from main.logger import get_logger
from main.config_loader import get_config

logger = get_logger(__name__)


class OCRService:
    """Service for processing screenshot OCR and database integration."""
    
    def __init__(self):
        """Initialize OCR service with dependencies."""
        self.config = get_config()
        self.ocr_engine = get_ocr_engine()
        self.snapshot_service = get_snapshot_service()
        self.activity_repo = ActivityRepository()
        
        # Processing callbacks
        self.ocr_callbacks: List[Callable] = []
        
        # Processing settings
        self.auto_process = True
        self.batch_size = self.config.get('ocr.batch_size', 5)
        
        logger.info("OCR service initialized")
    
    def process_latest_screenshot(self) -> Optional[Dict[str, Any]]:
        """
        Process the latest screenshot from the queue.
        
        Returns:
            OCR results with database integration or None if no screenshot
        """
        try:
            # Get latest screenshot from snapshot service
            screenshot_data = self.snapshot_service.get_latest_screenshot_for_processing()
            if not screenshot_data:
                logger.debug("No screenshot available for OCR processing")
                return None
            
            # Process OCR
            ocr_result = self.ocr_engine.extract_text_from_screenshot_data(screenshot_data)
            
            # Update database if screenshot has linked activity
            if 'activity_id' in screenshot_data:
                self._update_activity_with_ocr(screenshot_data['activity_id'], ocr_result)
            
            # Notify callbacks
            self._notify_ocr_callbacks(ocr_result)
            
            logger.info(f"Processed latest screenshot: {len(ocr_result.get('text', ''))} chars extracted")
            return ocr_result
            
        except Exception as e:
            logger.error(f"Failed to process latest screenshot: {e}")
            return None
    
    def process_screenshot_queue(self) -> List[Dict[str, Any]]:
        """
        Process all screenshots in the queue.
        
        Returns:
            List of OCR results
        """
        try:
            results = []
            processed_count = 0
            
            logger.info("Starting batch OCR processing...")
            
            while processed_count < self.batch_size:
                # Get next screenshot from queue
                screenshot_data = self.snapshot_service.consume_screenshot()
                if not screenshot_data:
                    break  # No more screenshots
                
                # Process OCR
                ocr_result = self.ocr_engine.extract_text_from_screenshot_data(screenshot_data)
                results.append(ocr_result)
                
                # Update database if screenshot has linked activity
                if 'activity_id' in screenshot_data:
                    self._update_activity_with_ocr(screenshot_data['activity_id'], ocr_result)
                
                # Notify callbacks
                self._notify_ocr_callbacks(ocr_result)
                
                processed_count += 1
                logger.debug(f"Processed screenshot {processed_count}: {len(ocr_result.get('text', ''))} chars")
            
            logger.info(f"Batch OCR processing complete: {processed_count} screenshots processed")
            return results
            
        except Exception as e:
            logger.error(f"Batch OCR processing failed: {e}")
            return []
    
    def process_single_screenshot(self, screenshot_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a single screenshot for OCR.
        
        Args:
            screenshot_data: Screenshot data from snapshot service
            
        Returns:
            OCR results
        """
        try:
            ocr_result = self.ocr_engine.extract_text_from_screenshot_data(screenshot_data)
            
            # Validate text quality
            validation = self.ocr_engine.validate_text_quality(ocr_result)
            ocr_result['validation'] = validation
            
            logger.info(f"Single screenshot processed: {len(ocr_result.get('text', ''))} chars, valid: {validation.get('is_valid', False)}")
            return ocr_result
            
        except Exception as e:
            logger.error(f"Single screenshot OCR failed: {e}")
            return {
                'text': '',
                'confidence': 0.0,
                'processing_time': 0.0,
                'error': str(e)
            }
    
    def create_activity_with_ocr(self, 
                               screenshot_data: Dict[str, Any],
                               title: Optional[str] = None,
                               description: Optional[str] = None) -> Optional[int]:
        """
        Create activity with OCR processing integrated.
        
        Args:
            screenshot_data: Screenshot data from snapshot service
            title: Activity title (auto-generated if None)
            description: Activity description
            
        Returns:
            Activity ID if successful, None otherwise
        """
        try:
            # Process OCR first
            ocr_result = self.process_single_screenshot(screenshot_data)
            
            # Generate title based on OCR content if not provided
            if not title:
                title = self._generate_title_from_ocr(ocr_result, screenshot_data.get('context', {}))
            
            # Generate description if not provided
            if not description:
                description = self._generate_description_from_ocr(ocr_result, screenshot_data.get('context', {}))
            
            # Create activity with OCR data
            activity_data = {
                'title': title,
                'description': description,
                'activity_type': self._classify_activity_from_ocr(ocr_result, screenshot_data.get('context', {})),
                'timestamp': datetime.utcnow(),
                'screenshot_path': None,  # Memory-only from Phase 3
                'raw_text': ocr_result.get('text', ''),
                'window_title': screenshot_data.get('context', {}).get('window_title'),
                'application_name': screenshot_data.get('context', {}).get('application_name'),
                'confidence_score': ocr_result.get('confidence', 0.0) / 100.0,  # Normalize to 0-1
                'processing_time': ocr_result.get('processing_time', 0.0),
                'ocr_confidence': ocr_result.get('confidence', 0.0),
                'ocr_processing_time': ocr_result.get('processing_time', 0.0),
                'tags': self._generate_tags_from_ocr(ocr_result, screenshot_data)
            }
            
            activity = self.activity_repo.create(activity_data)
            
            logger.info(f"Created activity {activity.id} with OCR content: {len(ocr_result.get('text', ''))} chars")
            return activity.id
            
        except Exception as e:
            logger.error(f"Failed to create activity with OCR: {e}")
            return None
    
    def _update_activity_with_ocr(self, activity_id: int, ocr_result: Dict[str, Any]) -> bool:
        """Update existing activity with OCR results."""
        try:
            activity = self.activity_repo.get_by_id(activity_id)
            if not activity:
                logger.warning(f"Activity {activity_id} not found for OCR update")
                return False
            
            # Update activity with OCR data
            update_data = {
                'raw_text': ocr_result.get('text', ''),
                'ocr_confidence': ocr_result.get('confidence', 0.0),
                'ocr_processing_time': ocr_result.get('processing_time', 0.0),
                'confidence_score': max(activity.confidence_score or 0.0, ocr_result.get('confidence', 0.0) / 100.0)
            }
            
            # Add OCR-derived tags
            existing_tags = activity.tags or ''
            ocr_tags = self._generate_tags_from_ocr(ocr_result, {'activity_id': activity_id})
            if ocr_tags:
                update_data['tags'] = f"{existing_tags},ocr_processed,{ocr_tags}" if existing_tags else f"ocr_processed,{ocr_tags}"
            
            updated_activity = self.activity_repo.update(activity_id, update_data)
            
            logger.info(f"Updated activity {activity_id} with OCR results: {len(ocr_result.get('text', ''))} chars")
            return updated_activity is not None
            
        except Exception as e:
            logger.error(f"Failed to update activity {activity_id} with OCR: {e}")
            return False
    
    def _generate_title_from_ocr(self, ocr_result: Dict[str, Any], context: Dict[str, Any]) -> str:
        """Generate activity title based on OCR content."""
        try:
            text = ocr_result.get('text', '')
            app_name = context.get('application_name', 'Unknown')
            
            if not text or len(text) < 10:
                return f"Activity in {app_name} at {datetime.now().strftime('%H:%M')}"
            
            # Extract first meaningful line/sentence
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            if lines:
                first_line = lines[0]
                if len(first_line) > 50:
                    first_line = first_line[:47] + "..."
                return f"{first_line} - {app_name}"
            
            # Fallback to word-based title
            words = text.split()[:8]  # First 8 words
            if words:
                title_text = ' '.join(words)
                if len(title_text) > 50:
                    title_text = title_text[:47] + "..."
                return f"{title_text} - {app_name}"
            
            return f"Text content in {app_name}"
            
        except Exception as e:
            logger.warning(f"Title generation failed: {e}")
            return f"OCR Activity at {datetime.now().strftime('%H:%M')}"
    
    def _generate_description_from_ocr(self, ocr_result: Dict[str, Any], context: Dict[str, Any]) -> str:
        """Generate activity description based on OCR content."""
        try:
            text = ocr_result.get('text', '')
            word_count = ocr_result.get('word_count', 0)
            confidence = ocr_result.get('confidence', 0)
            languages = ocr_result.get('languages_detected', [])
            
            description_parts = []
            
            if text:
                description_parts.append(f"Text extracted from {context.get('application_name', 'application')}")
                description_parts.append(f"Content: {word_count} words")
                if confidence > 0:
                    description_parts.append(f"OCR confidence: {confidence:.1f}%")
                if languages and languages[0] != 'unknown':
                    description_parts.append(f"Language: {languages[0]}")
                
                # Add structured data info
                structured = ocr_result.get('structured_data', {})
                structured_info = []
                for data_type, items in structured.items():
                    if items:
                        structured_info.append(f"{len(items)} {data_type}")
                
                if structured_info:
                    description_parts.append(f"Contains: {', '.join(structured_info)}")
            else:
                description_parts.append("No text content detected")
            
            return "; ".join(description_parts)
            
        except Exception as e:
            logger.warning(f"Description generation failed: {e}")
            return "OCR processing completed"
    
    def _classify_activity_from_ocr(self, ocr_result: Dict[str, Any], context: Dict[str, Any]):
        """Classify activity type based on OCR content and context."""
        try:
            from database.main.models import ActivityType
            
            text = ocr_result.get('text', '').lower()
            app_name = context.get('application_name', '').lower()
            
            # Check for code-related content
            code_indicators = ['function', 'class', 'import', 'def ', 'var ', 'const ', 'return', '==', '!=', '&&', '||']
            if any(indicator in text for indicator in code_indicators):
                return ActivityType.SOLVING
            
            # Check for learning content
            learning_indicators = ['tutorial', 'learn', 'course', 'lesson', 'documentation', 'guide', 'how to', 'example']
            if any(indicator in text for indicator in learning_indicators):
                return ActivityType.LEARNING
            
            # Check for productivity content
            productivity_indicators = ['task', 'todo', 'deadline', 'meeting', 'project', 'schedule', 'plan']
            if any(indicator in text for indicator in productivity_indicators):
                return ActivityType.ACHIEVING
            
            # Check for media/viewing content
            viewing_indicators = ['watch', 'video', 'movie', 'episode', 'play', 'pause', 'volume']
            if any(indicator in text for indicator in viewing_indicators):
                return ActivityType.VIEWING
            
            # Fall back to app-based classification
            if 'code' in app_name or 'terminal' in app_name:
                return ActivityType.SOLVING
            elif 'browser' in app_name or 'safari' in app_name:
                return ActivityType.LEARNING
            
            return ActivityType.OTHER
            
        except Exception as e:
            logger.warning(f"Activity classification failed: {e}")
            return ActivityType.OTHER
    
    def _generate_tags_from_ocr(self, ocr_result: Dict[str, Any], screenshot_data: Dict[str, Any]) -> str:
        """Generate tags based on OCR content."""
        try:
            tags = []
            
            # Add confidence-based tags
            confidence = ocr_result.get('confidence', 0)
            if confidence > 80:
                tags.append('high_confidence_ocr')
            elif confidence > 60:
                tags.append('medium_confidence_ocr')
            else:
                tags.append('low_confidence_ocr')
            
            # Add language tags
            languages = ocr_result.get('languages_detected', [])
            for lang in languages:
                if lang != 'unknown':
                    tags.append(f'lang_{lang}')
            
            # Add structured data tags
            structured = ocr_result.get('structured_data', {})
            for data_type, items in structured.items():
                if items:
                    tags.append(f'has_{data_type}')
            
            # Add text length tags
            word_count = ocr_result.get('word_count', 0)
            if word_count > 100:
                tags.append('long_text')
            elif word_count > 20:
                tags.append('medium_text')
            elif word_count > 0:
                tags.append('short_text')
            
            return ','.join(tags)
            
        except Exception as e:
            logger.warning(f"Tag generation failed: {e}")
            return 'ocr_processed'
    
    def add_ocr_callback(self, callback: Callable[[Dict[str, Any]], None]) -> None:
        """Add callback function to be called when OCR processing completes."""
        self.ocr_callbacks.append(callback)
        logger.debug(f"Added OCR callback: {callback.__name__}")
    
    def remove_ocr_callback(self, callback: Callable[[Dict[str, Any]], None]) -> bool:
        """Remove OCR callback."""
        try:
            self.ocr_callbacks.remove(callback)
            logger.debug(f"Removed OCR callback: {callback.__name__}")
            return True
        except ValueError:
            return False
    
    def _notify_ocr_callbacks(self, ocr_result: Dict[str, Any]) -> None:
        """Notify all registered callbacks about OCR completion."""
        for callback in self.ocr_callbacks:
            try:
                callback(ocr_result)
            except Exception as e:
                logger.error(f"OCR callback {callback.__name__} failed: {e}")
    
    def get_service_status(self) -> Dict[str, Any]:
        """Get OCR service status and statistics."""
        try:
            engine_info = self.ocr_engine.get_engine_info()
            queue_stats = self.snapshot_service.get_service_status().get('screenshot_queue', {})
            
            return {
                'ocr_engine': engine_info,
                'screenshot_queue_size': queue_stats.get('queue_size', 0),
                'batch_size': self.batch_size,
                'auto_process': self.auto_process,
                'active_callbacks': len(self.ocr_callbacks),
                'status': 'ready' if engine_info.get('status') == 'ready' else 'error'
            }
            
        except Exception as e:
            logger.error(f"Failed to get OCR service status: {e}")
            return {'status': 'error', 'error': str(e)}
    
    def cleanup(self):
        """Clean up OCR service resources."""
        try:
            self.ocr_callbacks.clear()
            logger.info("OCR service cleaned up")
        except Exception as e:
            logger.error(f"OCR service cleanup failed: {e}")


# Global service instance
_ocr_service: Optional[OCRService] = None


def get_ocr_service() -> OCRService:
    """Get global OCR service instance."""
    global _ocr_service
    if _ocr_service is None:
        _ocr_service = OCRService()
    return _ocr_service 
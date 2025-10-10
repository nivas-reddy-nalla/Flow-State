"""Processor service for FlowState integrating LLM analysis with OCR and database."""

import time
from typing import Optional, Dict, Any, List, Callable
from datetime import datetime

from processor.main.engine import get_llm_engine
from database.main.repository import ActivityRepository
from snapshot.main.service import get_snapshot_service
from ocr.main.service import get_ocr_service
from main.logger import get_logger
from main.config_loader import get_config

logger = get_logger(__name__)


class ProcessorService:
    """High-level service for intelligent text processing and analysis."""
    
    def __init__(self):
        """Initialize processor service with dependencies."""
        self.config = get_config()
        
        # Initialize components
        self.llm_engine = get_llm_engine()
        self.activity_repo = ActivityRepository()
        self.snapshot_service = get_snapshot_service()
        self.ocr_service = get_ocr_service()
        
        # Processing settings
        self.auto_process_ocr = self.config.get('processor.auto_process_ocr', True)
        self.generate_insights = self.config.get('processor.generate_insights', True)
        self.min_text_length = self.config.get('processor.min_text_length', 50)
        self.batch_size = self.config.get('processor.batch_size', 3)
        
        # Callbacks for processing events
        self.processing_callbacks: List[Callable] = []
        
        logger.info("Processor service initialized")
    
    def process_activity_with_llm(self, activity_id: int, analysis_types: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Process an existing activity with LLM analysis.
        
        Args:
            activity_id: ID of activity to process
            analysis_types: Types of analysis to perform
            
        Returns:
            Processing results with analysis data
        """
        try:
            # Get activity from database
            activity = self.activity_repo.get_by_id(activity_id)
            if not activity:
                logger.error(f"Activity {activity_id} not found")
                return {'success': False, 'error': 'Activity not found'}
            
            # Check if activity has sufficient text content
            text_content = activity.raw_text or ''
            if len(text_content) < self.min_text_length:
                logger.warning(f"Activity {activity_id} has insufficient text content ({len(text_content)} chars)")
                return {'success': False, 'error': 'Insufficient text content'}
            
            start_time = time.time()
            
            # Prepare context for LLM
            context = {
                'application_name': activity.application_name,
                'window_title': activity.window_title,
                'timestamp': activity.created_at,
                'activity_type': activity.activity_type.value,
                'ocr_confidence': activity.ocr_confidence
            }
            
            # Default analysis types
            if analysis_types is None:
                analysis_types = ['comprehensive', 'insights', 'title_description']
            
            results = {}
            
            # Perform different types of analysis
            for analysis_type in analysis_types:
                try:
                    if analysis_type == 'comprehensive':
                        result = self.llm_engine.analyze_text(text_content, 'comprehensive')
                        results['analysis'] = result
                        
                    elif analysis_type == 'insights':
                        result = self.llm_engine.extract_insights(text_content, context)
                        results['insights'] = result
                        
                    elif analysis_type == 'title_description':
                        result = self.llm_engine.generate_title_and_description(text_content, context)
                        results['title_description'] = result
                        
                    elif analysis_type == 'summary':
                        result = self.llm_engine.analyze_text(text_content, 'summary')
                        results['summary'] = result
                        
                    elif analysis_type == 'sentiment':
                        result = self.llm_engine.analyze_text(text_content, 'sentiment')
                        results['sentiment'] = result
                        
                    elif analysis_type == 'classification':
                        result = self.llm_engine.analyze_text(text_content, 'classification')
                        results['classification'] = result
                        
                except Exception as e:
                    logger.error(f"Analysis type '{analysis_type}' failed: {e}")
                    results[analysis_type] = {'success': False, 'error': str(e)}
            
            # Update activity with processed results if successful
            if results and any(r.get('success', False) for r in results.values()):
                self._update_activity_with_llm_results(activity_id, results)
            
            processing_time = time.time() - start_time
            
            logger.info(f"Activity {activity_id} processed with LLM in {processing_time:.3f}s")
            
            # Notify callbacks
            self._notify_processing_callbacks('activity_processed', {
                'activity_id': activity_id,
                'analysis_types': analysis_types,
                'results': results,
                'processing_time': processing_time
            })
            
            return {
                'success': True,
                'activity_id': activity_id,
                'results': results,
                'processing_time': processing_time,
                'text_length': len(text_content)
            }
            
        except Exception as e:
            logger.error(f"Failed to process activity {activity_id}: {e}")
            return {'success': False, 'error': str(e)}
    
    def process_text_content(self, text: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process raw text content with LLM analysis.
        
        Args:
            text: Text content to process
            context: Optional context information
            
        Returns:
            Processing results
        """
        try:
            if len(text) < self.min_text_length:
                return {'success': False, 'error': f'Text too short (minimum {self.min_text_length} characters)'}
            
            start_time = time.time()
            
            # Perform comprehensive analysis
            analysis_result = self.llm_engine.analyze_text(text, 'comprehensive')
            insights_result = self.llm_engine.extract_insights(text, context)
            title_desc_result = self.llm_engine.generate_title_and_description(text, context)
            
            processing_time = time.time() - start_time
            
            return {
                'success': True,
                'analysis': analysis_result,
                'insights': insights_result,
                'title_description': title_desc_result,
                'processing_time': processing_time,
                'text_length': len(text)
            }
            
        except Exception as e:
            logger.error(f"Failed to process text content: {e}")
            return {'success': False, 'error': str(e)}
    
    def process_latest_activity(self) -> Dict[str, Any]:
        """
        Process the most recent activity with LLM analysis.
        
        Returns:
            Processing results
        """
        try:
            # Get the most recent activity
            recent_activities = self.activity_repo.get_recent_activities(hours=1, limit=1)
            
            if not recent_activities:
                return {'success': False, 'error': 'No recent activities found'}
            
            latest_activity = recent_activities[0]
            return self.process_activity_with_llm(latest_activity.id)
            
        except Exception as e:
            logger.error(f"Failed to process latest activity: {e}")
            return {'success': False, 'error': str(e)}
    
    def batch_process_activities(self, activity_ids: List[int], analysis_types: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Process multiple activities in batch.
        
        Args:
            activity_ids: List of activity IDs to process
            analysis_types: Types of analysis to perform
            
        Returns:
            Batch processing results
        """
        try:
            start_time = time.time()
            results = {}
            processed_count = 0
            failed_count = 0
            
            # Process activities in batches
            for i in range(0, len(activity_ids), self.batch_size):
                batch = activity_ids[i:i + self.batch_size]
                
                for activity_id in batch:
                    try:
                        result = self.process_activity_with_llm(activity_id, analysis_types)
                        results[activity_id] = result
                        
                        if result.get('success', False):
                            processed_count += 1
                        else:
                            failed_count += 1
                            
                    except Exception as e:
                        logger.error(f"Failed to process activity {activity_id} in batch: {e}")
                        results[activity_id] = {'success': False, 'error': str(e)}
                        failed_count += 1
                
                # Small delay between batches to avoid overwhelming the LLM
                if i + self.batch_size < len(activity_ids):
                    time.sleep(1)
            
            processing_time = time.time() - start_time
            
            logger.info(f"Batch processed {processed_count} activities, {failed_count} failed in {processing_time:.3f}s")
            
            return {
                'success': True,
                'processed_count': processed_count,
                'failed_count': failed_count,
                'total_activities': len(activity_ids),
                'processing_time': processing_time,
                'results': results
            }
            
        except Exception as e:
            logger.error(f"Batch processing failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def create_activity_with_processing(self, screenshot_data: Dict[str, Any], title: str, description: str) -> Optional[int]:
        """
        Create a new activity with full OCR + LLM processing pipeline.
        
        Args:
            screenshot_data: Screenshot data from snapshot service
            title: Activity title
            description: Activity description
            
        Returns:
            Activity ID if successful
        """
        try:
            # Step 1: Create activity with OCR
            activity_id = self.ocr_service.create_activity_with_ocr(
                screenshot_data=screenshot_data,
                title=title,
                description=description
            )
            
            if not activity_id:
                logger.error("Failed to create activity with OCR")
                return None
            
            # Step 2: Process with LLM if auto-processing is enabled
            if self.auto_process_ocr:
                processing_result = self.process_activity_with_llm(activity_id)
                
                if processing_result.get('success', False):
                    logger.info(f"Activity {activity_id} created and processed successfully")
                else:
                    logger.warning(f"Activity {activity_id} created but LLM processing failed: {processing_result.get('error', 'Unknown error')}")
            
            return activity_id
            
        except Exception as e:
            logger.error(f"Failed to create activity with processing: {e}")
            return None
    
    def _update_activity_with_llm_results(self, activity_id: int, results: Dict[str, Any]) -> bool:
        """Update activity with LLM processing results."""
        try:
            # Extract processed information
            updates = {}
            
            # Update title and description if generated
            if 'title_description' in results and results['title_description'].get('success', False):
                title_desc_text = results['title_description'].get('text', '')
                
                # Parse title and description from LLM response
                if 'TITLE:' in title_desc_text and 'DESCRIPTION:' in title_desc_text:
                    lines = title_desc_text.split('\n')
                    for line in lines:
                        if line.strip().startswith('TITLE:'):
                            title = line.replace('TITLE:', '').strip()
                            if title and len(title) > 5:  # Only update if meaningful
                                updates['title'] = title
                        elif line.strip().startswith('DESCRIPTION:'):
                            description = line.replace('DESCRIPTION:', '').strip()
                            if description and len(description) > 10:  # Only update if meaningful
                                updates['description'] = description
            
            # Add LLM processing metadata
            updates['llm_processed'] = True
            updates['llm_processed_at'] = datetime.now()
            
            # Store analysis results as JSON in notes field (or create separate fields)
            if results:
                # You could add a llm_analysis field to the Activity model
                # For now, we'll append to notes
                analysis_summary = self._create_analysis_summary(results)
                activity = self.activity_repo.get_by_id(activity_id)
                if activity:
                    existing_notes = activity.notes or ''
                    updates['notes'] = f"{existing_notes}\n\nLLM Analysis:\n{analysis_summary}".strip()
            
            # Update the activity
            if updates:
                success = self.activity_repo.update(activity_id, **updates)
                if success:
                    logger.info(f"Activity {activity_id} updated with LLM results")
                    return True
                else:
                    logger.error(f"Failed to update activity {activity_id} with LLM results")
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to update activity {activity_id} with LLM results: {e}")
            return False
    
    def _create_analysis_summary(self, results: Dict[str, Any]) -> str:
        """Create a readable summary of analysis results."""
        summary_parts = []
        
        for analysis_type, result in results.items():
            if result.get('success', False):
                text = result.get('text', '')
                if text:
                    summary_parts.append(f"{analysis_type.upper()}:\n{text}\n")
        
        return '\n'.join(summary_parts)
    
    def add_processing_callback(self, callback: Callable) -> None:
        """Add callback for processing events."""
        self.processing_callbacks.append(callback)
    
    def remove_processing_callback(self, callback: Callable) -> None:
        """Remove processing callback."""
        if callback in self.processing_callbacks:
            self.processing_callbacks.remove(callback)
    
    def _notify_processing_callbacks(self, event_type: str, data: Dict[str, Any]) -> None:
        """Notify all processing callbacks."""
        for callback in self.processing_callbacks:
            try:
                callback(event_type, data)
            except Exception as e:
                logger.error(f"Processing callback failed: {e}")
    
    def get_service_status(self) -> Dict[str, Any]:
        """Get processor service status and statistics."""
        try:
            # Get LLM engine status
            engine_info = self.llm_engine.get_engine_info()
            
            # Get processing statistics
            total_activities = len(self.activity_repo.get_all())
            recent_activities = len(self.activity_repo.get_recent_activities(hours=24))
            
            return {
                'processor_service': {
                    'status': 'ready',
                    'auto_process_ocr': self.auto_process_ocr,
                    'min_text_length': self.min_text_length,
                    'batch_size': self.batch_size,
                    'callback_count': len(self.processing_callbacks)
                },
                'llm_engine': engine_info,
                'statistics': {
                    'total_activities': total_activities,
                    'recent_activities_24h': recent_activities
                }
            }
            
        except Exception as e:
            return {
                'processor_service': {
                    'status': 'error',
                    'error': str(e)
                }
            }


# Global service instance
_processor_service: Optional[ProcessorService] = None


def get_processor_service() -> ProcessorService:
    """Get global processor service instance."""
    global _processor_service
    if _processor_service is None:
        _processor_service = ProcessorService()
    return _processor_service 
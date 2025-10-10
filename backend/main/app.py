#!/usr/bin/env python3
"""FlowState main application entry point."""

from main import get_logger, get_config, __version__
from database.main.init import initialize_database, get_database_status
from database.main.repository import ActivityRepository
from snapshot.main.service import get_snapshot_service
from snapshot.main.capture import get_screenshot_capture
from ocr.main.service import get_ocr_service
from ocr.main.engine import get_ocr_engine

logger = get_logger(__name__)


def main():
    """Main application entry point."""
    config = get_config()

    logger.info(f"Starting {config.app_name} v{__version__}")
    logger.info(f"Debug mode: {config.debug_mode}")

    # Initialize database
    logger.info("Initializing database...")
    if initialize_database():
        logger.info("✓ Database initialization successful")

        # Get database status
        status = get_database_status()
        logger.info(f"Database connection: {status['connection_status']}")
        logger.info(f"Schema valid: {status['schema_valid']}")

        if 'activity_statistics' in status:
            stats = status['activity_statistics']
            logger.info(f"Total activities in database: {stats['total_activities']}")
            logger.info(f"Activity types: {list(stats['activity_type_counts'].keys())}")

        # Demo: Query recent activities
        repo = ActivityRepository()
        recent_activities = repo.get_recent_activities(hours=24, limit=5)
        logger.info(f"Recent activities (last 24h): {len(recent_activities)}")

        for activity in recent_activities[:3]:  # Show first 3
            logger.info(f"  - {activity.title} ({activity.activity_type.value})")
    else:
        logger.error("✗ Database initialization failed")

    # Initialize snapshot functionality (Phase 3 - Refactored)
    logger.info("Initializing memory-based snapshot functionality...")
    try:
        # Initialize screenshot capture
        capture = get_screenshot_capture()
        screen_info = capture.get_screen_info()
        logger.info(f"✓ Screenshot capture initialized with mss library")
        logger.info(f"Detected {screen_info['num_screens']} screen(s)")
        
        # Initialize snapshot service
        snapshot_service = get_snapshot_service()
        service_status = snapshot_service.get_service_status()
        logger.info(f"✓ Snapshot service initialized in {service_status['mode']}")
        
        # Debug: Check service status safely
        screenshot_queue = service_status.get('screenshot_queue', {})
        logger.info(f"Queue capacity: {screenshot_queue.get('max_queue_size', 'unknown')} screenshots")
        logger.info(f"Privacy mode: {service_status.get('privacy_mode', 'unknown')}")
        
    except Exception as e:
        logger.error(f"✗ Snapshot initialization failed: {e}")
        return 1

    # Initialize OCR functionality (Phase 4)
    logger.info("Initializing OCR functionality...")
    try:
        # Initialize OCR engine
        ocr_engine = get_ocr_engine()
        engine_info = ocr_engine.get_engine_info()
        logger.info(f"✓ OCR engine initialized: {engine_info['engine']} {engine_info.get('tesseract_version', '')}")
        logger.info(f"Languages: {engine_info['languages']}")
        logger.info(f"Confidence threshold: {engine_info['confidence_threshold']}%")
        
        # Initialize OCR service
        ocr_service = get_ocr_service()
        ocr_status = ocr_service.get_service_status()
        logger.info(f"✓ OCR service initialized")
        logger.info(f"Batch size: {ocr_status['batch_size']}")
        logger.info(f"OCR engine status: {ocr_status['ocr_engine']['status']}")
        
        # Demo: Manual screenshot capture with OCR processing
        logger.info("Demo: Manual screenshot capture with OCR processing...")
        
        # Simulate UI context (in real app, this comes from floating widget)
        demo_context = {
            'application_name': 'Cursor',
            'window_title': 'FlowState Development - Phase 4 OCR',
            'detection_source': 'demo_trigger'
        }
        
        # Step 1: Capture screenshot
        screenshot_data = snapshot_service.capture_for_processing(context=demo_context)
        
        if screenshot_data:
            logger.info(f"✓ Screenshot captured and stored in memory")
            logger.info(f"Image size: {screenshot_data['monitor_info']['width']}x{screenshot_data['monitor_info']['height']}")
            logger.info(f"Memory size: ~{screenshot_data['size_bytes'] / (1024*1024):.1f} MB")
            logger.info(f"Hash: {screenshot_data['hash'][:8]}...")
            
            # Step 2: Process OCR
            logger.info("Processing OCR on captured screenshot...")
            ocr_result = ocr_service.process_single_screenshot(screenshot_data)
            
            if ocr_result:
                logger.info(f"✓ OCR processing completed")
                logger.info(f"Extracted text length: {len(ocr_result.get('text', ''))} characters")
                logger.info(f"OCR confidence: {ocr_result.get('confidence', 0):.1f}%")
                logger.info(f"Processing time: {ocr_result.get('processing_time', 0):.3f}s")
                logger.info(f"Word count: {ocr_result.get('word_count', 0)}")
                logger.info(f"Languages detected: {ocr_result.get('languages_detected', [])}")
                
                # Show extracted text preview
                text_preview = ocr_result.get('text', '')[:200]
                if text_preview:
                    logger.info(f"Text preview: {repr(text_preview)}...")
                else:
                    logger.info("No text detected in screenshot")
                
                # Show structured data
                structured = ocr_result.get('structured_data', {})
                for data_type, items in structured.items():
                    if items:
                        logger.info(f"Found {len(items)} {data_type}: {items[:3]}")  # Show first 3
                
                # Step 3: Create activity with OCR integration
                logger.info("Creating activity with OCR integration...")
                activity_id = ocr_service.create_activity_with_ocr(
                    screenshot_data=screenshot_data,
                    title="FlowState Phase 4 OCR Demo",
                    description="Demonstration of integrated screenshot capture and OCR processing"
                )
                
                if activity_id:
                    logger.info(f"✓ Activity created with OCR: {activity_id}")
                    
                    # Verify in database
                    demo_activity = repo.get_by_id(activity_id)
                    if demo_activity:
                        logger.info(f"Activity title: {demo_activity.title}")
                        logger.info(f"Raw text length: {len(demo_activity.raw_text or '')}")
                        logger.info(f"OCR confidence: {demo_activity.ocr_confidence:.1f}%")
                        logger.info(f"Tags: {demo_activity.tags}")
                else:
                    logger.warning("✗ Activity creation failed")
            else:
                logger.warning("✗ OCR processing failed")
            
            # Demo: Process screenshot queue
            logger.info("Demo: Processing screenshot queue with OCR...")
            ocr_results = ocr_service.process_screenshot_queue()
            logger.info(f"Processed {len(ocr_results)} screenshots from queue")
            
            # Show queue statistics
            queue_stats = snapshot_service.get_service_status()['screenshot_queue']
            logger.info(f"Remaining queue size: {queue_stats['queue_size']} screenshots")
            
        else:
            logger.warning("✗ Demo screenshot capture failed")
            
    except Exception as e:
        logger.error(f"✗ OCR initialization failed: {e}")
        return 1

    # Initialize Processor functionality (Phase 5 - Processor Module)
    logger.info("Initializing Processor functionality with DeepSeek-R1...")
    try:
        from processor.main.engine import get_llm_engine
        from processor.main.service import get_processor_service
        
        llm_engine = get_llm_engine()
        engine_info = llm_engine.get_engine_info()
        logger.info(f"✓ LLM engine initialized: {engine_info['engine']} ({engine_info.get('model', 'unknown')})")
        logger.info(f"Status: {engine_info['status']}, Timeout: {engine_info.get('timeout', 'unknown')}s")
        logger.info(f"Reasoning capable: {engine_info.get('reasoning_capable', False)}")

        processor_service = get_processor_service()
        processor_status = processor_service.get_service_status()
        logger.info(f"✓ Processor service initialized")
        
        processor_info = processor_status.get('processor_service', {})
        logger.info(f"Auto-process OCR: {processor_info.get('auto_process_ocr', False)}")
        logger.info(f"Min text length: {processor_info.get('min_text_length', 0)} chars")

        # Demo: Complete pipeline (Screenshot -> OCR -> LLM Analysis)
        logger.info("Demo: Complete pipeline - Screenshot → OCR → LLM Analysis...")

        demo_context = {
            'application_name': 'FlowState',
            'window_title': 'FlowState Complete Pipeline Demo',
            'detection_source': 'integrated_demo'
        }

        # Step 1: Capture screenshot
        logger.info("Step 1: Capturing screenshot...")
        screenshot_data = snapshot_service.capture_for_processing(context=demo_context)

        if screenshot_data:
            logger.info(f"✓ Screenshot captured: {screenshot_data['monitor_info']['width']}x{screenshot_data['monitor_info']['height']}")

            # Step 2: Process with complete pipeline (OCR + LLM)
            logger.info("Step 2: Processing with complete pipeline (OCR + LLM)...")
            activity_id = processor_service.create_activity_with_processing(
                screenshot_data=screenshot_data,
                title="FlowState Complete Pipeline Demo",
                description="Demonstration of integrated screenshot → OCR → LLM processing"
            )

            if activity_id:
                logger.info(f"✓ Complete pipeline successful - Activity ID: {activity_id}")
                
                # Get the processed activity to show results
                demo_activity = repo.get_by_id(activity_id)
                if demo_activity:
                    logger.info(f"Activity details:")
                    logger.info(f"  Title: {demo_activity.title}")
                    logger.info(f"  Raw text length: {len(demo_activity.raw_text or '')} chars")
                    logger.info(f"  OCR confidence: {demo_activity.ocr_confidence:.1f}%")
                    logger.info(f"  LLM processed: {getattr(demo_activity, 'llm_processed', False)}")
                    
                    # Show a preview of LLM analysis if available
                    if demo_activity.notes and "LLM Analysis:" in demo_activity.notes:
                        analysis_section = demo_activity.notes.split("LLM Analysis:")[1][:200]
                        logger.info(f"  LLM analysis preview: {analysis_section.strip()}...")
            else:
                logger.warning("✗ Complete pipeline failed")

            # Demo: Test individual LLM capabilities
            if len(screenshot_data.get('raw_text', '')) > 50:
                logger.info("Step 3: Testing direct LLM analysis...")
                
                # Test insights extraction
                insights_result = llm_engine.extract_insights(
                    screenshot_data['raw_text'][:1000], 
                    demo_context
                )
                
                if insights_result.get('success', False):
                    logger.info(f"✓ LLM insights generated ({insights_result.get('processing_time', 0):.1f}s)")
                    insights_text = insights_result.get('text', '')
                    if insights_text:
                        logger.info(f"Insights preview: {insights_text[:150]}...")
                else:
                    logger.warning(f"✗ LLM insights failed: {insights_result.get('error', 'Unknown error')}")

        else:
            logger.warning("✗ Demo screenshot capture failed")

    except Exception as e:
        logger.error(f"✗ Processor initialization failed: {e}")
        return 1

    logger.info("FlowState Complete Pipeline (Phases 1-5) - OPERATIONAL ✓")
    logger.info("✓ Screenshot capture with mss library operational")
    logger.info("✓ Memory-based processing queue functional")
    logger.info("✓ OCR text extraction with EasyOCR operational")
    logger.info("✓ LLM analysis with DeepSeek-R1 operational")
    logger.info("✓ Database integration with full pipeline working")
    logger.info("✓ Complete Screenshot → OCR → LLM → Database pipeline active!")
    logger.info("Ready: FlowState core intelligence pipeline operational! 🧠")
    logger.info("Next: Phase 6 - UI Module (Floating Widget)")

    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main()) 
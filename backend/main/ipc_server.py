#!/usr/bin/env python3
"""
IPC Server for FlowState - handles communication with Rust backend
"""
import sys
import os
import json
import time
import uuid
import base64
from datetime import datetime, timezone
from io import BytesIO
from PIL import Image
import logging

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# CRITICAL: Completely disable ALL logging to prevent interference with JSON IPC
logging.disable(logging.CRITICAL)
# Redirect stderr to devnull to prevent any error output
sys.stderr = open(os.devnull, 'w')

# Import our modules
from ocr.main.engine import OCREngine
from main.config_loader import get_config
from database.main.repository import ActivityRepository
from snapshot.main.service import get_snapshot_service
from ocr.main.service import get_ocr_service
from processor.main.service import get_processor_service

# Remove all logger references - no logging at all!
# logger = logging.getLogger(__name__)

def _write_response(response: dict):
    """Write JSON response to stdout for Rust to read"""
    try:
        output = json.dumps(response)
        sys.stdout.write(output + '\n')
        sys.stdout.flush()
    except Exception as e:
        # Last resort error handling - try to send error response
        try:
            error_response = json.dumps({
                "id": response.get("id", "unknown"),
                "success": False,
                "error": f"Failed to encode response: {str(e)}"
            })
            sys.stdout.write(error_response + '\n')
            sys.stdout.flush()
        except:
            # Complete failure - nothing we can do
            pass


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


# Simple engines without complex initialization
config = get_config()
ocr_engine = None
simple_analysis_initialized = False

def _init_simple_engines():
    """Initialize simplified engines without complex multiprocessing."""
    global ocr_engine, simple_analysis_initialized
    
    if not simple_analysis_initialized:
        try:
            # Initialize services from full backend pipeline
            global snapshot_service, ocr_service, processor_service
            snapshot_service = get_snapshot_service()
            ocr_service = get_ocr_service()
            processor_service = get_processor_service()
            simple_analysis_initialized = True
        except Exception:
            # Silently fail - can't log anything
            simple_analysis_initialized = True
            pass


def _simple_text_analysis(text: str, app_name: str) -> dict:
    """Simple text analysis without LLM for fast response."""
    text_lower = text.lower()
    app_lower = app_name.lower()
    
    # logger.info(f"Analyzing text for app '{app_name}' with {len(text)} chars of text") # Removed logger
    
    # Basic categorization
    if any(word in app_lower for word in ["code", "cursor", "vim", "sublime", "atom"]):
        category = "solving"
        subcategory = "coding"
        topics = ["code", "development"]
    elif any(word in app_lower for word in ["browser", "safari", "chrome", "firefox"]):
        if any(word in text_lower for word in ["tutorial", "learn", "course", "documentation"]):
            category = "learning"
            subcategory = "reading"
            topics = ["learning", "documentation"]
        else:
            category = "viewing"
            subcategory = "browsing"
            topics = ["web", "browsing"]
    elif any(word in text_lower for word in ["meeting", "zoom", "call", "video"]):
        category = "achieving"
        subcategory = "meeting"
        topics = ["meeting", "communication"]
    else:
        category = "other"
        subcategory = "general"
        topics = ["general"]
    
    # Create summary
    words = text.split()
    summary = " ".join(words[:20]) + ("..." if len(words) > 20 else "")
    
    # logger.info(f"Analysis result: category={category}, subcategory={subcategory}") # Removed logger
    
    return {
        "title": f"Activity in {app_name}",
        "description": f"Text analysis from {app_name}",
        "summary": summary,
        "category": category,
        "subcategory": subcategory,
        "key_topics": topics,
        "confidence": 0.7
    }


def handle_health(request_id: str) -> None:
    # logger.info(f"Health check request: {request_id}") # Removed logger
    try:
        # Initialize engines if not already done
        _init_simple_engines()
        
        # Check if services are initialized
        services_status = {
            "snapshot_service": simple_analysis_initialized and 'snapshot_service' in globals(),
            "ocr_service": simple_analysis_initialized and 'ocr_service' in globals(),
            "processor_service": simple_analysis_initialized and 'processor_service' in globals()
        }
        
        # Check Ollama connectivity
        ollama_available = False
        try:
            import requests
            response = requests.get('http://localhost:11434/api/tags', timeout=2)
            ollama_available = response.status_code == 200
        except:
            pass
        
        _write_response({
            "id": request_id,
            "success": True,
            "data": {
                "status": "ok",
                "services": services_status,
                "ollama_available": ollama_available,
                "initialized": simple_analysis_initialized
            }
        })
    except Exception as e:
        _write_response({
            "id": request_id,
            "success": False,
            "error": str(e)
        })


def handle_process_llm(request_id: str, payload: dict) -> None:
    start = time.time()
    # logger.info(f"Processing LLM request: {request_id}") # Removed logger
    
    try:
        # Initialize simplified engines if needed
        _init_simple_engines()
        
        # Validate payload
        if not payload:
            _write_response({
                "id": request_id,
                "success": False,
                "error": "Empty payload received"
            })
            return
        
        # Extract data from payload
        application_name = payload.get("applicationName", "Unknown")
        window_title = payload.get("windowTitle", "")
        raw_text = payload.get("rawText", "")
        url = payload.get("url")
        timestamp = payload.get("timestamp") or _now_iso()
        image_data = payload.get("imageData")  # base64 PNG data
        
        # logger.info(f"Payload details:") # Removed logger
        # logger.info(f"  - Application: {application_name}") # Removed logger
        # logger.info(f"  - Window Title: {window_title}") # Removed logger
        # logger.info(f"  - Raw Text Length: {len(raw_text)}") # Removed logger
        # logger.info(f"  - Has Image Data: {bool(image_data)}") # Removed logger
        # logger.info(f"  - Image Data Size: {len(image_data) if image_data else 0} chars") # Removed logger
        
        # Process image if provided, otherwise use raw_text
        if image_data:
            try:
                image_bytes = base64.b64decode(image_data)
                image = Image.open(BytesIO(image_bytes))
                screenshot_data = {
                    'image': image,
                    'timestamp': datetime.utcnow(),
                    'context': {
                        'application_name': application_name,
                        'window_title': window_title
                    },
                    'capture_trigger': 'ipc_server'
                }

                # Run full pipeline: OCR + LLM
                ocr_result = ocr_service.process_single_screenshot(screenshot_data)
                raw_text = ocr_result.get('text', '')

                if raw_text:
                    activity_id = processor_service.create_activity_with_processing(
                        screenshot_data=screenshot_data,
                        title=f"Activity in {application_name}",
                        description=f"Captured automatically from {application_name}"
                    )

                    if activity_id:
                        repo = ActivityRepository()
                        db_activity = repo.get_by_id(activity_id)
                        if db_activity:
                            activity = db_activity.to_dict()
                            activity.update({
                                'confidenceScore': db_activity.confidence_score or 0.0,
                                'summary': db_activity.description or '',
                                'rawText': db_activity.raw_text or '',
                                'keyTopics': db_activity.tags.split(',') if db_activity.tags else []
                            })
                            _write_response({
                                'id': request_id,
                                'success': True,
                                'data': {
                                    'activity': activity,
                                    'processingTime': int((time.time() - start) * 1000)
                                }
                            })
                            return
            except Exception:
                pass

        # Fallback: retain existing simple analysis
        if not raw_text or len(raw_text.strip()) < 10:
            activity = {
                "id": f"activity-{uuid.uuid4()}",
                "timestamp": timestamp,
                "title": "No Text Detected",
                "description": "Screenshot captured but no readable text found",
                "applicationName": application_name,
                "windowTitle": window_title,
                "category": "other",
                "subcategory": "no-text",
                "tags": ["screenshot", "no-text"],
                "confidenceScore": 0.1,
                "rawText": raw_text,
                "summary": "No readable text detected in screenshot",
                "keyTopics": [],
                "url": url,
                "createdAt": timestamp,
                "updatedAt": None,
            }
        else:
            analysis = _simple_text_analysis(raw_text, application_name)
            activity = {
                "id": f"activity-{uuid.uuid4()}",
                "timestamp": timestamp,
                "title": analysis["title"],
                "description": analysis["description"],
                "applicationName": application_name,
                "windowTitle": window_title,
                "category": analysis["category"],
                "subcategory": analysis["subcategory"],
                "tags": [application_name.lower()] + analysis["key_topics"],
                "confidenceScore": analysis["confidence"],
                "rawText": raw_text,
                "summary": analysis["summary"],
                "keyTopics": analysis["key_topics"],
                "url": url,
                "createdAt": timestamp,
                "updatedAt": None,
            }
            # logger.info(f"Activity created: {activity['title']} ({activity['category']}/{activity['subcategory']})") # Removed logger

        processing_time_ms = int((time.time() - start) * 1000)
        # logger.info(f"Processing completed in {processing_time_ms}ms") # Removed logger

        _write_response({
            "id": request_id,
            "success": True,
            "data": {
                "activity": activity,
                "processingTime": processing_time_ms
            }
        })
        
    except Exception as e:
        # logger.error(f"Error in handle_process_llm: {e}", exc_info=True) # Removed logger
        _write_response({
            "id": request_id,
            "success": False,
            "error": str(e)
        })


def handle_shutdown(request_id: str) -> None:
    # logger.info(f"Shutdown request: {request_id}") # Removed logger
    _write_response({
        "id": request_id,
        "success": True,
        "data": {"status": "shutting_down"}
    })


def main() -> int:
    # logger.info("IPC Server starting...") # Removed logger
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        try:
            req = json.loads(line)
        except Exception as e:
            # logger.error(f"Invalid JSON received: {e}") # Removed logger
            _write_response({
                "id": "unknown",
                "success": False,
                "error": f"Invalid JSON: {e}"
            })
            continue

        req_id = req.get("id", "unknown")
        action = req.get("action")
        payload = req.get("payload", {}) or {}
        
        # logger.info(f"Request received: id={req_id}, action={action}") # Removed logger

        try:
            if action == "health":
                handle_health(req_id)
            elif action == "process_llm":
                handle_process_llm(req_id, payload)
            elif action == "shutdown":
                handle_shutdown(req_id)
                break
            else:
                # logger.error(f"Unknown action: {action}") # Removed logger
                _write_response({
                    "id": req_id,
                    "success": False,
                    "error": f"Unknown action: {action}"
                })
        except Exception as e:
            # logger.error(f"Error handling request: {e}", exc_info=True) # Removed logger
            _write_response({
                "id": req_id,
                "success": False,
                "error": str(e)
            })

    # logger.info("IPC Server shutting down") # Removed logger
    return 0


if __name__ == "__main__":
    sys.exit(main())

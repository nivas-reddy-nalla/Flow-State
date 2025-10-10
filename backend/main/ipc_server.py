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

# Remove all logger references - no logging at all!
# logger = logging.getLogger(__name__)

def _write_response(response: dict):
    """Write JSON response to stdout for Rust to read"""
    try:
        output = json.dumps(response)
        sys.stdout.write(output + '\n')
        sys.stdout.flush()
    except:
        # Silently fail - can't log or print anything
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
            from ocr.main.engine import OCREngine
            ocr_engine = OCREngine()
            simple_analysis_initialized = True
        except:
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
    _write_response({
        "id": request_id,
        "success": True,
        "data": {"status": "ok"}
    })


def handle_process_llm(request_id: str, payload: dict) -> None:
    start = time.time()
    # logger.info(f"Processing LLM request: {request_id}") # Removed logger
    
    try:
        # Initialize simplified engines if needed
        _init_simple_engines()
        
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
        if image_data and ocr_engine:
            try:
                # logger.info("Decoding base64 image...") # Removed logger
                # Decode base64 image
                image_bytes = base64.b64decode(image_data)
                # logger.info(f"Image decoded: {len(image_bytes)} bytes") # Removed logger
                
                image = Image.open(BytesIO(image_bytes))
                # logger.info(f"Image opened: {image.size[0]}x{image.size[1]} pixels") # Removed logger
                
                # Extract text using OCR
                # logger.info("Running OCR text extraction...") # Removed logger
                ocr_result = ocr_engine.extract_text_from_image(image)
                raw_text = ocr_result.get("text", "")
                # logger.info(f"OCR extracted {len(raw_text)} characters") # Removed logger
                if raw_text:
                    # logger.info(f"OCR text preview: {raw_text[:100]}...") # Removed logger
                    pass
                
            except Exception as e:
                # logger.error(f"OCR processing failed: {e}") # Removed logger
                # OCR failed, continue with existing raw_text
                pass
                
        # Skip processing if no text
        if not raw_text or len(raw_text.strip()) < 10:
            # logger.warning(f"No sufficient text detected (only {len(raw_text)} chars)") # Removed logger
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
            # Use simple text analysis (no LLM to avoid complexity)
            # logger.info(f"Running text analysis on {len(raw_text)} characters...") # Removed logger
            analysis = _simple_text_analysis(raw_text, application_name)
            
            # Map analysis to activity format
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

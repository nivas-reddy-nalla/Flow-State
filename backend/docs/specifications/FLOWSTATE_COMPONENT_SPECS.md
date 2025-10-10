# FlowState Component Specifications

## 1. Database Module Specification

### Models (`database/main/models.py`)
```python
from sqlalchemy import Column, String, DateTime, Text, JSON, Float
from sqlalchemy.ext.declarative import declarative_base
import uuid

Base = declarative_base()

class Activity(Base):
    __tablename__ = 'activities'
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    timestamp = Column(DateTime, nullable=False, index=True)
    application_name = Column(String(255), nullable=False)
    window_title = Column(String(500))
    url = Column(String(1000))
    raw_text = Column(Text)  # Raw OCR text, unformatted
    activity_description = Column(Text)
    category = Column(String(50))  # learning/viewing/achieving/solving
    subcategory = Column(String(100))
    tags = Column(JSON)  # Renamed from key_topics
    summary = Column(Text)
    context_clues = Column(JSON)
    confidence_score = Column(Float)
    processing_time = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
```

### Repository Pattern (`database/main/repository.py`)
```python
class ActivityRepository:
    def __init__(self, session):
        self.session = session
    
    def create(self, activity_data: dict) -> Activity:
        """Create new activity record"""
        
    def get_by_id(self, activity_id: str) -> Activity:
        """Retrieve activity by ID"""
        
    def get_by_date_range(self, start: datetime, end: datetime) -> List[Activity]:
        """Get activities within date range"""
        
    def search(self, query: str) -> List[Activity]:
        """Full-text search across activities"""
        
    def get_recent(self, limit: int = 50) -> List[Activity]:
        """Get most recent activities"""
        
    def update(self, activity_id: str, updates: dict) -> Activity:
        """Update activity record"""
        
    def delete(self, activity_id: str) -> bool:
        """Delete activity record"""
```

---

## 2. Snapshot Module Specification

### Capture Manager (`snapshot/main/capture.py`)
```python
import time
from PIL import ImageGrab
import os
import tempfile
from typing import Optional, Tuple
import atexit
import shutil

class ScreenshotCapture:
    def __init__(self):
        # Use system temp directory for temporary storage
        self.temp_dir = tempfile.mkdtemp(prefix="flowstate_screenshots_")
        # Register cleanup on exit
        atexit.register(self.cleanup_temp_dir)
    
    def capture_screen(self) -> Tuple[str, str]:
        """
        Capture full screen and save to temp directory
        Returns: (file_path, capture_id)
        """
        timestamp = time.time()
        capture_id = f"capture_{int(timestamp)}"
        filename = f"{capture_id}.png"
        filepath = os.path.join(self.temp_dir, filename)
        
        # Capture screenshot
        screenshot = ImageGrab.grab()
        screenshot.save(filepath, 'PNG')
        
        return filepath, capture_id
    
    def capture_active_window(self) -> Tuple[str, str]:
        """Capture only the active window"""
        # Mac-specific implementation using Quartz
        pass
    
    def cleanup_screenshot(self, filepath: str):
        """Remove screenshot after processing"""
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
        except Exception as e:
            print(f"Error cleaning up screenshot: {e}")
    
    def cleanup_temp_dir(self):
        """Clean up temp directory on exit"""
        try:
            shutil.rmtree(self.temp_dir)
        except Exception as e:
            print(f"Error cleaning up temp directory: {e}")
```

### Throttle Controller (`snapshot/main/throttle.py`)
```python
import time
from threading import Lock
from typing import Optional

class CaptureThrottle:
    def __init__(self, cooldown_seconds: float = 5.0):
        self.cooldown_seconds = cooldown_seconds
        self.last_capture_time = 0
        self.lock = Lock()
        self.pending_capture = False
    
    def can_capture(self) -> bool:
        """Check if capture is allowed based on cooldown"""
        with self.lock:
            current_time = time.time()
            if current_time - self.last_capture_time >= self.cooldown_seconds:
                self.last_capture_time = current_time
                return True
            return False
    
    def request_capture(self) -> Optional[float]:
        """
        Request a capture
        Returns: None if allowed, seconds to wait if throttled
        """
        with self.lock:
            current_time = time.time()
            time_since_last = current_time - self.last_capture_time
            
            if time_since_last >= self.cooldown_seconds:
                self.last_capture_time = current_time
                return None
            else:
                return self.cooldown_seconds - time_since_last
```

---

## 3. OCR Module Specification

### Text Extractor (`ocr/main/extractor.py`)
```python
import pytesseract
from PIL import Image
import cv2
import numpy as np
from typing import Dict, List

class TextExtractor:
    def __init__(self, lang='eng'):
        self.lang = lang
        # Configure Tesseract
        self.custom_config = r'--oem 3 --psm 11'
    
    def extract_text(self, image_path: str) -> Dict[str, any]:
        """
        Extract raw text from image without formatting
        Returns dict with raw text and confidence score
        """
        image = cv2.imread(image_path)
        
        # Preprocess image for better OCR
        processed = self._preprocess_image(image)
        
        # Extract raw text - no formatting, just plain text
        raw_text = pytesseract.image_to_string(
            processed,
            lang=self.lang,
            config=self.custom_config
        )
        
        # Get confidence data for quality assessment
        data = pytesseract.image_to_data(
            processed, 
            lang=self.lang,
            config=self.custom_config,
            output_type=pytesseract.Output.DICT
        )
        
        return {
            'raw_text': raw_text,  # Unformatted, raw OCR output
            'confidence': self._calculate_average_confidence(data),
            'char_count': len(raw_text),
            'word_count': len(raw_text.split())
        }
    
    def _preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """Apply preprocessing for better OCR accuracy"""
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply thresholding
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Denoise
        denoised = cv2.medianBlur(thresh, 3)
        
        return denoised
```

### Preprocessor (`ocr/main/preprocessor.py`)
```python
class ImagePreprocessor:
    def __init__(self):
        self.transformations = []
    
    def enhance_contrast(self, image: np.ndarray) -> np.ndarray:
        """Enhance image contrast for better text visibility"""
        
    def remove_noise(self, image: np.ndarray) -> np.ndarray:
        """Remove image noise"""
        
    def deskew(self, image: np.ndarray) -> np.ndarray:
        """Correct image skew"""
        
    def detect_text_regions(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """Detect regions containing text"""
```

---

## 4. Processor Module Specification

### LLM Client (`processor/main/llm_client.py`)
```python
import requests
from typing import Dict, Optional
import json

class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.model = "llama2"  # or any other Ollama model
    
    def generate(self, prompt: str, timeout: int = 30) -> Dict[str, any]:
        """
        Send prompt to Ollama and get response
        """
        endpoint = f"{self.base_url}/api/generate"
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.3,
                "top_p": 0.9,
                "max_tokens": 500
            }
        }
        
        try:
            response = requests.post(
                endpoint,
                json=payload,
                timeout=timeout
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"Ollama request failed: {str(e)}")
    
    def is_available(self) -> bool:
        """Check if Ollama service is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags")
            return response.status_code == 200
        except:
            return False
```

### Prompt Builder (`processor/main/prompt_builder.py`)
```python
class PromptBuilder:
    def __init__(self):
        self.template = """
You are an AI assistant specialized in analyzing user computer activities. Your task is to understand what the user is doing based on their screen content and provide structured insights.

CONTEXT INFORMATION:
- Application Name: {application_name}
- Window Title: {window_title}
- URL (if browser): {url}
- Screen Text Content:
{raw_ocr_text}

ANALYSIS REQUIREMENTS:
Please analyze the above information and provide a detailed response in the following JSON format:

{{
    "activity_description": "A detailed description of what the user is currently doing. Be specific about the task, include relevant details from the screen content (2-3 sentences)",
    
    "category": "One of: learning, viewing, achieving, solving",
    
    "subcategory": "More specific classification (e.g., 'programming', 'research', 'communication', 'entertainment', 'documentation', 'debugging', etc.)",
    
    "key_topics": ["List of 3-5 specific topics/technologies/concepts visible or implied from the activity"],
    
    "summary": "A concise summary of the user's current objective or goal based on the screen content (1-2 sentences)",
    
    "context_clues": ["Any important contextual information that helps understand the activity better"],
    
    "confidence_score": 0.95
}}

IMPORTANT GUIDELINES:
1. Base your analysis ONLY on the provided screen content
2. Be specific and avoid generic descriptions
3. If the text is unclear or insufficient, indicate this in your confidence score
4. For 'category' selection:
   - 'learning': User is acquiring new knowledge or skills
   - 'viewing': User is consuming content passively
   - 'achieving': User is completing tasks or creating something
   - 'solving': User is troubleshooting or finding solutions
5. Extract specific details like file names, error messages, search queries, etc.
6. The confidence_score should be between 0.0 and 1.0 based on text clarity and context

RESPOND ONLY WITH THE JSON OBJECT, NO ADDITIONAL TEXT.
"""
    
    def build_prompt(self, activity_data: Dict[str, str]) -> str:
        """Build structured prompt from activity data"""
        # Limit text length to avoid token limits while preserving context
        raw_text = activity_data.get('raw_ocr_text', '')
        if len(raw_text) > 4000:
            # Take beginning and end to preserve context
            raw_text = raw_text[:2000] + "\n\n[... middle content truncated ...]\n\n" + raw_text[-2000:]
        
        return self.template.format(
            application_name=activity_data.get('application_name', 'Unknown'),
            window_title=activity_data.get('window_title', ''),
            url=activity_data.get('url', 'N/A'),
            raw_ocr_text=raw_text
        )
```

### Response Parser (`processor/main/response_parser.py`)
```python
import json
from typing import Dict, Optional

class ResponseParser:
    def parse_llm_response(self, response: Dict[str, any]) -> Dict[str, any]:
        """
        Parse and validate LLM response with enhanced structure
        """
        try:
            # Extract the response text
            response_text = response.get('response', '')
            
            # Find JSON in response
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1
            
            if json_start != -1 and json_end > json_start:
                json_str = response_text[json_start:json_end]
                parsed = json.loads(json_str)
                
                # Validate required fields
                required_fields = [
                    'activity_description', 'category', 'subcategory', 
                    'key_topics', 'summary', 'context_clues', 'confidence_score'
                ]
                for field in required_fields:
                    if field not in parsed:
                        # Add defaults for missing fields
                        if field == 'subcategory':
                            parsed['subcategory'] = 'general'
                        elif field == 'context_clues':
                            parsed['context_clues'] = []
                        elif field == 'confidence_score':
                            parsed['confidence_score'] = 0.5
                        else:
                            raise ValueError(f"Missing required field: {field}")
                
                # Validate category
                valid_categories = ['learning', 'viewing', 'achieving', 'solving']
                if parsed['category'] not in valid_categories:
                    parsed['category'] = 'viewing'  # Default
                
                # Validate confidence score
                if not isinstance(parsed['confidence_score'], (int, float)):
                    parsed['confidence_score'] = 0.5
                else:
                    parsed['confidence_score'] = max(0.0, min(1.0, parsed['confidence_score']))
                
                # Ensure lists are actually lists
                if not isinstance(parsed.get('key_topics'), list):
                    parsed['key_topics'] = []
                if not isinstance(parsed.get('context_clues'), list):
                    parsed['context_clues'] = []
                
                return parsed
            else:
                raise ValueError("No JSON found in response")
                
        except Exception as e:
            # Return default structure on parse error
            return {
                "activity_description": "Unable to analyze activity",
                "category": "viewing",
                "subcategory": "error",
                "key_topics": [],
                "summary": "Activity processing failed",
                "context_clues": ["Processing error occurred"],
                "confidence_score": 0.0,
                "error": str(e)
            }
```

---

## 5. UI Module Specification

### Floating Widget (`ui/main/floating_widget.py`)
```python
import tkinter as tk
from tkinter import ttk
import threading

class FloatingWidget:
    def __init__(self, capture_callback):
        self.capture_callback = capture_callback
        self.root = tk.Tk()
        self.setup_window()
        self.setup_ui()
        self.is_capturing = False
        
    def setup_window(self):
        """Configure floating window properties"""
        self.root.title("FlowState")
        self.root.geometry("60x60")
        self.root.resizable(False, False)
        
        # Make window stay on top
        self.root.attributes('-topmost', True)
        
        # Make window semi-transparent (Mac)
        self.root.attributes('-alpha', 0.9)
        
        # Remove window decorations
        self.root.overrideredirect(True)
        
    def setup_ui(self):
        """Create UI elements"""
        # Main button
        self.capture_btn = tk.Button(
            self.root,
            text="📸",
            font=("Arial", 20),
            command=self.on_capture_click,
            relief=tk.FLAT,
            bg="#4A90E2",
            fg="white",
            activebackground="#357ABD"
        )
        self.capture_btn.pack(fill=tk.BOTH, expand=True)
        
        # Enable dragging
        self.capture_btn.bind("<Button-1>", self.start_drag)
        self.capture_btn.bind("<B1-Motion>", self.on_drag)
        
    def on_capture_click(self):
        """Handle capture button click"""
        if not self.is_capturing:
            self.is_capturing = True
            self.animate_capture()
            
            # Run capture in separate thread
            threading.Thread(
                target=self._capture_thread,
                daemon=True
            ).start()
    
    def animate_capture(self):
        """Show capture animation"""
        original_bg = self.capture_btn['bg']
        self.capture_btn.config(bg="#2ECC71")
        self.root.after(200, lambda: self.capture_btn.config(bg=original_bg))
```

### Main Window (`ui/main/window.py`)
```python
import tkinter as tk
from tkinter import ttk
from datetime import datetime

class MainWindow:
    def __init__(self, activity_repository):
        self.activity_repo = activity_repository
        self.root = tk.Tk()
        self.setup_window()
        self.setup_ui()
        
    def setup_window(self):
        """Configure main window"""
        self.root.title("FlowState - Activity Timeline")
        self.root.geometry("900x600")
        
    def setup_ui(self):
        """Create main UI layout"""
        # Search bar
        search_frame = ttk.Frame(self.root)
        search_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(
            search_frame,
            textvariable=self.search_var,
            font=("Arial", 12)
        )
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        search_btn = ttk.Button(
            search_frame,
            text="Search",
            command=self.perform_search
        )
        search_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        # Activity list
        self.create_activity_list()
        
    def create_activity_list(self):
        """Create scrollable activity list"""
        # Create canvas and scrollbar for scrolling
        canvas = tk.Canvas(self.root)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=5)
        scrollbar.pack(side="right", fill="y")
        
        self.activity_frame = scrollable_frame
        self.load_activities()
```

---

## 6. Main Module Specification

### Application Entry Point (`main/app.py`)
```python
import sys
import os
import threading
from queue import Queue

class FlowStateApp:
    def __init__(self):
        self.config = self.load_config()
        self.setup_directories()
        self.init_components()
        self.processing_queue = Queue()
        
    def load_config(self):
        """Load application configuration"""
        # Load from config.yaml
        pass
        
    def setup_directories(self):
        """Create necessary directories"""
        dirs = ['screenshots', 'logs', 'data']
        for dir_name in dirs:
            os.makedirs(dir_name, exist_ok=True)
            
    def init_components(self):
        """Initialize all components"""
        # Database
        self.db_session = create_database_session()
        self.activity_repo = ActivityRepository(self.db_session)
        
        # Snapshot
        self.capture_throttle = CaptureThrottle(cooldown_seconds=5)
        self.screenshot_capture = ScreenshotCapture()  # No directory needed, uses temp
        
        # OCR
        self.text_extractor = TextExtractor()
        
        # Processor
        self.ollama_client = OllamaClient()
        self.prompt_builder = PromptBuilder()
        self.response_parser = ResponseParser()
        
        # UI
        self.floating_widget = FloatingWidget(self.on_capture_request)
        self.main_window = MainWindow(self.activity_repo)
        
    def on_capture_request(self):
        """Handle capture request from floating widget"""
        wait_time = self.capture_throttle.request_capture()
        
        if wait_time is None:
            # Allowed to capture
            self.processing_queue.put("capture")
            threading.Thread(
                target=self.process_capture,
                daemon=True
            ).start()
        else:
            # Throttled
            print(f"Please wait {wait_time:.1f} seconds before next capture")
            
    def process_capture(self):
        """Complete capture and processing pipeline"""
        filepath = None
        try:
            # 1. Capture screenshot
            filepath, capture_id = self.screenshot_capture.capture_screen()
            
            # 2. Extract text (raw, unformatted)
            ocr_result = self.text_extractor.extract_text(filepath)
            
            # 3. Get current app info (Mac-specific)
            app_info = self.get_active_app_info()
            
            # 4. Build prompt with raw OCR text
            activity_data = {
                'application_name': app_info['app_name'],
                'window_title': app_info['window_title'],
                'url': app_info.get('url', ''),
                'raw_ocr_text': ocr_result['raw_text']
            }
            prompt = self.prompt_builder.build_prompt(activity_data)
            
            # 5. Get LLM analysis
            llm_response = self.ollama_client.generate(prompt)
            parsed_response = self.response_parser.parse_llm_response(llm_response)
            
            # 6. Save to database with all new fields
            activity = {
                'timestamp': datetime.now(),
                'application_name': app_info['app_name'],
                'window_title': app_info['window_title'],
                'url': app_info.get('url'),
                'raw_text': ocr_result['raw_text'],
                'activity_description': parsed_response['activity_description'],
                'category': parsed_response['category'],
                'subcategory': parsed_response.get('subcategory', 'general'),
                'tags': parsed_response['key_topics'],
                'summary': parsed_response['summary'],
                'context_clues': parsed_response.get('context_clues', []),
                'confidence_score': parsed_response.get('confidence_score', 0.5),
                'processing_time': time.time() - float(capture_id.split('_')[1])
            }
            
            self.activity_repo.create(activity)
            
            # 7. Update UI
            self.main_window.refresh_activities()
            
        except Exception as e:
            print(f"Error processing capture: {e}")
        finally:
            # 8. Clean up screenshot after processing
            if filepath:
                self.screenshot_capture.cleanup_screenshot(filepath)
            
    def get_active_app_info(self):
        """Get information about currently active application"""
        # Mac-specific implementation using PyObjC
        # This would get app name, window title, and URL if browser
        return {
            'app_name': 'Unknown',
            'window_title': 'Unknown',
            'url': None
        }
        
    def run(self):
        """Start the application"""
        # Start processing thread
        processing_thread = threading.Thread(
            target=self.process_queue,
            daemon=True
        )
        processing_thread.start()
        
        # Start UI
        self.floating_widget.run()

if __name__ == "__main__":
    app = FlowStateApp()
    app.run()
```

---

## Testing Specifications

### Example Test Structure (`snapshot/test/test_snapshot.py`)
```python
import pytest
import tempfile
import os
from snapshot.main.capture import ScreenshotCapture
from snapshot.main.throttle import CaptureThrottle

class TestScreenshotCapture:
    @pytest.fixture
    def capture_instance(self):
        yield ScreenshotCapture()
    
    def test_capture_creates_file(self, capture_instance):
        filepath, capture_id = capture_instance.capture_screen()
        assert os.path.exists(filepath)
        assert capture_id.startswith('capture_')
        
    def test_capture_returns_png(self, capture_instance):
        filepath, _ = capture_instance.capture_screen()
        assert filepath.endswith('.png')
    
    def test_cleanup_removes_file(self, capture_instance):
        filepath, _ = capture_instance.capture_screen()
        assert os.path.exists(filepath)
        capture_instance.cleanup_screenshot(filepath)
        assert not os.path.exists(filepath)

class TestCaptureThrottle:
    def test_initial_capture_allowed(self):
        throttle = CaptureThrottle(cooldown_seconds=1)
        assert throttle.can_capture() is True
        
    def test_immediate_second_capture_blocked(self):
        throttle = CaptureThrottle(cooldown_seconds=1)
        throttle.can_capture()
        assert throttle.can_capture() is False
        
    def test_capture_allowed_after_cooldown(self):
        throttle = CaptureThrottle(cooldown_seconds=0.1)
        throttle.can_capture()
        time.sleep(0.2)
        assert throttle.can_capture() is True
```

---

This detailed specification provides concrete implementation details for each module while maintaining the modular architecture requested. Each component has clear responsibilities, interfaces, and testing strategies. 
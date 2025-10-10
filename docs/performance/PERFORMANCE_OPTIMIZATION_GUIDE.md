# FlowState Performance Optimization Implementation Guide

## 1. Python Backend Optimizations

### 1.1 OCR Processing Improvements

#### 1.1.1 Implement Lazy OCR Model Loading
```python
# In ocr/main/engine.py
class OCREngine:
    def __init__(self, lazy_load=True):
        self.config = get_config()
        # OCR configuration
        self.languages = self.config.get('ocr.languages', ['en'])
        self.confidence_threshold = self.config.get('ocr.confidence_threshold', 60) / 100.0
        self.engine = self.config.get('ocr.engine', 'easyocr')
        self.gpu_enabled = self.config.get('ocr.easyocr_settings.gpu', False)
        # Add lazy loading support
        self.lazy_load = lazy_load
        self.reader = None
        if not lazy_load:
            self._initialize_reader()
        
    def _initialize_reader(self):
        try:
            self.reader = easyocr.Reader(
                self.languages,
                gpu=self.gpu_enabled,
                verbose=False
            )
        except Exception as e:
            # Fallback logic
            pass
            
    def extract_text_from_image(self, image):
        # Initialize reader on first use if lazy loading
        if self.reader is None and self.lazy_load:
            self._initialize_reader()
        # Continue with existing code
```

#### 1.1.2 Add Configurable Image Downscaling
```python
# In snapshot/main/capture.py - add adaptive scaling
def _optimize_image(self, image: Image.Image) -> Image.Image:
    # Get device capabilities
    system_memory = self._get_system_memory_gb()
    
    # Adjust max resolution based on available memory
    if system_memory < 4:  # Low memory devices
        target_res = (1280, 720)
    elif system_memory < 8:  # Medium memory devices
        target_res = (1600, 900)
    else:  # High memory devices
        target_res = self.max_resolution
        
    # Check if resizing is needed
    if image.width > target_res[0] or image.height > target_res[1]:
        scale = min(target_res[0] / image.width, target_res[1] / image.height)
        new_size = (int(image.width * scale), int(image.height * scale))
        return image.resize(new_size, Image.Resampling.LANCZOS)
    
    return image

def _get_system_memory_gb(self):
    try:
        import psutil
        return psutil.virtual_memory().total / (1024**3)
    except:
        return 8  # Default assumption
```

### 1.2 LLM Processing Optimization

#### 1.2.1 Implement Result Caching
```python
# In processor/main/service.py
import hashlib
import pickle
import os
from functools import lru_cache

class ProcessorService:
    def __init__(self):
        # Existing initialization
        self.cache_dir = os.path.join(os.path.expanduser("~"), ".flowstate", "cache")
        os.makedirs(self.cache_dir, exist_ok=True)
        self.cache_enabled = True
        
    def _compute_content_hash(self, text, context=None):
        # Create a stable hash of content to use as cache key
        content = f"{text}:{str(context or {})}"
        return hashlib.md5(content.encode()).hexdigest()
        
    def _get_cached_result(self, content_hash):
        if not self.cache_enabled:
            return None
            
        cache_path = os.path.join(self.cache_dir, f"{content_hash}.pkl")
        if os.path.exists(cache_path):
            try:
                with open(cache_path, 'rb') as f:
                    return pickle.load(f)
            except:
                return None
        return None
        
    def _save_to_cache(self, content_hash, result):
        if not self.cache_enabled:
            return
            
        cache_path = os.path.join(self.cache_dir, f"{content_hash}.pkl")
        try:
            with open(cache_path, 'wb') as f:
                pickle.dump(result, f)
        except:
            pass
            
    def process_activity(self, text, context=None):
        # Generate content hash
        content_hash = self._compute_content_hash(text, context)
        
        # Check cache
        cached_result = self._get_cached_result(content_hash)
        if cached_result:
            return cached_result
            
        # Process normally if not cached
        result = self._perform_processing(text, context)
        
        # Save to cache
        self._save_to_cache(content_hash, result)
        
        return result
```

#### 1.2.2 Optimize Chunking Thresholds
```python
# In processor/main/chunking.py
class TextChunker:
    def __init__(self, max_chunk_size=2000, overlap_size=200):
        # Existing initialization
        self.content_type_configs = {
            'code': {'max_chunk_size': 1000, 'overlap_size': 100},
            'prose': {'max_chunk_size': 2500, 'overlap_size': 200},
            'structured': {'max_chunk_size': 1500, 'overlap_size': 150},
        }
    
    def detect_content_type(self, text):
        # Basic content type detection
        code_markers = ['def ', 'class ', 'function', '{', '}', 'import ', '()', '[];']
        structured_markers = [':', '-', '*', '|', '1.', '2.', 'http']
        
        code_score = sum(1 for marker in code_markers if marker in text) / len(code_markers)
        structured_score = sum(1 for marker in structured_markers if marker in text) / len(structured_markers)
        
        if code_score > 0.3:
            return 'code'
        elif structured_score > 0.3:
            return 'structured'
        else:
            return 'prose'
    
    def chunk_text(self, text, strategy="intelligent"):
        # Detect content type and adjust chunking parameters
        content_type = self.detect_content_type(text)
        config = self.content_type_configs.get(content_type, {})
        
        max_chunk_size = config.get('max_chunk_size', self.max_chunk_size)
        overlap_size = config.get('overlap_size', self.overlap_size)
        
        # Temporarily adjust instance variables
        original_max_size = self.max_chunk_size
        original_overlap = self.overlap_size
        
        self.max_chunk_size = max_chunk_size
        self.overlap_size = overlap_size
        
        # Use existing chunking logic
        if len(text) <= self.max_chunk_size:
            return [TextChunk(
                content=text,
                chunk_id=0,
                start_pos=0,
                end_pos=len(text),
                word_count=len(text.split())
            )]
        
        if strategy == "intelligent":
            result = self._intelligent_chunk(text)
        elif strategy == "sentence":
            result = self._sentence_chunk(text)
        else:
            result = self._fixed_chunk(text)
            
        # Restore original parameters
        self.max_chunk_size = original_max_size
        self.overlap_size = original_overlap
        
        return result
```

## 2. IPC Communication Improvements

### 2.1 Optimize Image Data Transfer

#### 2.1.1 Use Binary Protocol for Image Data
```rust
// In src-tauri/src/commands.rs
#[tauri::command]
pub async fn capture_and_process_binary() -> Result<ActivityLog, String> {
    // 1. Capture screenshot as raw bytes
    let image_bytes = match crate::screenshot::capture_primary_screen_raw() {
        Ok(data) => data,
        Err(e) => return Err(format!("Screenshot capture failed: {}", e)),
    };

    // 2. Get current application info
    let (app_name, window_title) = get_active_app_info();
    let now = now_iso();
    
    // 3. Send to Python backend with binary data
    let payload = serde_json::json!({
        "applicationName": app_name,
        "windowTitle": window_title,
        "rawText": "",
        "url": null,
        "timestamp": now,
        "binaryImageData": true  // Flag to indicate we're using binary data
    });

    match crate::python_bridge::process_llm_binary(payload, &image_bytes).await {
        Ok(data) => {
            // Extract activity from Python response
            match serde_json::from_value::<ActivityLog>(data.get("activity").cloned().unwrap_or(serde_json::Value::Null)) {
                Ok(activity) => Ok(activity),
                Err(e) => Err(format!("Failed to parse activity from Python response: {}", e))
            }
        }
        Err(e) => Err(format!("Python backend processing failed: {}", e))
    }
}
```

```rust
// In src-tauri/src/python_bridge.rs
pub async fn process_llm_binary(payload: serde_json::Value, image_data: &[u8]) -> Result<serde_json::Value, String> {
    let req = PythonRequest {
        id: Uuid::new_v4().to_string(),
        action: "process_llm_binary".to_string(),
        payload,
    };
    
    let mut guard = GLOBAL_MANAGER.inner.lock().await;
    let proc = guard.as_mut().ok_or_else(|| "Python not running".to_string())?;

    // Send request header first
    let json = serde_json::to_string(&req).map_err(|e| e.to_string())?;
    proc.stdin.write_all(json.as_bytes()).await.map_err(|e| e.to_string())?;
    proc.stdin.write_all(b"\n").await.map_err(|e| e.to_string())?;
    
    // Send binary length as u32
    let len = image_data.len() as u32;
    let len_bytes = len.to_be_bytes();
    proc.stdin.write_all(&len_bytes).await.map_err(|e| e.to_string())?;
    
    // Send binary data
    proc.stdin.write_all(image_data).await.map_err(|e| e.to_string())?;
    proc.stdin.flush().await.map_err(|e| e.to_string())?;

    // Read response as normal
    let mut reader = BufReader::new(&mut proc.stdout);
    let mut line = String::new();
    reader.read_line(&mut line).await.map_err(|e| e.to_string())?;

    let resp: PythonResponse = serde_json::from_str(&line).map_err(|e| e.to_string())?;
    if resp.success {
        Ok(resp.data.unwrap_or_default())
    } else {
        Err(resp.error.unwrap_or_else(|| "Unknown error".into()))
    }
}
```

```python
# In src-python/main/ipc_server.py
def handle_process_llm_binary(request_id: str, payload: dict) -> None:
    try:
        # Read binary length (4 bytes)
        length_bytes = sys.stdin.buffer.read(4)
        image_length = int.from_bytes(length_bytes, byteorder='big')
        
        # Read binary data
        image_bytes = sys.stdin.buffer.read(image_length)
        
        # Convert to PIL Image
        image = Image.open(BytesIO(image_bytes))
        
        # Continue processing as before
        # ...

    except Exception as e:
        _write_response({
            "id": request_id,
            "success": False,
            "error": str(e)
        })
```

### 2.2 Implement Incremental Updates

```python
# In src-python/main/ipc_server.py - add support for streaming responses
def _write_update(request_id: str, progress: float, step: str, data: Optional[dict] = None):
    """Write incremental update for long-running processes"""
    update = {
        "id": request_id,
        "type": "update",
        "progress": progress,
        "step": step,
        "data": data,
        "timestamp": _now_iso()
    }
    
    try:
        output = json.dumps(update)
        sys.stdout.write(output + '\n')
        sys.stdout.flush()
    except:
        pass

def handle_process_llm(request_id: str, payload: dict) -> None:
    start = time.time()
    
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
        
        # Send 10% progress update
        _write_update(request_id, 0.1, "starting")
        
        # Process image if provided, otherwise use raw_text
        if image_data and ocr_engine:
            try:
                # Decode base64 image - send 20% progress
                _write_update(request_id, 0.2, "decoding_image")
                image_bytes = base64.b64decode(image_data)
                image = Image.open(BytesIO(image_bytes))
                
                # Extract text using OCR - send 40% progress
                _write_update(request_id, 0.4, "running_ocr")
                ocr_result = ocr_engine.extract_text_from_image(image)
                raw_text = ocr_result.get("text", "")
                
                # Send 60% progress with preliminary data
                _write_update(request_id, 0.6, "ocr_complete", {
                    "text_length": len(raw_text),
                    "confidence": ocr_result.get("confidence", 0)
                })
                
            except Exception as e:
                _write_update(request_id, 0.3, "ocr_failed", {"error": str(e)})
                pass
                
        # Skip processing if no text
        if not raw_text or len(raw_text.strip()) < 10:
            # Send final response with no-text activity
            activity = {
                "id": f"activity-{uuid.uuid4()}",
                "timestamp": timestamp,
                "title": "No Text Detected",
                # Other fields...
            }
            
            _write_response({
                "id": request_id,
                "success": True,
                "data": {
                    "activity": activity,
                    "processingTime": int((time.time() - start) * 1000)
                }
            })
            return
            
        # Continue with text analysis - send 80% progress
        _write_update(request_id, 0.8, "analyzing_text")
        analysis = _simple_text_analysis(raw_text, application_name)
        
        # Map analysis to activity format
        activity = {
            "id": f"activity-{uuid.uuid4()}",
            "timestamp": timestamp,
            "title": analysis["title"],
            # Other fields...
        }
        
        # Send 100% progress with final result
        _write_response({
            "id": request_id,
            "success": True,
            "data": {
                "activity": activity,
                "processingTime": int((time.time() - start) * 1000)
            }
        })
        
    except Exception as e:
        _write_response({
            "id": request_id,
            "success": False,
            "error": str(e)
        })
```

```rust
// In src-tauri/src/python_bridge.rs - add processing update handling
pub async fn process_llm_with_updates(
    app_handle: tauri::AppHandle,
    payload: serde_json::Value
) -> Result<serde_json::Value, String> {
    let req = PythonRequest {
        id: Uuid::new_v4().to_string(),
        action: "process_llm".to_string(),
        payload,
    };
    
    let request_id = req.id.clone();
    let mut guard = GLOBAL_MANAGER.inner.lock().await;
    let proc = guard.as_mut().ok_or_else(|| "Python not running".to_string())?;

    // Send request
    let json = serde_json::to_string(&req).map_err(|e| e.to_string())?;
    proc.stdin.write_all(json.as_bytes()).await.map_err(|e| e.to_string())?;
    proc.stdin.write_all(b"\n").await.map_err(|e| e.to_string())?;
    proc.stdin.flush().await.map_err(|e| e.to_string())?;

    // Start a task to process updates
    let mut reader = BufReader::new(&mut proc.stdout);
    drop(guard);
    
    let mut line = String::new();
    reader.read_line(&mut line).await.map_err(|e| e.to_string())?;
    
    // Process the response line
    let result: serde_json::Value = serde_json::from_str(&line).map_err(|e| e.to_string())?;
    
    // Check if this is an update or final response
    if let Some(type_field) = result.get("type") {
        if type_field == "update" {
            // Emit progress event to frontend
            let _ = app_handle.emit_all("processing_update", result);
            
            // Continue reading until we get the final response
            let mut final_line = String::new();
            reader.read_line(&mut final_line).await.map_err(|e| e.to_string())?;
            let final_resp: PythonResponse = serde_json::from_str(&final_line).map_err(|e| e.to_string())?;
            
            if final_resp.success {
                Ok(final_resp.data.unwrap_or_default())
            } else {
                Err(final_resp.error.unwrap_or_else(|| "Unknown error".into()))
            }
        } else {
            // This is the final response
            let resp: PythonResponse = serde_json::from_str(&line).map_err(|e| e.to_string())?;
            if resp.success {
                Ok(resp.data.unwrap_or_default())
            } else {
                Err(resp.error.unwrap_or_else(|| "Unknown error".into()))
            }
        }
    } else {
        // Legacy format without update type
        let resp: PythonResponse = serde_json::from_str(&line).map_err(|e| e.to_string())?;
        if resp.success {
            Ok(resp.data.unwrap_or_default())
        } else {
            Err(resp.error.unwrap_or_else(|| "Unknown error".into()))
        }
    }
}
```

## 3. React Frontend Optimizations

### 3.1 Implement Component Memoization

```tsx
// In src/components/ActivityCard/index.tsx
import React, { memo } from 'react';
import { ActivityLog } from '../../types/Activity';

interface ActivityCardProps {
  activity: ActivityLog;
  showOcrText: boolean;
}

const ActivityCard: React.FC<ActivityCardProps> = ({ activity, showOcrText }) => {
  return (
    <div data-testid="activity-card" className="p-3 border-b last:border-b-0">
      <div className="text-sm font-medium text-gray-900 dark:text-white">
        {activity.title}
      </div>
      <div className="text-xs text-gray-500 dark:text-gray-400 mt-1">
        {activity.category} • {activity.subcategory} • {activity.applicationName}
      </div>
      <div className="text-xs text-gray-600 dark:text-gray-400 mt-1">
        Confidence: {(activity.confidenceScore * 100).toFixed(0)}%
      </div>
      {showOcrText && activity.rawText && (
        <div className="mt-2 p-2 bg-gray-100 dark:bg-gray-700 rounded text-xs">
          <div className="font-semibold mb-1">OCR Text ({activity.rawText.length} chars):</div>
          <div className="whitespace-pre-wrap break-words max-h-32 overflow-y-auto">
            {activity.rawText}
          </div>
        </div>
      )}
      {activity.summary && (
        <div className="text-xs text-gray-600 dark:text-gray-400 mt-1 italic">
          Summary: {activity.summary}
        </div>
      )}
    </div>
  );
};

// Use React.memo to prevent unnecessary re-renders
export default memo(ActivityCard, (prevProps, nextProps) => {
  // Custom comparison function for deep equality
  return (
    prevProps.activity.id === nextProps.activity.id &&
    prevProps.activity.updatedAt === nextProps.activity.updatedAt &&
    prevProps.showOcrText === nextProps.showOcrText
  );
});
```

### 3.2 Implement Virtualized List for Activities

```tsx
// In src/components/Timeline/VirtualizedTimeline.tsx
import React, { memo } from 'react';
import { FixedSizeList } from 'react-window';
import AutoSizer from 'react-virtualized-auto-sizer';
import ActivityCard from '../ActivityCard';
import { ActivityLog } from '../../types/Activity';

interface VirtualizedTimelineProps {
  activities: ActivityLog[];
  showOcrText: boolean;
}

const VirtualizedTimeline: React.FC<VirtualizedTimelineProps> = ({ activities, showOcrText }) => {
  const Row = ({ index, style }: { index: number; style: React.CSSProperties }) => (
    <div style={style}>
      <ActivityCard activity={activities[index]} showOcrText={showOcrText} />
    </div>
  );

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg border h-64">
      <AutoSizer>
        {({ height, width }) => (
          <FixedSizeList
            height={height}
            width={width}
            itemCount={activities.length}
            itemSize={showOcrText ? 180 : 100}
          >
            {Row}
          </FixedSizeList>
        )}
      </AutoSizer>
    </div>
  );
};

export default memo(VirtualizedTimeline);
```

```tsx
// Update App.tsx to use virtualized list
import VirtualizedTimeline from './components/Timeline/VirtualizedTimeline';

// Replace the activities mapping with:
{activities.length > 0 ? (
  <div>
    <div className="flex items-center justify-between mb-2">
      <h4 className="text-sm font-semibold text-gray-700 dark:text-gray-300">
        Activities ({activities.length}):
      </h4>
      <button
        onClick={() => setShowOcrText(!showOcrText)}
        className="text-xs px-2 py-1 bg-gray-200 dark:bg-gray-700 rounded hover:bg-gray-300 dark:hover:bg-gray-600"
      >
        {showOcrText ? 'Hide' : 'Show'} OCR Text
      </button>
    </div>
    <VirtualizedTimeline 
      activities={activities} 
      showOcrText={showOcrText} 
    />
  </div>
) : (
  <div data-testid="empty-state" className="text-sm text-gray-500 dark:text-gray-400">
    No activities yet.
  </div>
)}
```

### 3.3 Optimize Image Loading

```tsx
// In src/components/ActivityCard/OptimizedImage.tsx
import React, { useState, useEffect } from 'react';

interface OptimizedImageProps {
  src: string;
  alt: string;
  placeholderColor?: string;
  className?: string;
}

const OptimizedImage: React.FC<OptimizedImageProps> = ({ 
  src, 
  alt,
  placeholderColor = '#f3f4f6',
  className = ''
}) => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);
  
  useEffect(() => {
    // Reset states when src changes
    setLoading(true);
    setError(false);
    
    const img = new Image();
    img.src = src;
    
    img.onload = () => {
      setLoading(false);
    };
    
    img.onerror = () => {
      setLoading(false);
      setError(true);
    };
    
    return () => {
      img.onload = null;
      img.onerror = null;
    };
  }, [src]);
  
  if (loading) {
    return (
      <div 
        className={`${className} animate-pulse`}
        style={{ backgroundColor: placeholderColor }}
      />
    );
  }
  
  if (error) {
    return (
      <div className={`${className} bg-gray-200 dark:bg-gray-700 flex items-center justify-center`}>
        <span className="text-gray-500 dark:text-gray-400">
          Failed to load image
        </span>
      </div>
    );
  }
  
  return (
    <img 
      src={src} 
      alt={alt} 
      className={className}
      loading="lazy"
    />
  );
};

export default OptimizedImage;
```

## 4. Memory Management Optimizations

### 4.1 Implement Configurable Screenshot Compression

```python
# In snapshot/main/capture.py
def _optimize_image(self, image: Image.Image) -> Image.Image:
    """Optimize image for processing with configurable compression."""
    # Resize based on max resolution if needed
    if image.width > self.max_resolution[0] or image.height > self.max_resolution[1]:
        scale = min(
            self.max_resolution[0] / image.width,
            self.max_resolution[1] / image.height
        )
        new_size = (int(image.width * scale), int(image.height * scale))
        image = image.resize(new_size, Image.Resampling.LANCZOS)
    
    # Apply compression based on quality setting
    # Convert to JPEG format with specified quality for better compression
    if self.config.get('snapshot.use_compression', True):
        quality = self.image_quality
        buffer = BytesIO()
        image.convert('RGB').save(buffer, format='JPEG', quality=quality)
        buffer.seek(0)
        image = Image.open(buffer)
    
    return image
```

### 4.2 Implement Automatic Garbage Collection

```python
# In processor/main/service.py
import gc

class ProcessorService:
    # ...existing code...
    
    def process_activity(self, screenshot_data, context=None):
        # Process the activity
        
        try:
            # Explicit memory cleanup after heavy operations
            if hasattr(screenshot_data, 'image') and screenshot_data['image'] is not None:
                # Remove reference to allow garbage collection of the image
                screenshot_data['image'] = None
                
            # Force garbage collection after processing large images
            gc.collect()
            
            return result
        except Exception as e:
            logger.error(f"Processing error: {e}")
            return None
```

### 4.3 Use Streaming Data Processing

```python
# In ocr/main/engine.py - add streaming OCR for larger images
def extract_text_from_image_streamed(self, image: Image.Image) -> Dict[str, Any]:
    """
    Extract text from large images using streaming approach to reduce memory footprint.
    """
    try:
        start_time = time.time()
        
        # Original image dimensions
        original_width, original_height = image.size
        
        # If image is very large, process in tiles
        if original_width * original_height > 2000000:  # > 2 million pixels
            return self._process_image_in_tiles(image)
        
        # For smaller images, use regular processing
        return self.extract_text_from_image(image)
    
    except Exception as e:
        logger.error(f"Streaming OCR extraction failed: {e}")
        return {'text': '', 'confidence': 0.0}
        
def _process_image_in_tiles(self, image: Image.Image) -> Dict[str, Any]:
    """Process large images by dividing into tiles and combining results."""
    width, height = image.size
    
    # Calculate tile size (approximately 1000x1000 pixels)
    tile_width = min(width, 1000)
    tile_height = min(height, 1000)
    
    # Calculate number of tiles in each dimension
    x_tiles = math.ceil(width / tile_width)
    y_tiles = math.ceil(height / tile_height)
    
    all_text_segments = []
    all_confidences = []
    all_regions = []
    
    # Process each tile
    for y in range(y_tiles):
        for x in range(x_tiles):
            # Calculate tile boundaries
            x_start = x * tile_width
            y_start = y * tile_height
            x_end = min(x_start + tile_width, width)
            y_end = min(y_start + tile_height, height)
            
            # Extract tile
            tile = image.crop((x_start, y_start, x_end, y_end))
            
            # Process tile
            result = self.extract_text_from_image(tile)
            
            # Adjust text region coordinates to original image coordinates
            for region in result.get('text_regions', []):
                bbox = region['bbox']
                adjusted_bbox = [(pt[0] + x_start, pt[1] + y_start) for pt in bbox]
                region['bbox'] = adjusted_bbox
                all_regions.append(region)
            
            # Collect results
            if result.get('text'):
                all_text_segments.append(result.get('text', ''))
                all_confidences.append(result.get('confidence', 0) / 100.0)
    
    # Combine results
    combined_text = '\n\n'.join(all_text_segments)
    avg_confidence = sum(all_confidences) / max(1, len(all_confidences)) * 100
    
    return {
        'text': combined_text,
        'confidence': avg_confidence,
        'processing_time': time.time() - start_time,
        'word_count': len(combined_text.split()),
        'line_count': combined_text.count('\n') + 1,
        'char_count': len(combined_text),
        'text_regions': all_regions,
        'meets_threshold': avg_confidence >= (self.confidence_threshold * 100),
        'tiled_processing': True
    }
```

## 5. Concurrency & Parallelism Optimizations

### 5.1 Implement Task Queue for Parallel Processing

```python
# In processor/main/service.py
import concurrent.futures
from queue import PriorityQueue
from threading import Thread

class WorkItem:
    def __init__(self, priority, fn, args=None, kwargs=None):
        self.priority = priority
        self.fn = fn
        self.args = args or ()
        self.kwargs = kwargs or {}
        
    def __lt__(self, other):
        return self.priority < other.priority

class WorkerPool:
    def __init__(self, num_workers=4):
        self.queue = PriorityQueue()
        self.workers = num_workers
        self.pool = concurrent.futures.ThreadPoolExecutor(max_workers=num_workers)
        self.results = {}
        self._running = True
        self._start_workers()
    
    def _start_workers(self):
        for _ in range(self.workers):
            Thread(target=self._worker_loop, daemon=True).start()
    
    def _worker_loop(self):
        while self._running:
            try:
                # Get work with timeout to allow checking _running flag
                work_item = self.queue.get(timeout=0.5)
                if work_item:
                    try:
                        # Execute the function
                        result = work_item.fn(*work_item.args, **work_item.kwargs)
                        # Store result if needed
                        if 'task_id' in work_item.kwargs:
                            self.results[work_item.kwargs['task_id']] = result
                    except Exception as e:
                        logger.error(f"Worker error: {e}")
                    finally:
                        self.queue.task_done()
            except:
                # Queue timeout, just continue
                pass
    
    def submit(self, priority, fn, *args, **kwargs):
        if not self._running:
            raise RuntimeError("WorkerPool is stopped")
        task_id = str(uuid.uuid4())
        kwargs['task_id'] = task_id
        self.queue.put(WorkItem(priority, fn, args, kwargs))
        return task_id
    
    def get_result(self, task_id, timeout=None):
        # Wait for result with optional timeout
        start_time = time.time()
        while timeout is None or time.time() - start_time < timeout:
            if task_id in self.results:
                return self.results.pop(task_id)
            time.sleep(0.1)
        raise TimeoutError("Task result not available within timeout")
    
    def shutdown(self):
        self._running = False
        # Clear the queue
        while not self.queue.empty():
            try:
                self.queue.get_nowait()
                self.queue.task_done()
            except:
                pass
```

### 5.2 Parallelize Processing Pipeline

```python
# In processor/main/service.py
class ProcessorService:
    def __init__(self):
        # Existing initialization
        self.worker_pool = WorkerPool(num_workers=4)
        
    def process_activity_async(self, screenshot_data, context=None):
        # Submit OCR task with high priority
        ocr_task_id = self.worker_pool.submit(
            priority=1,
            fn=self._perform_ocr_extraction,
            screenshot_data=screenshot_data
        )
        
        # Wait for OCR result
        try:
            ocr_result = self.worker_pool.get_result(ocr_task_id, timeout=30)
            
            # If OCR successful, submit LLM processing with lower priority
            if ocr_result and 'text' in ocr_result and ocr_result['text']:
                llm_task_id = self.worker_pool.submit(
                    priority=2,
                    fn=self._perform_llm_analysis,
                    text=ocr_result['text'],
                    context=context
                )
                
                # Return both task IDs for polling
                return {
                    'status': 'processing',
                    'ocr_complete': True,
                    'llm_task_id': llm_task_id,
                    'ocr_result': ocr_result
                }
            else:
                return {
                    'status': 'error',
                    'message': 'OCR extraction failed or produced no text'
                }
        except TimeoutError:
            return {
                'status': 'error',
                'message': 'OCR processing timed out'
            }
    
    def check_processing_status(self, llm_task_id):
        try:
            # Try to get result without blocking
            result = self.worker_pool.get_result(llm_task_id, timeout=0.1)
            return {
                'status': 'complete',
                'result': result
            }
        except TimeoutError:
            # Still processing
            return {
                'status': 'processing'
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }
```

## 6. Database & Storage Optimizations

### 6.1 Implement Indexed Queries

```python
# In database/main/repository.py
class ActivityRepository:
    def __init__(self, session_factory):
        self.session_factory = session_factory
        
    def find_by_filter(self, filter_params=None, page=1, limit=20):
        """Find activities with optimized indexed queries."""
        with self.session_factory() as session:
            query = session.query(ActivityModel)
            
            # Apply filters with indexes
            if filter_params:
                # Date range filter (indexed)
                if 'start_date' in filter_params and 'end_date' in filter_params:
                    query = query.filter(
                        ActivityModel.timestamp >= filter_params['start_date'],
                        ActivityModel.timestamp <= filter_params['end_date']
                    )
                
                # Category filter (indexed)
                if 'category' in filter_params:
                    query = query.filter(ActivityModel.category == filter_params['category'])
                
                # App name filter (indexed)
                if 'app_name' in filter_params:
                    query = query.filter(ActivityModel.application_name == filter_params['app_name'])
                
                # Tags filter (requires JOIN with tags table)
                if 'tags' in filter_params:
                    for tag in filter_params['tags']:
                        query = query.filter(ActivityModel.tags.any(name=tag))
            
            # Apply sorting
            query = query.order_by(ActivityModel.timestamp.desc())
            
            # Apply pagination
            total = query.count()
            offset = (page - 1) * limit
            activities = query.offset(offset).limit(limit).all()
            
            return {
                'items': activities,
                'total': total,
                'page': page,
                'limit': limit,
                'pages': (total + limit - 1) // limit
            }
```

### 6.2 Implement Lazy Loading of Activity Details

```typescript
// In src/stores/activityStore.ts
interface ActivityStore {
  // Existing fields...
  
  // Add lazy loading support
  activityDetails: Record<string, ActivityLog>;
  loadActivityDetails: (activityId: string) => Promise<void>;
  isLoadingDetails: boolean;
}

const useActivityStore = create<ActivityStore>((set, get) => ({
  // Existing implementation...
  
  // New fields for lazy loading
  activityDetails: {},
  isLoadingDetails: false,
  
  loadActivityDetails: async (activityId: string) => {
    const store = get();
    
    // Check if we already have the details
    if (store.activityDetails[activityId]) {
      return;
    }
    
    set({ isLoadingDetails: true });
    
    try {
      // Find basic info from activities list
      const basicInfo = store.activities.find(a => a.id === activityId);
      
      if (!basicInfo) {
        throw new Error('Activity not found');
      }
      
      // Load full details from backend
      const result = await tauriService.getActivityDetails(activityId);
      
      if (result.success && result.data) {
        set(state => ({
          activityDetails: {
            ...state.activityDetails,
            [activityId]: result.data
          }
        }));
      } else {
        // If details fetch fails, use the basic info
        set(state => ({
          activityDetails: {
            ...state.activityDetails,
            [activityId]: basicInfo
          }
        }));
      }
    } catch (error) {
      console.error('Error loading activity details:', error);
    } finally {
      set({ isLoadingDetails: false });
    }
  }
}));
```

### 6.3 Implement Activity Pagination

```typescript
// In src/stores/activityStore.ts - add pagination
interface ActivityStore {
  // Existing fields...
  
  // Pagination
  currentPage: number;
  pageSize: number;
  totalItems: number;
  totalPages: number;
  setPage: (page: number) => void;
  setPageSize: (size: number) => void;
  loadPage: (page: number) => Promise<void>;
}

const useActivityStore = create<ActivityStore>((set, get) => ({
  // Existing implementation...
  
  // Pagination fields
  currentPage: 1,
  pageSize: 20,
  totalItems: 0,
  totalPages: 1,
  
  setPage: (page) => {
    set({ currentPage: page });
    get().loadPage(page);
  },
  
  setPageSize: (size) => {
    set({ pageSize: size, currentPage: 1 });
    get().loadPage(1);
  },
  
  loadPage: async (page) => {
    const { pageSize, selectedFilter } = get();
    
    set({ isLoading: true, error: null });
    
    try {
      // Convert filter to date range
      const dateRange = filterToDateRange(selectedFilter);
      
      const result = await tauriService.loadActivitiesPage({
        page,
        pageSize,
        startDate: dateRange.startDate,
        endDate: dateRange.endDate
      });
      
      if (result.success && result.data) {
        set({ 
          activities: result.data.items,
          totalItems: result.data.total,
          totalPages: result.data.pages,
          currentPage: result.data.page,
          filteredActivities: result.data.items
        });
      } else {
        set({ error: result.error || 'Failed to load activities' });
      }
    } catch (error) {
      set({ error: String(error) });
    } finally {
      set({ isLoading: false });
    }
  }
}));

// Helper function to convert filter to date range
function filterToDateRange(filter: TimeFilter) {
  const now = new Date();
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  
  switch (filter) {
    case 'today':
      return {
        startDate: today.toISOString(),
        endDate: new Date(today.getTime() + 24 * 60 * 60 * 1000).toISOString()
      };
    case 'week':
      return {
        startDate: new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000).toISOString(),
        endDate: now.toISOString()
      };
    case 'month':
      return {
        startDate: new Date(now.getTime() - 30 * 24 * 60 * 60 * 1000).toISOString(),
        endDate: now.toISOString()
      };
    case 'all':
      return {
        startDate: null,
        endDate: null
      };
  }
}
```

## 7. Resource Usage Monitoring

### 7.1 Implement Performance Monitoring Telemetry

```python
# In main/logger.py - add performance monitoring
import time
import threading
import psutil
import os
from collections import deque
import json

class PerformanceMonitor:
    def __init__(self, history_size=100, monitoring_interval=5.0):
        self.process = psutil.Process(os.getpid())
        self.history_size = history_size
        self.monitoring_interval = monitoring_interval
        
        # Initialize metrics storage with deques for fixed-size history
        self.metrics = {
            'cpu': deque(maxlen=history_size),
            'memory': deque(maxlen=history_size),
            'disk_io': deque(maxlen=history_size),
            'ocr_timings': deque(maxlen=history_size),
            'llm_timings': deque(maxlen=history_size),
            'screenshot_timings': deque(maxlen=history_size)
        }
        
        self.monitoring_thread = None
        self.is_monitoring = False
        
        # Performance event callbacks
        self.high_usage_callbacks = []
    
    def start_monitoring(self):
        if self.is_monitoring:
            return
        
        self.is_monitoring = True
        self.monitoring_thread = threading.Thread(
            target=self._monitoring_loop,
            daemon=True
        )
        self.monitoring_thread.start()
    
    def stop_monitoring(self):
        self.is_monitoring = False
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=1.0)
    
    def _monitoring_loop(self):
        while self.is_monitoring:
            try:
                # Collect system metrics
                cpu_percent = self.process.cpu_percent()
                memory_info = self.process.memory_info()
                memory_percent = self.process.memory_percent()
                
                # Add to metrics history
                timestamp = time.time()
                self.metrics['cpu'].append({
                    'timestamp': timestamp,
                    'percent': cpu_percent
                })
                
                self.metrics['memory'].append({
                    'timestamp': timestamp,
                    'rss': memory_info.rss,
                    'vms': memory_info.vms,
                    'percent': memory_percent
                })
                
                # Check for high resource usage
                self._check_resource_thresholds(cpu_percent, memory_percent)
                
                # Sleep until next collection
                time.sleep(self.monitoring_interval)
                
            except Exception as e:
                print(f"Error in performance monitoring: {e}")
                time.sleep(self.monitoring_interval)
    
    def _check_resource_thresholds(self, cpu_percent, memory_percent):
        # Check CPU threshold (80%)
        if cpu_percent > 80:
            self._trigger_high_usage_callbacks('cpu', cpu_percent)
        
        # Check memory threshold (75%)
        if memory_percent > 75:
            self._trigger_high_usage_callbacks('memory', memory_percent)
    
    def _trigger_high_usage_callbacks(self, resource_type, value):
        for callback in self.high_usage_callbacks:
            try:
                callback(resource_type, value)
            except Exception as e:
                print(f"Error in high usage callback: {e}")
    
    def register_high_usage_callback(self, callback):
        if callback not in self.high_usage_callbacks:
            self.high_usage_callbacks.append(callback)
    
    def record_operation_timing(self, operation_type, duration_ms):
        """Record timing for specific operation types."""
        if operation_type in self.metrics:
            self.metrics[operation_type].append({
                'timestamp': time.time(),
                'duration_ms': duration_ms
            })
    
    def get_metrics(self, metric_type=None, limit=None):
        """Get collected metrics."""
        if metric_type and metric_type in self.metrics:
            data = list(self.metrics[metric_type])
            if limit:
                return data[-limit:]
            return data
        
        if not metric_type:
            result = {}
            for key, values in self.metrics.items():
                if limit:
                    result[key] = list(values)[-limit:]
                else:
                    result[key] = list(values)
            return result
        
        return []
    
    def get_summary(self):
        """Get summary statistics of metrics."""
        summary = {}
        
        for metric_name, values in self.metrics.items():
            if not values:
                continue
            
            if metric_name in ['cpu', 'memory']:
                if metric_name == 'cpu':
                    data = [item['percent'] for item in values]
                else:  # memory
                    data = [item['percent'] for item in values]
                
                summary[metric_name] = {
                    'current': data[-1] if data else 0,
                    'average': sum(data) / len(data) if data else 0,
                    'min': min(data) if data else 0,
                    'max': max(data) if data else 0
                }
            elif metric_name.endswith('_timings'):
                data = [item['duration_ms'] for item in values]
                if data:
                    summary[metric_name] = {
                        'average_ms': sum(data) / len(data),
                        'min_ms': min(data),
                        'max_ms': max(data),
                        'count': len(data)
                    }
        
        return summary
    
    def export_metrics(self, filepath):
        """Export collected metrics to a JSON file."""
        with open(filepath, 'w') as f:
            json.dump({
                'timestamp': time.time(),
                'metrics': {k: list(v) for k, v in self.metrics.items()},
                'summary': self.get_summary()
            }, f, indent=2)
        return filepath
```

### 7.2 Implement Adaptive Throttling

```python
# In processor/main/service.py
class ProcessorService:
    def __init__(self):
        # Existing initialization
        
        # Add performance monitoring
        self.performance_monitor = PerformanceMonitor()
        self.performance_monitor.start_monitoring()
        self.performance_monitor.register_high_usage_callback(self._handle_high_resource_usage)
        
        # Throttling settings
        self.throttling_enabled = True
        self.current_throttle_level = 0  # 0=none, 1=light, 2=moderate, 3=heavy
        
    def _handle_high_resource_usage(self, resource_type, value):
        """Handle high resource usage callback from monitor."""
        if not self.throttling_enabled:
            return
            
        if resource_type == 'memory':
            if value > 90:
                self._set_throttle_level(3)  # Heavy throttling
            elif value > 80:
                self._set_throttle_level(2)  # Moderate throttling
            elif value > 70:
                self._set_throttle_level(1)  # Light throttling
            else:
                self._set_throttle_level(0)  # No throttling
                
        elif resource_type == 'cpu':
            if value > 85:
                self._set_throttle_level(2)  # Moderate throttling
            elif value > 70:
                self._set_throttle_level(1)  # Light throttling
            else:
                self._set_throttle_level(0)  # No throttling
    
    def _set_throttle_level(self, level):
        """Set the current throttle level."""
        if self.current_throttle_level == level:
            return  # No change
            
        old_level = self.current_throttle_level
        self.current_throttle_level = level
        
        logger.info(f"Throttle level changed: {old_level} -> {level}")
        
        # Apply throttling settings
        if level == 0:
            # No throttling
            self.worker_pool.max_workers = 4
        elif level == 1:
            # Light throttling
            self.worker_pool.max_workers = 3
        elif level == 2:
            # Moderate throttling
            self.worker_pool.max_workers = 2
        else:
            # Heavy throttling
            self.worker_pool.max_workers = 1
```

## 8. User Experience Improvements

### 8.1 Implement Background Processing with Progress

```typescript
// In src/stores/processingStore.ts - enhance with cancellation
interface ProcessingStore {
  // Existing fields...
  
  // Cancellation support
  isCancellable: boolean;
  cancelProcessing: () => Promise<void>;
}

const useProcessingStore = create<ProcessingStore>((set, get) => ({
  // Existing implementation...
  
  // Cancellation
  isCancellable: true,
  
  cancelProcessing: async () => {
    try {
      const result = await tauriService.cancelCurrentProcessing();
      if (result.success) {
        set({ 
          isProcessing: false,
          statusMessage: 'Processing cancelled',
          progress: 0
        });
        return true;
      }
      return false;
    } catch (error) {
      console.error('Error cancelling processing:', error);
      return false;
    }
  },
}));
```

```tsx
// In src/components/ProcessingOverlay/index.tsx
import React from 'react';
import useProcessingStore from '../../stores/processingStore';

const ProcessingOverlay: React.FC = () => {
  const {
    isProcessing,
    currentStep,
    totalSteps,
    statusMessage,
    progress,
    steps,
    isCancellable,
    cancelProcessing
  } = useProcessingStore();
  
  if (!isProcessing) return null;
  
  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white dark:bg-gray-800 rounded-lg p-6 w-96 shadow-xl">
        <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
          Processing...
        </h3>
        
        {/* Progress bar */}
        <div className="w-full h-2 bg-gray-200 dark:bg-gray-700 rounded-full mb-4">
          <div 
            className="h-full bg-blue-600 rounded-full transition-all duration-300" 
            style={{ width: `${progress}%` }}
          />
        </div>
        
        {/* Status message */}
        <p className="text-sm text-gray-600 dark:text-gray-300 mb-4">
          {statusMessage}
        </p>
        
        {/* Steps */}
        <div className="space-y-2 mb-4">
          {steps.map((step) => (
            <div key={step.id} className="flex items-center">
              {step.isComplete ? (
                <span className="text-green-500 mr-2">✓</span>
              ) : step.isError ? (
                <span className="text-red-500 mr-2">✗</span>
              ) : step.isCurrent ? (
                <span className="text-blue-500 animate-pulse mr-2">◦</span>
              ) : (
                <span className="text-gray-400 mr-2">◦</span>
              )}
              <span className={`text-sm ${step.isCurrent ? 'font-medium text-blue-600 dark:text-blue-400' : 
                step.isComplete ? 'text-gray-900 dark:text-gray-100' : 
                step.isError ? 'text-red-600 dark:text-red-400' : 
                'text-gray-500 dark:text-gray-400'}`}>
                {step.label}
              </span>
            </div>
          ))}
        </div>
        
        {/* Cancel button if process is cancellable */}
        {isCancellable && (
          <button
            onClick={cancelProcessing}
            className="px-4 py-2 text-sm text-gray-600 dark:text-gray-300 hover:text-gray-800 dark:hover:text-gray-100"
          >
            Cancel
          </button>
        )}
      </div>
    </div>
  );
};

export default ProcessingOverlay;
```

### 8.2 Add Activity Preview During Processing

```tsx
// In src/components/ActivityCard/ActivityPreview.tsx
import React from 'react';
import { ActivityLog } from '../../types/Activity';

interface ActivityPreviewProps {
  activity: Partial<ActivityLog>;
  isPreview?: boolean;
}

const ActivityPreview: React.FC<ActivityPreviewProps> = ({ activity, isPreview = false }) => {
  return (
    <div className={`p-3 border rounded-lg ${isPreview ? 'bg-blue-50 dark:bg-blue-900/20' : 'bg-white dark:bg-gray-800'}`}>
      {isPreview && (
        <div className="text-xs text-blue-600 dark:text-blue-400 font-medium mb-1">
          Preview (Processing...)
        </div>
      )}
      
      <div className="text-sm font-medium text-gray-900 dark:text-white">
        {activity.title || 'Processing Activity...'}
      </div>
      
      {activity.applicationName && (
        <div className="text-xs text-gray-500 dark:text-gray-400 mt-1">
          {activity.category || '...'} • {activity.subcategory || '...'} • {activity.applicationName}
        </div>
      )}
      
      {activity.summary && (
        <div className="text-xs text-gray-600 dark:text-gray-400 mt-1 italic">
          Summary: {activity.summary}
        </div>
      )}
      
      {isPreview && (
        <div className="mt-2">
          <div className="animate-pulse h-2 w-3/4 bg-blue-200 dark:bg-blue-700 rounded mb-1"></div>
          <div className="animate-pulse h-2 w-1/2 bg-blue-200 dark:bg-blue-700 rounded"></div>
        </div>
      )}
    </div>
  );
};

export default ActivityPreview;
```

By implementing these optimizations, the FlowState application will see significant improvements in performance, resource usage, and user experience. This guide provides detailed, code-level instructions that address all identified bottlenecks in a systematic way.
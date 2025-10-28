"""Process isolation and error handling for LLM operations."""

import time
import json
import queue
import signal
import threading
import multiprocessing as mp
from typing import Dict, Any, Optional, Callable
from concurrent.futures import ProcessPoolExecutor, TimeoutError, as_completed
from dataclasses import dataclass, asdict

from main.logger import get_logger

logger = get_logger(__name__)


@dataclass
class LLMRequest:
    """Request structure for isolated LLM processing."""
    request_id: str
    prompt: str
    system_prompt: Optional[str] = None
    max_tokens: int = 1000
    temperature: float = 0.7
    timeout: int = 60
    metadata: Dict[str, Any] = None


@dataclass
class LLMResponse:
    """Response structure from isolated LLM processing."""
    request_id: str
    success: bool
    text: str = ""
    thinking: str = ""
    processing_time: float = 0.0
    error: Optional[str] = None
    metadata: Dict[str, Any] = None


class ProcessIsolatedLLM:
    """Process-isolated LLM execution with error handling and fallbacks."""
    
    def __init__(self, max_workers: int = 1, worker_timeout: int = 70):
        """
        Initialize process-isolated LLM executor.
        
        Args:
            max_workers: Maximum number of worker processes (default 1 for stability)
            worker_timeout: Timeout for worker processes in seconds
        """
        self.max_workers = max_workers
        self.worker_timeout = worker_timeout
        self.executor: Optional[ProcessPoolExecutor] = None
        self.fallback_enabled = True
        self.fallback_responses = {}
        self.executor_lock = threading.Lock()
        
        # Performance tracking
        self.request_count = 0
        self.success_count = 0
        self.error_count = 0
        self.total_processing_time = 0.0
        
        # Error handling
        self.max_retries = 2
        self.retry_delay = 1.0
        self.restart_count = 0
        self.last_restart_time = 0.0
        
        logger.info(f"Process isolated LLM initialized: {max_workers} workers, {worker_timeout}s timeout")
        
        # Initialize fallback responses
        self._initialize_fallbacks()
    
    def _initialize_fallbacks(self):
        """Initialize fallback responses for graceful degradation."""
        self.fallback_responses = {
            'analysis': {
                'text': "Analysis unavailable: LLM processing failed. Text appears to contain structured information. Manual review recommended.",
                'thinking': "",
                'processing_time': 0.1,
                'fallback': True
            },
            'summary': {
                'text': "Summary unavailable: LLM processing failed. Document contains multiple sections with technical content.",
                'thinking': "",
                'processing_time': 0.1,
                'fallback': True
            },
            'insights': {
                'text': "Insights unavailable: LLM processing failed. Content appears task-oriented. Consider manual analysis for actionable items.",
                'thinking': "",
                'processing_time': 0.1,
                'fallback': True
            },
            'title_description': {
                'text': "Title: Processing Failed\nDescription: LLM analysis unavailable. Content requires manual review.\nTags: failed_processing, manual_review",
                'thinking': "",
                'processing_time': 0.1,
                'fallback': True
            }
        }
    
    def start(self):
        """Start the process pool executor."""
        with self.executor_lock:
            if self.executor is None:
                try:
                    self.executor = ProcessPoolExecutor(
                        max_workers=self.max_workers,
                        mp_context=mp.get_context('spawn')  # More stable on macOS
                    )
                    logger.info(f"Process pool started with {self.max_workers} workers")
                except Exception as e:
                    logger.error(f"Failed to start process pool: {e}")
                    self.executor = None
    
    def stop(self):
        """Stop the process pool executor."""
        with self.executor_lock:
            if self.executor:
                try:
                    self.executor.shutdown(wait=True, cancel_futures=False)
                    logger.info("Process pool stopped")
                except Exception as e:
                    logger.error(f"Error stopping process pool: {e}")
                finally:
                    self.executor = None
    
    def process_request(self, request: LLMRequest) -> LLMResponse:
        """
        Process LLM request with isolation and error handling.
        
        Args:
            request: LLM request to process
            
        Returns:
            LLM response with results or fallback
        """
        self.request_count += 1
        start_time = time.time()
        
        # Ensure executor is started
        if self.executor is None:
            self.start()
        
        last_error = None
        
        # Try processing with retries
        for attempt in range(self.max_retries + 1):
            try:
                logger.debug(f"Processing request {request.request_id}, attempt {attempt + 1}")
                
                # Submit to isolated process
                future = self.executor.submit(_isolated_llm_worker, asdict(request))
                
                # Wait for result with timeout
                result_dict = future.result(timeout=request.timeout)
                response = LLMResponse(**result_dict)
                
                # Update performance tracking
                processing_time = time.time() - start_time
                self.total_processing_time += processing_time
                response.processing_time = processing_time
                
                if response.success:
                    self.success_count += 1
                    logger.info(f"Request {request.request_id} processed successfully in {processing_time:.1f}s")
                    return response
                else:
                    self.error_count += 1
                    last_error = response.error
                    logger.warning(f"Request {request.request_id} failed: {response.error}")
                
            except TimeoutError:
                self.error_count += 1
                last_error = f"Request timed out after {request.timeout}s"
                logger.warning(f"Request {request.request_id} timed out (attempt {attempt + 1})")
                
            except Exception as e:
                self.error_count += 1
                last_error = str(e)
                logger.error(f"Request {request.request_id} failed with exception: {e}")
                
                # If executor is broken, restart it with rate limiting
                error_str = str(e)
                if any(err in error_str for err in ["BrokenProcessPool", "BrokenPipe", "ProcessLookupError", "Broken pipe"]):
                    current_time = time.time()
                    # Rate limit restarts to prevent rapid cycling
                    if current_time - self.last_restart_time > 5.0:
                        logger.warning("Process pool appears broken, restarting...")
                        self.stop()
                        time.sleep(2)  # Give more time for cleanup
                        self.start()
                        self.restart_count += 1
                        self.last_restart_time = current_time
                    else:
                        logger.warning("Restart skipped due to rate limiting")
            
            # Wait before retry
            if attempt < self.max_retries:
                time.sleep(self.retry_delay)
        
        # All attempts failed, use fallback
        return self._create_fallback_response(request, last_error, time.time() - start_time)
    
    def _create_fallback_response(self, request: LLMRequest, error: str, processing_time: float) -> LLMResponse:
        """Create a fallback response when LLM processing fails."""
        if not self.fallback_enabled:
            return LLMResponse(
                request_id=request.request_id,
                success=False,
                error=error,
                processing_time=processing_time
            )
        
        # Determine fallback type based on request content
        fallback_type = self._determine_fallback_type(request.prompt)
        fallback_data = self.fallback_responses.get(fallback_type, self.fallback_responses['analysis'])
        
        logger.warning(f"Using fallback response for request {request.request_id}: {fallback_type}")
        
        return LLMResponse(
            request_id=request.request_id,
            success=True,  # Fallback is successful degradation
            text=fallback_data['text'],
            thinking=fallback_data['thinking'],
            processing_time=processing_time,
            metadata={'fallback': True, 'fallback_type': fallback_type, 'original_error': error}
        )
    
    def _determine_fallback_type(self, prompt: str) -> str:
        """Determine appropriate fallback type based on prompt content."""
        prompt_lower = prompt.lower()
        
        if 'summary' in prompt_lower or 'summarize' in prompt_lower:
            return 'summary'
        elif 'insight' in prompt_lower or 'actionable' in prompt_lower:
            return 'insights'
        elif 'title' in prompt_lower or 'description' in prompt_lower:
            return 'title_description'
        else:
            return 'analysis'
    
    def get_status(self) -> Dict[str, Any]:
        """Get status and performance metrics."""
        return {
            'process_pool': {
                'active': self.executor is not None,
                'max_workers': self.max_workers,
                'worker_timeout': self.worker_timeout,
                'restart_count': self.restart_count
            },
            'performance': {
                'total_requests': self.request_count,
                'successful_requests': self.success_count,
                'failed_requests': self.error_count,
                'success_rate': self.success_count / max(1, self.request_count),
                'average_processing_time': self.total_processing_time / max(1, self.success_count)
            },
            'fallback': {
                'enabled': self.fallback_enabled,
                'types_available': list(self.fallback_responses.keys())
            }
        }
    
    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop()


def _isolated_llm_worker(request_dict: Dict[str, Any]) -> Dict[str, Any]:
    """
    Worker function that runs in isolated process.
    
    Args:
        request_dict: Request data as dictionary
        
    Returns:
        Response data as dictionary
    """
    try:
        # Import inside worker to avoid module sharing issues
        import os
        import sys
        import requests
        import time
        
        # Reconstruct request
        request = LLMRequest(**request_dict)
        
        # Setup signal handler for timeout (Unix only)
        if hasattr(signal, 'SIGALRM'):
            def timeout_handler(signum, frame):
                raise TimeoutError(f"Worker process timed out after {request.timeout}s")
            
            signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(request.timeout)
        
        try:
            # Perform actual LLM call
            start_time = time.time()
            
            # Prepare Ollama request
            payload = {
                'model': 'gpt-oss:20b',  # Use configured model from config
                'prompt': request.prompt,
                'stream': False,
                'options': {
                    'temperature': request.temperature,
                    'num_predict': request.max_tokens,
                }
            }
            
            if request.system_prompt:
                payload['system'] = request.system_prompt
            
            # Make request to Ollama with connection pooling disabled
            response = requests.post(
                'http://localhost:11434/api/generate',
                json=payload,
                timeout=max(10, request.timeout - 5),  # Leave 5 seconds buffer, min 10s
                headers={'Connection': 'close'}  # Prevent connection reuse issues
            )
            
            if response.status_code == 200:
                result = response.json()
                generated_text = result.get('response', '')
                
                # Parse thinking process if present
                thinking_text = ""
                actual_response = generated_text
                
                if "Thinking..." in generated_text and "...done thinking." in generated_text:
                    parts = generated_text.split("...done thinking.")
                    if len(parts) >= 2:
                        thinking_text = parts[0].replace("Thinking...", "").strip()
                        actual_response = parts[1].strip()
                
                processing_time = time.time() - start_time
                
                return {
                    'request_id': request.request_id,
                    'success': True,
                    'text': actual_response,
                    'thinking': thinking_text,
                    'processing_time': processing_time,
                    'metadata': {
                        'tokens': result.get('eval_count', 0),
                        'worker_pid': os.getpid()
                    }
                }
            else:
                return {
                    'request_id': request.request_id,
                    'success': False,
                    'error': f"HTTP {response.status_code}: {response.text}",
                    'processing_time': time.time() - start_time
                }
                
        finally:
            # Cancel timeout if signal was set
            if hasattr(signal, 'SIGALRM'):
                signal.alarm(0)
            
    except Exception as e:
        return {
            'request_id': request_dict.get('request_id', 'unknown'),
            'success': False,
            'error': str(e),
            'processing_time': 0.0
        }


class MemoryPressureMonitor:
    """Monitor system memory pressure and trigger graceful degradation."""
    
    def __init__(self, warning_threshold: float = 0.75, critical_threshold: float = 0.85):
        """
        Initialize memory pressure monitor.
        
        Args:
            warning_threshold: Memory usage percentage to trigger warnings
            critical_threshold: Memory usage percentage to trigger degradation
        """
        self.warning_threshold = warning_threshold
        self.critical_threshold = critical_threshold
        self.monitoring = False
        self.monitor_thread: Optional[threading.Thread] = None
        self.callbacks: list[Callable[[float, str], None]] = []
        
        logger.info(f"Memory monitor initialized: warning={warning_threshold:.1%}, critical={critical_threshold:.1%}")
        
        # Memory optimization callback
        self.memory_optimization_enabled = True
    
    def add_callback(self, callback: Callable[[float, str], None]):
        """Add callback for memory pressure events."""
        self.callbacks.append(callback)
    
    def start_monitoring(self, interval: float = 30.0):
        """Start monitoring memory pressure."""
        if self.monitoring:
            return
        
        self.monitoring = True
        self.monitor_thread = threading.Thread(
            target=self._monitor_loop,
            args=(interval,),
            daemon=True
        )
        self.monitor_thread.start()
        logger.info(f"Memory monitoring started (interval: {interval}s)")
    
    def stop_monitoring(self):
        """Stop monitoring memory pressure."""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join()
            self.monitor_thread = None
        logger.info("Memory monitoring stopped")
    
    def _monitor_loop(self, interval: float):
        """Main monitoring loop."""
        while self.monitoring:
            try:
                memory_usage = self._get_memory_usage()
                
                if memory_usage >= self.critical_threshold:
                    self._notify_callbacks(memory_usage, 'critical')
                elif memory_usage >= self.warning_threshold:
                    self._notify_callbacks(memory_usage, 'warning')
                
                time.sleep(interval)
                
            except Exception as e:
                logger.error(f"Memory monitoring error: {e}")
                time.sleep(interval)
    
    def _get_memory_usage(self) -> float:
        """Get current memory usage percentage."""
        try:
            import psutil
            return psutil.virtual_memory().percent / 100.0
        except ImportError:
            # Fallback for systems without psutil
            try:
                import os
                # Simple macOS memory check
                if hasattr(os, 'uname') and 'Darwin' in os.uname().sysname:
                    import subprocess
                    result = subprocess.run(['vm_stat'], capture_output=True, text=True)
                    if result.returncode == 0:
                        # Parse vm_stat output (simplified)
                        lines = result.stdout.split('\n')
                        # This is a very basic estimation
                        return 0.5  # Default to 50% if we can't parse
                return 0.5  # Default fallback
            except Exception:
                return 0.5  # Safe fallback
    
    def _notify_callbacks(self, usage: float, level: str):
        """Notify all callbacks of memory pressure."""
        for callback in self.callbacks:
            try:
                callback(usage, level)
            except Exception as e:
                logger.error(f"Memory pressure callback failed: {e}")


# Global instances
_isolated_llm: Optional[ProcessIsolatedLLM] = None
_memory_monitor: Optional[MemoryPressureMonitor] = None


def get_isolated_llm(max_workers: int = 2, worker_timeout: int = 90) -> ProcessIsolatedLLM:
    """Get global process-isolated LLM instance."""
    global _isolated_llm
    if _isolated_llm is None:
        _isolated_llm = ProcessIsolatedLLM(max_workers, worker_timeout)
    return _isolated_llm


def get_memory_monitor() -> MemoryPressureMonitor:
    """Get global memory pressure monitor."""
    global _memory_monitor
    if _memory_monitor is None:
        _memory_monitor = MemoryPressureMonitor()
    return _memory_monitor 
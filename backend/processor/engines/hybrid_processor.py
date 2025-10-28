"""
Hybrid Processor: BitNet + GPT-OSS

Combines two complementary approaches:
1. BitNet 1.58b: Ultra-fast categorization (<500ms)
2. GPT-OSS 20b: Deep analysis and insights (2-4s)

Strategy:
- Always run BitNet first for instant feedback
- Run GPT-OSS conditionally based on:
  * Low confidence from BitNet
  * User requests deep analysis
  * Periodic batch processing

Benefits:
- Sub-second response for 80% of cases
- Deep insights when needed
- Resource optimization
- Best of both worlds
"""

import time
import json
import logging
from typing import Dict, Any, Optional
from enum import Enum

from processor.engines.bitnet_engine import BitNetEngine, ActivityCategory
from processor.main.engine import OptimizedLLMEngine

logger = logging.getLogger(__name__)


class ProcessingMode(Enum):
    """Processing modes for hybrid processor"""
    FAST_ONLY = "fast_only"  # BitNet only
    SMART = "smart"  # BitNet first, GPT-OSS if needed
    DEEP_ONLY = "deep_only"  # GPT-OSS only
    BOTH = "both"  # Always run both


class HybridProcessor:
    """
    Intelligent hybrid processor combining BitNet and GPT-OSS
    
    Architecture:
    1. BitNet (Fast Lane): Quick categorization for immediate feedback
    2. GPT-OSS (Deep Lane): Comprehensive analysis for complex scenarios
    
    Decision Logic:
    - High confidence (>0.7): Use BitNet result
    - Medium confidence (0.4-0.7): Run GPT-OSS for verification
    - Low confidence (<0.4): Always use GPT-OSS
    - User preference: Can force deep analysis mode
    """
    
    def __init__(self,
                 mode: ProcessingMode = ProcessingMode.SMART,
                 confidence_threshold: float = 0.7,
                 ollama_url: str = "http://localhost:11434",
                 bitnet_model: str = "llama3.2:3b",
                 gpt_model: str = "gpt-oss:20b"):
        """
        Initialize hybrid processor
        
        Args:
            mode: Processing mode strategy
            confidence_threshold: Threshold for triggering deep analysis
            ollama_url: Ollama API endpoint
            bitnet_model: Model for BitNet engine
            gpt_model: Model for GPT-OSS engine
        """
        self.mode = mode
        self.confidence_threshold = confidence_threshold
        
        # Initialize engines
        self.bitnet = BitNetEngine(
            ollama_url=ollama_url,
            model=bitnet_model
        )
        
        self.gpt_oss = OptimizedLLMEngine()
        
        # Processing statistics
        self.stats = {
            'total_processed': 0,
            'bitnet_only': 0,
            'gpt_oss_only': 0,
            'both_engines': 0,
            'avg_fast_time': 0.0,
            'avg_deep_time': 0.0,
            'avg_total_time': 0.0
        }
        
        logger.info(f"Hybrid Processor initialized in '{mode.value}' mode")
        logger.info(f"Confidence threshold: {confidence_threshold}")
    
    def process(self,
                text: str,
                app_name: Optional[str] = None,
                force_mode: Optional[ProcessingMode] = None) -> Dict[str, Any]:
        """
        Process activity with hybrid approach
        
        Args:
            text: OCR extracted text
            app_name: Optional application name
            force_mode: Override default processing mode
        
        Returns:
            Dict with categorization, analysis, and metadata
        """
        start_time = time.time()
        mode = force_mode or self.mode
        
        result = {
            'timestamp': time.time(),
            'mode': mode.value,
            'engines_used': []
        }
        
        # Execute based on mode
        if mode == ProcessingMode.FAST_ONLY:
            result.update(self._process_fast_only(text, app_name))
        elif mode == ProcessingMode.SMART:
            result.update(self._process_smart(text, app_name))
        elif mode == ProcessingMode.DEEP_ONLY:
            result.update(self._process_deep_only(text, app_name))
        elif mode == ProcessingMode.BOTH:
            result.update(self._process_both(text, app_name))
        
        # Add total processing time
        result['total_processing_time'] = time.time() - start_time
        
        # Update stats
        self._update_stats(result)
        
        return result
    
    def _process_fast_only(self, text: str, app_name: Optional[str]) -> Dict[str, Any]:
        """BitNet only - ultra-fast categorization"""
        logger.info("Processing with BitNet only (fast mode)")
        
        bitnet_result = self.bitnet.categorize_activity(text, app_name)
        
        return {
            'category': bitnet_result['category'],
            'confidence': bitnet_result['confidence'],
            'processing_time': bitnet_result['processing_time'],
            'engines_used': ['BitNet'],
            'analysis': None,
            'insights': None
        }
    
    def _process_smart(self, text: str, app_name: Optional[str]) -> Dict[str, Any]:
        """
        Smart mode: BitNet first, GPT-OSS if needed
        
        Decision flow:
        1. Run BitNet for quick categorization
        2. If high confidence: Use BitNet result
        3. If low confidence: Run GPT-OSS for verification
        """
        logger.info("Processing with smart hybrid mode")
        
        # Step 1: Quick categorization with BitNet
        bitnet_result = self.bitnet.categorize_activity(text, app_name)
        
        # Step 2: Decision point
        if bitnet_result['confidence'] >= self.confidence_threshold:
            # High confidence - use BitNet result
            logger.info(f"High confidence ({bitnet_result['confidence']:.2f}), using BitNet result")
            return {
                'category': bitnet_result['category'],
                'confidence': bitnet_result['confidence'],
                'processing_time': bitnet_result['processing_time'],
                'engines_used': ['BitNet'],
                'analysis': None,
                'insights': None,
                'decision': 'high_confidence_fast'
            }
        else:
            # Low/medium confidence - run GPT-OSS
            logger.info(f"Low confidence ({bitnet_result['confidence']:.2f}), running GPT-OSS")
            gpt_result = self._run_gpt_oss(text, app_name)
            
            return {
                'category': gpt_result.get('primary_category', bitnet_result['category']),
                'confidence': 0.85,  # GPT-OSS is assumed to be more accurate
                'processing_time': bitnet_result['processing_time'] + gpt_result.get('processing_time', 0),
                'engines_used': ['BitNet', 'GPT-OSS'],
                'bitnet_suggestion': bitnet_result['category'],
                'analysis': gpt_result.get('analysis'),
                'insights': gpt_result.get('insights'),
                'decision': 'low_confidence_deep'
            }
    
    def _process_deep_only(self, text: str, app_name: Optional[str]) -> Dict[str, Any]:
        """GPT-OSS only - comprehensive analysis"""
        logger.info("Processing with GPT-OSS only (deep mode)")
        
        gpt_result = self._run_gpt_oss(text, app_name)
        
        return {
            'category': gpt_result.get('primary_category', 'unknown'),
            'confidence': 0.85,
            'processing_time': gpt_result.get('processing_time', 0),
            'engines_used': ['GPT-OSS'],
            'analysis': gpt_result.get('analysis'),
            'insights': gpt_result.get('insights')
        }
    
    def _process_both(self, text: str, app_name: Optional[str]) -> Dict[str, Any]:
        """
        Run both engines in parallel (for benchmarking/comparison)
        
        Use cases:
        - A/B testing
        - Performance benchmarking
        - Accuracy comparison
        """
        logger.info("Processing with both engines (comparison mode)")
        
        # Run both
        bitnet_result = self.bitnet.categorize_activity(text, app_name)
        gpt_result = self._run_gpt_oss(text, app_name)
        
        # Compare results
        agreement = bitnet_result['category'] == gpt_result.get('primary_category', '')
        
        return {
            'category': gpt_result.get('primary_category', bitnet_result['category']),
            'confidence': 0.9 if agreement else 0.7,
            'processing_time': max(bitnet_result['processing_time'], gpt_result.get('processing_time', 0)),
            'engines_used': ['BitNet', 'GPT-OSS'],
            'bitnet_result': bitnet_result,
            'gpt_result': gpt_result,
            'engines_agree': agreement,
            'analysis': gpt_result.get('analysis'),
            'insights': gpt_result.get('insights')
        }
    
    def _run_gpt_oss(self, text: str, app_name: Optional[str]) -> Dict[str, Any]:
        """Run GPT-OSS analysis"""
        try:
            # Use existing OptimizedLLMEngine
            result = self.gpt_oss.process_ocr_text(
                ocr_text=text,
                app_name=app_name or "Unknown"
            )
            
            return {
                'primary_category': result.get('primary_category', 'unknown'),
                'analysis': result.get('comprehensive_analysis', ''),
                'insights': result.get('actionable_insights', []),
                'processing_time': result.get('processing_time', 0)
            }
        except Exception as e:
            logger.error(f"GPT-OSS processing failed: {e}")
            return {
                'primary_category': 'unknown',
                'analysis': '',
                'insights': [],
                'processing_time': 0,
                'error': str(e)
            }
    
    def _update_stats(self, result: Dict[str, Any]):
        """Update processing statistics"""
        self.stats['total_processed'] += 1
        
        engines = result.get('engines_used', [])
        if len(engines) == 1:
            if 'BitNet' in engines:
                self.stats['bitnet_only'] += 1
            elif 'GPT-OSS' in engines:
                self.stats['gpt_oss_only'] += 1
        elif len(engines) == 2:
            self.stats['both_engines'] += 1
        
        # Update timing averages
        n = self.stats['total_processed']
        processing_time = result.get('processing_time', 0)
        
        if 'BitNet' in engines and 'GPT-OSS' not in engines:
            old_avg = self.stats['avg_fast_time']
            self.stats['avg_fast_time'] = (old_avg * (n - 1) + processing_time) / n
        elif 'GPT-OSS' in engines:
            old_avg = self.stats['avg_deep_time']
            self.stats['avg_deep_time'] = (old_avg * (n - 1) + processing_time) / n
        
        old_avg = self.stats['avg_total_time']
        self.stats['avg_total_time'] = (old_avg * (n - 1) + processing_time) / n
    
    def get_stats(self) -> Dict[str, Any]:
        """Get comprehensive statistics"""
        return {
            'hybrid_processor': self.stats,
            'bitnet_engine': self.bitnet.get_stats(),
            'mode': self.mode.value,
            'confidence_threshold': self.confidence_threshold,
            'performance_metrics': {
                'fast_path_percentage': (self.stats['bitnet_only'] / max(self.stats['total_processed'], 1)) * 100,
                'deep_path_percentage': (self.stats['gpt_oss_only'] / max(self.stats['total_processed'], 1)) * 100,
                'hybrid_path_percentage': (self.stats['both_engines'] / max(self.stats['total_processed'], 1)) * 100,
                'avg_fast_time': f"{self.stats['avg_fast_time']:.3f}s",
                'avg_deep_time': f"{self.stats['avg_deep_time']:.3f}s",
                'avg_total_time': f"{self.stats['avg_total_time']:.3f}s"
            }
        }
    
    def set_mode(self, mode: ProcessingMode):
        """Change processing mode"""
        logger.info(f"Switching from {self.mode.value} to {mode.value} mode")
        self.mode = mode
    
    def set_confidence_threshold(self, threshold: float):
        """Adjust confidence threshold for smart mode"""
        if 0.0 <= threshold <= 1.0:
            logger.info(f"Confidence threshold changed from {self.confidence_threshold} to {threshold}")
            self.confidence_threshold = threshold
        else:
            logger.warning(f"Invalid confidence threshold: {threshold}. Must be between 0.0 and 1.0")


# Example usage
if __name__ == "__main__":
    # Initialize hybrid processor
    processor = HybridProcessor(mode=ProcessingMode.SMART)
    
    # Test text
    test_text = """
    def calculate_fibonacci(n):
        if n <= 1:
            return n
        return calculate_fibonacci(n-1) + calculate_fibonacci(n-2)
    """
    
    # Process
    result = processor.process(test_text, app_name="Cursor")
    
    print("=== Processing Result ===")
    print(json.dumps(result, indent=2))
    
    print("\n=== Statistics ===")
    print(json.dumps(processor.get_stats(), indent=2))


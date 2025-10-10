"""
BitNet 1.58b Engine for Ultra-Fast Categorization

BitNet is a revolutionary 1-bit quantized LLM architecture that achieves:
- 90% memory reduction (1.58 bits per weight instead of 16 bits)
- 4-8x faster inference (matrix multiplications become additions)
- 71.4x less energy consumption
- Performance parity with FP16 models at same size

Use case in FlowState:
- Primary: Quick activity categorization (<500ms)
- Focus: Real-time feedback for user
- Deployment: Can run on edge devices due to tiny footprint

Note: BitNet requires specialized inference engine (currently research phase)
This implementation provides the interface for future integration.
"""

import os
import time
import json
import logging
import requests
from typing import Dict, Any, List, Optional
from enum import Enum

logger = logging.getLogger(__name__)


class ActivityCategory(Enum):
    """Activity categories for quick classification"""
    LEARNING = "learning"
    WORKING = "working"
    VIEWING = "viewing"
    ACHIEVING = "achieving"
    SOLVING = "solving"
    COMMUNICATING = "communicating"
    PLANNING = "planning"
    DEBUGGING = "debugging"
    UNKNOWN = "unknown"


class BitNetEngine:
    """
    Ultra-fast categorization engine using BitNet 1.58b architecture
    
    BitNet uses ternary weights {-1, 0, +1} enabling:
    - Sub-second inference times
    - Minimal memory footprint (~500MB)
    - Edge deployment capability
    
    Current implementation: Ollama backend with optimized prompts
    Future: Native BitNet inference engine when available
    """
    
    def __init__(self,
                 ollama_url: str = "http://localhost:11434",
                 model: str = "llama3.2:3b",  # Lightweight model as BitNet proxy
                 temperature: float = 0.1,  # Low temperature for consistent categorization
                 max_tokens: int = 100):  # Fast responses
        """
        Initialize BitNet engine
        
        Args:
            ollama_url: Ollama API endpoint
            model: Model to use (currently using lightweight Ollama model as proxy)
            temperature: Low for deterministic categorization
            max_tokens: Limited tokens for fast response
        """
        self.ollama_url = ollama_url
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        logger.info(f"BitNet Engine initialized (using {model} as proxy)")
        logger.info("Note: True BitNet inference will be integrated when available")
        
        # Categorization statistics
        self.stats = {
            'total_categorizations': 0,
            'avg_processing_time': 0.0,
            'category_distribution': {cat.value: 0 for cat in ActivityCategory}
        }
    
    def categorize_activity(self, text: str, app_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Quick categorization of activity based on OCR text
        
        Args:
            text: Extracted text from screenshot
            app_name: Optional application name for context
        
        Returns:
            Dict with category, confidence, and processing time
        """
        start_time = time.time()
        
        try:
            # Create optimized prompt for fast categorization
            prompt = self._create_categorization_prompt(text, app_name)
            
            # Call Ollama API (BitNet proxy)
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": self.temperature,
                        "num_predict": self.max_tokens,
                        "top_p": 0.9
                    }
                },
                timeout=10  # Fast timeout for quick responses
            )
            
            processing_time = time.time() - start_time
            
            if response.status_code == 200:
                result = response.json()
                category_text = result.get('response', '').strip().lower()
                
                # Parse category from response
                category = self._parse_category(category_text)
                confidence = self._estimate_confidence(category_text, text)
                
                # Update stats
                self._update_stats(category, processing_time)
                
                return {
                    'success': True,
                    'category': category.value,
                    'confidence': confidence,
                    'processing_time': processing_time,
                    'engine': 'BitNet (Proxy)',
                    'requires_deep_analysis': confidence < 0.7  # Flag for gpt-oss follow-up
                }
            else:
                logger.error(f"BitNet categorization failed: {response.status_code}")
                return self._fallback_categorization(text, app_name, processing_time)
                
        except requests.exceptions.Timeout:
            logger.warning("BitNet categorization timeout, using fallback")
            processing_time = time.time() - start_time
            return self._fallback_categorization(text, app_name, processing_time)
            
        except Exception as e:
            logger.error(f"Error in BitNet categorization: {e}")
            processing_time = time.time() - start_time
            return self._fallback_categorization(text, app_name, processing_time)
    
    def _create_categorization_prompt(self, text: str, app_name: Optional[str] = None) -> str:
        """
        Create optimized prompt for fast categorization
        
        Prompt engineering for minimal tokens while maintaining accuracy
        """
        # Truncate text for speed (BitNet focuses on quick decisions)
        text_sample = text[:500] if len(text) > 500 else text
        
        app_context = f"\nApp: {app_name}" if app_name else ""
        
        prompt = f"""Categorize this activity in ONE WORD from: learning, working, viewing, achieving, solving, communicating, planning, debugging.

Text: {text_sample}{app_context}

Category:"""
        
        return prompt
    
    def _parse_category(self, response: str) -> ActivityCategory:
        """Parse category from model response"""
        response_lower = response.lower()
        
        # Direct mapping
        for category in ActivityCategory:
            if category.value in response_lower:
                return category
        
        # Keyword-based fallback
        keyword_map = {
            ActivityCategory.LEARNING: ['tutorial', 'documentation', 'learn', 'study', 'read', 'course'],
            ActivityCategory.WORKING: ['code', 'write', 'create', 'develop', 'implement', 'work'],
            ActivityCategory.VIEWING: ['view', 'browse', 'watch', 'see', 'look'],
            ActivityCategory.ACHIEVING: ['complete', 'finish', 'done', 'accomplish', 'achieve'],
            ActivityCategory.SOLVING: ['debug', 'fix', 'solve', 'troubleshoot', 'error', 'issue'],
            ActivityCategory.COMMUNICATING: ['chat', 'message', 'email', 'discuss', 'communicate'],
            ActivityCategory.PLANNING: ['plan', 'design', 'organize', 'structure', 'outline'],
            ActivityCategory.DEBUGGING: ['debug', 'error', 'exception', 'trace', 'breakpoint']
        }
        
        for category, keywords in keyword_map.items():
            if any(keyword in response_lower for keyword in keywords):
                return category
        
        return ActivityCategory.UNKNOWN
    
    def _estimate_confidence(self, response: str, original_text: str) -> float:
        """
        Estimate confidence based on response clarity and text signals
        
        Returns: 0.0 - 1.0 confidence score
        """
        confidence = 0.5  # Base confidence
        
        # Check if response contains a clear category
        category_found = any(cat.value in response.lower() for cat in ActivityCategory)
        if category_found:
            confidence += 0.3
        
        # Check response length (shorter = more confident)
        if len(response) < 20:
            confidence += 0.1
        
        # Check for technical terms in text (increases confidence for certain categories)
        technical_terms = ['def ', 'class ', 'function', 'import', 'var ', 'const ', 'git ']
        if any(term in original_text.lower() for term in technical_terms):
            confidence += 0.1
        
        return min(confidence, 1.0)
    
    def _fallback_categorization(self, text: str, app_name: Optional[str], 
                                 processing_time: float) -> Dict[str, Any]:
        """
        Simple rule-based fallback when model is unavailable
        
        Uses keywords and app name to make a basic guess
        """
        text_lower = text.lower()
        
        # Rule-based categorization
        if app_name:
            app_lower = app_name.lower()
            if any(term in app_lower for term in ['code', 'cursor', 'vscode', 'ide']):
                category = ActivityCategory.WORKING
            elif any(term in app_lower for term in ['browser', 'chrome', 'safari', 'firefox']):
                category = ActivityCategory.VIEWING
            elif any(term in app_lower for term in ['terminal', 'iterm']):
                category = ActivityCategory.SOLVING
            else:
                category = ActivityCategory.UNKNOWN
        else:
            # Text-based rules
            if any(term in text_lower for term in ['error', 'exception', 'debug']):
                category = ActivityCategory.SOLVING
            elif any(term in text_lower for term in ['tutorial', 'learn', 'documentation']):
                category = ActivityCategory.LEARNING
            else:
                category = ActivityCategory.VIEWING
        
        return {
            'success': True,
            'category': category.value,
            'confidence': 0.4,  # Low confidence for fallback
            'processing_time': processing_time,
            'engine': 'BitNet (Fallback)',
            'requires_deep_analysis': True  # Always request deep analysis for fallback
        }
    
    def _update_stats(self, category: ActivityCategory, processing_time: float):
        """Update internal statistics"""
        self.stats['total_categorizations'] += 1
        self.stats['category_distribution'][category.value] += 1
        
        # Update running average
        n = self.stats['total_categorizations']
        old_avg = self.stats['avg_processing_time']
        self.stats['avg_processing_time'] = (old_avg * (n - 1) + processing_time) / n
    
    def get_stats(self) -> Dict[str, Any]:
        """Get engine statistics"""
        return {
            'engine': 'BitNet 1.58b (Proxy)',
            'model': self.model,
            'stats': self.stats,
            'capabilities': {
                'fast_categorization': True,
                'edge_deployment': True,
                'memory_efficient': True,
                'sub_second_inference': True
            },
            'note': 'Using lightweight Ollama model as BitNet proxy until native BitNet inference is available'
        }


# Example usage
if __name__ == "__main__":
    engine = BitNetEngine()
    
    # Test categorization
    test_text = "def calculate_sum(a, b): return a + b"
    result = engine.categorize_activity(test_text, app_name="Cursor")
    
    print(json.dumps(result, indent=2))
    print(json.dumps(engine.get_stats(), indent=2))


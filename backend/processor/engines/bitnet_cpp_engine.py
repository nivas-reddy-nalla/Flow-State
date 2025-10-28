"""
Microsoft BitNet.cpp Engine Integration

True 1.58-bit quantization with official inference framework
- CPU-optimized inference
- 4-8x faster than standard models
- 90% memory reduction
- Production-ready

Falls back to Ollama lightweight model if BitNet not available
"""

import subprocess
import json
import time
import os
import requests
from typing import Dict, Any, Optional
from enum import Enum

class ActivityCategory(str, Enum):
    LEARNING = "learning"
    WORKING = "working"
    VIEWING = "viewing"
    ACHIEVING = "achieving"
    SOLVING = "solving"
    COMMUNICATING = "communicating"
    PLANNING = "planning"
    DEBUGGING = "debugging"

class BitNetCppEngine:
    """
    Official Microsoft BitNet inference engine with Ollama fallback
    
    Uses bitnet.cpp for true 1.58-bit quantization inference when available
    Falls back to fast Ollama model (deepseek-r1:8b) when BitNet unavailable
    Supports both categorization and insight generation
    """
    
    def __init__(self, 
                 model_path: Optional[str] = None,
                 bitnet_dir: str = "/Users/nivasreddy.n/Desktop/FlowState/BitNet",
                 threads: int = 4,
                 ollama_url: str = "http://localhost:11434",
                 fallback_model: str = "gemma3:12b"):  # Using gemma3:12b as it has actual responses
        
        self.model_path = model_path or f"{bitnet_dir}/models/BitNet-b1.58-2B-4T/ggml-model-i2_s.gguf"
        self.bitnet_dir = bitnet_dir
        self.threads = threads
        self.inference_script = f"{bitnet_dir}/run_inference.py"
        self.ollama_url = ollama_url
        self.fallback_model = fallback_model
        
        # Check BitNet availability
        self.bitnet_available = self._check_bitnet_available()
        
        if not self.bitnet_available:
            print(f"⚠️  BitNet.cpp not available (requires cmake build), using Ollama fallback: {fallback_model}")
        else:
            print(f"✅ BitNet.cpp ready: {self.model_path}")
    
    def _check_bitnet_available(self) -> bool:
        """Check if BitNet.cpp is built and ready"""
        bitnet_binary = f"{self.bitnet_dir}/build/bin/llama-cli"
        model_exists = os.path.exists(self.model_path)
        binary_exists = os.path.exists(bitnet_binary)
        
        return model_exists and binary_exists
    
    def categorize_activity(self, text: str, app_name: Optional[str] = None) -> Dict[str, Any]:
        """Fast categorization using BitNet or Ollama fallback"""
        if self.bitnet_available:
            return self._categorize_with_bitnet(text, app_name)
        else:
            return self._categorize_with_ollama(text, app_name)
    
    def generate_insights(self, text: str, app_name: Optional[str] = None) -> Dict[str, Any]:
        """Deep insight generation using BitNet or Ollama fallback"""
        if self.bitnet_available:
            return self._generate_insights_bitnet(text, app_name)
        else:
            return self._generate_insights_ollama(text, app_name)
    
    def _categorize_with_bitnet(self, text: str, app_name: Optional[str]) -> Dict[str, Any]:
        """Fast categorization using BitNet.cpp"""
        prompt = self._create_categorization_prompt(text, app_name)
        
        start_time = time.time()
        result = self._run_bitnet_inference(prompt, max_tokens=50)
        processing_time = time.time() - start_time
        
        category = self._parse_category(result['text'])
        
        return {
            'success': True,
            'category': category,
            'confidence': 0.85,  # BitNet high confidence
            'processing_time': processing_time,
            'engine': 'BitNet.cpp 1.58b',
            'requires_deep_analysis': False
        }
    
    def _categorize_with_ollama(self, text: str, app_name: Optional[str]) -> Dict[str, Any]:
        """Fast categorization using Ollama fallback"""
        prompt = self._create_categorization_prompt(text, app_name)
        
        start_time = time.time()
        
        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.fallback_model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.1,
                        "num_predict": 20
                    }
                },
                timeout=10
            )
            
            processing_time = time.time() - start_time
            
            if response.status_code == 200:
                result = response.json()
                category_text = result.get('response', '').strip()
                category = self._parse_category(category_text)
                
                return {
                    'success': True,
                    'category': category,
                    'confidence': 0.80,
                    'processing_time': processing_time,
                    'engine': f'Ollama {self.fallback_model}',
                    'requires_deep_analysis': False
                }
            else:
                return self._create_error_response(f"Ollama returned status {response.status_code}")
                
        except Exception as e:
            return self._create_error_response(str(e))
    
    def _generate_insights_bitnet(self, text: str, app_name: Optional[str]) -> Dict[str, Any]:
        """Deep insight generation using BitNet.cpp"""
        prompt = self._create_insight_prompt(text, app_name)
        
        start_time = time.time()
        result = self._run_bitnet_inference(prompt, max_tokens=500)
        processing_time = time.time() - start_time
        
        return {
            'success': True,
            'analysis': result['text'],
            'processing_time': processing_time,
            'engine': 'BitNet.cpp 1.58b'
        }
    
    def _generate_insights_ollama(self, text: str, app_name: Optional[str]) -> Dict[str, Any]:
        """Deep insight generation using Ollama fallback"""
        prompt = self._create_insight_prompt(text, app_name)
        
        start_time = time.time()
        
        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.fallback_model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "num_predict": 300
                    }
                },
                timeout=30
            )
            
            processing_time = time.time() - start_time
            
            if response.status_code == 200:
                result = response.json()
                
                return {
                    'success': True,
                    'analysis': result.get('response', '').strip(),
                    'processing_time': processing_time,
                    'engine': f'Ollama {self.fallback_model}'
                }
            else:
                return {
                    'success': False,
                    'error': f"Ollama returned status {response.status_code}",
                    'processing_time': processing_time
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'processing_time': time.time() - start_time
            }
    
    def _run_bitnet_inference(self, prompt: str, max_tokens: int = 128) -> Dict[str, Any]:
        """Execute BitNet inference via subprocess"""
        cmd = [
            'python', self.inference_script,
            '-m', self.model_path,
            '-p', prompt,
            '-n', str(max_tokens),
            '-t', str(self.threads),
            '-temp', '0.1'
        ]
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=self.bitnet_dir,
                timeout=30
            )
            
            return {
                'text': result.stdout.strip(),
                'success': result.returncode == 0
            }
        except subprocess.TimeoutExpired:
            return {
                'text': '',
                'success': False,
                'error': 'BitNet inference timeout'
            }
        except Exception as e:
            return {
                'text': '',
                'success': False,
                'error': str(e)
            }
    
    def _create_categorization_prompt(self, text: str, app_name: Optional[str]) -> str:
        """Same prompt as current system for consistency"""
        text_sample = text[:500]
        app_context = f"\nApp: {app_name}" if app_name else ""
        
        return f"""Categorize this activity in ONE WORD from: learning, working, viewing, achieving, solving, communicating, planning, debugging.

Text: {text_sample}{app_context}

Category:"""
    
    def _create_insight_prompt(self, text: str, app_name: Optional[str]) -> str:
        """Detailed insight generation prompt"""
        return f"""Analyze this activity and provide insights:

Text: {text[:1000]}
App: {app_name or 'Unknown'}

Provide:
1. Main activity category
2. Key insights (3-5 points)
3. Productivity score (1-10)
4. Recommendations

Analysis:"""
    
    def _parse_category(self, text: str) -> str:
        """Parse category from model response"""
        text = text.lower().strip()
        
        # Remove common prefixes/suffixes
        for prefix in ['category:', 'answer:', 'response:']:
            if text.startswith(prefix):
                text = text[len(prefix):].strip()
        
        # Try to match known categories
        for category in ActivityCategory:
            if category.value in text.lower():
                return category.value
        
        # Extract first word as fallback
        first_word = text.split()[0] if text.split() else "working"
        return first_word.lower()
    
    def _create_error_response(self, error_msg: str) -> Dict[str, Any]:
        """Create standardized error response"""
        return {
            'success': False,
            'category': 'working',  # Default fallback
            'confidence': 0.5,
            'processing_time': 0.0,
            'engine': f'BitNet (fallback - {self.fallback_model})',
            'requires_deep_analysis': True,
            'error': error_msg
        }
    
    def check_health(self) -> Dict[str, Any]:
        """Health check for the engine"""
        return {
            'bitnet_available': self.bitnet_available,
            'model_path': self.model_path,
            'fallback_model': self.fallback_model,
            'ollama_url': self.ollama_url
        }


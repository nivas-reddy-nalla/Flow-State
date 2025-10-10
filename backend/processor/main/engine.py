"""Core LLM engine for FlowState using DeepSeek-R1 via Ollama with optimizations."""

import time
import uuid
from typing import Optional, Dict, Any, List

from processor.main.chunking import get_text_chunker, get_text_summarizer, TextChunk
from processor.main.isolation import get_isolated_llm, get_memory_monitor, LLMRequest, LLMResponse
from main.logger import get_logger
from main.config_loader import get_config

logger = get_logger(__name__)


class OptimizedLLMEngine:
    """Optimized DeepSeek-R1 based LLM engine with chunking, process isolation, and fallbacks."""
    
    def __init__(self):
        """Initialize optimized LLM engine with configuration."""
        self.config = get_config()
        
        # Configuration
        self.model = self.config.get('ollama.model', 'deepseek-r1:8b')
        self.timeout = self.config.get('ollama.timeout', 60)
        self.temperature = 0.5  # Reduced for more consistent output
        self.top_p = 0.9
        
        # Optimization settings
        self.max_chunk_size = self.config.get('processor.max_chunk_size', 2000)
        self.enable_chunking = self.config.get('processor.enable_chunking', True)
        self.enable_summarization = self.config.get('processor.enable_summarization', True)
        self.enable_process_isolation = self.config.get('processor.enable_process_isolation', True)
        
        # Performance tracking
        self.total_requests = 0
        self.chunked_requests = 0
        self.summarized_requests = 0
        self.fallback_requests = 0
        
        # Initialize components
        self.text_chunker = get_text_chunker(self.max_chunk_size, 200)
        self.text_summarizer = get_text_summarizer(400)
        
        if self.enable_process_isolation:
            self.isolated_llm = get_isolated_llm(max_workers=1, worker_timeout=self.timeout + 10)
            self.memory_monitor = get_memory_monitor()
            self.memory_monitor.add_callback(self._handle_memory_pressure)
            self.memory_monitor.start_monitoring(30.0)
        
        # Optimized prompt templates
        self._init_prompt_templates()
        
        logger.info(f"Optimized LLM engine initialized - Model: {self.model}")
        logger.info(f"Chunking: {self.enable_chunking}, Summarization: {self.enable_summarization}")
        logger.info(f"Process isolation: {self.enable_process_isolation}")
    
    def _init_prompt_templates(self):
        """Initialize optimized prompt templates based on prompt engineering best practices."""
        # Concise, focused templates that reduce processing time
        self.prompt_templates = {
            'analysis': """Analyze this text:

{text}

Provide:
SUMMARY: Key points (1-2 sentences)
TYPE: Content category
TOPICS: Main themes
SENTIMENT: Overall tone
ACTIONS: Any tasks/todos mentioned

Be concise.""",

            'summary': """Summarize in 2-3 sentences:

{text}""",

            'insights': """Extract actionable insights:

{text}

Provide:
PURPOSE: Main goal
ACTIONS: What to do next
VALUE: Why important

Be brief and actionable.""",

            'title_description': """Generate title and description:

{text}

Format:
TITLE: [5-8 words]
DESCRIPTION: [1-2 sentences]
TAGS: [3-5 keywords]

Be specific and searchable.""",

            'classification': """Classify this content:

{text}

Determine:
CATEGORY: Type of content
PRIORITY: High/Medium/Low
PURPOSE: Main intent"""
        }
        
        # Optimized system prompts
        self.system_prompts = {
            'analysis': "You are a text analyst. Be concise and structured.",
            'summary': "Summarize clearly and briefly.",
            'insights': "Extract actionable insights for productivity.",
            'title_description': "Create searchable titles and descriptions.",
            'classification': "Classify content efficiently."
        }
    
    def generate_text(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """
        Generate text with optimizations and chunking support.
        
        Args:
            prompt: User prompt for text generation
            system_prompt: Optional system prompt for context
            **kwargs: Additional generation parameters
            
        Returns:
            Dictionary containing generated text and metadata
        """
        self.total_requests += 1
        start_time = time.time()
        
        try:
            # Check if text needs chunking
            if self.enable_chunking and len(prompt) > self.max_chunk_size:
                return self._process_with_chunking(prompt, system_prompt, **kwargs)
            
            # Use process isolation if enabled
            if self.enable_process_isolation:
                return self._process_with_isolation(prompt, system_prompt, **kwargs)
            
            # Fallback to direct processing
            return self._process_direct(prompt, system_prompt, **kwargs)
            
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error(f"Text generation failed: {e}")
            
            return {
                'text': '',
                'thinking': '',
                'full_response': '',
                'processing_time': processing_time,
                'model': self.model,
                'error': str(e),
                'success': False,
                'optimization_used': 'none'
            }
    
    def _process_with_chunking(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """Process large text using intelligent chunking."""
        self.chunked_requests += 1
        logger.info(f"Processing large text with chunking: {len(prompt)} chars")
        
        start_time = time.time()
        
        # Extract text from prompt (assuming it's the main content after instructions)
        text_start = prompt.find('\n') + 1 if '\n' in prompt else 0
        instruction_part = prompt[:text_start]
        text_part = prompt[text_start:]
        
        # Chunk the text
        chunks = self.text_chunker.chunk_text(text_part, strategy="intelligent")
        
        # Process high-priority chunks first
        chunks.sort(key=lambda x: x.priority, reverse=True)
        
        results = []
        total_chars = 0
        
        for i, chunk in enumerate(chunks[:3]):  # Process top 3 chunks only
            chunk_prompt = instruction_part + chunk.content
            
            logger.debug(f"Processing chunk {chunk.chunk_id}/{len(chunks)} ({chunk.word_count} words)")
            
            result = self._process_with_isolation(chunk_prompt, system_prompt, **kwargs)
            
            if result.get('success', False):
                results.append({
                    'chunk_id': chunk.chunk_id,
                    'text': result.get('text', ''),
                    'priority': chunk.priority
                })
                total_chars += len(result.get('text', ''))
            
            # Stop if we have enough content
            if total_chars > 1000:
                break
        
        # Combine results
        if results:
            combined_text = self._combine_chunk_results(results)
            processing_time = time.time() - start_time
            
            return {
                'text': combined_text,
                'thinking': f"Processed {len(results)} chunks from {len(chunks)} total",
                'full_response': combined_text,
                'processing_time': processing_time,
                'model': self.model,
                'success': True,
                'optimization_used': 'chunking',
                'chunks_processed': len(results),
                'total_chunks': len(chunks)
            }
        else:
            # Fallback: use summarization
            return self._process_with_summarization(prompt, system_prompt, **kwargs)
    
    def _process_with_summarization(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """Process text using summarization for efficiency."""
        self.summarized_requests += 1
        logger.info("Processing with summarization fallback")
        
        start_time = time.time()
        
        # Extract key information without LLM
        text_part = prompt.split('\n', 1)[1] if '\n' in prompt else prompt
        key_info = self.text_summarizer.extract_key_information(text_part)
        
        # Create a focused prompt with key information
        focused_prompt = f"""Analyze this content summary:

Length: {key_info['length']} chars, {key_info['word_count']} words
Structure: {', '.join(key_info['structure_indicators'])}
Key elements: {key_info['summary']}

Questions found: {'; '.join(key_info['questions'][:2])}
Actions: {'; '.join(key_info['action_items'][:3])}

Provide brief analysis focusing on main purpose and key insights."""
        
        result = self._process_with_isolation(focused_prompt, system_prompt, **kwargs)
        
        if result.get('success', False):
            result['optimization_used'] = 'summarization'
            result['original_length'] = len(prompt)
            result['summarized_length'] = len(focused_prompt)
            result['key_info'] = key_info
        
        return result
    
    def _process_with_isolation(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """Process using isolated process for reliability."""
        request_id = str(uuid.uuid4())[:8]
        
        request = LLMRequest(
            request_id=request_id,
            prompt=prompt,
            system_prompt=system_prompt,
            max_tokens=kwargs.get('max_tokens', 800),  # Reduced for efficiency
            temperature=kwargs.get('temperature', self.temperature),
            timeout=kwargs.get('timeout', self.timeout),
            metadata=kwargs.get('metadata', {})
        )
        
        response = self.isolated_llm.process_request(request)
        
        # Convert to standard format
        result = {
            'text': response.text,
            'thinking': response.thinking,
            'full_response': response.text,
            'processing_time': response.processing_time,
            'model': self.model,
            'success': response.success,
            'optimization_used': 'process_isolation'
        }
        
        if response.metadata and response.metadata.get('fallback'):
            result['optimization_used'] = 'fallback'
            result['fallback_type'] = response.metadata.get('fallback_type')
            self.fallback_requests += 1
        
        if response.error:
            result['error'] = response.error
        
        return result
    
    def _process_direct(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """Direct processing without isolation (fallback)."""
        import requests
        
        start_time = time.time()
        
        try:
            payload = {
                'model': self.model,
                'prompt': prompt,
                'stream': False,
                'options': {
                    'temperature': kwargs.get('temperature', self.temperature),
                    'top_p': self.top_p,
                    'num_predict': kwargs.get('max_tokens', 800),
                }
            }
            
            if system_prompt:
                payload['system'] = system_prompt
            
            response = requests.post(
                'http://localhost:11434/api/generate',
                json=payload,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                generated_text = result.get('response', '')
                
                # Parse thinking process
                thinking_text = ""
                actual_response = generated_text
                
                if "Thinking..." in generated_text and "...done thinking." in generated_text:
                    parts = generated_text.split("...done thinking.")
                    if len(parts) >= 2:
                        thinking_text = parts[0].replace("Thinking...", "").strip()
                        actual_response = parts[1].strip()
                
                processing_time = time.time() - start_time
                
                return {
                    'text': actual_response,
                    'thinking': thinking_text,
                    'full_response': generated_text,
                    'processing_time': processing_time,
                    'model': self.model,
                    'success': True,
                    'optimization_used': 'direct'
                }
            else:
                raise Exception(f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            processing_time = time.time() - start_time
            return {
                'text': '',
                'thinking': '',
                'full_response': '',
                'processing_time': processing_time,
                'model': self.model,
                'error': str(e),
                'success': False,
                'optimization_used': 'direct_failed'
            }
    
    def _combine_chunk_results(self, results: List[Dict[str, Any]]) -> str:
        """Combine results from multiple chunks intelligently."""
        if not results:
            return ""
        
        if len(results) == 1:
            return results[0]['text']
        
        # Sort by priority and combine
        results.sort(key=lambda x: x['priority'], reverse=True)
        
        combined_parts = []
        for i, result in enumerate(results):
            text = result['text'].strip()
            if text:
                if i == 0:
                    combined_parts.append(f"Primary Analysis:\n{text}")
                else:
                    combined_parts.append(f"Additional Context {i}:\n{text}")
        
        return "\n\n".join(combined_parts)
    
    def analyze_text(self, text: str, analysis_type: str = "comprehensive") -> Dict[str, Any]:
        """Analyze text using optimized prompts and processing."""
        template_key = 'analysis' if analysis_type == 'comprehensive' else analysis_type
        
        if template_key not in self.prompt_templates:
            template_key = 'analysis'
        
        prompt = self.prompt_templates[template_key].format(text=text)
        system_prompt = self.system_prompts.get(template_key, self.system_prompts['analysis'])
        
        return self.generate_text(prompt, system_prompt, max_tokens=600)
    
    def extract_insights(self, text: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Extract actionable insights using optimized processing."""
        context_info = ""
        if context:
            app_name = context.get('application_name', '')
            if app_name:
                context_info = f"\nSource: {app_name}"
        
        prompt = self.prompt_templates['insights'].format(text=text + context_info)
        system_prompt = self.system_prompts['insights']
        
        return self.generate_text(prompt, system_prompt, max_tokens=400)
    
    def generate_title_and_description(self, text: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Generate title and description using optimized processing."""
        context_info = ""
        if context:
            app_name = context.get('application_name', '')
            if app_name:
                context_info = f"\nApp: {app_name}"
        
        prompt = self.prompt_templates['title_description'].format(text=text + context_info)
        system_prompt = self.system_prompts['title_description']
        
        return self.generate_text(prompt, system_prompt, max_tokens=200)
    
    def _handle_memory_pressure(self, usage: float, level: str):
        """Handle memory pressure events."""
        if level == 'critical':
            logger.warning(f"Critical memory pressure detected: {usage:.1%}")
            # Reduce processing capability
            if hasattr(self, 'isolated_llm'):
                self.isolated_llm.max_workers = 1
        elif level == 'warning':
            logger.info(f"Memory pressure warning: {usage:.1%}")
    
    def get_engine_info(self) -> Dict[str, Any]:
        """Get engine information and optimization statistics."""
        base_info = {
            'engine': 'optimized-deepseek-r1',
            'model': self.model,
            'timeout': self.timeout,
            'optimizations': {
                'chunking_enabled': self.enable_chunking,
                'summarization_enabled': self.enable_summarization,
                'process_isolation_enabled': self.enable_process_isolation,
                'max_chunk_size': self.max_chunk_size
            },
            'performance': {
                'total_requests': self.total_requests,
                'chunked_requests': self.chunked_requests,
                'summarized_requests': self.summarized_requests,
                'fallback_requests': self.fallback_requests,
                'chunking_rate': self.chunked_requests / max(1, self.total_requests),
                'summarization_rate': self.summarized_requests / max(1, self.total_requests),
                'fallback_rate': self.fallback_requests / max(1, self.total_requests)
            }
        }
        
        # Add isolation stats if available
        if self.enable_process_isolation and hasattr(self, 'isolated_llm'):
            isolation_status = self.isolated_llm.get_status()
            base_info['isolation'] = isolation_status
        
        return base_info


# Global engine instance
_optimized_llm_engine: Optional[OptimizedLLMEngine] = None


def get_llm_engine() -> OptimizedLLMEngine:
    """Get global optimized LLM engine instance."""
    global _optimized_llm_engine
    if _optimized_llm_engine is None:
        _optimized_llm_engine = OptimizedLLMEngine()
    return _optimized_llm_engine 
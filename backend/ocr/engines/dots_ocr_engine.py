"""
DotsOCR Engine Integration for FlowState

dots.ocr is a state-of-the-art vision-language model for document parsing that combines:
- Layout detection
- Text recognition (multilingual)
- Table extraction (HTML output)
- Formula recognition (LaTeX output)
- Reading order preservation

Architecture: Single unified VLM (1.7B parameters) instead of separate detection+recognition models
Performance: SOTA on OmniDocBench for text, tables, and reading order
"""

import os
import sys
import json
import time
import base64
import logging
import requests
from typing import Dict, Any, Optional, List
from pathlib import Path
from PIL import Image
import io

logger = logging.getLogger(__name__)


class DotsOCREngine:
    """
    Integration with dots.ocr vision-language model for document parsing.
    
    Supports two deployment modes:
    1. vLLM Server (recommended for production): HTTP API client
    2. Direct Transformers (for development): Local model inference
    
    Features:
    - Unified layout detection + OCR in a single model
    - Table extraction (HTML format)
    - Formula recognition (LaTeX format)
    - Multilingual support (100+ languages)
    - Reading order preservation
    """
    
    def __init__(self, 
                 mode: str = "vllm",
                 vllm_url: str = "http://localhost:8000/v1/chat/completions",
                 model_path: Optional[str] = None,
                 served_model_name: str = "model"):
        """
        Initialize DotsOCR engine
        
        Args:
            mode: Deployment mode - "vllm" (HTTP API) or "transformers" (direct)
            vllm_url: URL for vLLM server API endpoint
            model_path: Path to downloaded model weights (for transformers mode)
            served_model_name: Model name used by vLLM server
        """
        self.mode = mode
        self.vllm_url = vllm_url
        self.model_path = model_path or os.path.expanduser("~/Desktop/FlowState/dots.ocr/weights/DotsOCR")
        self.served_model_name = served_model_name
        
        # Lazy load model/processor for transformers mode
        self.model = None
        self.processor = None
        
        logger.info(f"DotsOCR Engine initialized in '{mode}' mode")
        
        if mode == "vllm":
            logger.info(f"vLLM endpoint: {vllm_url}")
            # Check vLLM server health
            self._check_vllm_health()
        elif mode == "transformers":
            logger.info(f"Model path: {model_path}")
            # Delay model loading until first use to save memory
        else:
            raise ValueError(f"Invalid mode: {mode}. Must be 'vllm' or 'transformers'")
    
    def _check_vllm_health(self) -> Dict[str, Any]:
        """Check if vLLM server is running and accessible"""
        try:
            # Try to ping the server
            health_url = self.vllm_url.replace("/v1/chat/completions", "/health")
            response = requests.get(health_url, timeout=5)
            
            if response.status_code == 200:
                logger.info("✅ vLLM server is healthy")
                return {"status": "healthy", "message": "Server is running"}
            else:
                logger.warning(f"⚠️ vLLM server returned status {response.status_code}")
                return {"status": "unhealthy", "message": f"Status code: {response.status_code}"}
                
        except requests.exceptions.RequestException as e:
            logger.warning(f"⚠️ vLLM server not accessible: {e}")
            logger.info("To start vLLM server:")
            logger.info("  cd dots.ocr && vllm serve ./weights/DotsOCR --gpu-memory-utilization 0.95")
            return {"status": "error", "message": str(e)}
    
    def _load_transformers_model(self):
        """Lazy load transformers model and processor"""
        if self.model is not None:
            return  # Already loaded
        
        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoProcessor
            
            logger.info("Loading DotsOCR model with transformers...")
            start_time = time.time()
            
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_path,
                attn_implementation="flash_attention_2",
                torch_dtype=torch.bfloat16,
                device_map="auto",
                trust_remote_code=True
            )
            
            self.processor = AutoProcessor.from_pretrained(
                self.model_path,
                trust_remote_code=True
            )
            
            load_time = time.time() - start_time
            logger.info(f"✅ Model loaded in {load_time:.2f}s")
            
        except Exception as e:
            logger.error(f"Failed to load transformers model: {e}")
            raise
    
    def _create_prompt(self, 
                       task: str = "layout_all",
                       language: str = "en",
                       bbox: Optional[List[int]] = None) -> str:
        """
        Create prompt for dots.ocr based on task type
        
        Args:
            task: Task type - "layout_all" (full parsing), "layout_only" (detection only),
                  "ocr" (text only), "grounding_ocr" (OCR within bbox)
            language: Language code (en, zh, etc.)
            bbox: Bounding box [x1, y1, x2, y2] for grounding tasks
        
        Returns:
            Formatted prompt string
        """
        prompts = {
            "layout_all_en": """Please output the layout information from the PDF image, including each layout element's bbox, its category, and the corresponding text content within the bbox.

1. Bbox format: [x1, y1, x2, y2]

2. Layout Categories: The possible categories are ['Caption', 'Footnote', 'Formula', 'List-item', 'Page-footer', 'Page-header', 'Picture', 'Section-header', 'Table', 'Text', 'Title'].

3. Text Extraction & Formatting Rules:
    - Picture: For the 'Picture' category, the text field should be omitted.
    - Formula: Format its text as LaTeX.
    - Table: Format its text as HTML.
    - All Others (Text, Title, etc.): Format their text as Markdown.

4. Constraints:
    - The output text must be the original text from the image, with no translation.
    - All layout elements must be sorted according to human reading order.

5. Final Output: The entire output must be a single JSON object.""",
            
            "layout_only_en": """Please detect all layout elements in the image and output their bounding boxes and categories.

1. Bbox format: [x1, y1, x2, y2]
2. Categories: ['Caption', 'Footnote', 'Formula', 'List-item', 'Page-footer', 'Page-header', 'Picture', 'Section-header', 'Table', 'Text', 'Title']
3. Sort by reading order
4. Output as JSON""",
            
            "ocr_en": """Extract all text from the image, excluding Page-header and Page-footer.

1. Preserve original text formatting
2. Sort by reading order
3. Output as plain text""",
            
            "grounding_ocr_en": f"""Extract text within the bounding box {bbox if bbox else '[x1, y1, x2, y2]'}.

1. Only extract text inside the specified region
2. Preserve formatting
3. Output as plain text"""
        }
        
        task_key = f"{task}_{language}"
        return prompts.get(task_key, prompts["layout_all_en"])
    
    def process_image_vllm(self, 
                          image_path: str,
                          task: str = "layout_all",
                          language: str = "en",
                          max_tokens: int = 24000) -> Dict[str, Any]:
        """
        Process image using vLLM server
        
        Args:
            image_path: Path to input image
            task: Task type
            language: Language code
            max_tokens: Maximum tokens in response
        
        Returns:
            Dict with success status, results, and metadata
        """
        try:
            # Read and encode image
            with open(image_path, 'rb') as f:
                image_data = base64.b64encode(f.read()).decode('utf-8')
            
            # Create prompt
            prompt = self._create_prompt(task=task, language=language)
            
            # Prepare request payload
            payload = {
                "model": self.served_model_name,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{image_data}"
                                }
                            },
                            {
                                "type": "text",
                                "text": prompt
                            }
                        ]
                    }
                ],
                "max_tokens": max_tokens,
                "temperature": 0.0  # Deterministic output for OCR
            }
            
            # Send request to vLLM server
            start_time = time.time()
            response = requests.post(
                self.vllm_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=120
            )
            processing_time = time.time() - start_time
            
            if response.status_code == 200:
                result = response.json()
                output_text = result['choices'][0]['message']['content']
                
                # Parse JSON output if task involves layout
                parsed_output = None
                if task in ["layout_all", "layout_only"]:
                    try:
                        parsed_output = json.loads(output_text)
                    except json.JSONDecodeError:
                        logger.warning("Failed to parse JSON output, returning raw text")
                
                return {
                    'success': True,
                    'text': output_text,
                    'parsed_layout': parsed_output,
                    'processing_time': processing_time,
                    'engine': 'dots.ocr (vLLM)',
                    'task': task,
                    'language': language
                }
            else:
                return {
                    'success': False,
                    'error': f"vLLM server error: {response.status_code}",
                    'processing_time': processing_time
                }
                
        except Exception as e:
            logger.error(f"Error processing image with vLLM: {e}")
            return {
                'success': False,
                'error': str(e),
                'processing_time': 0
            }
    
    def process_image_transformers(self,
                                   image_path: str,
                                   task: str = "layout_all",
                                   language: str = "en",
                                   max_new_tokens: int = 24000) -> Dict[str, Any]:
        """
        Process image using direct transformers inference
        
        Args:
            image_path: Path to input image
            task: Task type
            language: Language code
            max_new_tokens: Maximum tokens to generate
        
        Returns:
            Dict with success status, results, and metadata
        """
        try:
            # Lazy load model
            self._load_transformers_model()
            
            from qwen_vl_utils import process_vision_info
            
            # Create prompt
            prompt = self._create_prompt(task=task, language=language)
            
            # Prepare messages
            messages = [
                {
                    "role": "user",
                    "content": [
                        {"type": "image", "image": image_path},
                        {"type": "text", "text": prompt}
                    ]
                }
            ]
            
            # Process with model
            start_time = time.time()
            
            text = self.processor.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True
            )
            
            image_inputs, video_inputs = process_vision_info(messages)
            inputs = self.processor(
                text=[text],
                images=image_inputs,
                videos=video_inputs,
                padding=True,
                return_tensors="pt",
            )
            
            inputs = inputs.to("cuda")
            
            # Generate output
            generated_ids = self.model.generate(**inputs, max_new_tokens=max_new_tokens)
            generated_ids_trimmed = [
                out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
            ]
            output_text = self.processor.batch_decode(
                generated_ids_trimmed,
                skip_special_tokens=True,
                clean_up_tokenization_spaces=False
            )[0]
            
            processing_time = time.time() - start_time
            
            # Parse JSON output if task involves layout
            parsed_output = None
            if task in ["layout_all", "layout_only"]:
                try:
                    parsed_output = json.loads(output_text)
                except json.JSONDecodeError:
                    logger.warning("Failed to parse JSON output, returning raw text")
            
            return {
                'success': True,
                'text': output_text,
                'parsed_layout': parsed_output,
                'processing_time': processing_time,
                'engine': 'dots.ocr (Transformers)',
                'task': task,
                'language': language
            }
            
        except Exception as e:
            logger.error(f"Error processing image with transformers: {e}")
            return {
                'success': False,
                'error': str(e),
                'processing_time': 0
            }
    
    def process_image_file(self,
                          image_path: str,
                          task: str = "layout_all",
                          language: str = "en") -> Dict[str, Any]:
        """
        Process image file - automatically uses configured mode
        
        Args:
            image_path: Path to input image
            task: Task type - "layout_all", "layout_only", "ocr", "grounding_ocr"
            language: Language code
        
        Returns:
            Dict with success status, results, and metadata
        """
        if self.mode == "vllm":
            return self.process_image_vllm(image_path, task, language)
        elif self.mode == "transformers":
            return self.process_image_transformers(image_path, task, language)
        else:
            raise ValueError(f"Invalid mode: {self.mode}")
    
    def extract_text_from_image(self, image: Image.Image) -> Dict[str, Any]:
        """
        Extract text from PIL Image (FlowState compatibility method)
        
        Args:
            image: PIL Image object
        
        Returns:
            Dict with text and metadata (compatible with EasyOCR interface)
        """
        try:
            # Save image temporarily
            temp_path = "/tmp/dots_ocr_temp.png"
            image.save(temp_path)
            
            # Process with dots.ocr
            result = self.process_image_file(temp_path, task="ocr", language="en")
            
            if result['success']:
                return {
                    'text': result['text'],
                    'confidence': 1.0,  # dots.ocr doesn't provide confidence, assume high
                    'processing_time': result['processing_time'],
                    'engine': result['engine']
                }
            else:
                return {
                    'text': '',
                    'error': result.get('error', 'Unknown error'),
                    'processing_time': result.get('processing_time', 0)
                }
                
        except Exception as e:
            logger.error(f"Error in extract_text_from_image: {e}")
            return {
                'text': '',
                'error': str(e),
                'processing_time': 0
            }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get engine statistics and configuration"""
        return {
            'engine': 'dots.ocr',
            'mode': self.mode,
            'model_path': self.model_path if self.mode == "transformers" else None,
            'vllm_url': self.vllm_url if self.mode == "vllm" else None,
            'server_health': self._check_vllm_health() if self.mode == "vllm" else None,
            'capabilities': {
                'layout_detection': True,
                'text_recognition': True,
                'table_extraction': True,
                'formula_recognition': True,
                'multilingual': True,
                'reading_order': True
            }
        }


# Example usage
if __name__ == "__main__":
    # Test with vLLM mode
    engine = DotsOCREngine(mode="vllm")
    stats = engine.get_stats()
    print(json.dumps(stats, indent=2))


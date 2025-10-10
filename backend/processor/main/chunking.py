"""Text chunking and summarization utilities for LLM optimization."""

import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

from main.logger import get_logger

logger = get_logger(__name__)


@dataclass
class TextChunk:
    """Represents a chunk of text with metadata."""
    content: str
    chunk_id: int
    start_pos: int
    end_pos: int
    word_count: int
    priority: float = 1.0  # Higher priority chunks processed first


class TextChunker:
    """Intelligent text chunking for LLM processing optimization."""
    
    def __init__(self, max_chunk_size: int = 2000, overlap_size: int = 200):
        """
        Initialize text chunker.
        
        Args:
            max_chunk_size: Maximum characters per chunk
            overlap_size: Number of characters to overlap between chunks
        """
        self.max_chunk_size = max_chunk_size
        self.overlap_size = overlap_size
        
        # Sentence boundary patterns for intelligent splitting
        self.sentence_patterns = [
            r'[.!?]+\s+',  # Standard sentence endings
            r'\n\n+',      # Paragraph breaks
            r'[.!?]+$',    # End of text
        ]
        
        logger.info(f"Text chunker initialized: max_size={max_chunk_size}, overlap={overlap_size}")
    
    def chunk_text(self, text: str, strategy: str = "intelligent") -> List[TextChunk]:
        """
        Split text into optimal chunks for LLM processing.
        
        Args:
            text: Input text to chunk
            strategy: Chunking strategy ('intelligent', 'fixed', 'sentence')
            
        Returns:
            List of text chunks with metadata
        """
        if len(text) <= self.max_chunk_size:
            return [TextChunk(
                content=text,
                chunk_id=0,
                start_pos=0,
                end_pos=len(text),
                word_count=len(text.split())
            )]
        
        if strategy == "intelligent":
            return self._intelligent_chunk(text)
        elif strategy == "sentence":
            return self._sentence_chunk(text)
        else:
            return self._fixed_chunk(text)
    
    def _intelligent_chunk(self, text: str) -> List[TextChunk]:
        """Intelligent chunking that preserves context and meaning."""
        chunks = []
        chunk_id = 0
        start_pos = 0
        
        while start_pos < len(text):
            # Calculate end position with overlap consideration
            if start_pos == 0:
                end_pos = min(start_pos + self.max_chunk_size, len(text))
            else:
                end_pos = min(start_pos + self.max_chunk_size - self.overlap_size, len(text))
            
            # Try to find a good breaking point
            if end_pos < len(text):
                # Look for sentence boundaries near the end
                search_start = max(end_pos - 200, start_pos)
                search_text = text[search_start:end_pos + 100]
                
                best_break = None
                for pattern in self.sentence_patterns:
                    matches = list(re.finditer(pattern, search_text))
                    if matches:
                        # Find the match closest to our target end position
                        target_offset = end_pos - search_start
                        best_match = min(matches, key=lambda m: abs(m.end() - target_offset))
                        potential_break = search_start + best_match.end()
                        
                        if start_pos + 500 <= potential_break <= end_pos + 100:
                            best_break = potential_break
                            break
                
                if best_break:
                    end_pos = best_break
            
            # Extract chunk content
            if start_pos == 0:
                chunk_content = text[start_pos:end_pos]
                next_start = end_pos - self.overlap_size if end_pos < len(text) else end_pos
            else:
                # Include overlap from previous chunk
                overlap_start = max(0, start_pos - self.overlap_size)
                chunk_content = text[overlap_start:end_pos]
                next_start = end_pos - self.overlap_size if end_pos < len(text) else end_pos
            
            # Calculate priority based on content
            priority = self._calculate_priority(chunk_content)
            
            chunks.append(TextChunk(
                content=chunk_content,
                chunk_id=chunk_id,
                start_pos=start_pos,
                end_pos=end_pos,
                word_count=len(chunk_content.split()),
                priority=priority
            ))
            
            start_pos = next_start
            chunk_id += 1
            
            if start_pos >= len(text):
                break
        
        logger.info(f"Intelligent chunking created {len(chunks)} chunks from {len(text)} chars")
        return chunks
    
    def _sentence_chunk(self, text: str) -> List[TextChunk]:
        """Chunk text by complete sentences."""
        sentences = re.split(r'([.!?]+\s*)', text)
        chunks = []
        chunk_id = 0
        current_chunk = ""
        start_pos = 0
        
        for i in range(0, len(sentences), 2):
            sentence = sentences[i] + (sentences[i + 1] if i + 1 < len(sentences) else "")
            
            if len(current_chunk + sentence) > self.max_chunk_size and current_chunk:
                # Save current chunk
                chunks.append(TextChunk(
                    content=current_chunk.strip(),
                    chunk_id=chunk_id,
                    start_pos=start_pos,
                    end_pos=start_pos + len(current_chunk),
                    word_count=len(current_chunk.split())
                ))
                
                start_pos += len(current_chunk)
                chunk_id += 1
                current_chunk = sentence
            else:
                current_chunk += sentence
        
        # Add final chunk
        if current_chunk.strip():
            chunks.append(TextChunk(
                content=current_chunk.strip(),
                chunk_id=chunk_id,
                start_pos=start_pos,
                end_pos=start_pos + len(current_chunk),
                word_count=len(current_chunk.split())
            ))
        
        logger.info(f"Sentence chunking created {len(chunks)} chunks")
        return chunks
    
    def _fixed_chunk(self, text: str) -> List[TextChunk]:
        """Simple fixed-size chunking with overlap."""
        chunks = []
        chunk_id = 0
        
        for start in range(0, len(text), self.max_chunk_size - self.overlap_size):
            end = min(start + self.max_chunk_size, len(text))
            chunk_content = text[start:end]
            
            chunks.append(TextChunk(
                content=chunk_content,
                chunk_id=chunk_id,
                start_pos=start,
                end_pos=end,
                word_count=len(chunk_content.split())
            ))
            
            chunk_id += 1
        
        logger.info(f"Fixed chunking created {len(chunks)} chunks")
        return chunks
    
    def _calculate_priority(self, text: str) -> float:
        """Calculate chunk priority based on content importance."""
        priority = 1.0
        
        # Higher priority for chunks with structured content
        if any(marker in text for marker in ['1.', '2.', '3.', '-', '*', '•']):
            priority += 0.3
        
        # Higher priority for chunks with questions or commands
        if any(word in text.lower() for word in ['?', 'how', 'what', 'why', 'when', 'todo', 'action']):
            priority += 0.2
        
        # Higher priority for chunks with code or technical content
        if any(marker in text for marker in ['()', '{}', '[]', 'def ', 'function', 'import', 'class']):
            priority += 0.4
        
        # Lower priority for very short chunks
        if len(text.split()) < 10:
            priority -= 0.2
        
        return max(0.1, priority)  # Minimum priority


class TextSummarizer:
    """Fast text summarization for pre-processing large inputs."""
    
    def __init__(self, max_summary_length: int = 500):
        """
        Initialize text summarizer.
        
        Args:
            max_summary_length: Maximum length of summary in characters
        """
        self.max_summary_length = max_summary_length
        
    def extract_key_information(self, text: str) -> Dict[str, Any]:
        """
        Extract key information from text without LLM processing.
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary with extracted key information
        """
        # Basic extraction using pattern matching and heuristics
        key_info = {
            'length': len(text),
            'word_count': len(text.split()),
            'sentences': len(re.findall(r'[.!?]+', text)),
            'paragraphs': len(re.findall(r'\n\s*\n', text)) + 1,
            'structure_indicators': [],
            'key_phrases': [],
            'questions': [],
            'action_items': [],
            'technical_terms': []
        }
        
        # Detect structure indicators
        structure_patterns = {
            'numbered_list': r'\d+\.',
            'bullet_points': r'[•\-*]\s',
            'headers': r'^#{1,6}\s',
            'code_blocks': r'```|`[^`]+`',
            'urls': r'https?://[^\s]+',
            'emails': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        }
        
        for indicator, pattern in structure_patterns.items():
            if re.search(pattern, text, re.MULTILINE):
                key_info['structure_indicators'].append(indicator)
        
        # Extract questions
        questions = re.findall(r'[^.!?]*\?[^.!?]*', text)
        key_info['questions'] = [q.strip() for q in questions[:3]]  # Top 3 questions
        
        # Extract potential action items
        action_patterns = [
            r'(todo|TODO|action|Action|task|Task)[:]\s*([^.\n]+)',
            r'(need to|should|must|have to)\s+([^.\n]+)',
            r'(schedule|meeting|call|email)\s+([^.\n]+)'
        ]
        
        for pattern in action_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    action_text = ' '.join(match).strip()
                else:
                    action_text = match.strip()
                
                if len(action_text) < 100:  # Reasonable action item length
                    key_info['action_items'].append(action_text)
        
        # Extract potential technical terms
        tech_patterns = [
            r'\b[A-Z]{2,10}\b',  # Acronyms
            r'\b\w+\(\)',        # Function calls
            r'\b\w+\.\w+',       # Dotted notation
            r'\b\d+%',           # Percentages
            r'\$\d+',            # Currency
        ]
        
        for pattern in tech_patterns:
            matches = re.findall(pattern, text)
            key_info['technical_terms'].extend(matches[:10])  # Limit to 10
        
        # Generate a simple extractive summary
        key_info['summary'] = self._create_extractive_summary(text)
        
        return key_info
    
    def _create_extractive_summary(self, text: str) -> str:
        """Create a simple extractive summary."""
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
        
        if not sentences:
            return text[:self.max_summary_length]
        
        # Score sentences based on simple criteria
        scored_sentences = []
        for i, sentence in enumerate(sentences):
            score = 0
            
            # First and last sentences get higher scores
            if i == 0:
                score += 2
            if i == len(sentences) - 1:
                score += 1
            
            # Sentences with numbers or specific terms
            if re.search(r'\d+', sentence):
                score += 1
            
            # Sentences with question words or action words
            if any(word in sentence.lower() for word in ['what', 'how', 'why', 'action', 'need', 'should']):
                score += 1
            
            # Avoid very short or very long sentences
            word_count = len(sentence.split())
            if 8 <= word_count <= 25:
                score += 1
            
            scored_sentences.append((score, sentence))
        
        # Select top sentences
        scored_sentences.sort(key=lambda x: x[0], reverse=True)
        
        summary_parts = []
        current_length = 0
        
        for score, sentence in scored_sentences:
            if current_length + len(sentence) > self.max_summary_length:
                break
            summary_parts.append(sentence)
            current_length += len(sentence)
        
        # Maintain original order
        summary_sentences = []
        for sentence in sentences:
            if sentence in [s for _, s in scored_sentences[:len(summary_parts)]]:
                summary_sentences.append(sentence)
        
        return '. '.join(summary_sentences[:3]) + ('.' if summary_sentences else '')


# Global instances
_text_chunker: Optional[TextChunker] = None
_text_summarizer: Optional[TextSummarizer] = None


def get_text_chunker(max_chunk_size: int = 2000, overlap_size: int = 200) -> TextChunker:
    """Get global text chunker instance."""
    global _text_chunker
    if _text_chunker is None:
        _text_chunker = TextChunker(max_chunk_size, overlap_size)
    return _text_chunker


def get_text_summarizer(max_summary_length: int = 500) -> TextSummarizer:
    """Get global text summarizer instance."""
    global _text_summarizer
    if _text_summarizer is None:
        _text_summarizer = TextSummarizer(max_summary_length)
    return _text_summarizer 
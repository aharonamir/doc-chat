import re
from typing import List, Tuple, Dict
from dataclasses import dataclass
import numpy as np

@dataclass
class Chunk:
    """Represents a text chunk with metadata."""
    text: str
    source_url: str
    heading: str
    token_count: int
    embedding: np.ndarray = None

class Chunker:
    def __init__(self, max_tokens: int = 512):
        """
        Initialize the chunker.
        
        Args:
            max_tokens (int): Maximum tokens per chunk
        """
        self.max_tokens = max_tokens
        
    def count_tokens(self, text: str) -> int:
        """
        Simple token counting based on spaces and punctuation.
        In a real implementation, you'd use a proper tokenizer.
        
        Args:
            text (str): Text to count tokens for
            
        Returns:
            int: Number of tokens
        """
        # Basic approximation: count words and add some for punctuation
        words = re.findall(r'\w+', text)
        return len(words) + len(re.findall(r'[^\w\s]', text))
        
    def chunk_text(self, text: str, source_url: str, heading: str) -> List[Chunk]:
        """
        Split text into chunks that don't exceed max_tokens.
        
        Args:
            text (str): Text to chunk
            source_url (str): Source URL for metadata
            heading (str): Heading for metadata
            
        Returns:
            List[Chunk]: List of text chunks
        """
        # If text is already small enough, return as single chunk
        if self.count_tokens(text) <= self.max_tokens:
            return [Chunk(
                text=text,
                source_url=source_url,
                heading=heading,
                token_count=self.count_tokens(text)
            )]
            
        # Split by sentences first
        sentences = re.split(r'[.!?]+', text)
        chunks = []
        current_chunk = ""
        current_token_count = 0
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            sentence_tokens = self.count_tokens(sentence)
            
            # If adding this sentence would exceed the limit, finalize current chunk
            if current_token_count + sentence_tokens > self.max_tokens and current_chunk:
                chunks.append(Chunk(
                    text=current_chunk.strip(),
                    source_url=source_url,
                    heading=heading,
                    token_count=current_token_count
                ))
                current_chunk = sentence + ". "
                current_token_count = sentence_tokens
            else:
                current_chunk += sentence + ". "
                current_token_count += sentence_tokens
                
        # Add the final chunk if it exists
        if current_chunk.strip():
            chunks.append(Chunk(
                text=current_chunk.strip(),
                source_url=source_url,
                heading=heading,
                token_count=current_token_count
            ))
            
        return chunks
        
    def chunk_content(self, content_blocks: List[Tuple[str, str]], source_url: str) -> List[Chunk]:
        """
        Chunk content blocks into smaller pieces.
        
        Args:
            content_blocks (List[Tuple[str, str]]): List of (heading, text) tuples
            source_url (str): Source URL for metadata
            
        Returns:
            List[Chunk]: List of text chunks with metadata
        """
        all_chunks = []
        
        for heading, text in content_blocks:
            # Skip empty texts
            if not text.strip():
                continue
                
            # Chunk the text
            chunks = self.chunk_text(text, source_url, heading)
            all_chunks.extend(chunks)
            
        return all_chunks
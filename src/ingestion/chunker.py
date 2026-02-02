"""
Text chunking for semantic analysis.

Splits documents into overlapping chunks of configurable size for embedding
and analysis.
"""

from dataclasses import dataclass
from typing import List


@dataclass
class Chunk:
    """Represents a text chunk with source metadata."""
    
    text: str
    source_path: str
    source_title: str
    chunk_index: int


def chunk_text(
    text: str,
    chunk_size: int = 512,
    overlap: int = 128,
) -> List[str]:
    """
    Split text into overlapping chunks by word boundaries.
    
    Args:
        text: Text to chunk.
        chunk_size: Target chunk size in characters.
        overlap: Number of overlapping characters between chunks.
    
    Returns:
        List of text chunks.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be non-negative and less than chunk_size")
    
    chunks = []
    words = text.split()
    
    if not words:
        return chunks
    
    current_chunk = []
    current_length = 0
    
    for word in words:
        word_len = len(word) + 1  # +1 for space
        
        # If adding this word would exceed chunk_size and we have content
        if current_length + word_len > chunk_size and current_chunk:
            chunk_text_str = " ".join(current_chunk)
            chunks.append(chunk_text_str)
            
            # Calculate overlap: keep last words that fit in overlap window
            overlap_words = []
            overlap_length = 0
            for w in reversed(current_chunk):
                w_len = len(w) + 1
                if overlap_length + w_len <= overlap:
                    overlap_words.insert(0, w)
                    overlap_length += w_len
                else:
                    break
            
            current_chunk = overlap_words
            current_length = overlap_length
        
        current_chunk.append(word)
        current_length += word_len
    
    # Add final chunk
    if current_chunk:
        chunks.append(" ".join(current_chunk))
    
    return chunks


def chunk_documents(
    documents: List,
    chunk_size: int = 512,
    overlap: int = 128,
) -> List[Chunk]:
    """
    Chunk a list of documents.
    
    Args:
        documents: List of Document objects with path, title, and content.
        chunk_size: Target chunk size in characters.
        overlap: Number of overlapping characters between chunks.
    
    Returns:
        List of Chunk objects with source metadata.
    """
    chunks = []
    
    for doc in documents:
        text_chunks = chunk_text(doc.content, chunk_size, overlap)
        
        for chunk_index, chunk_text_str in enumerate(text_chunks):
            chunk = Chunk(
                text=chunk_text_str,
                source_path=doc.path,
                source_title=doc.title,
                chunk_index=chunk_index,
            )
            chunks.append(chunk)
    
    return chunks

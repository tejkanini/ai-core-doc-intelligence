"""
AI Core embedding client wrapper.

Provides a clean interface to the AI Core embeddings API.
For now, uses random vectors as mock. Replace with real API calls.
"""

from typing import List
import random


class AIEmbeddingClient:
    """
    Client for generating embeddings using AI Core.
    
    This is a mock implementation that returns random vectors.
    Replace with actual API calls to AI Core.
    """
    
    def __init__(self, embedding_dim: int = 384, seed: int | None = None):
        """
        Initialize the embedding client.
        
        Args:
            embedding_dim: Dimension of embedding vectors. Default 384.
            seed: Random seed for reproducibility. If None, unseeded.
        """
        self.embedding_dim = embedding_dim
        if seed is not None:
            random.seed(seed)
    
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of texts.
        
        Args:
            texts: List of text strings to embed.
        
        Returns:
            List of embedding vectors (each a list of floats).
        
        Raises:
            ValueError: If texts list is empty.
        """
        if not texts:
            raise ValueError("texts list cannot be empty")
        
        embeddings = []
        for _ in texts:
            # Mock: return random vector
            # In production: call AI Core API
            embedding = [random.gauss(0, 1) for _ in range(self.embedding_dim)]
            embeddings.append(embedding)
        
        return embeddings
    
    def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for a single text.
        
        Args:
            text: Text string to embed.
        
        Returns:
            Embedding vector.
        
        Raises:
            ValueError: If text is empty.
        """
        if not text or not text.strip():
            raise ValueError("text cannot be empty")
        
        # Use embed_texts for consistency
        return self.embed_texts([text])[0]

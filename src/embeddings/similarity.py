"""
Similarity metrics and search.

Computes cosine similarity between embeddings and finds similar pairs.
"""

from typing import List, Tuple
from dataclasses import dataclass
import math


@dataclass
class SimilarPair:
    """Represents a pair of similar items."""
    
    index_a: int
    index_b: int
    similarity: float


def cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
    """
    Compute cosine similarity between two vectors.
    
    Args:
        vec_a: First vector.
        vec_b: Second vector.
    
    Returns:
        Cosine similarity in range [-1, 1].
    
    Raises:
        ValueError: If vectors have different lengths or are zero vectors.
    """
    if len(vec_a) != len(vec_b):
        raise ValueError("Vectors must have the same length")
    
    if len(vec_a) == 0:
        raise ValueError("Vectors cannot be empty")
    
    # Compute dot product
    dot_product = sum(a * b for a, b in zip(vec_a, vec_b))
    
    # Compute magnitudes
    mag_a = math.sqrt(sum(a * a for a in vec_a))
    mag_b = math.sqrt(sum(b * b for b in vec_b))
    
    # Handle zero vectors
    if mag_a == 0 or mag_b == 0:
        return 0.0
    
    return dot_product / (mag_a * mag_b)


def find_similar_pairs(
    embeddings: List[List[float]],
    threshold: float = 0.8,
) -> List[SimilarPair]:
    """
    Find all pairs of embeddings with similarity above threshold.
    
    Computes pairwise cosine similarity and returns pairs where
    similarity >= threshold. Results are sorted by similarity descending.
    
    Args:
        embeddings: List of embedding vectors.
        threshold: Similarity threshold in range [0, 1].
    
    Returns:
        List of SimilarPair objects, sorted by similarity descending.
    
    Raises:
        ValueError: If threshold is outside [0, 1].
    """
    if not (0 <= threshold <= 1):
        raise ValueError("threshold must be in range [0, 1]")
    
    if len(embeddings) < 2:
        return []
    
    pairs = []
    
    # Compare all pairs (avoid duplicates by only comparing i < j)
    for i in range(len(embeddings)):
        for j in range(i + 1, len(embeddings)):
            similarity = cosine_similarity(embeddings[i], embeddings[j])
            
            if similarity >= threshold:
                pairs.append(SimilarPair(
                    index_a=i,
                    index_b=j,
                    similarity=similarity,
                ))
    
    # Sort by similarity descending
    pairs.sort(key=lambda p: p.similarity, reverse=True)
    
    return pairs


def find_nearest_neighbors(
    query_embedding: List[float],
    embeddings: List[List[float]],
    k: int = 5,
) -> List[Tuple[int, float]]:
    """
    Find k nearest neighbors to a query embedding.
    
    Args:
        query_embedding: Query vector.
        embeddings: List of embedding vectors to search.
        k: Number of neighbors to return.
    
    Returns:
        List of (index, similarity) tuples, sorted by similarity descending.
    
    Raises:
        ValueError: If k is non-positive or embeddings is empty.
    """
    if k <= 0:
        raise ValueError("k must be positive")
    
    if not embeddings:
        raise ValueError("embeddings list cannot be empty")
    
    similarities = []
    
    for i, embedding in enumerate(embeddings):
        similarity = cosine_similarity(query_embedding, embedding)
        similarities.append((i, similarity))
    
    # Sort by similarity descending and take top k
    similarities.sort(key=lambda x: x[1], reverse=True)
    return similarities[:k]

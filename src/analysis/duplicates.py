"""
Duplicate and near-duplicate content detection.

Uses embeddings and similarity to identify redundant or overlapping content.
"""

from dataclasses import dataclass
from typing import List
from src.embeddings.similarity import find_similar_pairs, SimilarPair


@dataclass
class DuplicateIssue:
    """Represents a detected duplicate or near-duplicate pair."""
    
    path_a: str
    title_a: str
    path_b: str
    title_b: str
    similarity: float
    reason: str  # "duplicate" or "near_duplicate"


def detect_duplicates(
    chunks: List,
    embeddings: List[List[float]],
    duplicate_threshold: float = 0.95,
    near_duplicate_threshold: float = 0.80,
) -> List[DuplicateIssue]:
    """
    Detect duplicate and near-duplicate chunks across documents.
    
    Args:
        chunks: List of Chunk objects with text and metadata.
        embeddings: List of embedding vectors (one per chunk).
        duplicate_threshold: Threshold for exact duplicates (default 0.95).
        near_duplicate_threshold: Threshold for near-duplicates (default 0.80).
    
    Returns:
        List of DuplicateIssue objects.
    
    Raises:
        ValueError: If chunks and embeddings lengths don't match.
    """
    if len(chunks) != len(embeddings):
        raise ValueError("chunks and embeddings must have same length")
    
    if len(chunks) < 2:
        return []
    
    # Find all similar pairs above near_duplicate threshold
    similar_pairs = find_similar_pairs(
        embeddings,
        threshold=near_duplicate_threshold,
    )
    
    issues = []
    
    for pair in similar_pairs:
        chunk_a = chunks[pair.index_a]
        chunk_b = chunks[pair.index_b]
        
        # Skip same document
        if chunk_a.source_path == chunk_b.source_path:
            continue
        
        # Classify as duplicate or near-duplicate
        if pair.similarity >= duplicate_threshold:
            reason = "duplicate"
        else:
            reason = "near_duplicate"
        
        issue = DuplicateIssue(
            path_a=chunk_a.source_path,
            title_a=chunk_a.source_title,
            path_b=chunk_b.source_path,
            title_b=chunk_b.source_title,
            similarity=pair.similarity,
            reason=reason,
        )
        issues.append(issue)
    
    return issues


def deduplicate_chunks(
    chunks: List,
    embeddings: List[List[float]],
    threshold: float = 0.95,
) -> tuple[List, List[List[float]]]:
    """
    Remove exact duplicate chunks, keeping only first occurrence.
    
    Args:
        chunks: List of Chunk objects.
        embeddings: List of embedding vectors.
        threshold: Similarity threshold for considering chunks identical.
    
    Returns:
        Tuple of (deduplicated_chunks, deduplicated_embeddings).
    """
    if len(chunks) != len(embeddings):
        raise ValueError("chunks and embeddings must have same length")
    
    similar_pairs = find_similar_pairs(embeddings, threshold=threshold)
    
    # Build set of indices to remove (keep first of each duplicate pair)
    indices_to_remove = set()
    for pair in similar_pairs:
        # Remove the later index (keep earlier one)
        indices_to_remove.add(pair.index_b)
    
    # Keep chunks and embeddings not marked for removal
    deduplicated_chunks = [
        c for i, c in enumerate(chunks) if i not in indices_to_remove
    ]
    deduplicated_embeddings = [
        e for i, e in enumerate(embeddings) if i not in indices_to_remove
    ]
    
    return deduplicated_chunks, deduplicated_embeddings

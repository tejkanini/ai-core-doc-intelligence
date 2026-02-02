"""
Main analysis orchestration script.

Loads documentation, generates embeddings, analyzes content, and produces
a diagnostic report.

Usage:
    python scripts/analyze_docs.py <docs_dir>
    python scripts/analyze_docs.py ./docs
"""

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.ingestion.loader import load_documents
from src.ingestion.chunker import chunk_documents
from src.embeddings.client import AIEmbeddingClient
from src.analysis.duplicates import detect_duplicates


def run_analysis(docs_dir: str) -> dict:
    """
    Run full documentation analysis pipeline.
    
    Args:
        docs_dir: Path to documentation directory.
    
    Returns:
        Dictionary with analysis results.
    """
    print(f"Loading documents from {docs_dir}...")
    documents = load_documents(docs_dir)
    print(f"Loaded {len(documents)} documents")
    
    if not documents:
        print("No documents found. Exiting.")
        return {"documents": 0, "chunks": 0, "duplicates": []}
    
    print(f"\nChunking documents...")
    chunks = chunk_documents(documents, chunk_size=512, overlap=128)
    print(f"Created {len(chunks)} chunks")
    
    print(f"\nGenerating embeddings...")
    embedding_client = AIEmbeddingClient(embedding_dim=384, seed=42)
    chunk_texts = [chunk.text for chunk in chunks]
    embeddings = embedding_client.embed_texts(chunk_texts)
    print(f"Generated {len(embeddings)} embeddings")
    
    print(f"\nDetecting duplicates...")
    duplicate_issues = detect_duplicates(
        chunks,
        embeddings,
        duplicate_threshold=0.95,
        near_duplicate_threshold=0.80,
    )
    print(f"Found {len(duplicate_issues)} duplicate/near-duplicate issues")
    
    return {
        "documents": len(documents),
        "chunks": len(chunks),
        "duplicates": duplicate_issues,
    }


def print_report(results: dict) -> None:
    """
    Print analysis report.
    
    Args:
        results: Dictionary returned from run_analysis.
    """
    print("\n" + "="*70)
    print("DOCUMENTATION ANALYSIS REPORT")
    print("="*70)
    
    print(f"\nSummary:")
    print(f"  Documents:      {results['documents']}")
    print(f"  Chunks:         {results['chunks']}")
    print(f"  Duplicates:     {len(results['duplicates'])}")
    
    if results["duplicates"]:
        print(f"\nDuplicate Issues:")
        print("-" * 70)
        
        for i, issue in enumerate(results["duplicates"][:10], 1):
            print(f"\n{i}. {issue.reason.upper()}")
            print(f"   Document A: {issue.path_a}")
            print(f"   Title A:    {issue.title_a}")
            print(f"   Document B: {issue.path_b}")
            print(f"   Title B:    {issue.title_b}")
            print(f"   Similarity: {issue.similarity:.3f}")
        
        if len(results["duplicates"]) > 10:
            print(f"\n... and {len(results['duplicates']) - 10} more duplicates")
    
    print("\n" + "="*70)


def main() -> int:
    """
    Main entry point.
    
    Returns:
        Exit code (0 for success, 1 for error).
    """
    if len(sys.argv) < 2:
        print("Usage: python scripts/analyze_docs.py <docs_dir>")
        print("Example: python scripts/analyze_docs.py ./docs")
        return 1
    
    docs_dir = sys.argv[1]
    
    try:
        results = run_analysis(docs_dir)
        print_report(results)
        return 0
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

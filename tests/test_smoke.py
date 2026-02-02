"""
Basic smoke test for all modules.

Verifies that implementations load and basic operations work.
"""

import sys
from pathlib import Path
import tempfile

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.ingestion.loader import load_documents, extract_front_matter
from src.ingestion.chunker import chunk_text, chunk_documents
from src.embeddings.client import AIEmbeddingClient
from src.embeddings.similarity import cosine_similarity, find_similar_pairs
from src.analysis.duplicates import detect_duplicates


def test_extract_front_matter():
    """Test front matter extraction."""
    text = """---
title: Test Doc
category: guide
---
# Hello World

This is content."""
    
    front_matter, content = extract_front_matter(text)
    assert front_matter["title"] == "Test Doc"
    assert "Hello World" in content
    print("✓ extract_front_matter works")


def test_chunk_text():
    """Test text chunking."""
    text = "word " * 200  # Create long text
    chunks = chunk_text(text, chunk_size=50, overlap=10)
    assert len(chunks) > 1
    assert all(isinstance(c, str) for c in chunks)
    print("✓ chunk_text works")


def test_embedding_client():
    """Test embedding client."""
    client = AIEmbeddingClient(embedding_dim=128, seed=42)
    
    # Single embedding
    vec = client.embed_text("Hello world")
    assert len(vec) == 128
    assert all(isinstance(x, float) for x in vec)
    
    # Multiple embeddings
    vecs = client.embed_texts(["Hello", "World"])
    assert len(vecs) == 2
    assert all(len(v) == 128 for v in vecs)
    print("✓ AIEmbeddingClient works")


def test_cosine_similarity():
    """Test cosine similarity."""
    vec_a = [1.0, 0.0, 0.0]
    vec_b = [1.0, 0.0, 0.0]
    vec_c = [0.0, 1.0, 0.0]
    
    sim_same = cosine_similarity(vec_a, vec_b)
    assert abs(sim_same - 1.0) < 0.001  # Should be 1.0
    
    sim_orthogonal = cosine_similarity(vec_a, vec_c)
    assert abs(sim_orthogonal) < 0.001  # Should be 0.0
    print("✓ cosine_similarity works")


def test_find_similar_pairs():
    """Test finding similar pairs."""
    embeddings = [
        [1.0, 0.0],
        [1.0, 0.0],  # Similar to first
        [0.0, 1.0],  # Different
    ]
    
    pairs = find_similar_pairs(embeddings, threshold=0.9)
    assert len(pairs) >= 1
    assert pairs[0].similarity > 0.9
    print("✓ find_similar_pairs works")


def test_loader_with_temp_files():
    """Test document loader with temporary files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create test markdown files
        md_file = Path(tmpdir) / "test.md"
        md_file.write_text("""---
title: Test Document
---
# Test Document

This is test content.""")
        
        mdx_file = Path(tmpdir) / "guide.mdx"
        mdx_file.write_text("# MDX Guide\n\nMDX content here.")
        
        docs = load_documents(tmpdir)
        assert len(docs) == 2
        assert any(d.title == "Test Document" for d in docs)
        assert any("MDX" in d.title for d in docs)
        print("✓ load_documents works")


def main():
    """Run all tests."""
    print("Running smoke tests...\n")
    
    try:
        test_extract_front_matter()
        test_chunk_text()
        test_embedding_client()
        test_cosine_similarity()
        test_find_similar_pairs()
        test_loader_with_temp_files()
        
        print("\n✓ All tests passed!")
        return 0
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        return 1
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())

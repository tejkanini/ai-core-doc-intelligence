"""
Document loader for Docusaurus markdown and MDX files.

Recursively loads .md and .mdx files from a directory and returns documents
with extracted text and metadata.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import List
import yaml
import re


@dataclass
class Document:
    """Represents a loaded document with content and metadata."""
    
    path: str
    title: str
    content: str
    front_matter: dict


def extract_front_matter(text: str) -> tuple[dict, str]:
    """
    Extract YAML front matter from markdown content.
    
    Expects front matter to be at the start of the file, delimited by ---.
    
    Args:
        text: Raw markdown content.
    
    Returns:
        Tuple of (front_matter_dict, remaining_content).
    """
    if not text.startswith("---"):
        return {}, text
    
    # Find closing ---
    lines = text.split("\n", 1)
    if len(lines) < 2:
        return {}, text
    
    rest = lines[1]
    match = re.match(r"^(.*?)\n---\n", rest, re.DOTALL)
    
    if not match:
        return {}, text
    
    front_matter_str = match.group(1)
    content = rest[match.end():]
    
    try:
        front_matter = yaml.safe_load(front_matter_str) or {}
    except yaml.YAMLError:
        return {}, text
    
    return front_matter, content


def extract_title_from_content(content: str) -> str:
    """
    Extract title from markdown content.
    
    Looks for the first H1 heading. Falls back to first non-empty line
    if no H1 found.
    
    Args:
        content: Markdown content.
    
    Returns:
        Extracted title or empty string.
    """
    lines = content.split("\n")
    
    for line in lines:
        if line.startswith("# "):
            return line[2:].strip()
    
    for line in lines:
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            return stripped[:100]
    
    return ""


def load_documents(docs_dir: str | Path) -> List[Document]:
    """
    Recursively load all .md and .mdx files from a directory.
    
    Args:
        docs_dir: Path to the documentation directory.
    
    Returns:
        List of Document objects.
    
    Raises:
        FileNotFoundError: If docs_dir does not exist.
    """
    docs_path = Path(docs_dir)
    
    if not docs_path.exists():
        raise FileNotFoundError(f"Documentation directory not found: {docs_dir}")
    
    if not docs_path.is_dir():
        raise ValueError(f"Path is not a directory: {docs_dir}")
    
    documents = []
    
    # Find all markdown files
    md_files = list(docs_path.glob("**/*.md")) + list(docs_path.glob("**/*.mdx"))
    
    for file_path in md_files:
        try:
            content = file_path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, IOError) as e:
            print(f"Warning: Could not read {file_path}: {e}")
            continue
        
        # Extract front matter
        front_matter, markdown_content = extract_front_matter(content)
        
        # Extract title from front matter or content
        title = front_matter.get("title", "")
        if not title:
            title = extract_title_from_content(markdown_content)
        if not title:
            title = file_path.stem
        
        # Create document
        doc = Document(
            path=str(file_path.relative_to(docs_path)),
            title=title,
            content=markdown_content.strip(),
            front_matter=front_matter,
        )
        documents.append(doc)
    
    return documents

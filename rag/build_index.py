#!/usr/bin/env python3
"""
Script to build a FAISS index from markdown knowledge base for RAG usage.
Splits documents into semantic chunks, generates embeddings, saves index and metadata.
"""

import os
import sys
import json
from pathlib import Path
from typing import List, Dict, Tuple, Any
import logging

# Add parent directory to path so we can import utils
SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(PROJECT_ROOT))

import faiss
from sentence_transformers import SentenceTransformer

from utils.logger import setup_logger

# Configuration - use absolute paths relative to script location
KNOWLEDGE_DIR = PROJECT_ROOT / "data" / "knowledge"
OUTPUT_DIR = PROJECT_ROOT / "rag"
FAISS_INDEX_PATH = OUTPUT_DIR / "index.faiss"
METADATA_PATH = OUTPUT_DIR / "index_metadata.json"
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

# Setup structured logger
logger = setup_logger(__name__, log_file=OUTPUT_DIR / "index_build.log", log_level="INFO")

def read_markdown_files(knowledge_dir: Path) -> List[Tuple[Path, str]]:
    """
    Read all markdown files from the knowledge directory.
    Returns a list of tuples: (file_path, file_contents)
    """
    files_contents = []
    for md_file in knowledge_dir.glob("*.md"):
        try:
            with open(md_file, "r", encoding="utf-8") as f:
                content = f.read()
            files_contents.append((md_file, content))
            logger.info(f"Read file: {md_file.name}")
        except Exception as e:
            logger.error(f"Failed to read {md_file}: {e}")
    return files_contents

def split_markdown_chunks(content: str) -> List[Tuple[str, str]]:
    """
    Splits markdown content into chunks by headings and separators.
    Returns a list of (section_title, chunk_text).
    """
    import re

    chunks = []
    lines = content.splitlines()
    current_title = "Introduction"
    current_chunk_lines = []

    def flush_chunk(title, chunk_lines):
        text = "\n".join(chunk_lines).strip()
        if text:
            return (title, text)
        return None

    for line in lines:
        heading_match = re.match(r"^(##\s+)(.+)", line)
        separator_match = re.match(r"^---\s*$", line)
        if heading_match:
            # If we hit a heading, flush current chunk
            if current_chunk_lines:
                chunk = flush_chunk(current_title, current_chunk_lines)
                if chunk:
                    chunks.append(chunk)
            current_title = heading_match.group(2).strip()
            current_chunk_lines = []
        elif separator_match:
            # Separator = semantic break, flush current chunk
            if current_chunk_lines:
                chunk = flush_chunk(current_title, current_chunk_lines)
                if chunk:
                    chunks.append(chunk)
            current_chunk_lines = []
        else:
            current_chunk_lines.append(line)
    # Flush any trailing chunk
    chunk = flush_chunk(current_title, current_chunk_lines)
    if chunk:
        chunks.append(chunk)
    return chunks

def build_chunks_metadata(files_contents: List[Tuple[Path, str]]) -> Tuple[List[str], List[Dict[str, Any]]]:
    """
    For each markdown file, produce chunks and corresponding metadata.
    Returns two lists:
        - chunk_texts: List of chunk bodies
        - metadata: List of metadata dicts (source_file, rock_type, section_title, chunk_text)
    """
    all_chunk_texts = []
    all_metadata = []
    for file_path, content in files_contents:
        rock_type = file_path.stem   # E.g., "sandstone" from "sandstone.md"
        source_file = file_path.name
        chunks = split_markdown_chunks(content)
        for section_title, chunk_text in chunks:
            all_chunk_texts.append(chunk_text)
            all_metadata.append({
                "source_file": source_file,
                "rock_type": rock_type,
                "section_title": section_title,
                "chunk_text": chunk_text,  # Include chunk text in metadata for retrieval
            })
    logger.info(f"Split into {len(all_chunk_texts)} chunks total from {len(files_contents)} files.")
    return all_chunk_texts, all_metadata

def generate_embeddings(texts: List[str], model_name: str) -> Any:
    """
    Generate dense embeddings for list of texts.
    Returns an ndarray.
    """
    logger.info(f"Loading embedding model: {model_name}")
    model = SentenceTransformer(model_name)
    logger.info(f"Generating embeddings for {len(texts)} chunks.")
    embeddings = model.encode(texts, show_progress_bar=True, normalize_embeddings=True)
    return embeddings

def save_faiss_index(embeddings, index_path: Path):
    """
    Save FAISS index with the given embeddings.
    """
    d = embeddings.shape[1]
    logger.info(f"Creating FAISS index of dimension {d} for {embeddings.shape[0]} vectors.")
    index = faiss.IndexFlatIP(d)
    index.add(embeddings)
    faiss.write_index(index, str(index_path))
    logger.info(f"Saved FAISS index to {index_path}")

def save_metadata(metadata: List[Dict[str, Any]], metadata_path: Path):
    """
    Save chunk metadata to JSON file.
    """
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    logger.info(f"Saved metadata to {metadata_path}")

def ensure_output_dir(path: Path):
    if not path.exists():
        path.mkdir(parents=True, exist_ok=True)

def main():
    """Main routine to build RAG index."""
    logger.info("Starting RAG index build process.")
    ensure_output_dir(OUTPUT_DIR)

    files_contents = read_markdown_files(KNOWLEDGE_DIR)
    if not files_contents:
        logger.error("No markdown files found. Exiting.")
        return

    chunk_texts, metadata = build_chunks_metadata(files_contents)
    if not chunk_texts:
        logger.error("No text chunks to index. Exiting.")
        return

    embeddings = generate_embeddings(chunk_texts, EMBEDDING_MODEL_NAME)
    save_faiss_index(embeddings, FAISS_INDEX_PATH)
    save_metadata(metadata, METADATA_PATH)

    logger.info("RAG index build completed successfully.")

if __name__ == "__main__":
    main()

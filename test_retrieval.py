#!/usr/bin/env python3
"""Test script to verify retrieval functionality matches expected behavior."""

import logging
from pathlib import Path
from rag.knowledge_retriever import KnowledgeRetriever

# Setup basic logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_retrieval():
    """Test the retrieval example from the documentation."""
    logger.info("Testing retrieval example...")
    
    # Example usage as shown in documentation
    retriever = KnowledgeRetriever()
    results = retriever.search("marble acid cleaning")
    
    logger.info(f"\nQuery: 'marble acid cleaning'")
    logger.info(f"Found {len(results)} result(s)\n")
    
    # Verify expected results
    marble_warning_found = False
    high_score_found = False
    correct_metadata_found = False
    
    for i, result in enumerate(results, 1):
        logger.info(f"Result {i}:")
        logger.info(f"  Rock Type: {result.get('rock_type', 'N/A')}")
        logger.info(f"  Section: {result.get('section_title', 'N/A')}")
        logger.info(f"  Similarity Score: {result.get('similarity_score', 0):.4f}")
        logger.info(f"  Source File: {result.get('source_file', 'N/A')}")
        logger.info(f"  Matched Text (first 200 chars): {result.get('matched_text', '')[:200]}...")
        logger.info("")
        
        # Check for marble acid warning
        matched_text = result.get('matched_text', '').lower()
        if 'marble' in matched_text and ('acid' in matched_text or 'warning' in matched_text):
            marble_warning_found = True
        
        # Check for high similarity score (cosine similarity, should be > 0.5 for good matches)
        if result.get('similarity_score', 0) > 0.5:
            high_score_found = True
        
        # Check for correct metadata
        if (result.get('rock_type') == 'marble' and 
            result.get('source_file') == 'marble.md' and
            result.get('matched_text')):
            correct_metadata_found = True
    
    # Summary
    logger.info("=" * 60)
    logger.info("Test Results:")
    logger.info(f"  ✓ Marble acid warning appears: {marble_warning_found}")
    logger.info(f"  ✓ High similarity score (>0.5): {high_score_found}")
    logger.info(f"  ✓ Correct metadata: {correct_metadata_found}")
    logger.info("=" * 60)
    
    if marble_warning_found and high_score_found and correct_metadata_found:
        logger.info("✅ All tests passed!")
        return True
    else:
        logger.warning("⚠️  Some tests did not pass. Make sure the index is built.")
        return False


if __name__ == "__main__":
    # Check if index files exist
    index_path = Path("rag/index.faiss")
    metadata_path = Path("rag/index_metadata.json")
    
    if not index_path.exists() or not metadata_path.exists():
        logger.error("Index files not found!")
        logger.info("Please run 'python rag/build_index.py' first to build the index.")
    else:
        test_retrieval()


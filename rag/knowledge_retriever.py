from pathlib import Path
from typing import List, Dict, Any, Optional, Union
import logging
import json

import numpy as np

try:
    import faiss
except ImportError:
    raise ImportError("faiss is required for vector search. Please install faiss.")

try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    raise ImportError("sentence-transformers is required. Please install sentence-transformers.")

# Try to import config, but don't fail if it's not available
try:
    from config import config
    DEFAULT_INDEX_PATH = config.faiss_index_path
    DEFAULT_METADATA_PATH = config.faiss_metadata_path
except ImportError:
    # Fallback if config is not available
    DEFAULT_INDEX_PATH = Path("rag/index.faiss")
    DEFAULT_METADATA_PATH = Path("rag/index_metadata.json")

logger = logging.getLogger(__name__)


class KnowledgeRetriever:
    """
    A class to retrieve relevant knowledge chunks for a query
    using a FAISS index and pre-computed metadata.

    Attributes:
        index_path (Path): Path to the FAISS index file.
        metadata_path (Path): Path to the metadata JSON file.
    """

    def __init__(
        self,
        index_path: Optional[Union[str, Path]] = None,
        metadata_path: Optional[Union[str, Path]] = None
    ):
        """
        Initialize the KnowledgeRetriever.

        Args:
            index_path (str or Path, optional): Path to 'rag/index.faiss'.
                Defaults to config.faiss_index_path or 'rag/index.faiss'.
            metadata_path (str or Path, optional): Path to 'rag/index_metadata.json'.
                Defaults to config.faiss_metadata_path or 'rag/index_metadata.json'.

        Raises:
            FileNotFoundError: If index or metadata files are missing.
            Exception: For errors during loading.
        """
        self.index_path = Path(index_path) if index_path else DEFAULT_INDEX_PATH
        self.metadata_path = Path(metadata_path) if metadata_path else DEFAULT_METADATA_PATH
        self.model_name = "all-MiniLM-L6-v2"
        self.model = None
        self.index = None
        self.metadata: List[Dict[str, Any]] = []
        self._load_resources()

    def _load_resources(self):
        """Load model, FAISS index, and metadata with error handling."""
        # Load embedding model
        try:
            logger.info(f"Loading embedding model: {self.model_name}")
            self.model = SentenceTransformer(self.model_name)
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise

        # Load FAISS index
        if not self.index_path.exists():
            logger.error(f"FAISS index not found at {self.index_path}")
            raise FileNotFoundError(f"FAISS index not found at {self.index_path}")
        try:
            self.index = faiss.read_index(str(self.index_path))
            logger.info("FAISS index loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load FAISS index: {e}")
            raise

        # Load metadata
        if not self.metadata_path.exists():
            logger.error(f"Metadata file not found at {self.metadata_path}")
            raise FileNotFoundError(f"Metadata file not found at {self.metadata_path}")
        try:
            with open(self.metadata_path, "r", encoding="utf-8") as f:
                self.metadata = json.load(f)
            logger.info("Metadata loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load metadata: {e}")
            raise

        if len(self.metadata) != self.index.ntotal:
            logger.warning("Number of metadata entries does not match number of vectors in FAISS index.")

    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Search the index with a text query and return top-k matches.

        Args:
            query (str): The input search query.
            top_k (int): Number of top results to return.

        Returns:
            List[Dict[str, Any]]: List of matches with relevant fields.

        Raises:
            Exception: For unexpected errors during search.
        """
        if not query or not isinstance(query, str):
            logger.error("Query must be a non-empty string.")
            return []
        if top_k < 1:
            logger.warning("top_k must be >= 1. Defaulting to 3.")
            top_k = 3

        try:
            # Embed the query (ensure 2D shape for FAISS)
            query_emb = self.model.encode([query], normalize_embeddings=True)
            if not isinstance(query_emb, np.ndarray):
                query_emb = np.array(query_emb)
            logger.debug("Query embedding shape: %s", query_emb.shape)

            # Retrieve top_k using FAISS (cosine similarity: inner product)
            D, I = self.index.search(query_emb, top_k)
            scores = D[0]
            indices = I[0]

            results = []
            for rank, (idx, score) in enumerate(zip(indices, scores)):
                if idx == -1 or idx >= len(self.metadata):
                    continue  # Skip invalid indices

                meta = self.metadata[idx]
                result = {
                    "matched_text": meta.get("chunk_text", ""),  # fallback in case key changes
                    "source_file": meta.get("source_file", ""),
                    "rock_type": meta.get("rock_type", ""),
                    "section_title": meta.get("section_title", ""),
                    "similarity_score": float(score)
                }

                # Optionally, handle case where 'matched_text' is missing and chunk is text only
                if not result["matched_text"]:
                    # Some indexers may store chunk text as 'text' or 'body'
                    for k in ("text", "body"):
                        if meta.get(k):
                            result["matched_text"] = meta[k]
                            break

                results.append(result)

            logger.info(f"Query '{query}' - returning {len(results)} result(s).")
            return results

        except Exception as e:
            logger.error(f"Error during search: {e}")
            return []
    
    def get_knowledge(self, rock_type: str) -> Optional[str]:
        """
        Retrieve knowledge for a specific rock type (backward compatibility method).
        Uses search to find the most relevant chunk for the rock type.
        
        Args:
            rock_type: Type of rock (e.g., 'granite', 'marble', 'sandstone')
        
        Returns:
            Knowledge content or None if not found
        """
        results = self.search(f"{rock_type} restoration", top_k=1)
        if results:
            return results[0].get("matched_text")
        return None
    
    def search_knowledge(self, query: str) -> List[Dict[str, Any]]:
        """
        Search knowledge base for relevant information (backward compatibility method).
        
        Args:
            query: Search query string
        
        Returns:
            List of matching knowledge entries with rock type and content
        """
        results = self.search(query, top_k=10)
        # Transform to match old format
        formatted_results = []
        for result in results:
            formatted_results.append({
                "rock_type": result.get("rock_type", ""),
                "content": result.get("matched_text", ""),
                "relevance": result.get("similarity_score", 0.0)
            })
        return formatted_results
    
    def list_available_rocks(self) -> List[str]:
        """
        Get list of available rock types in knowledge base.
        
        Returns:
            List of rock type names
        """
        rock_types = set()
        for meta in self.metadata:
            rock_type = meta.get("rock_type")
            if rock_type:
                rock_types.add(rock_type)
        return sorted(list(rock_types))


"""Configuration management for the rock restoration AI application."""

import os
from pathlib import Path
from typing import Optional
from dataclasses import dataclass


@dataclass
class Config:
    """Application configuration settings."""
    
    # Paths
    project_root: Path = Path(__file__).parent
    data_dir: Path = project_root / "data"
    knowledge_dir: Path = data_dir / "knowledge"
    images_dir: Path = data_dir / "images"
    rag_dir: Path = project_root / "rag"
    faiss_index_path: Path = rag_dir / "index.faiss"
    faiss_metadata_path: Path = rag_dir / "index_metadata.json"
    
    # RAG settings
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    chunk_size: int = 500
    chunk_overlap: int = 50
    
    # Vision settings
    image_size: tuple[int, int] = (224, 224)
    supported_formats: list[str] = None
    
    # API settings
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # Logging
    log_level: str = "INFO"
    log_file: Optional[str] = None
    
    def __post_init__(self):
        """Initialize default values after dataclass creation."""
        if self.supported_formats is None:
            self.supported_formats = [".jpg", ".jpeg", ".png", ".bmp", ".tiff"]
        
        # Create directories if they don't exist
        self.knowledge_dir.mkdir(parents=True, exist_ok=True)
        self.images_dir.mkdir(parents=True, exist_ok=True)
        self.rag_dir.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def from_env(cls) -> "Config":
        """Create configuration from environment variables."""
        config = cls()
        
        # Override with environment variables if present
        if os.getenv("API_HOST"):
            config.api_host = os.getenv("API_HOST")
        if os.getenv("API_PORT"):
            config.api_port = int(os.getenv("API_PORT"))
        if os.getenv("LOG_LEVEL"):
            config.log_level = os.getenv("LOG_LEVEL")
        if os.getenv("LOG_FILE"):
            config.log_file = os.getenv("LOG_FILE")
        
        return config


# Global configuration instance
config = Config.from_env()


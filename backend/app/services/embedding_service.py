"""Embedding service for generating vector embeddings using local models."""
from typing import List, Optional
import os
from sentence_transformers import SentenceTransformer
from app.config import settings


class EmbeddingService:
    """Service for generating embeddings using local sentence-transformers models."""
    
    def __init__(self):
        """Initialize the embedding service."""
        self.provider = settings.embedding_provider
        self.model_name = settings.embedding_model
        self.model = None
        self._initialized = False
    
    def _ensure_initialized(self):
        """Lazy initialization - only load model when actually needed."""
        if self._initialized:
            return
        
        try:
            # Use a fast, efficient embedding model
            # Options: 'all-MiniLM-L6-v2' (fast, 384 dim), 'all-mpnet-base-v2' (better quality, 768 dim)
            model_name = self.model_name if self.model_name else "all-MiniLM-L6-v2"
            self.model = SentenceTransformer(model_name)
            self._initialized = True
        except Exception as e:
            raise Exception(f"Failed to load embedding model: {str(e)}")
    
    async def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for a single text.
        
        Args:
            text: Text to embed
        
        Returns:
            List of floats representing the embedding vector
        """
        self._ensure_initialized()
        try:
            # SentenceTransformer.encode returns numpy array, convert to list
            embedding = self.model.encode(text, convert_to_numpy=True)
            return embedding.tolist()
        except Exception as e:
            raise Exception(f"Embedding generation failed: {str(e)}")
    
    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts.
        
        Args:
            texts: List of texts to embed
        
        Returns:
            List of embedding vectors
        """
        self._ensure_initialized()
        try:
            # SentenceTransformer supports batch processing natively
            embeddings = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
            return embeddings.tolist()
        except Exception as e:
            raise Exception(f"Batch embedding generation failed: {str(e)}")

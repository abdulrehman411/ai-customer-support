"""Vector store service for ChromaDB operations."""
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings as ChromaSettings
from chromadb import HttpClient, PersistentClient
from app.config import settings
import warnings

# Suppress urllib3 OpenSSL warning
warnings.filterwarnings("ignore", message=".*urllib3.*OpenSSL.*")

# Disable ChromaDB telemetry
import os
os.environ["ANONYMIZED_TELEMETRY"] = "FALSE"


class VectorStore:
    """Service for managing vector storage with ChromaDB."""
    
    def __init__(self):
        """Initialize the vector store."""
        # Use persistent client for local development, REST client for Docker
        try:
            if settings.chroma_host == "localhost" or settings.chroma_host == "127.0.0.1":
                # Local persistent client with telemetry disabled
                self.client = chromadb.PersistentClient(
                    path="./chroma_db",
                    settings=ChromaSettings(anonymized_telemetry=False)
                )
            else:
                # REST client for remote ChromaDB
                self.client = chromadb.HttpClient(
                    host=settings.chroma_host,
                    port=settings.chroma_port,
                    settings=ChromaSettings(anonymized_telemetry=False)
                )
        except Exception:
            # Fallback to persistent client
            self.client = chromadb.PersistentClient(
                path="./chroma_db",
                settings=ChromaSettings(anonymized_telemetry=False)
            )
        self.collection_name = settings.chroma_collection_name
        self.collection = None
        self._ensure_collection()
    
    def _ensure_collection(self):
        """Ensure the collection exists, create if it doesn't."""
        try:
            self.collection = self.client.get_collection(name=self.collection_name)
        except Exception:
            # Collection doesn't exist, create it
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"description": "Support knowledge base embeddings"}
            )
    
    def add_documents(
        self,
        texts: List[str],
        embeddings: List[List[float]],
        metadatas: List[Dict[str, Any]],
        ids: Optional[List[str]] = None
    ):
        """
        Add documents to the vector store.
        
        Args:
            texts: List of text chunks
            embeddings: List of embedding vectors
            metadatas: List of metadata dictionaries
            ids: Optional list of document IDs
        """
        if ids is None:
            import uuid
            ids = [str(uuid.uuid4()) for _ in texts]
        
        # Ensure all lists have the same length
        assert len(texts) == len(embeddings) == len(metadatas) == len(ids)
        
        self.collection.add(
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )
    
    def search(
        self,
        query_embedding: List[float],
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None,
        include: List[str] = ["documents", "metadatas", "distances"]
    ) -> Dict[str, Any]:
        """
        Search for similar documents.
        
        Args:
            query_embedding: Query embedding vector
            n_results: Number of results to return
            where: Optional metadata filter
            include: What to include in results
        
        Returns:
            Dictionary with search results
        """
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where,
            include=include
        )
        
        return results
    
    def hybrid_search(
        self,
        query_embedding: List[float],
        query_text: str,
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Perform hybrid search (vector + keyword).
        
        Args:
            query_embedding: Query embedding vector
            query_text: Query text for keyword matching
            n_results: Number of results to return
            where: Optional metadata filter
        
        Returns:
            Dictionary with search results
        """
        # ChromaDB supports text search via where clauses
        # For true hybrid search, we combine vector search with keyword filtering
        # This is a simplified version - full hybrid search would require
        # combining results from both methods
        
        # First, do vector search
        vector_results = self.search(
            query_embedding=query_embedding,
            n_results=n_results * 2,  # Get more results to filter
            where=where
        )
        
        # Then filter by keyword relevance (simple keyword matching)
        # Extract keywords from query
        keywords = set(query_text.lower().split())
        
        # Score results by keyword matches
        scored_results = []
        for i, doc in enumerate(vector_results.get("documents", [[]])[0]):
            if not doc:
                continue
            
            doc_lower = doc.lower()
            keyword_matches = sum(1 for kw in keywords if kw in doc_lower)
            score = keyword_matches / max(len(keywords), 1)
            
            scored_results.append({
                "document": doc,
                "metadata": vector_results.get("metadatas", [[]])[0][i] if vector_results.get("metadatas") else {},
                "distance": vector_results.get("distances", [[]])[0][i] if vector_results.get("distances") else 1.0,
                "keyword_score": score
            })
        
        # Sort by combined score (lower distance = better, higher keyword_score = better)
        scored_results.sort(key=lambda x: (x["distance"] - x["keyword_score"]))
        
        # Return top n_results
        top_results = scored_results[:n_results]
        
        return {
            "documents": [[r["document"] for r in top_results]],
            "metadatas": [[r["metadata"] for r in top_results]],
            "distances": [[r["distance"] for r in top_results]],
            "ids": [[r["metadata"].get("chunk_id", "") for r in top_results]]
        }
    
    def delete_collection(self):
        """Delete the collection (use with caution)."""
        self.client.delete_collection(name=self.collection_name)
        self.collection = None
    
    def get_collection_info(self) -> Dict[str, Any]:
        """Get information about the collection."""
        count = self.collection.count()
        return {
            "name": self.collection_name,
            "document_count": count
        }


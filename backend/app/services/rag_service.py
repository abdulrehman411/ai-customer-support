"""RAG service for retrieving relevant context with citations."""
from typing import List, Dict, Any
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore
from app.models.reply import Citation


class RAGService:
    """Service for Retrieval-Augmented Generation."""
    
    def __init__(self):
        """Initialize the RAG service."""
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()
    
    async def retrieve(
        self,
        query: str,
        top_k: int = 5,
        use_hybrid: bool = True
    ) -> List[Citation]:
        """
        Retrieve relevant documents for a query.
        
        Args:
            query: Search query
            top_k: Number of results to return
            use_hybrid: Whether to use hybrid search
        
        Returns:
            List of Citation objects
        """
        # Generate query embedding
        query_embedding = await self.embedding_service.embed_text(query)
        
        # Perform search
        if use_hybrid:
            results = self.vector_store.hybrid_search(
                query_embedding=query_embedding,
                query_text=query,
                n_results=top_k
            )
        else:
            results = self.vector_store.search(
                query_embedding=query_embedding,
                n_results=top_k
            )
        
        # Format results as citations
        citations = []
        documents = results.get("documents", [[]])[0] if results.get("documents") else []
        metadatas = results.get("metadatas", [[]])[0] if results.get("metadatas") else []
        distances = results.get("distances", [[]])[0] if results.get("distances") else []
        
        for i, doc in enumerate(documents):
            if not doc:
                continue
            
            metadata = metadatas[i] if i < len(metadatas) else {}
            distance = distances[i] if i < len(distances) else 1.0
            
            # Convert distance to relevance score (lower distance = higher relevance)
            relevance_score = max(0.0, 1.0 - distance)
            
            citation = Citation(
                source=metadata.get("source_document", "Unknown"),
                doc_id=metadata.get("chunk_id", ""),
                content=doc,
                relevance_score=relevance_score,
                section=metadata.get("section"),
                timestamp=metadata.get("uploaded_at")
            )
            citations.append(citation)
        
        return citations
    
    async def retrieve_for_email(self, email_text: str, top_k: int = 5) -> List[Citation]:
        """
        Retrieve relevant context for an email.
        
        Args:
            email_text: Email content
            top_k: Number of results to return
        
        Returns:
            List of Citation objects
        """
        # Extract key information from email for better search
        # Use the email text as the query
        return await self.retrieve(email_text, top_k=top_k, use_hybrid=True)


"""API endpoints for RAG retrieval."""
from fastapi import APIRouter, Query
from typing import List
from app.services.rag_service import RAGService
from app.models.reply import Citation

router = APIRouter(prefix="/retrieve", tags=["retrieve"])

rag_service = RAGService()


@router.post("/", response_model=List[Citation])
async def retrieve_context(
    email_text: str,
    top_k: int = Query(default=5, ge=1, le=20)
):
    """
    Retrieve relevant context for an email.
    
    Args:
        email_text: Email content to search for
        top_k: Number of results to return (1-20)
    
    Returns:
        List of Citation objects
    """
    return await rag_service.retrieve_for_email(email_text, top_k=top_k)


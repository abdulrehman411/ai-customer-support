"""Pydantic models for reply generation."""
from pydantic import BaseModel
from typing import List, Optional


class Citation(BaseModel):
    """Citation model for RAG results."""
    source: str
    doc_id: str
    content: str
    relevance_score: float
    section: Optional[str] = None
    timestamp: Optional[str] = None


class ReplyRequest(BaseModel):
    """Request model for reply generation."""
    email_text: str
    tone: Optional[str] = "friendly"  # friendly, formal, concise, empathetic, technical
    style: Optional[str] = None


class ReplyResponse(BaseModel):
    """Response model for reply generation."""
    draft: str
    confidence: float  # 0.0 to 1.0
    reasoning: str
    citations: List[Citation]
    intent: List[str]
    priority: str
    sentiment: str


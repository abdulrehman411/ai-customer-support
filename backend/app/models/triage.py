"""Pydantic models for triage operations."""
from pydantic import BaseModel
from typing import List, Optional


class TriageRequest(BaseModel):
    """Request model for triage operation."""
    email_text: str


class TriageResponse(BaseModel):
    """Response model for triage operation."""
    intent: List[str]  # Can have multiple intents
    priority: str  # Low, Medium, High, Critical
    sentiment: str  # Positive, Neutral, Negative
    keywords: List[str]
    summary: Optional[str] = None
    confidence: float  # 0.0 to 1.0


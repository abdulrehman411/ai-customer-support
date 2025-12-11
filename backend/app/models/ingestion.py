"""Pydantic models for document ingestion."""
from pydantic import BaseModel
from typing import Optional, List


class IngestionResponse(BaseModel):
    """Response model for document ingestion."""
    document_id: str
    status: str
    chunks_created: int
    message: str
    metadata: Optional[dict] = None


class IngestionStatus(BaseModel):
    """Status of an ingestion operation."""
    document_id: str
    filename: str
    status: str  # uploading, processing, completed, error
    progress: float  # 0.0 to 1.0
    chunks_created: Optional[int] = None
    error_message: Optional[str] = None


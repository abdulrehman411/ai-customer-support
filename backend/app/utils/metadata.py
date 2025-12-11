"""Metadata extraction utilities."""
from typing import Dict, Any
from datetime import datetime
import hashlib


def extract_document_metadata(
    filename: str,
    file_type: str,
    file_size: int,
    content: str = None
) -> Dict[str, Any]:
    """
    Extract metadata from a document.
    
    Args:
        filename: Name of the file
        file_type: Type/extension of the file
        file_size: Size of the file in bytes
        content: Optional content for generating hash
    
    Returns:
        Dictionary of metadata
    """
    metadata = {
        "filename": filename,
        "file_type": file_type,
        "file_size": file_size,
        "uploaded_at": datetime.utcnow().isoformat(),
    }
    
    # Generate content hash if content is provided
    if content:
        content_hash = hashlib.md5(content.encode()).hexdigest()
        metadata["content_hash"] = content_hash
    
    # Extract additional metadata based on file type
    if file_type.lower() in [".csv", ".xls", ".xlsx"]:
        metadata["document_type"] = "support_tickets"
    elif file_type.lower() in [".pdf", ".md", ".html", ".docx"]:
        metadata["document_type"] = "knowledge_base"
    else:
        metadata["document_type"] = "unknown"
    
    return metadata


def create_chunk_metadata(
    chunk_index: int,
    total_chunks: int,
    document_metadata: Dict[str, Any],
    chunk_text: str
) -> Dict[str, Any]:
    """
    Create metadata for a text chunk.
    
    Args:
        chunk_index: Index of this chunk (0-based)
        total_chunks: Total number of chunks
        document_metadata: Metadata from the parent document
        chunk_text: The chunk text content
    
    Returns:
        Dictionary of chunk metadata
    """
    return {
        "chunk_index": chunk_index,
        "total_chunks": total_chunks,
        "chunk_size": len(chunk_text),
        "source_document": document_metadata.get("filename"),
        "document_type": document_metadata.get("document_type"),
        "uploaded_at": document_metadata.get("uploaded_at"),
        "content_hash": document_metadata.get("content_hash"),
    }


"""API endpoints for document ingestion."""
import os
import uuid
import logging
import aiofiles
from fastapi import APIRouter, UploadFile, File, HTTPException, status
from typing import List
from app.services.document_processor import DocumentProcessor
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore
from app.utils.chunking import chunk_text
from app.utils.metadata import extract_document_metadata, create_chunk_metadata
from app.utils.validation import validate_filename, sanitize_filename, ValidationError
from app.models.ingestion import IngestionResponse
from app.config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/ingest", tags=["ingestion"])

# Initialize services
doc_processor = DocumentProcessor()
embedding_service = EmbeddingService()
vector_store = VectorStore()

# Temporary storage for uploads
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/", response_model=IngestionResponse)
async def ingest_document(file: UploadFile = File(...)):
    """
    Upload and ingest a document into the knowledge base.
    
    Args:
        file: Uploaded file (PDF, DOCX, CSV, MD, HTML, etc.)
    
    Returns:
        IngestionResponse with document ID and status
    """
    try:
        # Validate filename
        if not file.filename:
            raise ValidationError("Filename is required")
        
        filename = validate_filename(file.filename, max_length=settings.max_file_name_length)
        
        # Validate file type
        file_ext = os.path.splitext(filename)[1].lower()
        if file_ext not in settings.allowed_file_types:
            logger.warning(f"Unsupported file type: {file_ext}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type {file_ext} not supported. Allowed types: {', '.join(settings.allowed_file_types)}"
            )
        
        # Validate file size
        file_content = await file.read()
        if len(file_content) > settings.max_upload_size:
            logger.warning(f"File size exceeds limit: {len(file_content)} > {settings.max_upload_size}")
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File size exceeds maximum allowed size of {settings.max_upload_size / 1024 / 1024:.1f}MB"
            )
        
        if len(file_content) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File is empty"
            )
        
        # Save file temporarily
        document_id = str(uuid.uuid4())
        sanitized_filename = sanitize_filename(filename)
        file_path = os.path.join(UPLOAD_DIR, f"{document_id}_{sanitized_filename}")
        
        logger.info(f"Ingesting document: {document_id} ({len(file_content)} bytes)")
        
        async with aiofiles.open(file_path, "wb") as f:
            await f.write(file_content)
        
    except ValidationError as e:
        logger.error(f"Validation error during ingestion: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during file upload: {str(e)}", exc_info=True)
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception as cleanup_error:
                logger.error(f"Failed to cleanup file: {cleanup_error}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error uploading file"
        )
    
    try:
        # Process document
        content, doc_metadata = doc_processor.process_file(file_path, file.filename)
        
        if not doc_metadata.get("success", False):
            raise HTTPException(
                status_code=500,
                detail=f"Failed to process document: {doc_metadata.get('error', 'Unknown error')}"
            )
        
        # Extract document metadata
        full_metadata = extract_document_metadata(
            filename=file.filename,
            file_type=file_ext,
            file_size=len(file_content),
            content=content
        )
        
        # Chunk the content
        chunks = chunk_text(content, chunk_size=1000, chunk_overlap=100)
        
        # Generate embeddings
        embeddings = await embedding_service.embed_batch(chunks)
        
        # Prepare metadata for each chunk
        chunk_metadatas = []
        chunk_ids = []
        for i, chunk in enumerate(chunks):
            chunk_meta = create_chunk_metadata(
                chunk_index=i,
                total_chunks=len(chunks),
                document_metadata=full_metadata,
                chunk_text=chunk
            )
            chunk_meta["chunk_id"] = f"{document_id}_chunk_{i}"
            chunk_meta["document_id"] = document_id
            chunk_metadatas.append(chunk_meta)
            chunk_ids.append(chunk_meta["chunk_id"])
        
        # Store in vector database
        vector_store.add_documents(
            texts=chunks,
            embeddings=embeddings,
            metadatas=chunk_metadatas,
            ids=chunk_ids
        )
        
        # Clean up temporary file
        os.remove(file_path)
        
        return IngestionResponse(
            document_id=document_id,
            status="completed",
            chunks_created=len(chunks),
            message=f"Successfully ingested {file.filename}",
            metadata=full_metadata
        )
        
    except Exception as e:
        # Clean up on error
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"Error ingesting document: {str(e)}")


@router.post("/batch")
async def ingest_batch(files: List[UploadFile] = File(...)):
    """
    Upload and ingest multiple documents.
    
    Args:
        files: List of uploaded files
    
    Returns:
        List of IngestionResponse objects
    """
    results = []
    for file in files:
        try:
            result = await ingest_document(file)
            results.append(result)
        except Exception as e:
            results.append({
                "document_id": None,
                "status": "error",
                "chunks_created": 0,
                "message": f"Error processing {file.filename}: {str(e)}",
                "metadata": None
            })
    
    return results


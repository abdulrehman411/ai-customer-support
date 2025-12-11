"""Text chunking utilities for document processing."""
import re
from typing import List


def chunk_text(
    text: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 100,
    min_chunk_size: int = 200
) -> List[str]:
    """
    Split text into semantic chunks with overlap.
    
    Args:
        text: Input text to chunk
        chunk_size: Target size for each chunk (characters)
        chunk_overlap: Number of characters to overlap between chunks
        min_chunk_size: Minimum size for a chunk (prevents tiny chunks)
    
    Returns:
        List of text chunks
    """
    if not text or len(text.strip()) == 0:
        return []
    
    # Clean the text
    text = text.strip()
    
    # Split by sentences first (try to keep sentences intact)
    sentences = re.split(r'(?<=[.!?])\s+', text)
    
    chunks = []
    current_chunk = []
    current_length = 0
    
    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
        
        sentence_length = len(sentence)
        
        # If adding this sentence would exceed chunk_size, finalize current chunk
        if current_length + sentence_length > chunk_size and current_chunk:
            chunk_text = ' '.join(current_chunk)
            if len(chunk_text) >= min_chunk_size:
                chunks.append(chunk_text)
            
            # Start new chunk with overlap
            if chunk_overlap > 0:
                # Take last few sentences for overlap
                overlap_text = ' '.join(current_chunk[-3:])  # Last 3 sentences
                if len(overlap_text) > chunk_overlap:
                    overlap_text = overlap_text[-chunk_overlap:]
                current_chunk = [overlap_text] if overlap_text else []
                current_length = len(overlap_text)
            else:
                current_chunk = []
                current_length = 0
        
        current_chunk.append(sentence)
        current_length += sentence_length + 1  # +1 for space
    
    # Add the last chunk if it exists
    if current_chunk:
        chunk_text = ' '.join(current_chunk)
        if len(chunk_text) >= min_chunk_size:
            chunks.append(chunk_text)
    
    # If no chunks were created (text was too short), return the whole text
    if not chunks:
        chunks = [text]
    
    return chunks


def chunk_by_paragraphs(text: str, max_chunk_size: int = 1000) -> List[str]:
    """
    Chunk text by paragraphs, respecting max_chunk_size.
    
    Args:
        text: Input text to chunk
        max_chunk_size: Maximum size for each chunk
    
    Returns:
        List of text chunks
    """
    paragraphs = text.split('\n\n')
    chunks = []
    current_chunk = []
    current_length = 0
    
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
        
        para_length = len(para)
        
        if current_length + para_length > max_chunk_size and current_chunk:
            chunks.append('\n\n'.join(current_chunk))
            current_chunk = [para]
            current_length = para_length
        else:
            current_chunk.append(para)
            current_length += para_length + 2  # +2 for \n\n
    
    if current_chunk:
        chunks.append('\n\n'.join(current_chunk))
    
    return chunks if chunks else [text]


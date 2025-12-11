"""Document processing service for multiple file formats."""
import os
import pandas as pd
from typing import Tuple, Dict, Any
from pathlib import Path
import PyPDF2
from docx import Document
from bs4 import BeautifulSoup
import markdown


class DocumentProcessor:
    """Process various document formats and extract text content."""
    
    @staticmethod
    def process_file(file_path: str, filename: str) -> Tuple[str, Dict[str, Any]]:
        """
        Process a file and extract text content with metadata.
        
        Args:
            file_path: Path to the file
            filename: Original filename
        
        Returns:
            Tuple of (text_content, metadata)
        """
        file_ext = Path(filename).suffix.lower()
        file_size = os.path.getsize(file_path)
        
        metadata = {
            "filename": filename,
            "file_type": file_ext,
            "file_size": file_size,
        }
        
        try:
            if file_ext == ".pdf":
                content = DocumentProcessor._process_pdf(file_path)
            elif file_ext in [".docx"]:
                content = DocumentProcessor._process_docx(file_path)
            elif file_ext in [".csv", ".xls", ".xlsx"]:
                content = DocumentProcessor._process_csv(file_path)
            elif file_ext == ".md":
                content = DocumentProcessor._process_markdown(file_path)
            elif file_ext in [".html", ".htm"]:
                content = DocumentProcessor._process_html(file_path)
            elif file_ext == ".txt":
                content = DocumentProcessor._process_text(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_ext}")
            
            metadata["content_length"] = len(content)
            metadata["success"] = True
            
            return content, metadata
            
        except Exception as e:
            metadata["success"] = False
            metadata["error"] = str(e)
            raise
    
    @staticmethod
    def _process_pdf(file_path: str) -> str:
        """Extract text from PDF file."""
        text_parts = []
        with open(file_path, "rb") as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)
        return "\n\n".join(text_parts)
    
    @staticmethod
    def _process_docx(file_path: str) -> str:
        """Extract text from DOCX file."""
        doc = Document(file_path)
        paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
        return "\n\n".join(paragraphs)
    
    @staticmethod
    def _process_csv(file_path: str) -> str:
        """Extract text from CSV/Excel file."""
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext == ".csv":
            df = pd.read_csv(file_path)
        else:  # .xls or .xlsx
            df = pd.read_excel(file_path)
        
        # Convert DataFrame to text representation
        # Combine all columns into a readable format
        text_parts = []
        for idx, row in df.iterrows():
            row_text = " | ".join([f"{col}: {val}" for col, val in row.items() if pd.notna(val)])
            if row_text:
                text_parts.append(row_text)
        
        return "\n".join(text_parts)
    
    @staticmethod
    def _process_markdown(file_path: str) -> str:
        """Extract text from Markdown file."""
        with open(file_path, "r", encoding="utf-8") as file:
            content = file.read()
        # Convert markdown to plain text (remove formatting)
        html = markdown.markdown(content)
        soup = BeautifulSoup(html, "html.parser")
        return soup.get_text(separator="\n\n")
    
    @staticmethod
    def _process_html(file_path: str) -> str:
        """Extract text from HTML file."""
        with open(file_path, "r", encoding="utf-8") as file:
            content = file.read()
        soup = BeautifulSoup(content, "html.parser")
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        return soup.get_text(separator="\n\n")
    
    @staticmethod
    def _process_text(file_path: str) -> str:
        """Extract text from plain text file."""
        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()


"""Configuration management for the application."""
import os
from pathlib import Path
from typing import Optional
from pydantic import BaseModel, Field, field_validator
from dotenv import load_dotenv, find_dotenv

# Find and load .env file - look in backend directory and parent directories
env_path = find_dotenv()
if not env_path:
    # If not found, try explicitly in backend directory
    backend_dir = Path(__file__).parent.parent
    env_file = backend_dir / ".env"
    if env_file.exists():
        env_path = str(env_file)

if env_path:
    load_dotenv(env_path, override=True)
else:
    # Still try to load, it will search from current directory
    load_dotenv(override=True)


class Settings(BaseModel):
    """Application settings loaded from environment variables."""
    
    # API Keys
    groq_api_key: Optional[str] = None
    
    # LLM Configuration
    llm_provider: str = "groq"  # groq
    llm_model: str = "llama-3.1-8b-instant"
    
    # Embedding Configuration (using local sentence-transformers)
    embedding_provider: str = "local"  # local (sentence-transformers)
    embedding_model: str = "all-MiniLM-L6-v2"  # Fast, efficient model (384 dimensions)
    
    # ChromaDB Configuration
    chroma_host: str = "localhost"
    chroma_port: int = 8000
    chroma_collection_name: str = "support_knowledge_base"
    chroma_timeout: int = 30  # seconds
    
    # Application Configuration
    app_name: str = "AI Customer Support Inbox"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # CORS Configuration
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000", "http://localhost:3001"]
    
    # File Upload Configuration
    max_upload_size: int = 50 * 1024 * 1024  # 50MB
    allowed_file_types: list[str] = [".pdf", ".docx", ".csv", ".md", ".html", ".txt", ".xls", ".xlsx"]
    max_file_name_length: int = 255
    
    # Validation Configuration
    min_email_length: int = 5
    max_email_length: int = 255
    min_text_length: int = 1
    max_text_length: int = 100000
    
    # Rate Limiting
    rate_limit_requests_per_minute: int = 100
    rate_limit_upload_per_minute: int = 20
    
    # SMTP Configuration
    smtp_host: Optional[str] = None
    smtp_port: int = 587
    smtp_username: Optional[str] = None
    smtp_password: Optional[str] = None
    smtp_from_email: Optional[str] = None
    smtp_from_name: Optional[str] = "AI Customer Support"
    smtp_use_tls: bool = True
    smtp_timeout: int = 30
    
    # Security Configuration
    request_timeout: int = 30
    max_concurrent_uploads: int = 10
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    @field_validator('max_upload_size')
    @classmethod
    def validate_upload_size(cls, v):
        """Validate upload size is reasonable."""
        if v < 1024:  # At least 1KB
            raise ValueError('max_upload_size must be at least 1024 bytes')
        if v > 1024 * 1024 * 1024:  # No more than 1GB
            raise ValueError('max_upload_size cannot exceed 1GB')
        return v
    
    @field_validator('rate_limit_requests_per_minute')
    @classmethod
    def validate_rate_limit(cls, v):
        """Validate rate limit is positive."""
        if v < 1:
            raise ValueError('rate_limit_requests_per_minute must be at least 1')
        return v
    
    @classmethod
    def load_from_env(cls):
        """Load settings from environment variables."""
        return cls(
            groq_api_key=os.getenv("GROQ_API_KEY"),
            llm_provider=os.getenv("LLM_PROVIDER", "groq"),
            llm_model=os.getenv("LLM_MODEL", "llama-3.1-8b-instant"),
            embedding_provider=os.getenv("EMBEDDING_PROVIDER", "local"),
            embedding_model=os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2"),
            chroma_host=os.getenv("CHROMA_HOST", "localhost"),
            chroma_port=int(os.getenv("CHROMA_PORT", "8000")),
            chroma_collection_name=os.getenv("CHROMA_COLLECTION_NAME", "support_knowledge_base"),
            chroma_timeout=int(os.getenv("CHROMA_TIMEOUT", "30")),
            debug=os.getenv("DEBUG", "false").lower() == "true",
            rate_limit_requests_per_minute=int(os.getenv("RATE_LIMIT_RPM", "100")),
            rate_limit_upload_per_minute=int(os.getenv("RATE_LIMIT_UPLOAD_RPM", "20")),
            request_timeout=int(os.getenv("REQUEST_TIMEOUT", "30")),
            smtp_host=os.getenv("SMTP_HOST"),
            smtp_port=int(os.getenv("SMTP_PORT", "587")),
            smtp_username=os.getenv("SMTP_USERNAME"),
            smtp_password=os.getenv("SMTP_PASSWORD"),
            smtp_from_email=os.getenv("SMTP_FROM_EMAIL"),
            smtp_from_name=os.getenv("SMTP_FROM_NAME", "AI Customer Support"),
            smtp_use_tls=os.getenv("SMTP_USE_TLS", "true").lower() == "true",
            smtp_timeout=int(os.getenv("SMTP_TIMEOUT", "30")),
        )


settings = Settings.load_from_env()

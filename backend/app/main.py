"""Main FastAPI application."""
import warnings
import os
import sys
import logging
from datetime import datetime
from typing import Any
from contextlib import asynccontextmanager

# Suppress urllib3 OpenSSL warning (harmless, just a compatibility notice)
warnings.filterwarnings("ignore", message=".*urllib3.*OpenSSL.*")
warnings.filterwarnings("ignore", category=UserWarning, module="urllib3")

# Disable ChromaDB telemetry
os.environ["ANONYMIZED_TELEMETRY"] = "FALSE"

# Configure comprehensive logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('logs/app.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

# Suppress ChromaDB telemetry errors
logging.getLogger("chromadb").setLevel(logging.ERROR)
logging.getLogger("urllib3").setLevel(logging.WARNING)

# Redirect stderr to suppress telemetry errors during import
class SuppressTelemetryErrors:
    def write(self, message):
        if "telemetry" not in message.lower() and "ClientStartEvent" not in message:
            sys.__stderr__.write(message)
    
    def flush(self):
        sys.__stderr__.flush()

# Only suppress during imports, restore after
_original_stderr = sys.stderr

# Temporarily suppress stderr during imports to hide telemetry errors
sys.stderr = SuppressTelemetryErrors()

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from app.config import settings
from app.api import ingestion, triage, retrieve, reply, export, send_email
from app.middleware.rate_limiter import rate_limit_middleware
from app.middleware.security_headers import security_headers_middleware

# Restore original stderr after imports
sys.stderr = _original_stderr

logger.info(f"Starting {settings.app_name} v{settings.app_version}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application startup and shutdown."""
    logger.info("Application startup")
    # Create logs directory if it doesn't exist
    os.makedirs("logs", exist_ok=True)
    yield
    logger.info("Application shutdown")

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI Customer Support Inbox API",
    lifespan=lifespan
)

# Configure CORS with security headers
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add security headers middleware
app.middleware("http")(security_headers_middleware)

# Add rate limiting middleware
app.middleware("http")(rate_limit_middleware)

# Error handling middleware
@app.middleware("http")
async def error_handling_middleware(request: Request, call_next):
    """Middleware for comprehensive error handling and logging."""
    start_time = datetime.utcnow()
    
    try:
        response = await call_next(request)
        process_time = (datetime.utcnow() - start_time).total_seconds()
        
        # Log successful requests
        logger.info(
            f"{request.method} {request.url.path} - "
            f"Status: {response.status_code} - "
            f"Duration: {process_time:.3f}s"
        )
        
        response.headers["X-Process-Time"] = str(process_time)
        return response
    
    except Exception as exc:
        process_time = (datetime.utcnow() - start_time).total_seconds()
        logger.error(
            f"{request.method} {request.url.path} - "
            f"Error: {str(exc)} - "
            f"Duration: {process_time:.3f}s",
            exc_info=True
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "detail": "Internal server error",
                "type": type(exc).__name__
            }
        )

# Global exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors with detailed logging."""
    logger.warning(
        f"Validation error on {request.method} {request.url.path}: {exc.errors()}"
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": exc.errors(),
            "body": exc.body if hasattr(exc, 'body') else None
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle all unhandled exceptions."""
    logger.error(
        f"Unhandled exception on {request.method} {request.url.path}: {str(exc)}",
        exc_info=True
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"}
    )

# Include routers
app.include_router(ingestion.router)
app.include_router(triage.router)
app.include_router(retrieve.router)
app.include_router(reply.router)
app.include_router(export.router)
app.include_router(send_email.router)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "AI Customer Support Inbox API",
        "version": settings.app_version,
        "docs": "/docs"
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


@app.get("/health/llm")
async def health_llm():
    """Check LLM service health and configuration."""
    from app.services.llm_service import LLMService
    
    health_info: dict[str, Any] = {
        "llm_provider": settings.llm_provider,
        "llm_model": settings.llm_model,
        "api_key_configured": bool(settings.groq_api_key or os.getenv("GROQ_API_KEY")),
    }
    
    # Try to initialize the service
    try:
        llm_service = LLMService()
        # Try a simple test call
        test_response = await llm_service.generate(
            prompt="Say 'OK' if you can read this.",
            max_tokens=10
        )
        health_info["test_successful"] = True
        health_info["test_response"] = test_response[:50]  # First 50 chars
        health_info["status"] = "healthy"
        logger.info("LLM health check passed")
    except Exception as e:
        health_info["test_successful"] = False
        health_info["error"] = str(e)
        health_info["status"] = "unhealthy"
        logger.error(f"LLM health check failed: {str(e)}", exc_info=True)
    
    return health_info


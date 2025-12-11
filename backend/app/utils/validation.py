"""Input validation utilities."""
import re
from typing import Optional
from fastapi import HTTPException, status


class ValidationError(ValueError):
    """Custom validation error."""
    pass


def validate_email(email: str, max_length: int = 255) -> str:
    """Validate email address."""
    if not email or not isinstance(email, str):
        raise ValidationError("Email must be a non-empty string")
    
    email = email.strip()
    
    if len(email) > max_length:
        raise ValidationError(f"Email exceeds maximum length of {max_length}")
    
    # Basic email validation using regex
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, email):
        raise ValidationError("Invalid email format")
    
    return email


def validate_text(text: str, min_length: int = 1, max_length: int = 100000) -> str:
    """Validate text input."""
    if not isinstance(text, str):
        raise ValidationError("Text must be a string")
    
    text = text.strip()
    
    if len(text) < min_length:
        raise ValidationError(f"Text must be at least {min_length} character(s)")
    
    if len(text) > max_length:
        raise ValidationError(f"Text exceeds maximum length of {max_length}")
    
    return text


def validate_filename(filename: str, max_length: int = 255, allowed_extensions: Optional[list[str]] = None) -> str:
    """Validate filename."""
    if not filename or not isinstance(filename, str):
        raise ValidationError("Filename must be a non-empty string")
    
    filename = filename.strip()
    
    if len(filename) > max_length:
        raise ValidationError(f"Filename exceeds maximum length of {max_length}")
    
    # Check for dangerous characters
    dangerous_chars = ['/', '\\', '\x00', '\n', '\r']
    if any(char in filename for char in dangerous_chars):
        raise ValidationError("Filename contains invalid characters")
    
    # Validate extension if provided
    if allowed_extensions:
        ext = ''.join([p for p in filename.split('.')[1:]])
        ext = f".{ext.lower()}" if ext else ""
        
        if ext and ext not in allowed_extensions:
            raise ValidationError(f"File extension {ext} not allowed. Allowed: {allowed_extensions}")
    
    return filename


def validate_url(url: str, max_length: int = 2048) -> str:
    """Validate URL."""
    if not url or not isinstance(url, str):
        raise ValidationError("URL must be a non-empty string")
    
    url = url.strip()
    
    if len(url) > max_length:
        raise ValidationError(f"URL exceeds maximum length of {max_length}")
    
    # Basic URL validation
    url_pattern = r'^https?://[^\s/$.?#].[^\s]*$'
    if not re.match(url_pattern, url, re.IGNORECASE):
        raise ValidationError("Invalid URL format")
    
    return url


def validate_integer(value: int, min_value: Optional[int] = None, max_value: Optional[int] = None) -> int:
    """Validate integer value."""
    if not isinstance(value, int):
        raise ValidationError("Value must be an integer")
    
    if min_value is not None and value < min_value:
        raise ValidationError(f"Value must be at least {min_value}")
    
    if max_value is not None and value > max_value:
        raise ValidationError(f"Value must be at most {max_value}")
    
    return value


def sanitize_filename(filename: str) -> str:
    """Sanitize filename by removing/replacing dangerous characters."""
    # Replace dangerous characters with underscore
    dangerous_chars = ['/', '\\', '\x00', '\n', '\r', '\t', ':', '*', '?', '"', '<', '>', '|']
    sanitized = filename
    for char in dangerous_chars:
        sanitized = sanitized.replace(char, '_')
    
    # Remove leading/trailing dots and spaces
    sanitized = sanitized.strip('. ')
    
    # Ensure it's not empty
    if not sanitized:
        sanitized = "file"
    
    return sanitized

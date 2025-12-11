"""Rate limiting middleware for API protection."""
import time
from collections import defaultdict
from typing import Optional
from fastapi import Request, status
from fastapi.responses import JSONResponse


class RateLimiter:
    """Simple in-memory rate limiter."""
    
    def __init__(self, requests_per_minute: int = 60, cleanup_interval: int = 3600):
        self.requests_per_minute = requests_per_minute
        self.cleanup_interval = cleanup_interval
        self.requests: dict[str, list[float]] = defaultdict(list)
        self.last_cleanup = time.time()
    
    def _cleanup_old_entries(self):
        """Remove old entries to prevent memory leaks."""
        current_time = time.time()
        if current_time - self.last_cleanup > self.cleanup_interval:
            cutoff_time = current_time - 60
            for client_id in list(self.requests.keys()):
                self.requests[client_id] = [
                    t for t in self.requests[client_id] if t > cutoff_time
                ]
                if not self.requests[client_id]:
                    del self.requests[client_id]
            self.last_cleanup = current_time
    
    def is_allowed(self, client_id: str) -> tuple[bool, dict]:
        """Check if request is allowed and return metadata."""
        self._cleanup_old_entries()
        
        current_time = time.time()
        cutoff_time = current_time - 60
        
        # Keep only requests within the last minute
        self.requests[client_id] = [
            t for t in self.requests[client_id] if t > cutoff_time
        ]
        
        request_count = len(self.requests[client_id])
        
        if request_count >= self.requests_per_minute:
            return False, {
                "limit": self.requests_per_minute,
                "current": request_count,
                "reset_after": 60 - (current_time - self.requests[client_id][0])
            }
        
        self.requests[client_id].append(current_time)
        return True, {
            "limit": self.requests_per_minute,
            "current": request_count + 1,
            "remaining": self.requests_per_minute - (request_count + 1)
        }


# Global rate limiter instance
rate_limiter = RateLimiter(requests_per_minute=100)


async def rate_limit_middleware(request: Request, call_next):
    """Middleware for rate limiting."""
    # Get client IP, considering reverse proxies
    client_ip = request.headers.get("x-forwarded-for", request.client.host if request.client else "unknown")
    if "," in client_ip:
        client_ip = client_ip.split(",")[0].strip()
    
    # Check rate limit
    allowed, metadata = rate_limiter.is_allowed(client_ip)
    
    if not allowed:
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={
                "detail": "Rate limit exceeded",
                "limit": metadata["limit"],
                "current": metadata["current"],
                "reset_after_seconds": metadata["reset_after"]
            },
            headers={
                "Retry-After": str(int(metadata["reset_after"])),
                "X-RateLimit-Limit": str(metadata["limit"]),
                "X-RateLimit-Remaining": str(0),
            }
        )
    
    response = await call_next(request)
    
    # Add rate limit headers to response
    response.headers["X-RateLimit-Limit"] = str(metadata["limit"])
    response.headers["X-RateLimit-Remaining"] = str(metadata["remaining"])
    
    return response

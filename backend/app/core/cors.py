"""
CORS utilities and configuration helpers
"""
from typing import List, Optional
from fastapi import Request
from fastapi.responses import JSONResponse
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


def get_allowed_origins() -> List[str]:
    """
    Get the list of allowed CORS origins based on configuration
    """
    # Use configured origins if available
    if settings.BACKEND_CORS_ORIGINS:
        if isinstance(settings.BACKEND_CORS_ORIGINS, str):
            origins = [origin.strip() for origin in settings.BACKEND_CORS_ORIGINS.split(",")]
        else:
            origins = list(settings.BACKEND_CORS_ORIGINS)
    else:
        # Default development origins
        origins = [
            "http://localhost",
            "http://localhost:3000",  # React dev server
            "http://localhost:3001",  # Alternative React port
            "http://localhost:8000",  # Backend API
            "http://localhost:8080",  # Alternative frontend port
            "http://127.0.0.1:3000",
            "http://127.0.0.1:3001", 
            "http://127.0.0.1:8000",
            "http://127.0.0.1:8080",
            "https://localhost",
            "https://localhost:3000",
            "https://localhost:3001",
            "https://localhost:8000",
            "https://localhost:8080",
        ]
    
    # Add wildcard for development mode
    if settings.DEBUG:
        origins.append("*")
    
    return origins


def is_origin_allowed(origin: Optional[str], allowed_origins: Optional[List[str]] = None) -> bool:
    """
    Check if an origin is allowed for CORS
    
    Args:
        origin: The origin to check
        allowed_origins: List of allowed origins (uses default if not provided)
        
    Returns:
        True if origin is allowed, False otherwise
    """
    if not origin:
        return True  # No origin header is allowed (same-origin requests)
    
    if allowed_origins is None:
        allowed_origins = get_allowed_origins()
    
    # Check for wildcard
    if "*" in allowed_origins:
        return True
    
    # Direct match
    if origin in allowed_origins:
        return True
    
    # Check if origin starts with any allowed origin (for subdomains)
    for allowed in allowed_origins:
        if allowed != "*" and origin.startswith(allowed):
            return True
    
    return False


def create_cors_headers(origin: Optional[str] = None) -> dict:
    """
    Create CORS headers for a response
    
    Args:
        origin: The request origin
        
    Returns:
        Dictionary of CORS headers
    """
    headers = {
        "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, PATCH, OPTIONS, HEAD",
        "Access-Control-Allow-Headers": "Accept, Accept-Language, Content-Language, Content-Type, Authorization, X-Requested-With, X-CSRF-Token, X-Correlation-ID, X-Request-ID, X-API-Key, User-Agent, Origin, Referer, Cache-Control, Pragma, Expires",
        "Access-Control-Expose-Headers": "Content-Type, Content-Length, X-Process-Time, X-Request-ID, X-Correlation-ID, X-RateLimit-Limit, X-RateLimit-Remaining, X-RateLimit-Reset, Location, ETag, Cache-Control, Last-Modified",
        "Access-Control-Max-Age": str(settings.CORS_MAX_AGE),
    }
    
    if settings.CORS_ALLOW_CREDENTIALS:
        headers["Access-Control-Allow-Credentials"] = "true"
    
    # Set specific origin if allowed
    if origin and is_origin_allowed(origin):
        headers["Access-Control-Allow-Origin"] = origin
    elif "*" in get_allowed_origins():
        headers["Access-Control-Allow-Origin"] = "*"
    
    return headers


async def handle_preflight(request: Request) -> JSONResponse:
    """
    Handle CORS preflight requests
    
    Args:
        request: The incoming request
        
    Returns:
        JSONResponse with appropriate CORS headers
    """
    origin = request.headers.get("origin")
    
    if not is_origin_allowed(origin):
        logger.warning(f"CORS preflight rejected for origin: {origin}")
        return JSONResponse(
            status_code=403,
            content={"detail": "Origin not allowed"}
        )
    
    headers = create_cors_headers(origin)
    
    return JSONResponse(
        status_code=200,
        content={"status": "ok"},
        headers=headers
    )


def validate_websocket_origin(origin: Optional[str]) -> bool:
    """
    Validate WebSocket connection origin
    
    Args:
        origin: The WebSocket connection origin
        
    Returns:
        True if origin is allowed, False otherwise
    """
    # WebSockets from same origin don't send origin header
    if not origin:
        return True
    
    # Use same logic as HTTP CORS
    return is_origin_allowed(origin)
"""
Rate limiting configuration and utilities
"""
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from fastapi import Request, HTTPException
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from limits import RateLimitItemPerMinute, RateLimitItemPerHour, RateLimitItemPerDay
import logging

from app.core.config import settings
from app.services.redis_service import redis_service

logger = logging.getLogger(__name__)


def get_client_identifier(request: Request) -> str:
    """
    Get a unique identifier for the client making the request.
    Uses authenticated user ID if available, otherwise falls back to IP address.
    """
    # Check if request has user attribute (set by authentication)
    if hasattr(request.state, "user") and request.state.user:
        return f"user:{request.state.user.id}"
    
    # Fall back to IP address
    return f"ip:{get_remote_address(request)}"


def get_rate_limit_key_func(request: Request) -> str:
    """
    Generate rate limit key based on endpoint and client identifier.
    """
    client_id = get_client_identifier(request)
    endpoint = request.url.path
    return f"rate_limit:{endpoint}:{client_id}"


# Create limiter with Redis storage
def get_redis_storage_uri():
    """Get Redis storage URI with optional password"""
    if settings.REDIS_PASSWORD:
        return f"redis://:{settings.REDIS_PASSWORD}@{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}"
    else:
        return f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}"

limiter = Limiter(
    key_func=get_client_identifier,
    storage_uri=get_redis_storage_uri(),
    strategy="fixed-window-elastic-expiry"
)


# Define rate limit tiers
RATE_LIMIT_TIERS = {
    "anonymous": {
        "search": "10/minute;50/hour;100/day",
        "public": "5/minute;20/hour;50/day",
        "default": "30/minute;500/hour;2000/day"
    },
    "authenticated": {
        "search": "30/minute;200/hour;1000/day",
        "public": "20/minute;100/hour;500/day",
        "default": "60/minute;1000/hour;10000/day"
    },
    "premium": {
        "search": "60/minute;500/hour;5000/day",
        "public": "50/minute;300/hour;2000/day",
        "default": "120/minute;2000/hour;20000/day"
    },
    "admin": {
        # Admin users have much higher limits
        "search": "1000/minute;10000/hour;100000/day",
        "public": "1000/minute;10000/hour;100000/day",
        "default": "1000/minute;10000/hour;100000/day"
    }
}


async def get_user_tier(request: Request) -> str:
    """
    Determine the user's rate limit tier based on authentication and subscription status.
    """
    if not hasattr(request.state, "user") or not request.state.user:
        return "anonymous"
    
    user = request.state.user
    
    # Check if admin
    if user.is_superuser:
        return "admin"
    
    # Check if premium (you can extend this based on subscription model)
    if hasattr(user, "is_premium") and user.is_premium:
        return "premium"
    
    return "authenticated"


def get_endpoint_category(path: str) -> str:
    """
    Categorize endpoint for rate limiting purposes.
    """
    if "/search" in path:
        return "search"
    elif "/public" in path:
        return "public"
    else:
        return "default"


async def check_rate_limit(request: Request) -> Optional[Dict[str, Any]]:
    """
    Check if request exceeds rate limit and return limit info.
    """
    client_id = get_client_identifier(request)
    endpoint_category = get_endpoint_category(request.url.path)
    user_tier = await get_user_tier(request)
    
    # Get limits for this tier and endpoint
    limits_str = RATE_LIMIT_TIERS[user_tier][endpoint_category]
    
    # Parse limits
    limits = []
    for limit in limits_str.split(";"):
        count, period = limit.split("/")
        count = int(count)
        
        if period == "minute":
            limits.append((count, 60, "minute"))
        elif period == "hour":
            limits.append((count, 3600, "hour"))
        elif period == "day":
            limits.append((count, 86400, "day"))
    
    # Check each limit
    current_time = datetime.utcnow()
    rate_limit_info = {
        "tier": user_tier,
        "limits": {},
        "remaining": {},
        "reset": {}
    }
    
    for count, seconds, period in limits:
        key = f"rate_limit:{endpoint_category}:{period}:{client_id}"
        
        try:
            # Get current count from Redis
            current_count = await redis_service.redis.get(key)
            current_count = int(current_count) if current_count else 0
            
            if current_count >= count:
                # Rate limit exceeded
                reset_time = await redis_service.redis.ttl(key)
                raise HTTPException(
                    status_code=429,
                    detail={
                        "error": "Rate limit exceeded",
                        "limit": count,
                        "period": period,
                        "reset_in_seconds": reset_time,
                        "tier": user_tier
                    },
                    headers={
                        "X-RateLimit-Limit": str(count),
                        "X-RateLimit-Remaining": "0",
                        "X-RateLimit-Reset": str(int(current_time.timestamp()) + reset_time),
                        "Retry-After": str(reset_time)
                    }
                )
            
            # Increment counter
            pipe = redis_service.redis.pipeline()
            pipe.incr(key)
            pipe.expire(key, seconds)
            await pipe.execute()
            
            # Store rate limit info
            rate_limit_info["limits"][period] = count
            rate_limit_info["remaining"][period] = count - current_count - 1
            rate_limit_info["reset"][period] = int(current_time.timestamp()) + seconds
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Rate limit check error: {e}")
    
    return rate_limit_info


async def get_rate_limit_status(request: Request) -> Dict[str, Any]:
    """
    Get current rate limit status for the user without incrementing counters.
    """
    client_id = get_client_identifier(request)
    endpoint_category = get_endpoint_category(request.url.path)
    user_tier = await get_user_tier(request)
    
    # Get limits for this tier and endpoint
    limits_str = RATE_LIMIT_TIERS[user_tier][endpoint_category]
    
    status = {
        "tier": user_tier,
        "endpoint_category": endpoint_category,
        "limits": {}
    }
    
    # Parse and check each limit
    for limit in limits_str.split(";"):
        count, period = limit.split("/")
        count = int(count)
        
        key = f"rate_limit:{endpoint_category}:{period}:{client_id}"
        current_count = await redis_service.redis.get(key)
        current_count = int(current_count) if current_count else 0
        ttl = await redis_service.redis.ttl(key)
        
        status["limits"][period] = {
            "limit": count,
            "used": current_count,
            "remaining": max(0, count - current_count),
            "reset_in_seconds": ttl if ttl > 0 else 0
        }
    
    return status


# Custom rate limit decorators for different endpoint types
def rate_limit_search(func):
    """Rate limit decorator for search endpoints"""
    async def wrapper(request: Request, *args, **kwargs):
        await check_rate_limit(request)
        return await func(request, *args, **kwargs)
    return wrapper


def rate_limit_public(func):
    """Rate limit decorator for public endpoints"""
    async def wrapper(request: Request, *args, **kwargs):
        await check_rate_limit(request)
        return await func(request, *args, **kwargs)
    return wrapper


# Middleware for adding rate limit headers to responses
async def add_rate_limit_headers(request: Request, call_next):
    """Add rate limit information to response headers."""
    response = await call_next(request)
    
    # Skip if error response
    if response.status_code >= 400:
        return response
    
    try:
        # Get rate limit status
        status = await get_rate_limit_status(request)
        
        # Add headers for the most restrictive limit
        most_restrictive = None
        min_remaining = float('inf')
        
        for period, info in status["limits"].items():
            if info["remaining"] < min_remaining:
                min_remaining = info["remaining"]
                most_restrictive = (period, info)
        
        if most_restrictive:
            period, info = most_restrictive
            response.headers["X-RateLimit-Limit"] = str(info["limit"])
            response.headers["X-RateLimit-Remaining"] = str(info["remaining"])
            response.headers["X-RateLimit-Reset"] = str(
                int(datetime.utcnow().timestamp()) + info["reset_in_seconds"]
            )
            response.headers["X-RateLimit-Tier"] = status["tier"]
    except Exception as e:
        logger.error(f"Error adding rate limit headers: {e}")
    
    return response


# Rate limit error response handler
async def custom_rate_limit_exceeded_handler(request: Request, exc: RateLimitExceeded):
    """Custom handler for rate limit exceeded errors."""
    response = JSONResponse(
        status_code=429,
        content={
            "detail": "Rate limit exceeded",
            "error": "too_many_requests",
            "message": str(exc)
        }
    )
    
    # Add retry-after header
    response.headers["Retry-After"] = "60"  # Default to 60 seconds
    
    return response
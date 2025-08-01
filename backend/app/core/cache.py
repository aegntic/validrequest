"""
Redis caching configuration and utilities for reCONTACT
"""

import json
import pickle
from typing import Any, Optional, Union
from functools import wraps
import hashlib
import asyncio
from datetime import timedelta

import redis.asyncio as redis
from redis.asyncio.connection import ConnectionPool
from fastapi import Request
from app.core.config import settings


class RedisCache:
    """Async Redis cache manager with connection pooling"""
    
    def __init__(self):
        self.pool: Optional[ConnectionPool] = None
        self.redis: Optional[redis.Redis] = None
        
    async def init(self):
        """Initialize Redis connection pool"""
        self.pool = ConnectionPool(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            password=settings.REDIS_PASSWORD,
            decode_responses=False,
            max_connections=50,
            health_check_interval=30,
            socket_keepalive=True,
            socket_keepalive_options={
                1: 1,  # TCP_KEEPIDLE
                2: 3,  # TCP_KEEPINTVL
                3: 5,  # TCP_KEEPCNT
            }
        )
        self.redis = redis.Redis(connection_pool=self.pool)
        
    async def close(self):
        """Close Redis connection pool"""
        if self.redis:
            await self.redis.close()
        if self.pool:
            await self.pool.disconnect()
            
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        try:
            value = await self.redis.get(key)
            if value:
                return pickle.loads(value)
            return None
        except Exception as e:
            print(f"Cache get error: {e}")
            return None
            
    async def set(
        self, 
        key: str, 
        value: Any, 
        expire: Optional[int] = None
    ) -> bool:
        """Set value in cache with optional expiration"""
        try:
            serialized = pickle.dumps(value)
            if expire:
                await self.redis.setex(key, expire, serialized)
            else:
                await self.redis.set(key, serialized)
            return True
        except Exception as e:
            print(f"Cache set error: {e}")
            return False
            
    async def delete(self, key: str) -> bool:
        """Delete key from cache"""
        try:
            await self.redis.delete(key)
            return True
        except Exception as e:
            print(f"Cache delete error: {e}")
            return False
            
    async def exists(self, key: str) -> bool:
        """Check if key exists in cache"""
        try:
            return await self.redis.exists(key) > 0
        except Exception as e:
            print(f"Cache exists error: {e}")
            return False
            
    async def clear_pattern(self, pattern: str) -> int:
        """Clear all keys matching pattern"""
        try:
            keys = []
            async for key in self.redis.scan_iter(match=pattern):
                keys.append(key)
            if keys:
                return await self.redis.delete(*keys)
            return 0
        except Exception as e:
            print(f"Cache clear pattern error: {e}")
            return 0


# Global cache instance
cache = RedisCache()


def cache_key_wrapper(prefix: str = ""):
    """Generate cache key with prefix"""
    def generate_key(*args, **kwargs):
        key_data = f"{prefix}:{str(args)}:{str(sorted(kwargs.items()))}"
        return hashlib.md5(key_data.encode()).hexdigest()
    return generate_key


def cached(
    expire: Union[int, timedelta] = 300,
    key_prefix: str = "",
    key_builder: Optional[callable] = None
):
    """
    Decorator for caching function results
    
    Args:
        expire: Cache expiration in seconds or timedelta
        key_prefix: Prefix for cache keys
        key_builder: Custom function to build cache keys
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Build cache key
            if key_builder:
                cache_key = key_builder(*args, **kwargs)
            else:
                # Default key builder
                key_data = f"{key_prefix}:{func.__name__}:{str(args)}:{str(sorted(kwargs.items()))}"
                cache_key = hashlib.md5(key_data.encode()).hexdigest()
            
            # Try to get from cache
            cached_value = await cache.get(cache_key)
            if cached_value is not None:
                return cached_value
            
            # Execute function
            result = await func(*args, **kwargs)
            
            # Convert timedelta to seconds
            if isinstance(expire, timedelta):
                expire_seconds = int(expire.total_seconds())
            else:
                expire_seconds = expire
            
            # Store in cache
            await cache.set(cache_key, result, expire_seconds)
            
            return result
        return wrapper
    return decorator


class CacheManager:
    """Advanced cache management with tagging and invalidation"""
    
    def __init__(self, cache_instance: RedisCache):
        self.cache = cache_instance
        
    async def get_or_set(
        self,
        key: str,
        factory: callable,
        expire: Optional[int] = None,
        tags: Optional[list] = None
    ) -> Any:
        """Get from cache or set using factory function"""
        value = await self.cache.get(key)
        if value is not None:
            return value
            
        # Generate value using factory
        if asyncio.iscoroutinefunction(factory):
            value = await factory()
        else:
            value = factory()
            
        # Set in cache
        await self.cache.set(key, value, expire)
        
        # Store tags
        if tags:
            for tag in tags:
                tag_key = f"tag:{tag}"
                await self.cache.redis.sadd(tag_key, key)
                if expire:
                    await self.cache.redis.expire(tag_key, expire)
                    
        return value
        
    async def invalidate_tag(self, tag: str) -> int:
        """Invalidate all cache entries with a specific tag"""
        tag_key = f"tag:{tag}"
        keys = await self.cache.redis.smembers(tag_key)
        
        if keys:
            # Delete all keys with this tag
            deleted = await self.cache.redis.delete(*keys)
            # Delete the tag set itself
            await self.cache.redis.delete(tag_key)
            return deleted
        return 0


# Cache key builders for common patterns
def user_cache_key(user_id: int, prefix: str = "user") -> str:
    """Generate cache key for user-specific data"""
    return f"{prefix}:{user_id}"


def api_cache_key(request: Request, prefix: str = "api") -> str:
    """Generate cache key for API endpoints"""
    path = request.url.path
    query = str(sorted(request.query_params.items()))
    return f"{prefix}:{path}:{query}"


def model_cache_key(model_name: str, model_id: Any, prefix: str = "model") -> str:
    """Generate cache key for model instances"""
    return f"{prefix}:{model_name}:{model_id}"


# Example usage patterns
"""
# Basic caching
@cached(expire=3600, key_prefix="users")
async def get_user(user_id: int):
    # Expensive database operation
    return await db.get_user(user_id)

# Custom key builder
@cached(expire=300, key_builder=lambda req: api_cache_key(req))
async def get_api_data(request: Request):
    # API logic
    return {"data": "example"}

# Manual cache management
async def update_user(user_id: int, data: dict):
    # Update database
    await db.update_user(user_id, data)
    # Invalidate cache
    await cache.delete(user_cache_key(user_id))
"""
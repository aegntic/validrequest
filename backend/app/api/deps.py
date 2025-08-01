from typing import Generator, Optional
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import AsyncSessionLocal
from app.core import security
from app.core.config import settings
from app.models.user import User
from app.models.api_key import APIKey
from app.services.redis_service import redis_service
import logging

logger = logging.getLogger(__name__)

reusable_oauth2 = HTTPBearer(scheme_name="Bearer")


async def get_db() -> Generator:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def get_current_user(
    db: AsyncSession = Depends(get_db),
    credentials: HTTPAuthorizationCredentials = Depends(reusable_oauth2)
) -> User:
    token = credentials.credentials
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Could not validate credentials",
            )
    except (JWTError, ValidationError):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Could not validate credentials",
        )
    
    # Check if it's an API key
    if token.startswith("rlv_"):
        result = await db.execute(
            select(APIKey).where(
                APIKey.key == token,
                APIKey.is_active == True
            )
        )
        api_key = result.scalar_one_or_none()
        if not api_key:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid API key",
            )
        user_id = str(api_key.user_id)
    
    # Get user from database
    result = await db.execute(
        select(User).where(User.id == int(user_id))
    )
    user = result.scalar_one_or_none()
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return user


async def get_current_active_superuser(
    current_user: User = Depends(get_current_user),
) -> User:
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Not enough permissions"
        )
    return current_user


async def check_rate_limit(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> None:
    """Check if user has exceeded rate limits based on their role"""
    from app.core.permissions import get_user_roles
    
    user_id = str(current_user.id)
    
    # Get user's roles to determine rate limit multiplier
    roles = await get_user_roles(db, current_user)
    multiplier = 1
    if roles:
        # Use the highest multiplier from user's roles
        multiplier = max(role.rate_limit_multiplier for role in roles)
    
    # Get base tier limits and apply multiplier
    base_limits = settings.RATE_LIMITS.get(
        current_user.rate_limit_tier, 
        settings.RATE_LIMITS["free"]
    )
    
    tier_limits = {
        "minute": base_limits["minute"] * multiplier,
        "hour": base_limits["hour"] * multiplier,
        "day": base_limits["day"] * multiplier
    }
    
    # Check per-minute limit
    minute_key = f"rate_limit:minute:{user_id}"
    minute_count = int(await redis_service.get(minute_key) or 0)
    if minute_count >= tier_limits["minute"]:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded ({tier_limits['minute']}/min). Please try again later."
        )
    
    # Check per-hour limit
    hour_key = f"rate_limit:hour:{user_id}"
    hour_count = int(await redis_service.get(hour_key) or 0)
    if hour_count >= tier_limits["hour"]:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Hourly rate limit exceeded ({tier_limits['hour']}/hour)."
        )
    
    # Check per-day limit
    day_key = f"rate_limit:day:{user_id}"
    day_count = int(await redis_service.get(day_key) or 0)
    if day_count >= tier_limits["day"]:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Daily rate limit exceeded ({tier_limits['day']}/day)."
        )
    
    # Increment counters
    await redis_service.increment(minute_key)
    await redis_service.expire(minute_key, 60)
    
    await redis_service.increment(hour_key)
    await redis_service.expire(hour_key, 3600)
    
    await redis_service.increment(day_key)
    await redis_service.expire(day_key, 86400)


async def get_current_user_optional(
    db: AsyncSession = Depends(get_db),
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(reusable_oauth2)
) -> Optional[User]:
    """Get current user if authenticated, otherwise return None"""
    if not credentials:
        return None
    
    try:
        return await get_current_user(db, credentials)
    except HTTPException:
        return None
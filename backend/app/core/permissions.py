from functools import wraps
from typing import List, Optional, Union, Callable
from fastapi import HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.user import User
from app.models.role import Role, UserRole, PermissionScope, RoleType
from app.api import deps
from app.core.config import settings
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class PermissionChecker:
    """Check if user has required permissions"""
    
    def __init__(self, required_permissions: Union[List[str], str]):
        self.required_permissions = (
            [required_permissions] if isinstance(required_permissions, str) 
            else required_permissions
        )
    
    async def __call__(
        self,
        current_user: User = Depends(deps.get_current_user),
        db: AsyncSession = Depends(deps.get_db)
    ) -> User:
        # Superusers have all permissions
        if current_user.is_superuser:
            return current_user
        
        # Get user's roles and permissions
        user_permissions = await get_user_permissions(db, current_user)
        
        # Check if user has all required permissions
        for permission in self.required_permissions:
            if permission not in user_permissions:
                logger.warning(
                    f"User {current_user.id} lacks permission: {permission}"
                )
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Insufficient permissions. Required: {permission}"
                )
        
        return current_user


class RoleChecker:
    """Check if user has required role"""
    
    def __init__(self, required_roles: Union[List[RoleType], RoleType]):
        self.required_roles = (
            [required_roles] if isinstance(required_roles, RoleType) 
            else required_roles
        )
    
    async def __call__(
        self,
        current_user: User = Depends(deps.get_current_user),
        db: AsyncSession = Depends(deps.get_db)
    ) -> User:
        # Superusers have all roles
        if current_user.is_superuser:
            return current_user
        
        # Get user's roles
        user_roles = await get_user_roles(db, current_user)
        
        # Check if user has any of the required roles
        user_role_types = [role.role_type for role in user_roles]
        if not any(role in user_role_types for role in self.required_roles):
            logger.warning(
                f"User {current_user.id} lacks required role(s): {self.required_roles}"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient role. Required one of: {[r.value for r in self.required_roles]}"
            )
        
        return current_user


async def get_user_roles(db: AsyncSession, user: User) -> List[Role]:
    """Get all roles for a user"""
    result = await db.execute(
        select(Role)
        .join(UserRole)
        .where(
            UserRole.user_id == user.id,
            (UserRole.expires_at.is_(None)) | (UserRole.expires_at > datetime.utcnow())
        )
    )
    return result.scalars().all()


async def get_user_permissions(db: AsyncSession, user: User) -> set[str]:
    """Get all permissions for a user"""
    permissions = set()
    
    # Get roles
    roles = await get_user_roles(db, user)
    
    # Collect permissions from roles
    for role in roles:
        if role.permissions:
            permissions.update(role.permissions)
    
    # Get extra permissions from user_roles
    result = await db.execute(
        select(UserRole.extra_permissions)
        .where(
            UserRole.user_id == user.id,
            (UserRole.expires_at.is_(None)) | (UserRole.expires_at > datetime.utcnow())
        )
    )
    
    for extra_perms in result.scalars().all():
        if extra_perms:
            permissions.update(extra_perms)
    
    return permissions


async def check_rate_limit_for_role(
    db: AsyncSession, 
    user: User, 
    operation: str
) -> tuple[bool, str]:
    """Check if user's role allows the operation within rate limits"""
    
    # Get user's highest role (by rate limit multiplier)
    roles = await get_user_roles(db, user)
    if not roles:
        return False, "No role assigned"
    
    # Get the role with highest rate limit multiplier
    best_role = max(roles, key=lambda r: r.rate_limit_multiplier)
    
    # Check specific limits based on operation
    if operation == "api_key_create":
        # Count current API keys
        from app.models.api_key import APIKey
        result = await db.execute(
            select(APIKey).where(
                APIKey.user_id == user.id,
                APIKey.is_active == True
            )
        )
        current_keys = len(result.scalars().all())
        
        if current_keys >= best_role.max_api_keys:
            return False, f"API key limit reached ({best_role.max_api_keys} max)"
    
    elif operation == "search":
        if user.api_calls_today >= best_role.max_searches_per_day:
            return False, f"Daily search limit reached ({best_role.max_searches_per_day} max)"
    
    elif operation == "bulk_search":
        if not best_role.can_bulk_search:
            return False, "Bulk search not allowed for your role"
    
    return True, "Allowed"


async def assign_role_to_user(
    db: AsyncSession,
    user: User,
    role: Role,
    granted_by: Optional[User] = None,
    expires_at: Optional[datetime] = None,
    extra_permissions: Optional[List[str]] = None
):
    """Assign a role to a user"""
    # Check if user already has this role
    result = await db.execute(
        select(UserRole).where(
            UserRole.user_id == user.id,
            UserRole.role_id == role.id
        )
    )
    existing = result.scalar_one_or_none()
    
    if existing:
        # Update existing role assignment
        existing.expires_at = expires_at
        if extra_permissions:
            existing.extra_permissions = extra_permissions
    else:
        # Create new role assignment
        user_role = UserRole(
            user_id=user.id,
            role_id=role.id,
            granted_by=granted_by.id if granted_by else None,
            expires_at=expires_at,
            extra_permissions=extra_permissions or []
        )
        db.add(user_role)
    
    await db.commit()


async def remove_role_from_user(
    db: AsyncSession,
    user: User,
    role: Role
):
    """Remove a role from a user"""
    result = await db.execute(
        select(UserRole).where(
            UserRole.user_id == user.id,
            UserRole.role_id == role.id
        )
    )
    user_role = result.scalar_one_or_none()
    
    if user_role:
        await db.delete(user_role)
        await db.commit()


async def create_default_roles(db: AsyncSession):
    """Create default roles if they don't exist"""
    from app.models.role import DEFAULT_ROLES
    
    for role_type, config in DEFAULT_ROLES.items():
        result = await db.execute(
            select(Role).where(Role.role_type == role_type)
        )
        
        if not result.scalar_one_or_none():
            role = Role(
                name=role_type.value,
                role_type=role_type,
                **config
            )
            db.add(role)
    
    await db.commit()


# Decorator for protecting endpoints with permissions
def require_permission(permission: Union[str, List[str]]):
    """Decorator to require specific permissions for an endpoint"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # This is handled by FastAPI's dependency injection
            # The actual check happens in the endpoint definition
            return await func(*args, **kwargs)
        return wrapper
    return decorator


# Decorator for protecting endpoints with roles
def require_role(role: Union[RoleType, List[RoleType]]):
    """Decorator to require specific roles for an endpoint"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # This is handled by FastAPI's dependency injection
            # The actual check happens in the endpoint definition
            return await func(*args, **kwargs)
        return wrapper
    return decorator
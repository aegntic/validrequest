from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from typing import List, Optional
from datetime import datetime, timedelta

from app.api import deps
from app.models.user import User
from app.models.role import Role, UserRole, RoleType, PermissionScope
from app.models.search import Search
from app.models.api_key import APIKey
from app.core.permissions import PermissionChecker, RoleChecker, assign_role_to_user, remove_role_from_user
from app.api.v1.schemas.admin import (
    UserAdminResponse, UserAdminUpdate, RoleResponse, RoleAssignment,
    SystemStats, UserStats, SearchStats, AdminDashboard
)
from app.services.redis_service import redis_service
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

# Permission dependencies
require_admin = RoleChecker(RoleType.ADMIN)
require_moderator = RoleChecker([RoleType.ADMIN, RoleType.MODERATOR])
require_admin_users = PermissionChecker(PermissionScope.ADMIN_USERS.value)
require_admin_analytics = PermissionChecker(PermissionScope.ADMIN_ANALYTICS.value)


@router.get("/dashboard", response_model=AdminDashboard)
async def get_admin_dashboard(
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(require_admin_analytics)
):
    """Get admin dashboard statistics"""
    # User stats
    total_users = await db.scalar(select(func.count(User.id)))
    active_users = await db.scalar(
        select(func.count(User.id)).where(User.is_active == True)
    )
    verified_users = await db.scalar(
        select(func.count(User.id)).where(User.is_verified == True)
    )
    
    # Users by tier
    users_by_tier = {}
    for tier in ["free", "basic", "premium"]:
        count = await db.scalar(
            select(func.count(User.id)).where(User.rate_limit_tier == tier)
        )
        users_by_tier[tier] = count
    
    # Recent signups (last 7 days)
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_signups = await db.scalar(
        select(func.count(User.id)).where(User.created_at >= week_ago)
    )
    
    # Search stats
    total_searches = await db.scalar(select(func.count(Search.id)))
    searches_today = await db.scalar(
        select(func.count(Search.id)).where(
            Search.created_at >= datetime.utcnow().replace(hour=0, minute=0, second=0)
        )
    )
    
    # API key stats
    total_api_keys = await db.scalar(select(func.count(APIKey.id)))
    active_api_keys = await db.scalar(
        select(func.count(APIKey.id)).where(APIKey.is_active == True)
    )
    
    # System health
    try:
        redis_ping = await redis_service.ping()
        redis_status = "healthy" if redis_ping else "unhealthy"
    except:
        redis_status = "unhealthy"
    
    return AdminDashboard(
        user_stats=UserStats(
            total=total_users,
            active=active_users,
            verified=verified_users,
            by_tier=users_by_tier,
            recent_signups=recent_signups
        ),
        search_stats=SearchStats(
            total=total_searches,
            today=searches_today,
            average_per_user=total_searches / max(total_users, 1)
        ),
        system_stats=SystemStats(
            total_api_keys=total_api_keys,
            active_api_keys=active_api_keys,
            redis_status=redis_status,
            uptime_hours=0  # Would need to track this separately
        )
    )


@router.get("/users", response_model=List[UserAdminResponse])
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = None,
    role_type: Optional[RoleType] = None,
    is_active: Optional[bool] = None,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(require_admin_users)
):
    """List all users with admin view"""
    query = select(User)
    
    # Apply filters
    filters = []
    if search:
        filters.append(
            or_(
                User.email.ilike(f"%{search}%"),
                User.username.ilike(f"%{search}%"),
                User.full_name.ilike(f"%{search}%")
            )
        )
    
    if is_active is not None:
        filters.append(User.is_active == is_active)
    
    if role_type:
        # Need to join with roles
        query = query.join(UserRole).join(Role).where(Role.role_type == role_type)
    
    if filters:
        query = query.where(and_(*filters))
    
    # Apply pagination
    query = query.offset(skip).limit(limit).order_by(User.created_at.desc())
    
    result = await db.execute(query)
    users = result.scalars().all()
    
    # Get roles for each user
    user_responses = []
    for user in users:
        roles = await db.execute(
            select(Role)
            .join(UserRole)
            .where(UserRole.user_id == user.id)
        )
        user_roles = roles.scalars().all()
        
        user_responses.append(
            UserAdminResponse(
                id=user.id,
                email=user.email,
                username=user.username,
                full_name=user.full_name,
                is_active=user.is_active,
                is_superuser=user.is_superuser,
                is_verified=user.is_verified,
                rate_limit_tier=user.rate_limit_tier,
                created_at=user.created_at,
                last_login=user.last_login,
                api_calls_today=user.api_calls_today,
                roles=[r.name for r in user_roles],
                locked_until=user.locked_until
            )
        )
    
    return user_responses


@router.get("/users/{user_id}", response_model=UserAdminResponse)
async def get_user_details(
    user_id: int,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(require_admin_users)
):
    """Get detailed user information"""
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get roles
    roles = await db.execute(
        select(Role)
        .join(UserRole)
        .where(UserRole.user_id == user.id)
    )
    user_roles = roles.scalars().all()
    
    return UserAdminResponse(
        id=user.id,
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        is_active=user.is_active,
        is_superuser=user.is_superuser,
        is_verified=user.is_verified,
        rate_limit_tier=user.rate_limit_tier,
        created_at=user.created_at,
        last_login=user.last_login,
        api_calls_today=user.api_calls_today,
        roles=[r.name for r in user_roles],
        locked_until=user.locked_until
    )


@router.put("/users/{user_id}", response_model=UserAdminResponse)
async def update_user(
    user_id: int,
    user_update: UserAdminUpdate,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(require_admin_users)
):
    """Update user information (admin)"""
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Prevent modifying your own superuser status
    if user_id == current_user.id and user_update.is_superuser is False:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot remove your own superuser status"
        )
    
    # Update user fields
    update_data = user_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    await db.commit()
    await db.refresh(user)
    
    # Get updated roles
    roles = await db.execute(
        select(Role)
        .join(UserRole)
        .where(UserRole.user_id == user.id)
    )
    user_roles = roles.scalars().all()
    
    return UserAdminResponse(
        id=user.id,
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        is_active=user.is_active,
        is_superuser=user.is_superuser,
        is_verified=user.is_verified,
        rate_limit_tier=user.rate_limit_tier,
        created_at=user.created_at,
        last_login=user.last_login,
        api_calls_today=user.api_calls_today,
        roles=[r.name for r in user_roles],
        locked_until=user.locked_until
    )


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(require_admin)
):
    """Delete a user (admin only)"""
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )
    
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    await db.delete(user)
    await db.commit()
    
    return {"message": "User deleted successfully"}


@router.get("/roles", response_model=List[RoleResponse])
async def list_roles(
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(require_moderator)
):
    """List all available roles"""
    result = await db.execute(
        select(Role).order_by(Role.rate_limit_multiplier.desc())
    )
    roles = result.scalars().all()
    
    return [
        RoleResponse(
            id=role.id,
            name=role.name,
            role_type=role.role_type,
            description=role.description,
            permissions=role.permissions,
            rate_limit_multiplier=role.rate_limit_multiplier,
            max_api_keys=role.max_api_keys,
            max_searches_per_day=role.max_searches_per_day,
            user_count=len(role.users)
        )
        for role in roles
    ]


@router.post("/users/{user_id}/roles")
async def assign_role(
    user_id: int,
    assignment: RoleAssignment,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(require_admin)
):
    """Assign a role to a user"""
    # Get user
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get role
    result = await db.execute(
        select(Role).where(Role.id == assignment.role_id)
    )
    role = result.scalar_one_or_none()
    
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found"
        )
    
    # Assign role
    await assign_role_to_user(
        db,
        user,
        role,
        granted_by=current_user,
        expires_at=assignment.expires_at,
        extra_permissions=assignment.extra_permissions
    )
    
    return {"message": f"Role {role.name} assigned to user {user.username}"}


@router.delete("/users/{user_id}/roles/{role_id}")
async def remove_role(
    user_id: int,
    role_id: int,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(require_admin)
):
    """Remove a role from a user"""
    # Get user and role
    user_result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = user_result.scalar_one_or_none()
    
    role_result = await db.execute(
        select(Role).where(Role.id == role_id)
    )
    role = role_result.scalar_one_or_none()
    
    if not user or not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User or role not found"
        )
    
    # Remove role
    await remove_role_from_user(db, user, role)
    
    return {"message": f"Role {role.name} removed from user {user.username}"}


@router.post("/users/{user_id}/unlock")
async def unlock_user(
    user_id: int,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(require_moderator)
):
    """Unlock a locked user account"""
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.locked_until = None
    user.failed_login_attempts = 0
    await db.commit()
    
    return {"message": "User account unlocked"}


@router.post("/users/{user_id}/verify")
async def verify_user_email(
    user_id: int,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(require_moderator)
):
    """Manually verify a user's email"""
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.is_verified = True
    user.email_verified_at = datetime.utcnow()
    await db.commit()
    
    return {"message": "User email verified"}
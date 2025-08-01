from typing import Any, Dict, Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import selectinload
from app.crud.base import CRUDBase
from app.models.role import Role, UserRole, RoleType, DEFAULT_ROLES
from app.models.user import User
from datetime import datetime


class CRUDRole(CRUDBase[Role, Dict[str, Any], Dict[str, Any]]):
    async def get_by_name(self, db: AsyncSession, *, name: str) -> Optional[Role]:
        result = await db.execute(select(Role).filter(Role.name == name))
        return result.scalar_one_or_none()

    async def get_by_type(self, db: AsyncSession, *, role_type: RoleType) -> Optional[Role]:
        result = await db.execute(select(Role).filter(Role.role_type == role_type))
        return result.scalar_one_or_none()

    async def create_default_roles(self, db: AsyncSession) -> List[Role]:
        """Create default roles if they don't exist"""
        created_roles = []
        
        for role_type, config in DEFAULT_ROLES.items():
            existing = await self.get_by_type(db, role_type=role_type)
            if not existing:
                role = Role(
                    name=role_type.value.capitalize(),
                    role_type=role_type,
                    description=config["description"],
                    permissions=config["permissions"],
                    rate_limit_multiplier=config["rate_limit_multiplier"],
                    max_api_keys=config["max_api_keys"],
                    max_searches_per_day=config["max_searches_per_day"],
                    max_bulk_searches=config["max_bulk_searches"],
                    can_bulk_search=config.get("can_bulk_search", False),
                    can_export=config.get("can_export", True),
                    can_use_api=config.get("can_use_api", True),
                    requires_email_verification=config.get("requires_email_verification", True),
                )
                db.add(role)
                created_roles.append(role)
                
        if created_roles:
            await db.commit()
            
        return created_roles

    async def assign_role_to_user(
        self, 
        db: AsyncSession, 
        *, 
        user_id: int, 
        role_id: int,
        granted_by: Optional[int] = None,
        expires_at: Optional[datetime] = None,
        extra_permissions: Optional[List[str]] = None
    ) -> UserRole:
        """Assign a role to a user"""
        # Check if assignment already exists
        existing = await db.execute(
            select(UserRole).filter(
                and_(UserRole.user_id == user_id, UserRole.role_id == role_id)
            )
        )
        
        user_role = existing.scalar_one_or_none()
        if user_role:
            # Update existing assignment
            user_role.expires_at = expires_at
            user_role.extra_permissions = extra_permissions or []
            if granted_by:
                user_role.granted_by = granted_by
        else:
            # Create new assignment
            user_role = UserRole(
                user_id=user_id,
                role_id=role_id,
                granted_by=granted_by,
                expires_at=expires_at,
                extra_permissions=extra_permissions or []
            )
            db.add(user_role)
            
        await db.commit()
        await db.refresh(user_role)
        return user_role

    async def remove_role_from_user(
        self, db: AsyncSession, *, user_id: int, role_id: int
    ) -> bool:
        """Remove a role from a user"""
        result = await db.execute(
            select(UserRole).filter(
                and_(UserRole.user_id == user_id, UserRole.role_id == role_id)
            )
        )
        user_role = result.scalar_one_or_none()
        
        if user_role:
            await db.delete(user_role)
            await db.commit()
            return True
            
        return False

    async def get_user_roles(self, db: AsyncSession, *, user_id: int) -> List[Role]:
        """Get all roles for a user"""
        result = await db.execute(
            select(Role)
            .join(UserRole)
            .filter(UserRole.user_id == user_id)
            .filter(
                or_(
                    UserRole.expires_at.is_(None),
                    UserRole.expires_at > datetime.utcnow()
                )
            )
        )
        return result.scalars().all()

    async def get_users_by_role(
        self, db: AsyncSession, *, role_id: int, skip: int = 0, limit: int = 100
    ) -> List[User]:
        """Get all users with a specific role"""
        result = await db.execute(
            select(User)
            .join(UserRole)
            .filter(UserRole.role_id == role_id)
            .filter(
                or_(
                    UserRole.expires_at.is_(None),
                    UserRole.expires_at > datetime.utcnow()
                )
            )
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def clean_expired_roles(self, db: AsyncSession) -> int:
        """Remove expired role assignments"""
        result = await db.execute(
            select(UserRole).filter(
                and_(
                    UserRole.expires_at.isnot(None),
                    UserRole.expires_at <= datetime.utcnow()
                )
            )
        )
        expired_roles = result.scalars().all()
        
        count = len(expired_roles)
        for role in expired_roles:
            await db.delete(role)
            
        if count > 0:
            await db.commit()
            
        return count


role = CRUDRole(Role)
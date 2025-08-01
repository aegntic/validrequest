from typing import Any, Dict, Optional, Union, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import selectinload
from app.core.security import get_password_hash, verify_password
from app.crud.base import CRUDBase
from app.models.user import User
from app.models.role import UserRole
from datetime import datetime, timedelta


class CRUDUser(CRUDBase[User, Dict[str, Any], Dict[str, Any]]):
    async def get_by_email(self, db: AsyncSession, *, email: str) -> Optional[User]:
        result = await db.execute(select(User).filter(User.email == email))
        return result.scalar_one_or_none()

    async def get_by_username(self, db: AsyncSession, *, username: str) -> Optional[User]:
        result = await db.execute(select(User).filter(User.username == username))
        return result.scalar_one_or_none()

    async def get_with_roles(self, db: AsyncSession, *, user_id: int) -> Optional[User]:
        result = await db.execute(
            select(User)
            .options(selectinload(User.roles).selectinload(UserRole.role))
            .filter(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, *, obj_in: Dict[str, Any]) -> User:
        # Handle OAuth users (no password required)
        hashed_password = None
        if obj_in.get("password"):
            hashed_password = get_password_hash(obj_in["password"])
        
        db_obj = User(
            email=obj_in["email"],
            username=obj_in["username"],
            hashed_password=hashed_password,
            full_name=obj_in.get("full_name"),
            is_active=obj_in.get("is_active", True),
            is_superuser=obj_in.get("is_superuser", False),
            is_verified=obj_in.get("is_verified", obj_in.get("oauth_provider") is not None),  # Auto-verify OAuth users
            oauth_provider=obj_in.get("oauth_provider"),
            oauth_id=obj_in.get("oauth_id"),
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def update(
        self, db: AsyncSession, *, db_obj: User, obj_in: Union[Dict[str, Any], Dict[str, Any]]
    ) -> User:
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.dict(exclude_unset=True)
        
        if "password" in update_data:
            hashed_password = get_password_hash(update_data["password"])
            del update_data["password"]
            update_data["hashed_password"] = hashed_password
            update_data["password_changed_at"] = datetime.utcnow()
            
        return await super().update(db, db_obj=db_obj, obj_in=update_data)

    async def authenticate(self, db: AsyncSession, *, email: str, password: str) -> Optional[User]:
        user = await self.get_by_email(db, email=email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            # Increment failed login attempts
            user.failed_login_attempts = (user.failed_login_attempts or 0) + 1
            
            # Lock account after 5 failed attempts
            if user.failed_login_attempts >= 5:
                user.locked_until = datetime.utcnow() + timedelta(hours=1)
                user.is_active = False
                
            await db.commit()
            return None
            
        # Check if account is locked
        if user.locked_until and user.locked_until > datetime.utcnow():
            return None
            
        # Reset failed attempts on successful login
        user.failed_login_attempts = 0
        user.last_login = datetime.utcnow()
        await db.commit()
        
        return user

    def is_active(self, user: User) -> bool:
        return user.is_active

    def is_superuser(self, user: User) -> bool:
        return user.is_superuser

    def is_verified(self, user: User) -> bool:
        return user.is_verified

    async def search_users(
        self, db: AsyncSession, *, query: str, skip: int = 0, limit: int = 100
    ) -> List[User]:
        search_filter = or_(
            User.email.ilike(f"%{query}%"),
            User.username.ilike(f"%{query}%"),
            User.full_name.ilike(f"%{query}%"),
            User.company.ilike(f"%{query}%"),
        )
        
        result = await db.execute(
            select(User)
            .filter(search_filter)
            .offset(skip)
            .limit(limit)
            .order_by(User.created_at.desc())
        )
        return result.scalars().all()

    async def increment_api_calls(self, db: AsyncSession, *, user_id: int) -> None:
        user = await self.get(db, id=user_id)
        if user:
            user.api_calls_today = (user.api_calls_today or 0) + 1
            user.last_api_call = datetime.utcnow()
            await db.commit()

    async def reset_daily_api_calls(self, db: AsyncSession) -> None:
        await db.execute(
            select(User).execution_options(synchronize_session="fetch")
        )
        await db.execute("UPDATE users SET api_calls_today = 0")
        await db.commit()


user = CRUDUser(User)
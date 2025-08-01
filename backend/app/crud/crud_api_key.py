from typing import Any, Dict, Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import selectinload
from app.crud.base import CRUDBase
from app.models.api_key import APIKey
from app.core.security import hash_api_key
from datetime import datetime
from ipaddress import ip_address, ip_network


class CRUDAPIKey(CRUDBase[APIKey, Dict[str, Any], Dict[str, Any]]):
    async def get_by_key(self, db: AsyncSession, *, api_key: str) -> Optional[APIKey]:
        """Get API key by the key value"""
        # In production, you should hash the API key before storing
        result = await db.execute(
            select(APIKey)
            .options(selectinload(APIKey.user))
            .filter(APIKey.key == api_key)
        )
        return result.scalar_one_or_none()

    async def get_by_prefix(self, db: AsyncSession, *, key_prefix: str) -> List[APIKey]:
        """Get API keys by prefix (for debugging/support)"""
        result = await db.execute(
            select(APIKey).filter(APIKey.key.startswith(key_prefix))
        )
        return result.scalars().all()

    async def get_user_api_keys(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        is_active: Optional[bool] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[APIKey]:
        """Get all API keys for a user"""
        query = select(APIKey).filter(APIKey.user_id == user_id)
        
        if is_active is not None:
            query = query.filter(APIKey.is_active == is_active)
            
        query = query.order_by(APIKey.created_at.desc()).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()

    async def create_api_key(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        name: str,
        description: Optional[str] = None,
        scopes: Optional[List[str]] = None,
        expires_at: Optional[datetime] = None,
        allowed_ips: Optional[List[str]] = None,
        allowed_origins: Optional[List[str]] = None,
        rate_limit_override: Optional[int] = None
    ) -> APIKey:
        """Create a new API key"""
        # Generate the key
        raw_key = APIKey.generate_key()
        
        api_key = APIKey(
            user_id=user_id,
            key=raw_key,  # In production, store hash_api_key(raw_key)
            name=name,
            description=description,
            scopes=scopes or ["read"],
            expires_at=expires_at,
            allowed_ips=allowed_ips or [],
            allowed_origins=allowed_origins or [],
            rate_limit_override=rate_limit_override,
            is_active=True
        )
        
        db.add(api_key)
        await db.commit()
        await db.refresh(api_key)
        
        # Return the object with the raw key for display to user
        # In production, this is the only time the raw key is available
        return api_key

    async def validate_api_key(
        self,
        db: AsyncSession,
        *,
        api_key: str,
        required_scope: Optional[str] = None,
        ip_address: Optional[str] = None,
        origin: Optional[str] = None
    ) -> Optional[APIKey]:
        """Validate an API key and check permissions"""
        key_obj = await self.get_by_key(db, api_key=api_key)
        
        if not key_obj:
            return None
            
        # Check if active
        if not key_obj.is_active:
            return None
            
        # Check expiration
        if key_obj.expires_at and key_obj.expires_at < datetime.utcnow():
            key_obj.is_active = False
            await db.commit()
            return None
            
        # Check required scope
        if required_scope and required_scope not in key_obj.scopes:
            return None
            
        # Check IP restrictions
        if ip_address and key_obj.allowed_ips:
            ip_allowed = False
            client_ip = ip_address(ip_address)
            
            for allowed_ip in key_obj.allowed_ips:
                try:
                    if '/' in allowed_ip:
                        # CIDR notation
                        if client_ip in ip_network(allowed_ip):
                            ip_allowed = True
                            break
                    else:
                        # Single IP
                        if client_ip == ip_address(allowed_ip):
                            ip_allowed = True
                            break
                except:
                    continue
                    
            if not ip_allowed:
                return None
                
        # Check origin restrictions
        if origin and key_obj.allowed_origins:
            origin_allowed = False
            for allowed_origin in key_obj.allowed_origins:
                if allowed_origin == "*" or origin == allowed_origin:
                    origin_allowed = True
                    break
                elif allowed_origin.startswith("*.") and origin.endswith(allowed_origin[1:]):
                    # Wildcard subdomain
                    origin_allowed = True
                    break
                    
            if not origin_allowed:
                return None
                
        # Update usage stats
        key_obj.last_used_at = datetime.utcnow()
        key_obj.usage_count = (key_obj.usage_count or 0) + 1
        if ip_address:
            key_obj.last_ip_address = ip_address
            
        await db.commit()
        return key_obj

    async def deactivate_key(
        self, db: AsyncSession, *, api_key_id: int, user_id: int
    ) -> Optional[APIKey]:
        """Deactivate an API key"""
        key_obj = await db.execute(
            select(APIKey).filter(
                and_(
                    APIKey.id == api_key_id,
                    APIKey.user_id == user_id
                )
            )
        )
        key_obj = key_obj.scalar_one_or_none()
        
        if key_obj:
            key_obj.is_active = False
            await db.commit()
            await db.refresh(key_obj)
            
        return key_obj

    async def rotate_key(
        self, db: AsyncSession, *, api_key_id: int, user_id: int
    ) -> Optional[APIKey]:
        """Rotate an API key (generate new key value)"""
        key_obj = await db.execute(
            select(APIKey).filter(
                and_(
                    APIKey.id == api_key_id,
                    APIKey.user_id == user_id
                )
            )
        )
        key_obj = key_obj.scalar_one_or_none()
        
        if key_obj:
            # Generate new key
            new_key = APIKey.generate_key()
            key_obj.key = new_key  # In production, store hash_api_key(new_key)
            key_obj.rotated_at = datetime.utcnow()
            
            await db.commit()
            await db.refresh(key_obj)
            
        return key_obj

    async def clean_expired_keys(self, db: AsyncSession) -> int:
        """Deactivate expired API keys"""
        result = await db.execute(
            select(APIKey).filter(
                and_(
                    APIKey.expires_at.isnot(None),
                    APIKey.expires_at <= datetime.utcnow(),
                    APIKey.is_active == True
                )
            )
        )
        expired_keys = result.scalars().all()
        
        count = len(expired_keys)
        for key in expired_keys:
            key.is_active = False
            
        if count > 0:
            await db.commit()
            
        return count

    async def get_usage_statistics(
        self, db: AsyncSession, *, api_key_id: int
    ) -> Dict[str, Any]:
        """Get usage statistics for an API key"""
        key_obj = await self.get(db, id=api_key_id)
        
        if not key_obj:
            return {}
            
        return {
            "total_requests": key_obj.usage_count or 0,
            "last_used_at": key_obj.last_used_at,
            "last_ip_address": key_obj.last_ip_address,
            "created_at": key_obj.created_at,
            "expires_at": key_obj.expires_at,
            "is_active": key_obj.is_active,
            "scopes": key_obj.scopes,
            "days_until_expiry": (
                (key_obj.expires_at - datetime.utcnow()).days
                if key_obj.expires_at and key_obj.expires_at > datetime.utcnow()
                else None
            )
        }


api_key = CRUDAPIKey(APIKey)
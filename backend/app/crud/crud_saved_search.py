from typing import Any, Dict, Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from sqlalchemy.orm import selectinload
from app.crud.base import CRUDBase
from app.models.saved_search import SavedSearch
from datetime import datetime
import secrets


class CRUDSavedSearch(CRUDBase[SavedSearch, Dict[str, Any], Dict[str, Any]]):
    async def get_user_saved_searches(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        skip: int = 0,
        limit: int = 100,
        folder: Optional[str] = None,
        is_favorite: Optional[bool] = None,
        tags: Optional[List[str]] = None
    ) -> List[SavedSearch]:
        """Get saved searches for a user with filters"""
        query = select(SavedSearch).filter(SavedSearch.user_id == user_id)
        
        if folder is not None:
            query = query.filter(SavedSearch.folder == folder)
        if is_favorite is not None:
            query = query.filter(SavedSearch.is_favorite == is_favorite)
        if tags:
            # Filter by any of the provided tags
            query = query.filter(
                SavedSearch.tags.op('@>')([tag for tag in tags])
            )
            
        query = query.order_by(SavedSearch.created_at.desc()).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()

    async def get_by_share_token(
        self, db: AsyncSession, *, share_token: str
    ) -> Optional[SavedSearch]:
        """Get a saved search by its share token"""
        result = await db.execute(
            select(SavedSearch)
            .options(selectinload(SavedSearch.user))
            .filter(SavedSearch.share_token == share_token)
        )
        return result.scalar_one_or_none()

    async def create_saved_search(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        name: str,
        query: str,
        query_type: str,
        description: Optional[str] = None,
        search_id: Optional[int] = None,
        filters: Optional[Dict[str, Any]] = None,
        folder: Optional[str] = None,
        tags: Optional[List[str]] = None,
        is_favorite: bool = False
    ) -> SavedSearch:
        """Create a new saved search"""
        saved_search = SavedSearch(
            user_id=user_id,
            search_id=search_id,
            name=name,
            description=description,
            query=query,
            query_type=query_type,
            filters=filters or {},
            folder=folder,
            tags=tags or [],
            is_favorite=is_favorite
        )
        
        db.add(saved_search)
        await db.commit()
        await db.refresh(saved_search)
        return saved_search

    async def toggle_favorite(
        self, db: AsyncSession, *, saved_search_id: int, user_id: int
    ) -> Optional[SavedSearch]:
        """Toggle favorite status of a saved search"""
        saved_search = await db.execute(
            select(SavedSearch).filter(
                and_(
                    SavedSearch.id == saved_search_id,
                    SavedSearch.user_id == user_id
                )
            )
        )
        saved_search = saved_search.scalar_one_or_none()
        
        if saved_search:
            saved_search.is_favorite = not saved_search.is_favorite
            await db.commit()
            await db.refresh(saved_search)
            
        return saved_search

    async def share_search(
        self, db: AsyncSession, *, saved_search_id: int, user_id: int
    ) -> Optional[SavedSearch]:
        """Generate a share token for a saved search"""
        saved_search = await db.execute(
            select(SavedSearch).filter(
                and_(
                    SavedSearch.id == saved_search_id,
                    SavedSearch.user_id == user_id
                )
            )
        )
        saved_search = saved_search.scalar_one_or_none()
        
        if saved_search:
            saved_search.is_public = True
            saved_search.share_token = secrets.token_urlsafe(32)
            saved_search.shared_at = datetime.utcnow()
            await db.commit()
            await db.refresh(saved_search)
            
        return saved_search

    async def unshare_search(
        self, db: AsyncSession, *, saved_search_id: int, user_id: int
    ) -> Optional[SavedSearch]:
        """Remove sharing for a saved search"""
        saved_search = await db.execute(
            select(SavedSearch).filter(
                and_(
                    SavedSearch.id == saved_search_id,
                    SavedSearch.user_id == user_id
                )
            )
        )
        saved_search = saved_search.scalar_one_or_none()
        
        if saved_search:
            saved_search.is_public = False
            saved_search.share_token = None
            saved_search.shared_at = None
            await db.commit()
            await db.refresh(saved_search)
            
        return saved_search

    async def update_last_run(
        self, db: AsyncSession, *, saved_search_id: int
    ) -> Optional[SavedSearch]:
        """Update the last run timestamp for a saved search"""
        saved_search = await self.get(db, id=saved_search_id)
        
        if saved_search:
            saved_search.last_run_at = datetime.utcnow()
            await db.commit()
            await db.refresh(saved_search)
            
        return saved_search

    async def get_folders(
        self, db: AsyncSession, *, user_id: int
    ) -> List[str]:
        """Get all unique folders for a user"""
        result = await db.execute(
            select(func.distinct(SavedSearch.folder))
            .filter(
                and_(
                    SavedSearch.user_id == user_id,
                    SavedSearch.folder.isnot(None)
                )
            )
        )
        return [row[0] for row in result.fetchall()]

    async def get_all_tags(
        self, db: AsyncSession, *, user_id: int
    ) -> List[str]:
        """Get all unique tags used by a user"""
        result = await db.execute(
            select(SavedSearch.tags)
            .filter(SavedSearch.user_id == user_id)
        )
        
        all_tags = set()
        for row in result.fetchall():
            if row[0]:
                all_tags.update(row[0])
                
        return sorted(list(all_tags))

    async def search_saved_searches(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        search_query: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[SavedSearch]:
        """Search within saved searches by name, description, or query"""
        search_filter = or_(
            SavedSearch.name.ilike(f"%{search_query}%"),
            SavedSearch.description.ilike(f"%{search_query}%"),
            SavedSearch.query.ilike(f"%{search_query}%"),
        )
        
        result = await db.execute(
            select(SavedSearch)
            .filter(
                and_(
                    SavedSearch.user_id == user_id,
                    search_filter
                )
            )
            .order_by(SavedSearch.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_alert_enabled_searches(
        self, db: AsyncSession, *, frequency: str
    ) -> List[SavedSearch]:
        """Get all saved searches with alerts enabled for a specific frequency"""
        result = await db.execute(
            select(SavedSearch)
            .options(selectinload(SavedSearch.user))
            .filter(
                and_(
                    SavedSearch.alert_enabled == True,
                    SavedSearch.alert_frequency == frequency
                )
            )
        )
        return result.scalars().all()

    async def update_alert_sent(
        self, db: AsyncSession, *, saved_search_id: int
    ) -> None:
        """Update the last alert sent timestamp"""
        saved_search = await self.get(db, id=saved_search_id)
        if saved_search:
            saved_search.last_alert_sent = datetime.utcnow()
            await db.commit()


saved_search = CRUDSavedSearch(SavedSearch)
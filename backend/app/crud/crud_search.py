from typing import Any, Dict, Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from sqlalchemy.orm import selectinload
from app.crud.base import CRUDBase
from app.models.search import Search, SearchStatus
from app.models.result import SearchResult
from datetime import datetime, timedelta
import hashlib
import json


class CRUDSearch(CRUDBase[Search, Dict[str, Any], Dict[str, Any]]):
    async def get_by_search_id(self, db: AsyncSession, *, search_id: str) -> Optional[Search]:
        result = await db.execute(select(Search).filter(Search.search_id == search_id))
        return result.scalar_one_or_none()

    async def get_with_results(self, db: AsyncSession, *, search_id: str) -> Optional[Search]:
        result = await db.execute(
            select(Search)
            .options(selectinload(Search.results))
            .filter(Search.search_id == search_id)
        )
        return result.scalar_one_or_none()

    async def get_user_searches(
        self, 
        db: AsyncSession, 
        *, 
        user_id: int, 
        skip: int = 0, 
        limit: int = 100,
        status: Optional[SearchStatus] = None,
        query_type: Optional[str] = None
    ) -> List[Search]:
        query = select(Search).filter(Search.user_id == user_id)
        
        if status:
            query = query.filter(Search.status == status)
        if query_type:
            query = query.filter(Search.query_type == query_type)
            
        query = query.order_by(Search.created_at.desc()).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()

    async def get_by_cache_key(
        self, db: AsyncSession, *, cache_key: str
    ) -> Optional[Search]:
        """Get a cached search result that hasn't expired"""
        result = await db.execute(
            select(Search)
            .options(selectinload(Search.results))
            .filter(
                and_(
                    Search.cache_key == cache_key,
                    Search.status == SearchStatus.COMPLETED,
                    Search.cached_until > datetime.utcnow()
                )
            )
        )
        return result.scalar_one_or_none()

    def generate_cache_key(self, query: str, query_type: str, deep_search: bool = False) -> str:
        """Generate a cache key for a search"""
        cache_data = {
            "query": query.lower().strip(),
            "query_type": query_type,
            "deep_search": deep_search
        }
        cache_string = json.dumps(cache_data, sort_keys=True)
        return hashlib.md5(cache_string.encode()).hexdigest()

    async def create_search(
        self, 
        db: AsyncSession, 
        *, 
        user_id: int,
        query: str,
        query_type: str,
        deep_search: bool = False,
        sources_requested: Optional[List[str]] = None,
        filters: Optional[Dict[str, Any]] = None
    ) -> Search:
        """Create a new search record"""
        cache_key = self.generate_cache_key(query, query_type, deep_search)
        
        search = Search(
            user_id=user_id,
            query=query,
            query_type=query_type,
            deep_search=deep_search,
            sources_requested=sources_requested or [],
            filters=filters or {},
            cache_key=cache_key,
            status=SearchStatus.PENDING
        )
        
        db.add(search)
        await db.commit()
        await db.refresh(search)
        return search

    async def update_search_status(
        self,
        db: AsyncSession,
        *,
        search_id: str,
        status: SearchStatus,
        confidence_score: Optional[float] = None,
        processing_time_ms: Optional[int] = None,
        sources_used: Optional[List[str]] = None,
        cache_duration_hours: int = 1
    ) -> Optional[Search]:
        """Update search status and metadata"""
        search = await self.get_by_search_id(db, search_id=search_id)
        if not search:
            return None
            
        search.status = status
        
        if status == SearchStatus.PROCESSING:
            search.started_at = datetime.utcnow()
        elif status == SearchStatus.COMPLETED:
            search.completed_at = datetime.utcnow()
            search.cached_until = datetime.utcnow() + timedelta(hours=cache_duration_hours)
            
            if search.started_at:
                search.processing_time_ms = int(
                    (search.completed_at - search.started_at).total_seconds() * 1000
                )
                
        if confidence_score is not None:
            search.confidence_score = confidence_score
        if processing_time_ms is not None:
            search.processing_time_ms = processing_time_ms
        if sources_used is not None:
            search.sources_used = sources_used
            
        await db.commit()
        await db.refresh(search)
        return search

    async def add_search_result(
        self,
        db: AsyncSession,
        *,
        search_id: int,
        source: str,
        result_type: str,
        value: str,
        display_name: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        confidence: int = 50,
        is_verified: bool = False
    ) -> SearchResult:
        """Add a result to a search"""
        result = SearchResult(
            search_id=search_id,
            source=source,
            result_type=result_type,
            value=value,
            display_name=display_name,
            metadata=metadata or {},
            confidence=confidence,
            is_verified=is_verified
        )
        
        db.add(result)
        await db.commit()
        await db.refresh(result)
        return result

    async def get_search_statistics(
        self, db: AsyncSession, *, user_id: Optional[int] = None, days: int = 30
    ) -> Dict[str, Any]:
        """Get search statistics for analytics"""
        since_date = datetime.utcnow() - timedelta(days=days)
        
        query = select(
            func.count(Search.id).label("total_searches"),
            func.count(func.distinct(Search.user_id)).label("unique_users"),
            func.avg(Search.confidence_score).label("avg_confidence"),
            func.avg(Search.processing_time_ms).label("avg_processing_time"),
            func.sum(Search.total_emails).label("total_emails_found"),
            func.sum(Search.total_profiles).label("total_profiles_found"),
        ).filter(Search.created_at >= since_date)
        
        if user_id:
            query = query.filter(Search.user_id == user_id)
            
        result = await db.execute(query)
        stats = result.first()
        
        # Get search type distribution
        type_query = select(
            Search.query_type,
            func.count(Search.id).label("count")
        ).filter(Search.created_at >= since_date)
        
        if user_id:
            type_query = type_query.filter(Search.user_id == user_id)
            
        type_query = type_query.group_by(Search.query_type)
        
        type_result = await db.execute(type_query)
        type_distribution = {row.query_type: row.count for row in type_result}
        
        return {
            "total_searches": stats.total_searches or 0,
            "unique_users": stats.unique_users or 0,
            "avg_confidence_score": float(stats.avg_confidence or 0),
            "avg_processing_time_ms": float(stats.avg_processing_time or 0),
            "total_emails_found": stats.total_emails_found or 0,
            "total_profiles_found": stats.total_profiles_found or 0,
            "query_type_distribution": type_distribution,
            "period_days": days
        }

    async def clean_old_searches(
        self, db: AsyncSession, *, days_to_keep: int = 90
    ) -> int:
        """Delete old searches and their results"""
        cutoff_date = datetime.utcnow() - timedelta(days=days_to_keep)
        
        # Get searches to delete
        result = await db.execute(
            select(Search.id).filter(Search.created_at < cutoff_date)
        )
        search_ids = [row[0] for row in result.fetchall()]
        
        if search_ids:
            # Delete searches (results will cascade)
            await db.execute(
                select(Search).filter(Search.id.in_(search_ids))
            )
            for search_id in search_ids:
                search = await self.get(db, id=search_id)
                if search:
                    await db.delete(search)
                    
            await db.commit()
            
        return len(search_ids)


search = CRUDSearch(Search)
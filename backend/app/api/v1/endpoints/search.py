from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import List, Dict, Any, Optional, AsyncGenerator
from datetime import datetime, timedelta
import asyncio
import hashlib
import csv
import io
import json
from json import JSONEncoder
import logging

from app.api import deps
from app.models.user import User
from app.models.search import Search, SearchStatus
from app.models.result import SearchResult
from app.services.osint_engine import OSINTEngine
from app.services.redis_service import redis_service
from app.core.security import sanitize_input
from app.core.config import settings
from app.core.logging import log_performance, get_logger, log_event, log_metric
from app.api.v1.schemas.search import (
    SearchRequest, SearchResponse, BulkSearchRequest,
    ExportFormat, SearchExportResponse
)

router = APIRouter()
osint_engine = OSINTEngine()
logger = get_logger(__name__)


@router.post("/search", response_model=SearchResponse)
async def search_contact(
    search_request: SearchRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
    _: None = Depends(deps.check_rate_limit)
):
    """
    Perform OSINT search for contact information.
    Supports email, phone, name, LinkedIn URL, and username queries.
    Results are cached for improved performance.
    """
    # Sanitize input
    query = sanitize_input(search_request.query)
    if not query:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid query provided"
        )
    
    # Generate cache key
    cache_key = redis_service.generate_cache_key(
        "search", query, current_user.rate_limit_tier
    )
    
    # Check cache
    cached_result = await redis_service.get(cache_key)
    if cached_result and not search_request.force_refresh:
        # Create search record with cached status
        search = Search(
            search_id=cached_result.get("search_id"),
            user_id=current_user.id,
            query=query,
            query_type=cached_result.get("query_type"),
            status=SearchStatus.CACHED,
            confidence_score=cached_result.get("confidence_score"),
            created_at=datetime.utcnow(),
            completed_at=datetime.utcnow(),
            total_emails=cached_result.get("summary", {}).get("total_emails", 0),
            total_profiles=cached_result.get("summary", {}).get("total_profiles", 0),
            total_hosts=cached_result.get("summary", {}).get("total_hosts", 0),
            sources_used=cached_result.get("summary", {}).get("sources_used", []),
            cache_key=cache_key,
            cached_until=datetime.utcnow() + timedelta(seconds=settings.CACHE_TTL)
        )
        db.add(search)
        await db.commit()
        
        return SearchResponse(**cached_result, cached=True)
    
    # Create new search record
    search = Search(
        search_id=hashlib.sha256(
            f"{query}{datetime.utcnow().isoformat()}".encode()
        ).hexdigest()[:16],
        user_id=current_user.id,
        query=query,
        query_type="unknown",
        status=SearchStatus.PENDING,
        created_at=datetime.utcnow(),
        cache_key=cache_key
    )
    db.add(search)
    await db.commit()
    await db.refresh(search)
    
    # Run search in background
    background_tasks.add_task(
        process_search,
        search_id=search.id,
        query=query,
        sources=search_request.sources,
        db_session=db
    )
    
    return SearchResponse(
        search_id=search.search_id,
        query=query,
        status=SearchStatus.PROCESSING.value,
        message="Search initiated. Use WebSocket or poll for results."
    )


@log_performance("process_search")
async def process_search(
    search_id: int,
    query: str,
    sources: Optional[List[str]],
    db_session: AsyncSession
):
    """Process search in background with comprehensive logging"""
    search = None
    try:
        # Log search start
        log_event(
            logger,
            "search_processing_started",
            search_id=search_id,
            query_length=len(query),
            sources=sources
        )
        
        # Get search record
        result = await db_session.execute(
            select(Search).where(Search.id == search_id)
        )
        search = result.scalar_one()
        
        # Update status
        search.status = SearchStatus.PROCESSING
        await db_session.commit()
        
        # Run OSINT engine with timing
        start_time = datetime.utcnow()
        results = await osint_engine.aggregate_results(query, sources)
        processing_time_ms = int((datetime.utcnow() - start_time).total_seconds() * 1000)
        
        # Log OSINT results
        log_event(
            logger,
            "osint_processing_completed",
            search_id=search_id,
            processing_time_ms=processing_time_ms,
            query_type=results.get("query_type"),
            confidence_score=results.get("confidence_score"),
            total_results=len(results.get("results", []))
        )
        
        # Update search record
        search.query_type = results.get("query_type")
        search.confidence_score = results.get("confidence_score")
        search.status = SearchStatus.COMPLETED
        search.completed_at = datetime.utcnow()
        search.processing_time_ms = processing_time_ms
        search.total_emails = results.get("summary", {}).get("total_emails", 0)
        search.total_profiles = results.get("summary", {}).get("total_profiles", 0)
        search.total_hosts = results.get("summary", {}).get("total_hosts", 0)
        search.sources_used = results.get("summary", {}).get("sources_used", [])
        
        # Save individual results
        for result_data in results.get("results", []):
            # Save emails
            for email in result_data.get("emails", []):
                result = SearchResult(
                    search_id=search.id,
                    source=result_data.get("source"),
                    result_type="email",
                    value=email,
                    confidence=80
                )
                db_session.add(result)
            
            # Save profiles
            for profile in result_data.get("profiles", []):
                result = SearchResult(
                    search_id=search.id,
                    source=result_data.get("source"),
                    result_type="profile",
                    value=profile.get("url"),
                    result_metadata=profile,
                    confidence=90
                )
                db_session.add(result)
            
            # Save hosts
            for host in result_data.get("hosts", []):
                result = SearchResult(
                    search_id=search.id,
                    source=result_data.get("source"),
                    result_type="host",
                    value=host,
                    confidence=70
                )
                db_session.add(result)
        
        await db_session.commit()
        
        # Log search completion metrics
        log_metric("search_processing_time", processing_time_ms, unit="ms", 
                  query_type=search.query_type,
                  confidence_score=search.confidence_score)
        log_metric("search_results_count", search.total_emails + search.total_profiles, 
                  unit="count", query_type=search.query_type)
        
        # Cache results
        await redis_service.set(
            search.cache_key,
            results,
            expire=settings.CACHE_TTL
        )
        
        log_event(
            logger,
            "search_processing_completed",
            search_id=search_id,
            status="success",
            total_time_ms=processing_time_ms
        )
        
    except Exception as e:
        # Log failure
        log_event(
            logger,
            "search_processing_failed",
            level=logging.ERROR,
            search_id=search_id,
            error_type=type(e).__name__,
            error_message=str(e)
        )
        
        # Update search status to failed
        if search:
            search.status = SearchStatus.FAILED
            await db_session.commit()
        raise


@router.post("/bulk-search", response_model=List[SearchResponse])
async def bulk_search(
    bulk_request: BulkSearchRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user),
    _: None = Depends(deps.check_rate_limit)
):
    """
    Perform bulk OSINT searches (up to 10 queries).
    Each query is processed independently.
    """
    if len(bulk_request.queries) > 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum 10 queries allowed per bulk request"
        )
    
    responses = []
    for query in bulk_request.queries:
        # Create individual search request
        search_req = SearchRequest(
            query=query,
            sources=bulk_request.sources,
            force_refresh=bulk_request.force_refresh
        )
        
        # Process each search
        response = await search_contact(
            search_req,
            background_tasks,
            db,
            current_user,
            None  # Rate limit already checked
        )
        responses.append(response)
    
    return responses


@router.get("/export/{format}", response_model=SearchExportResponse)
async def export_searches(
    format: ExportFormat,
    search_ids: Optional[List[str]] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Export search results in various formats (JSON, CSV, PDF).
    Can filter by search IDs or date range.
    """
    # Build query
    query = select(Search).where(Search.user_id == current_user.id)
    
    if search_ids:
        query = query.where(Search.search_id.in_(search_ids))
    
    if start_date:
        query = query.where(Search.created_at >= start_date)
    
    if end_date:
        query = query.where(Search.created_at <= end_date)
    
    # Execute query
    result = await db.execute(query)
    searches = result.scalars().all()
    
    if not searches:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No searches found for export"
        )
    
    # Prepare export data
    export_data = []
    for search in searches:
        # Get results
        result = await db.execute(
            select(SearchResult).where(SearchResult.search_id == search.id)
        )
        results = result.scalars().all()
        
        search_data = {
            "search_id": search.search_id,
            "query": search.query,
            "query_type": search.query_type,
            "confidence_score": search.confidence_score,
            "created_at": search.created_at.isoformat(),
            "results": [
                {
                    "type": r.result_type,
                    "value": r.value,
                    "source": r.source,
                    "confidence": r.confidence
                }
                for r in results
            ]
        }
        export_data.append(search_data)
    
    # Format based on requested type
    if format == ExportFormat.JSON:
        return SearchExportResponse(
            format=format,
            data=export_data,
            filename=f"recontactical_export_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
        )
    
    elif format == ExportFormat.CSV:
        # Convert to CSV format
        csv_data = []
        for search in export_data:
            for result in search["results"]:
                csv_data.append({
                    "search_id": search["search_id"],
                    "query": search["query"],
                    "query_type": search["query_type"],
                    "result_type": result["type"],
                    "result_value": result["value"],
                    "source": result["source"],
                    "confidence": result["confidence"],
                    "created_at": search["created_at"]
                })
        
        return SearchExportResponse(
            format=format,
            data=csv_data,
            filename=f"recontactical_export_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
        )
    
    else:  # PDF
        # For PDF, we'll return the data and let the frontend handle PDF generation
        return SearchExportResponse(
            format=format,
            data=export_data,
            filename=f"recontactical_export_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.pdf"
        )


@router.get("/search/{search_id}", response_model=SearchResponse)
async def get_search_results(
    search_id: str,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """Get results for a specific search by ID"""
    # Get search
    result = await db.execute(
        select(Search).where(
            Search.search_id == search_id,
            Search.user_id == current_user.id
        )
    )
    search = result.scalar_one_or_none()
    
    if not search:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Search not found"
        )
    
    # Get results
    result = await db.execute(
        select(SearchResult).where(SearchResult.search_id == search.id)
    )
    results = result.scalars().all()
    
    # Format response
    response_data = {
        "search_id": search.search_id,
        "query": search.query,
        "query_type": search.query_type,
        "status": search.status.value,
        "confidence_score": search.confidence_score,
        "timestamp": search.created_at.isoformat(),
        "results": [],
        "summary": {
            "total_emails": search.total_emails,
            "total_profiles": search.total_profiles,
            "total_hosts": search.total_hosts,
            "sources_used": search.sources_used or []
        }
    }
    
    # Group results by source
    results_by_source = {}
    for r in results:
        if r.source not in results_by_source:
            results_by_source[r.source] = {
                "source": r.source,
                "emails": [],
                "profiles": [],
                "hosts": []
            }
        
        if r.result_type == "email":
            results_by_source[r.source]["emails"].append(r.value)
        elif r.result_type == "profile":
            results_by_source[r.source]["profiles"].append({
                "url": r.value,
                "metadata": r.result_metadata
            })
        elif r.result_type == "host":
            results_by_source[r.source]["hosts"].append(r.value)
    
    response_data["results"] = list(results_by_source.values())
    
    return SearchResponse(**response_data)


@router.get("/export/json/{search_id}")
async def export_search_json(
    search_id: str,
    include_metadata: bool = True,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Export a single search result as JSON with streaming support for large datasets.
    
    Parameters:
    - search_id: The search ID to export
    - include_metadata: Include full metadata for results (default: True)
    """
    # Get search
    result = await db.execute(
        select(Search).where(
            Search.search_id == search_id,
            Search.user_id == current_user.id
        )
    )
    search = result.scalar_one_or_none()
    
    if not search:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Search not found"
        )
    
    # Create filename
    filename = f"recontactical_search_{search_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
    
    async def generate_json_stream() -> AsyncGenerator[bytes, None]:
        """Stream JSON data for large result sets"""
        # Start JSON object
        yield b'{\n'
        
        # Add search metadata
        search_meta = {
            "search_id": search.search_id,
            "query": search.query,
            "query_type": search.query_type,
            "status": search.status.value,
            "confidence_score": search.confidence_score,
            "created_at": search.created_at.isoformat(),
            "completed_at": search.completed_at.isoformat() if search.completed_at else None,
            "processing_time_ms": search.processing_time_ms,
            "total_emails": search.total_emails,
            "total_profiles": search.total_profiles,
            "total_hosts": search.total_hosts,
            "sources_used": search.sources_used or []
        }
        
        yield f'  "metadata": {json.dumps(search_meta, indent=2)},\n'.encode()
        yield b'  "results": [\n'
        
        # Stream results
        result = await db.execute(
            select(SearchResult).where(SearchResult.search_id == search.id)
        )
        results = result.scalars().all()
        
        for i, r in enumerate(results):
            result_data = {
                "type": r.result_type,
                "value": r.value,
                "source": r.source,
                "confidence": r.confidence,
                "created_at": r.created_at.isoformat()
            }
            
            if include_metadata and r.result_metadata:
                result_data["metadata"] = r.result_metadata
                
            json_str = json.dumps(result_data, indent=4)
            # Add proper formatting
            formatted = "\n".join(f"    {line}" for line in json_str.split("\n"))
            
            yield formatted.encode()
            if i < len(results) - 1:
                yield b',\n'
            else:
                yield b'\n'
                
        yield b'  ]\n}\n'
    
    return StreamingResponse(
        generate_json_stream(),
        media_type="application/json",
        headers={
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )


@router.get("/export/csv/{search_id}")
async def export_search_csv(
    search_id: str,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Export a single search result as CSV with streaming support.
    
    CSV columns:
    - search_id, query, query_type, result_type, result_value, source, confidence, created_at
    """
    # Get search
    result = await db.execute(
        select(Search).where(
            Search.search_id == search_id,
            Search.user_id == current_user.id
        )
    )
    search = result.scalar_one_or_none()
    
    if not search:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Search not found"
        )
    
    # Create filename
    filename = f"recontactical_search_{search_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
    
    async def generate_csv_stream() -> AsyncGenerator[bytes, None]:
        """Stream CSV data"""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            "search_id", "query", "query_type", "confidence_score",
            "result_type", "result_value", "source", "result_confidence",
            "search_created_at", "result_created_at"
        ])
        output.seek(0)
        yield output.read().encode()
        
        # Stream results
        result = await db.execute(
            select(SearchResult).where(SearchResult.search_id == search.id)
        )
        results = result.scalars().all()
        
        for r in results:
            output = io.StringIO()
            writer = csv.writer(output)
            writer.writerow([
                search.search_id,
                search.query,
                search.query_type,
                search.confidence_score,
                r.result_type,
                r.value,
                r.source,
                r.confidence,
                search.created_at.isoformat(),
                r.created_at.isoformat()
            ])
            output.seek(0)
            yield output.read().encode()
    
    return StreamingResponse(
        generate_csv_stream(),
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )


@router.post("/export/bulk")
async def export_bulk_searches(
    search_ids: List[str],
    format: ExportFormat = ExportFormat.JSON,
    include_metadata: bool = True,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Export multiple search results in a single file.
    
    Parameters:
    - search_ids: List of search IDs to export
    - format: Export format (json or csv)
    - include_metadata: Include full metadata (JSON only)
    """
    if len(search_ids) > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum 100 searches allowed per bulk export"
        )
    
    # Verify all searches belong to user
    result = await db.execute(
        select(Search).where(
            and_(
                Search.search_id.in_(search_ids),
                Search.user_id == current_user.id
            )
        )
    )
    searches = result.scalars().all()
    
    if len(searches) != len(search_ids):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="One or more searches not found"
        )
    
    timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
    
    if format == ExportFormat.JSON:
        filename = f"recontactical_bulk_export_{timestamp}.json"
        
        async def generate_bulk_json() -> AsyncGenerator[bytes, None]:
            yield b'{\n  "export_metadata": {\n'
            yield f'    "exported_at": "{datetime.utcnow().isoformat()}",\n'.encode()
            yield f'    "total_searches": {len(searches)},\n'.encode()
            yield f'    "user_id": {current_user.id}\n'.encode()
            yield b'  },\n  "searches": [\n'
            
            for i, search in enumerate(searches):
                # Get results for this search
                result = await db.execute(
                    select(SearchResult).where(SearchResult.search_id == search.id)
                )
                results = result.scalars().all()
                
                search_data = {
                    "search_id": search.search_id,
                    "query": search.query,
                    "query_type": search.query_type,
                    "confidence_score": search.confidence_score,
                    "created_at": search.created_at.isoformat(),
                    "results": []
                }
                
                for r in results:
                    result_data = {
                        "type": r.result_type,
                        "value": r.value,
                        "source": r.source,
                        "confidence": r.confidence
                    }
                    if include_metadata and r.result_metadata:
                        result_data["metadata"] = r.result_metadata
                    search_data["results"].append(result_data)
                
                json_str = json.dumps(search_data, indent=4)
                formatted = "\n".join(f"    {line}" for line in json_str.split("\n"))
                
                yield formatted.encode()
                if i < len(searches) - 1:
                    yield b',\n'
                else:
                    yield b'\n'
                    
            yield b'  ]\n}\n'
        
        return StreamingResponse(
            generate_bulk_json(),
            media_type="application/json",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
        
    else:  # CSV format
        filename = f"recontactical_bulk_export_{timestamp}.csv"
        
        async def generate_bulk_csv() -> AsyncGenerator[bytes, None]:
            output = io.StringIO()
            writer = csv.writer(output)
            
            # Write header
            writer.writerow([
                "search_id", "query", "query_type", "confidence_score",
                "result_type", "result_value", "source", "result_confidence",
                "search_created_at", "result_created_at", "profile_url", "profile_platform"
            ])
            output.seek(0)
            yield output.read().encode()
            
            for search in searches:
                # Get results
                result = await db.execute(
                    select(SearchResult).where(SearchResult.search_id == search.id)
                )
                results = result.scalars().all()
                
                for r in results:
                    output = io.StringIO()
                    writer = csv.writer(output)
                    
                    # Extract profile data if available
                    profile_url = ""
                    profile_platform = ""
                    if r.result_type == "profile" and r.result_metadata:
                        profile_url = r.result_metadata.get("url", "")
                        profile_platform = r.result_metadata.get("platform", "")
                    
                    writer.writerow([
                        search.search_id,
                        search.query,
                        search.query_type,
                        search.confidence_score,
                        r.result_type,
                        r.value,
                        r.source,
                        r.confidence,
                        search.created_at.isoformat(),
                        r.created_at.isoformat(),
                        profile_url,
                        profile_platform
                    ])
                    output.seek(0)
                    yield output.read().encode()
        
        return StreamingResponse(
            generate_bulk_csv(),
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
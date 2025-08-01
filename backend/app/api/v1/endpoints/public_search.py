from fastapi import APIRouter, HTTPException, BackgroundTasks, Request
from typing import Optional, List, Dict, Any
from datetime import datetime
import asyncio
import hashlib

from app.services.osint_engine import OSINTEngine
from app.services.redis_service import redis_service
from app.core.security import sanitize_input
from app.core.config import settings
from app.api.v1.schemas.search import SearchRequest, SearchResponse, ContactInfo, SearchResult, SearchSummary

router = APIRouter()
osint_engine = OSINTEngine()


@router.post("/search", response_model=SearchResponse)
async def public_search_contact(
    search_request: SearchRequest,
    background_tasks: BackgroundTasks,
    request: Request
):
    """
    Public OSINT search endpoint - no authentication required.
    Demo mode for testing purposes.
    """
    # Sanitize input
    query = sanitize_input(search_request.query)
    if not query:
        raise HTTPException(
            status_code=400,
            detail="Invalid query provided"
        )
    
    # Generate cache key
    deep_search = getattr(search_request, 'deep_search', False)
    cache_key = f"public_search:{hashlib.md5(f'{query}:{deep_search}'.encode()).hexdigest()}"
    
    # Check cache
    cached_result = await redis_service.get(cache_key)
    if cached_result and not search_request.force_refresh:
        return SearchResponse(**cached_result, cached=True)
    
    try:
        # Run OSINT search
        start_time = datetime.utcnow()
        results = await osint_engine.aggregate_results(
            query,
            search_request.sources or ["theharvester", "sherlock", "emailrep"]
        )
        
        # Format response
        contact_info = ContactInfo(
            full_name=results.get("full_name"),
            email_addresses=results.get("email_addresses", []),
            phone_numbers=results.get("phone_numbers", []),
            social_profiles=results.get("social_profiles", {}),
            company=results.get("company"),
            job_title=results.get("job_title"),
            location=results.get("location"),
            websites=results.get("websites", []),
            additional_info=results.get("additional_info", {}),
            confidence_score=results.get("confidence_score", 0.0),
            sources=results.get("sources", []),
            last_updated=datetime.utcnow()
        )
        
        import uuid
        
        # Create search results
        search_results = []
        if contact_info.email_addresses:
            search_results.append(SearchResult(
                source="demo_osint",
                emails=contact_info.email_addresses,
                profiles=[{"platform": k, "url": v} for k, v in contact_info.social_profiles.items()],
                hosts=[],
                ips=[],
                timestamp=datetime.utcnow().isoformat()
            ))
        
        # Create summary
        summary = SearchSummary(
            total_emails=len(contact_info.email_addresses),
            total_profiles=len(contact_info.social_profiles),
            total_hosts=0,
            sources_used=["demo_osint"]
        )
        
        response_data = {
            "search_id": str(uuid.uuid4()),
            "query": query,
            "query_type": "name",
            "status": "success",
            "confidence_score": contact_info.confidence_score,
            "timestamp": datetime.utcnow().isoformat(),
            "results": [r.dict() for r in search_results],
            "summary": summary.dict(),
            "cached": False,
            "message": f"Found {len(contact_info.email_addresses)} emails and {len(contact_info.social_profiles)} social profiles"
        }
        
        # Cache results
        await redis_service.set(
            cache_key,
            response_data,
            expire=3600  # 1 hour cache
        )
        
        return SearchResponse(**response_data)
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )


@router.post("/bulk-search", response_model=List[SearchResponse])
async def public_bulk_search(
    queries: List[str],
    deep_search: bool = False,
    background_tasks: BackgroundTasks = None,
    request: Request = None
):
    """
    Public bulk search endpoint - limited to 5 queries.
    """
    if len(queries) > 5:
        raise HTTPException(
            status_code=400,
            detail="Maximum 5 queries allowed for public bulk search"
        )
    
    responses = []
    for query in queries:
        search_req = SearchRequest(
            query=query,
            deep_search=deep_search,
            force_refresh=False
        )
        
        try:
            response = await public_search_contact(
                search_req,
                background_tasks,
                request
            )
            responses.append(response)
        except Exception as e:
            responses.append({
                "query": query,
                "status": "error",
                "data": None,
                "error": str(e)
            })
    
    return responses


@router.get("/demo")
async def demo_info():
    """Get demo mode information"""
    return {
        "mode": "demo",
        "limits": {
            "search": "Unlimited single searches",
            "bulk_search": "5 queries per request",
            "rate_limit": "No rate limiting in demo mode",
            "cache": "1 hour cache retention"
        },
        "available_endpoints": [
            "/api/v1/public/search",
            "/api/v1/public/bulk-search",
            "/api/v1/public/demo"
        ],
        "note": "This is a demo mode. For production use, authentication is required."
    }
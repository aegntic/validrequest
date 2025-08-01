"""
Unit tests for search API endpoints.
"""
import pytest
from unittest.mock import patch, AsyncMock
from datetime import datetime
import json

from app.models.search import SearchStatus
from app.api.v1.schemas.search import ExportFormat


class TestSearchEndpoints:
    """Test cases for search API endpoints."""
    
    @pytest.mark.asyncio
    async def test_search_contact_success(self, client, auth_headers, mock_osint_engine):
        """Test successful contact search."""
        with patch('app.api.v1.endpoints.search.osint_engine', mock_osint_engine):
            response = await client.post(
                "/api/v1/search/search",
                json={"query": "test@example.com", "sources": ["theharvester"]},
                headers=auth_headers
            )
        
        assert response.status_code == 200
        data = response.json()
        assert "search_id" in data
        assert data["query"] == "test@example.com"
        assert data["status"] == "processing"
    
    @pytest.mark.asyncio
    async def test_search_contact_invalid_query(self, client, auth_headers):
        """Test search with invalid query."""
        response = await client.post(
            "/api/v1/search/search",
            json={"query": ""},
            headers=auth_headers
        )
        
        assert response.status_code == 400
        assert "Invalid query" in response.json()["detail"]
    
    @pytest.mark.asyncio
    async def test_search_contact_cached_result(self, client, auth_headers, redis_client):
        """Test search returning cached result."""
        # Pre-populate cache
        cached_data = {
            "search_id": "cached_123",
            "query": "test@example.com",
            "query_type": "email",
            "confidence_score": 0.85,
            "summary": {
                "total_emails": 2,
                "total_profiles": 0,
                "total_hosts": 1,
                "sources_used": ["theharvester"]
            }
        }
        await redis_client.set("search:test@example.com:basic", json.dumps(cached_data))
        
        response = await client.post(
            "/api/v1/search/search",
            json={"query": "test@example.com"},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["cached"] is True
        assert data["search_id"] == "cached_123"
    
    @pytest.mark.asyncio
    async def test_search_contact_force_refresh(self, client, auth_headers, redis_client, mock_osint_engine):
        """Test search with force refresh ignoring cache."""
        # Pre-populate cache
        await redis_client.set("search:test@example.com:basic", json.dumps({"cached": True}))
        
        with patch('app.api.v1.endpoints.search.osint_engine', mock_osint_engine):
            response = await client.post(
                "/api/v1/search/search",
                json={"query": "test@example.com", "force_refresh": True},
                headers=auth_headers
            )
        
        assert response.status_code == 200
        data = response.json()
        assert "cached" not in data or data.get("cached") is False
    
    @pytest.mark.asyncio
    async def test_search_contact_unauthorized(self, client):
        """Test search without authentication."""
        response = await client.post(
            "/api/v1/search/search",
            json={"query": "test@example.com"}
        )
        
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_search_contact_api_key_auth(self, client, api_key_headers, mock_osint_engine):
        """Test search with API key authentication."""
        with patch('app.api.v1.endpoints.search.osint_engine', mock_osint_engine):
            response = await client.post(
                "/api/v1/search/search",
                json={"query": "test@example.com"},
                headers=api_key_headers
            )
        
        assert response.status_code == 200
    
    # Bulk search tests
    @pytest.mark.asyncio
    async def test_bulk_search_success(self, client, auth_headers, mock_osint_engine):
        """Test successful bulk search."""
        with patch('app.api.v1.endpoints.search.osint_engine', mock_osint_engine):
            response = await client.post(
                "/api/v1/search/bulk-search",
                json={
                    "queries": ["test1@example.com", "test2@example.com"],
                    "sources": ["theharvester"]
                },
                headers=auth_headers
            )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert all("search_id" in item for item in data)
    
    @pytest.mark.asyncio
    async def test_bulk_search_limit_exceeded(self, client, auth_headers):
        """Test bulk search with too many queries."""
        response = await client.post(
            "/api/v1/search/bulk-search",
            json={
                "queries": [f"test{i}@example.com" for i in range(11)],
                "sources": ["theharvester"]
            },
            headers=auth_headers
        )
        
        assert response.status_code == 400
        assert "Maximum 10 queries" in response.json()["detail"]
    
    # Get search results tests
    @pytest.mark.asyncio
    async def test_get_search_results_success(self, client, auth_headers, db_session, test_user):
        """Test getting search results by ID."""
        # Create a search record
        from app.models.search import Search
        search = Search(
            search_id="test_search_123",
            user_id=test_user.id,
            query="test@example.com",
            query_type="email",
            status=SearchStatus.COMPLETED,
            confidence_score=0.85,
            total_emails=2,
            total_profiles=1,
            total_hosts=1,
            sources_used=["theharvester", "sherlock"]
        )
        db_session.add(search)
        await db_session.commit()
        
        response = await client.get(
            f"/api/v1/search/search/test_search_123",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["search_id"] == "test_search_123"
        assert data["query"] == "test@example.com"
        assert data["confidence_score"] == 0.85
    
    @pytest.mark.asyncio
    async def test_get_search_results_not_found(self, client, auth_headers):
        """Test getting non-existent search results."""
        response = await client.get(
            "/api/v1/search/search/nonexistent_id",
            headers=auth_headers
        )
        
        assert response.status_code == 404
        assert "Search not found" in response.json()["detail"]
    
    @pytest.mark.asyncio
    async def test_get_search_results_wrong_user(self, client, auth_headers, db_session):
        """Test getting search results for another user."""
        # Create a search for different user
        from app.models.search import Search
        from app.models.user import User
        
        other_user = User(
            username="otheruser",
            email="other@example.com",
            hashed_password="hash"
        )
        db_session.add(other_user)
        await db_session.commit()
        
        search = Search(
            search_id="other_user_search",
            user_id=other_user.id,
            query="test@example.com",
            query_type="email",
            status=SearchStatus.COMPLETED
        )
        db_session.add(search)
        await db_session.commit()
        
        response = await client.get(
            "/api/v1/search/search/other_user_search",
            headers=auth_headers
        )
        
        assert response.status_code == 404
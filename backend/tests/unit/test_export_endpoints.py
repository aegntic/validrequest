"""
Unit tests for export API endpoints.
"""
import pytest
from datetime import datetime, timedelta

from app.models.search import Search, SearchStatus
from app.models.result import SearchResult
from app.api.v1.schemas.search import ExportFormat


class TestExportEndpoints:
    """Test cases for export API endpoints."""
    
    @pytest.mark.asyncio
    async def test_export_json_success(self, client, auth_headers, db_session, test_user):
        """Test successful JSON export."""
        # Create test data
        search = Search(
            search_id="export_test_1",
            user_id=test_user.id,
            query="test@example.com",
            query_type="email",
            status=SearchStatus.COMPLETED,
            confidence_score=0.85,
            total_emails=2,
            total_profiles=0,
            total_hosts=1,
            sources_used=["theharvester"],
            created_at=datetime.utcnow()
        )
        db_session.add(search)
        await db_session.commit()
        
        # Add results
        result1 = SearchResult(
            search_id=search.id,
            source="theharvester",
            result_type="email",
            value="test@example.com",
            confidence=80
        )
        result2 = SearchResult(
            search_id=search.id,
            source="theharvester",
            result_type="host",
            value="example.com",
            confidence=70
        )
        db_session.add_all([result1, result2])
        await db_session.commit()
        
        response = await client.get(
            "/api/v1/search/export/json",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["format"] == "json"
        assert len(data["data"]) == 1
        assert data["data"][0]["search_id"] == "export_test_1"
        assert len(data["data"][0]["results"]) == 2
        assert data["filename"].endswith(".json")
    
    @pytest.mark.asyncio
    async def test_export_csv_success(self, client, auth_headers, db_session, test_user):
        """Test successful CSV export."""
        # Create test data
        search = Search(
            search_id="export_test_csv",
            user_id=test_user.id,
            query="test@example.com",
            query_type="email",
            status=SearchStatus.COMPLETED,
            created_at=datetime.utcnow()
        )
        db_session.add(search)
        await db_session.commit()
        
        response = await client.get(
            "/api/v1/search/export/csv",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["format"] == "csv"
        assert isinstance(data["data"], list)
        assert data["filename"].endswith(".csv")
    
    @pytest.mark.asyncio
    async def test_export_pdf_success(self, client, auth_headers, db_session, test_user):
        """Test successful PDF export metadata."""
        # Create test data
        search = Search(
            search_id="export_test_pdf",
            user_id=test_user.id,
            query="test@example.com",
            query_type="email",
            status=SearchStatus.COMPLETED,
            created_at=datetime.utcnow()
        )
        db_session.add(search)
        await db_session.commit()
        
        response = await client.get(
            "/api/v1/search/export/pdf",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["format"] == "pdf"
        assert data["filename"].endswith(".pdf")
    
    @pytest.mark.asyncio
    async def test_export_with_search_ids_filter(self, client, auth_headers, db_session, test_user):
        """Test export with specific search IDs."""
        # Create multiple searches
        searches = []
        for i in range(3):
            search = Search(
                search_id=f"filter_test_{i}",
                user_id=test_user.id,
                query=f"test{i}@example.com",
                query_type="email",
                status=SearchStatus.COMPLETED,
                created_at=datetime.utcnow()
            )
            searches.append(search)
        db_session.add_all(searches)
        await db_session.commit()
        
        # Export only first two
        response = await client.get(
            "/api/v1/search/export/json?search_ids=filter_test_0&search_ids=filter_test_1",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 2
        search_ids = [item["search_id"] for item in data["data"]]
        assert "filter_test_0" in search_ids
        assert "filter_test_1" in search_ids
        assert "filter_test_2" not in search_ids
    
    @pytest.mark.asyncio
    async def test_export_with_date_range_filter(self, client, auth_headers, db_session, test_user):
        """Test export with date range filter."""
        # Create searches with different dates
        old_search = Search(
            search_id="old_search",
            user_id=test_user.id,
            query="old@example.com",
            query_type="email",
            status=SearchStatus.COMPLETED,
            created_at=datetime.utcnow() - timedelta(days=10)
        )
        recent_search = Search(
            search_id="recent_search",
            user_id=test_user.id,
            query="recent@example.com",
            query_type="email",
            status=SearchStatus.COMPLETED,
            created_at=datetime.utcnow() - timedelta(days=2)
        )
        db_session.add_all([old_search, recent_search])
        await db_session.commit()
        
        # Export only recent (last 5 days)
        start_date = (datetime.utcnow() - timedelta(days=5)).isoformat()
        response = await client.get(
            f"/api/v1/search/export/json?start_date={start_date}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 1
        assert data["data"][0]["search_id"] == "recent_search"
    
    @pytest.mark.asyncio
    async def test_export_no_results(self, client, auth_headers):
        """Test export with no search results."""
        response = await client.get(
            "/api/v1/search/export/json",
            headers=auth_headers
        )
        
        assert response.status_code == 404
        assert "No searches found" in response.json()["detail"]
    
    @pytest.mark.asyncio
    async def test_export_unauthorized(self, client):
        """Test export without authentication."""
        response = await client.get("/api/v1/search/export/json")
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_export_csv_format_structure(self, client, auth_headers, db_session, test_user):
        """Test CSV export data structure."""
        # Create search with multiple results
        search = Search(
            search_id="csv_structure_test",
            user_id=test_user.id,
            query="test@example.com",
            query_type="email",
            status=SearchStatus.COMPLETED,
            created_at=datetime.utcnow()
        )
        db_session.add(search)
        await db_session.commit()
        
        # Add various result types
        results = [
            SearchResult(
                search_id=search.id,
                source="theharvester",
                result_type="email",
                value="test@example.com",
                confidence=80
            ),
            SearchResult(
                search_id=search.id,
                source="sherlock",
                result_type="profile",
                value="https://twitter.com/test",
                confidence=90
            )
        ]
        db_session.add_all(results)
        await db_session.commit()
        
        response = await client.get(
            "/api/v1/search/export/csv",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Check CSV structure
        assert len(data["data"]) == 2  # Two results
        for row in data["data"]:
            assert "search_id" in row
            assert "query" in row
            assert "query_type" in row
            assert "result_type" in row
            assert "result_value" in row
            assert "source" in row
            assert "confidence" in row
            assert "created_at" in row
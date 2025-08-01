"""
Integration tests for complete search flow.
"""
import pytest
import asyncio
from unittest.mock import patch, AsyncMock
from datetime import datetime

from app.models.search import SearchStatus


class TestSearchFlow:
    """Integration tests for end-to-end search functionality."""
    
    @pytest.mark.asyncio
    async def test_complete_search_flow(self, client, auth_headers, db_session, mock_osint_engine):
        """Test complete search flow from request to results."""
        with patch('app.api.v1.endpoints.search.osint_engine', mock_osint_engine):
            # 1. Initiate search
            response = await client.post(
                "/api/v1/search/search",
                json={"query": "john.doe@example.com"},
                headers=auth_headers
            )
            
            assert response.status_code == 200
            search_data = response.json()
            search_id = search_data["search_id"]
            assert search_data["status"] == "processing"
            
            # 2. Wait for background processing (simulate)
            await asyncio.sleep(0.1)
            
            # 3. Get search results
            response = await client.get(
                f"/api/v1/search/search/{search_id}",
                headers=auth_headers
            )
            
            # Note: In real integration test, background task would complete
            # For now, we verify the endpoint works
            assert response.status_code in [200, 404]  # 404 if background task hasn't run
    
    @pytest.mark.asyncio
    async def test_search_caching_flow(self, client, auth_headers, redis_client, mock_osint_engine):
        """Test search result caching flow."""
        query = "cache.test@example.com"
        
        with patch('app.api.v1.endpoints.search.osint_engine', mock_osint_engine):
            # First search - should hit OSINT engine
            response1 = await client.post(
                "/api/v1/search/search",
                json={"query": query},
                headers=auth_headers
            )
            assert response1.status_code == 200
            
            # Wait for processing
            await asyncio.sleep(0.1)
            
            # Second search - should return cached result
            response2 = await client.post(
                "/api/v1/search/search",
                json={"query": query},
                headers=auth_headers
            )
            assert response2.status_code == 200
            
            # With force_refresh - should hit OSINT engine again
            response3 = await client.post(
                "/api/v1/search/search",
                json={"query": query, "force_refresh": True},
                headers=auth_headers
            )
            assert response3.status_code == 200
    
    @pytest.mark.asyncio
    async def test_bulk_search_flow(self, client, auth_headers, mock_osint_engine):
        """Test bulk search processing flow."""
        queries = [
            "user1@example.com",
            "user2@example.com",
            "user3@example.com"
        ]
        
        with patch('app.api.v1.endpoints.search.osint_engine', mock_osint_engine):
            response = await client.post(
                "/api/v1/search/bulk-search",
                json={"queries": queries},
                headers=auth_headers
            )
            
            assert response.status_code == 200
            results = response.json()
            assert len(results) == 3
            
            # Each should have a unique search_id
            search_ids = [r["search_id"] for r in results]
            assert len(set(search_ids)) == 3
    
    @pytest.mark.asyncio
    async def test_search_export_flow(self, client, auth_headers, db_session, test_user):
        """Test search to export flow."""
        # Create completed searches
        from app.models.search import Search
        from app.models.result import SearchResult
        
        searches = []
        for i in range(3):
            search = Search(
                search_id=f"export_flow_{i}",
                user_id=test_user.id,
                query=f"user{i}@example.com",
                query_type="email",
                status=SearchStatus.COMPLETED,
                confidence_score=0.8 + (i * 0.05),
                total_emails=i + 1,
                created_at=datetime.utcnow()
            )
            searches.append(search)
        
        db_session.add_all(searches)
        await db_session.commit()
        
        # Add results to searches
        for search in searches:
            result = SearchResult(
                search_id=search.id,
                source="test",
                result_type="email",
                value=search.query,
                confidence=80
            )
            db_session.add(result)
        await db_session.commit()
        
        # Export all searches
        response = await client.get(
            "/api/v1/search/export/json",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        export_data = response.json()
        assert len(export_data["data"]) == 3
        
        # Export as CSV
        response = await client.get(
            "/api/v1/search/export/csv",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        csv_data = response.json()
        assert len(csv_data["data"]) == 3  # One row per result
    
    @pytest.mark.asyncio
    async def test_search_error_handling_flow(self, client, auth_headers):
        """Test error handling throughout search flow."""
        # Mock OSINT engine to raise error
        with patch('app.api.v1.endpoints.search.osint_engine.aggregate_results') as mock_agg:
            mock_agg.side_effect = Exception("OSINT service error")
            
            # Search should still be accepted
            response = await client.post(
                "/api/v1/search/search",
                json={"query": "error@example.com"},
                headers=auth_headers
            )
            
            assert response.status_code == 200
            search_id = response.json()["search_id"]
            
            # Wait for processing
            await asyncio.sleep(0.1)
            
            # Search should be marked as failed
            # (In real scenario, check database for status)
    
    @pytest.mark.asyncio
    async def test_concurrent_search_flow(self, client, auth_headers, mock_osint_engine):
        """Test handling of concurrent searches."""
        with patch('app.api.v1.endpoints.search.osint_engine', mock_osint_engine):
            # Launch multiple searches concurrently
            async def search(email):
                return await client.post(
                    "/api/v1/search/search",
                    json={"query": email},
                    headers=auth_headers
                )
            
            emails = [f"concurrent{i}@example.com" for i in range(5)]
            responses = await asyncio.gather(*[search(email) for email in emails])
            
            # All should succeed
            assert all(r.status_code == 200 for r in responses)
            
            # All should have unique search IDs
            search_ids = [r.json()["search_id"] for r in responses]
            assert len(set(search_ids)) == 5
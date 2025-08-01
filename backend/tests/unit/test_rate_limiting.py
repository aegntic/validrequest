"""
Unit tests for rate limiting functionality.
"""
import pytest
from datetime import datetime, timedelta
import asyncio

from app.core.config import settings


class TestRateLimiting:
    """Test cases for rate limiting."""
    
    @pytest.mark.asyncio
    async def test_rate_limit_basic_tier(self, client, auth_headers, redis_client):
        """Test rate limiting for basic tier."""
        # Clear any existing rate limit data
        await redis_client.delete("rate_limit:testuser")
        
        # Make requests up to the limit
        for i in range(settings.RATE_LIMIT_BASIC):
            response = await client.post(
                "/api/v1/search/search",
                json={"query": f"test{i}@example.com"},
                headers=auth_headers
            )
            assert response.status_code == 200
        
        # Next request should be rate limited
        response = await client.post(
            "/api/v1/search/search",
            json={"query": "exceeded@example.com"},
            headers=auth_headers
        )
        
        assert response.status_code == 429
        assert "Rate limit exceeded" in response.json()["detail"]
    
    @pytest.mark.asyncio
    async def test_rate_limit_reset(self, client, auth_headers, redis_client):
        """Test rate limit reset after time window."""
        # Clear rate limit
        await redis_client.delete("rate_limit:testuser")
        
        # Hit rate limit
        for i in range(settings.RATE_LIMIT_BASIC + 1):
            response = await client.post(
                "/api/v1/search/search",
                json={"query": f"test{i}@example.com"},
                headers=auth_headers
            )
        
        # Should be rate limited
        assert response.status_code == 429
        
        # Wait for rate limit window to pass (simulated by clearing cache)
        await redis_client.delete("rate_limit:testuser")
        
        # Should work again
        response = await client.post(
            "/api/v1/search/search",
            json={"query": "reset@example.com"},
            headers=auth_headers
        )
        assert response.status_code == 200
    
    @pytest.mark.asyncio
    async def test_rate_limit_pro_tier(self, client, db_session, test_user, redis_client):
        """Test higher rate limit for pro tier."""
        # Update user to pro tier
        test_user.rate_limit_tier = "pro"
        db_session.add(test_user)
        await db_session.commit()
        
        # Clear rate limit
        await redis_client.delete("rate_limit:testuser")
        
        # Create new auth headers (to refresh user data)
        from app.core.security import create_access_token
        token = create_access_token(subject=str(test_user.id))
        headers = {"Authorization": f"Bearer {token}"}
        
        # Pro tier should have higher limit
        assert settings.RATE_LIMIT_PRO > settings.RATE_LIMIT_BASIC
        
        # Make requests up to basic limit
        for i in range(settings.RATE_LIMIT_BASIC):
            response = await client.post(
                "/api/v1/search/search",
                json={"query": f"test{i}@example.com"},
                headers=headers
            )
            assert response.status_code == 200
        
        # Should still be able to make more requests (pro tier)
        response = await client.post(
            "/api/v1/search/search",
            json={"query": "pro@example.com"},
            headers=headers
        )
        assert response.status_code == 200
    
    @pytest.mark.asyncio
    async def test_rate_limit_api_key(self, client, api_key_headers, redis_client):
        """Test rate limiting with API key authentication."""
        # Clear rate limit
        await redis_client.delete("rate_limit:api_key:test_api_key_123456")
        
        # API key rate limits should work independently
        for i in range(settings.RATE_LIMIT_BASIC):
            response = await client.post(
                "/api/v1/search/search",
                json={"query": f"test{i}@example.com"},
                headers=api_key_headers
            )
            assert response.status_code == 200
        
        # Should be rate limited
        response = await client.post(
            "/api/v1/search/search",
            json={"query": "exceeded@example.com"},
            headers=api_key_headers
        )
        assert response.status_code == 429
    
    @pytest.mark.asyncio
    async def test_rate_limit_different_endpoints(self, client, auth_headers, redis_client):
        """Test rate limits are per endpoint."""
        # Clear rate limit
        await redis_client.delete("rate_limit:testuser")
        
        # Hit rate limit on search endpoint
        for i in range(settings.RATE_LIMIT_BASIC + 1):
            await client.post(
                "/api/v1/search/search",
                json={"query": f"test{i}@example.com"},
                headers=auth_headers
            )
        
        # Other endpoints should still work
        response = await client.get(
            "/api/v1/auth/me",
            headers=auth_headers
        )
        assert response.status_code == 200
    
    @pytest.mark.asyncio
    async def test_rate_limit_headers(self, client, auth_headers, redis_client):
        """Test rate limit headers in response."""
        # Clear rate limit
        await redis_client.delete("rate_limit:testuser")
        
        response = await client.post(
            "/api/v1/search/search",
            json={"query": "test@example.com"},
            headers=auth_headers
        )
        
        # Check rate limit headers
        assert "X-RateLimit-Limit" in response.headers
        assert "X-RateLimit-Remaining" in response.headers
        assert "X-RateLimit-Reset" in response.headers
        
        limit = int(response.headers["X-RateLimit-Limit"])
        remaining = int(response.headers["X-RateLimit-Remaining"])
        
        assert limit == settings.RATE_LIMIT_BASIC
        assert remaining == settings.RATE_LIMIT_BASIC - 1
    
    @pytest.mark.asyncio
    async def test_rate_limit_concurrent_requests(self, client, auth_headers, redis_client):
        """Test rate limiting with concurrent requests."""
        # Clear rate limit
        await redis_client.delete("rate_limit:testuser")
        
        # Make concurrent requests
        async def make_request(i):
            return await client.post(
                "/api/v1/search/search",
                json={"query": f"concurrent{i}@example.com"},
                headers=auth_headers
            )
        
        # Create more requests than the limit
        tasks = [make_request(i) for i in range(settings.RATE_LIMIT_BASIC + 5)]
        responses = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Count successful and rate limited responses
        success_count = sum(1 for r in responses if not isinstance(r, Exception) and r.status_code == 200)
        rate_limited_count = sum(1 for r in responses if not isinstance(r, Exception) and r.status_code == 429)
        
        # Should have exactly the limit number of successes
        assert success_count == settings.RATE_LIMIT_BASIC
        assert rate_limited_count == 5
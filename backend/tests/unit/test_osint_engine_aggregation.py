"""
Unit tests for OSINTEngine aggregation functionality.
"""
import pytest
from unittest.mock import AsyncMock, patch
from datetime import datetime

from app.services.osint_engine import OSINTEngine, QueryType


class TestOSINTEngineAggregation:
    """Test cases for OSINTEngine aggregation methods."""
    
    @pytest.fixture
    def osint_engine(self):
        """Create OSINTEngine instance."""
        return OSINTEngine()
    
    @pytest.mark.asyncio
    @patch.object(OSINTEngine, 'run_theharvester')
    @patch.object(OSINTEngine, 'run_sherlock')
    async def test_aggregate_results_email_query(self, mock_sherlock, mock_harvester, osint_engine):
        """Test result aggregation for email query."""
        # Mock responses
        mock_harvester.return_value = {
            "source": "theharvester",
            "query": "test@example.com",
            "emails": ["test@example.com", "test2@example.com"],
            "hosts": ["example.com"],
            "ips": ["192.168.1.1"],
            "timestamp": datetime.utcnow().isoformat()
        }
        
        result = await osint_engine.aggregate_results("test@example.com")
        
        # Verify structure
        assert "query" in result
        assert "query_type" in result
        assert "confidence_score" in result
        assert "timestamp" in result
        assert "results" in result
        assert "summary" in result
        assert "search_id" in result
        
        # Verify values
        assert result["query"] == "test@example.com"
        assert result["query_type"] == "email"
        assert result["confidence_score"] > 0
        assert result["summary"]["total_emails"] == 2
        assert result["summary"]["total_hosts"] == 1
        assert "theharvester" in result["summary"]["sources_used"]
        
        # Verify mock was called
        mock_harvester.assert_called_once()
        mock_sherlock.assert_not_called()
    
    @pytest.mark.asyncio
    @patch.object(OSINTEngine, 'run_sherlock')
    async def test_aggregate_results_username_query(self, mock_sherlock, osint_engine):
        """Test result aggregation for username query."""
        # Mock response
        mock_sherlock.return_value = {
            "source": "sherlock",
            "query": "johndoe",
            "profiles": [
                {"platform": "Twitter", "url": "https://twitter.com/johndoe", "status": "found"},
                {"platform": "GitHub", "url": "https://github.com/johndoe", "status": "found"}
            ],
            "timestamp": datetime.utcnow().isoformat()
        }
        
        result = await osint_engine.aggregate_results("johndoe")
        
        assert result["query_type"] == "username"
        assert result["summary"]["total_profiles"] == 2
        assert "sherlock" in result["summary"]["sources_used"]
        
        mock_sherlock.assert_called_once_with("johndoe")
    
    @pytest.mark.asyncio
    @patch.object(OSINTEngine, 'run_theharvester')
    @patch.object(OSINTEngine, 'run_sherlock')
    @patch.object(OSINTEngine, 'generate_email_permutations')
    async def test_aggregate_results_name_query(self, mock_email_gen, mock_sherlock, mock_harvester, osint_engine):
        """Test result aggregation for name query."""
        # Mock responses
        mock_harvester.return_value = {
            "source": "theharvester",
            "emails": ["john.doe@example.com"],
            "timestamp": datetime.utcnow().isoformat()
        }
        
        mock_sherlock.return_value = {
            "source": "sherlock",
            "profiles": [{"platform": "LinkedIn", "url": "https://linkedin.com/in/johndoe"}],
            "timestamp": datetime.utcnow().isoformat()
        }
        
        mock_email_gen.return_value = ["john.doe@gmail.com", "johndoe@yahoo.com"]
        
        result = await osint_engine.aggregate_results("John Doe")
        
        assert result["query_type"] == "name"
        assert len(result["results"]) >= 3  # harvester, sherlock, email generator
        assert result["summary"]["total_emails"] >= 3
        assert result["summary"]["total_profiles"] >= 1
        
        mock_harvester.assert_called()
        mock_sherlock.assert_called()
        mock_email_gen.assert_called()
    
    @pytest.mark.asyncio
    async def test_aggregate_results_custom_sources(self, osint_engine):
        """Test result aggregation with custom sources."""
        with patch.object(osint_engine, 'run_theharvester') as mock_harvester:
            mock_harvester.return_value = {
                "source": "theharvester",
                "emails": ["test@example.com"],
                "timestamp": datetime.utcnow().isoformat()
            }
            
            result = await osint_engine.aggregate_results(
                "test@example.com",
                sources=["theharvester"]
            )
            
            assert len(result["results"]) == 1
            assert result["results"][0]["source"] == "theharvester"
    
    @pytest.mark.asyncio
    async def test_aggregate_results_empty_sources(self, osint_engine):
        """Test result aggregation with empty sources."""
        result = await osint_engine.aggregate_results("test@example.com", sources=[])
        
        assert result["query"] == "test@example.com"
        assert len(result["results"]) == 0
        assert result["confidence_score"] == 0.0
    
    @pytest.mark.asyncio
    @patch.object(OSINTEngine, 'run_theharvester')
    async def test_aggregate_results_with_exceptions(self, mock_harvester, osint_engine):
        """Test result aggregation handling exceptions."""
        # Mock to raise exception
        mock_harvester.side_effect = Exception("API Error")
        
        result = await osint_engine.aggregate_results("test@example.com")
        
        # Should still return valid structure
        assert "query" in result
        assert "results" in result
        assert result["confidence_score"] == 0.0  # No successful results
    
    @pytest.mark.asyncio
    async def test_aggregate_results_search_id_generation(self, osint_engine):
        """Test unique search ID generation."""
        result1 = await osint_engine.aggregate_results("test1@example.com", sources=[])
        result2 = await osint_engine.aggregate_results("test2@example.com", sources=[])
        result3 = await osint_engine.aggregate_results("test1@example.com", sources=[])
        
        # Different queries should have different IDs
        assert result1["search_id"] != result2["search_id"]
        
        # Same query at different times should have different IDs
        assert result1["search_id"] != result3["search_id"]
        
        # All should be 16 characters (truncated hash)
        assert len(result1["search_id"]) == 16
        assert len(result2["search_id"]) == 16
        assert len(result3["search_id"]) == 16
    
    @pytest.mark.asyncio
    async def test_aggregate_results_confidence_score_range(self, osint_engine):
        """Test confidence score stays within valid range."""
        # Create mock results with all positive factors
        with patch.object(osint_engine, '_calculate_confidence_score') as mock_calc:
            # Try to return score > 1.0
            mock_calc.return_value = 1.5
            
            # Should be capped at 1.0
            score = osint_engine._calculate_confidence_score([])
            assert score <= 1.0
            
            # Try negative score
            mock_calc.return_value = -0.5
            score = osint_engine._calculate_confidence_score([])
            assert score >= 0.0
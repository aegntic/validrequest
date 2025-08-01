"""
Unit tests for OSINTEngine service.
"""
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from datetime import datetime

from app.services.osint_engine import OSINTEngine, QueryType


class TestOSINTEngine:
    """Test cases for OSINTEngine class."""
    
    @pytest.fixture
    def osint_engine(self):
        """Create OSINTEngine instance."""
        return OSINTEngine()
    
    # Test query type detection
    @pytest.mark.asyncio
    async def test_detect_query_type_email(self, osint_engine):
        """Test email query type detection."""
        assert await osint_engine.detect_query_type("john@example.com") == QueryType.EMAIL
        assert await osint_engine.detect_query_type("test.user@company.co.uk") == QueryType.EMAIL
        assert await osint_engine.detect_query_type("admin+tag@example.org") == QueryType.EMAIL
    
    @pytest.mark.asyncio
    async def test_detect_query_type_phone(self, osint_engine):
        """Test phone query type detection."""
        assert await osint_engine.detect_query_type("+1234567890") == QueryType.PHONE
        assert await osint_engine.detect_query_type("555-123-4567") == QueryType.PHONE
        assert await osint_engine.detect_query_type("(555) 123-4567") == QueryType.PHONE
    
    @pytest.mark.asyncio
    async def test_detect_query_type_linkedin(self, osint_engine):
        """Test LinkedIn URL query type detection."""
        assert await osint_engine.detect_query_type("https://linkedin.com/in/johndoe") == QueryType.LINKEDIN
        assert await osint_engine.detect_query_type("www.linkedin.com/in/jane-smith/") == QueryType.LINKEDIN
        assert await osint_engine.detect_query_type("linkedin.com/in/user123") == QueryType.LINKEDIN
    
    @pytest.mark.asyncio
    async def test_detect_query_type_username(self, osint_engine):
        """Test username query type detection."""
        assert await osint_engine.detect_query_type("johndoe123") == QueryType.USERNAME
        assert await osint_engine.detect_query_type("user_name") == QueryType.USERNAME
        assert await osint_engine.detect_query_type("test.user") == QueryType.USERNAME
    
    @pytest.mark.asyncio
    async def test_detect_query_type_name(self, osint_engine):
        """Test name query type detection."""
        assert await osint_engine.detect_query_type("John Doe") == QueryType.NAME
        assert await osint_engine.detect_query_type("Jane Smith-Johnson") == QueryType.NAME
        assert await osint_engine.detect_query_type("Mary O'Connor") == QueryType.NAME
    
    @pytest.mark.asyncio
    async def test_detect_query_type_unknown(self, osint_engine):
        """Test unknown query type detection."""
        assert await osint_engine.detect_query_type("!@#$%^&*") == QueryType.UNKNOWN
        assert await osint_engine.detect_query_type("123456") == QueryType.UNKNOWN
        assert await osint_engine.detect_query_type("") == QueryType.UNKNOWN
    
    # Test email permutation generation
    @pytest.mark.asyncio
    async def test_generate_email_permutations(self, osint_engine):
        """Test email permutation generation."""
        emails = await osint_engine.generate_email_permutations("John Doe")
        
        # Check various patterns are included
        assert "john.doe@gmail.com" in emails
        assert "johndoe@gmail.com" in emails
        assert "john_doe@gmail.com" in emails
        assert "jdoe@gmail.com" in emails
        assert "john.d@gmail.com" in emails
        assert "doe.john@gmail.com" in emails
        
        # Check multiple domains
        assert any("@yahoo.com" in email for email in emails)
        assert any("@outlook.com" in email for email in emails)
    
    @pytest.mark.asyncio
    async def test_generate_email_permutations_single_name(self, osint_engine):
        """Test email permutation with single name."""
        emails = await osint_engine.generate_email_permutations("John")
        assert len(emails) == 0  # Should return empty for single names
    
    @pytest.mark.asyncio
    async def test_generate_email_permutations_custom_domains(self, osint_engine):
        """Test email permutation with custom domains."""
        custom_domains = ["company.com", "business.org"]
        emails = await osint_engine.generate_email_permutations("John Doe", custom_domains)
        
        assert all("@company.com" in email or "@business.org" in email for email in emails)
        assert not any("@gmail.com" in email for email in emails)
    
    # Test confidence score calculation
    def test_calculate_confidence_score_empty(self, osint_engine):
        """Test confidence score with no results."""
        score = osint_engine._calculate_confidence_score([])
        assert score == 0.0
    
    def test_calculate_confidence_score_with_emails(self, osint_engine):
        """Test confidence score with email results."""
        results = [
            {"source": "test", "emails": ["test@example.com", "test2@example.com"]}
        ]
        score = osint_engine._calculate_confidence_score(results)
        assert score > 0.0
        assert score <= 1.0
    
    def test_calculate_confidence_score_with_profiles(self, osint_engine):
        """Test confidence score with profile results."""
        results = [
            {"source": "test", "profiles": [{"url": "https://example.com"}]}
        ]
        score = osint_engine._calculate_confidence_score(results)
        assert score > 0.0
        assert score <= 1.0
    
    def test_calculate_confidence_score_multiple_sources(self, osint_engine):
        """Test confidence score with multiple sources."""
        results = [
            {"source": "source1", "emails": ["test@example.com"]},
            {"source": "source2", "emails": ["test2@example.com"]}
        ]
        score = osint_engine._calculate_confidence_score(results)
        assert score > 0.5  # Should be higher with multiple sources
    
    def test_calculate_confidence_score_with_errors(self, osint_engine):
        """Test confidence score with errors."""
        results = [
            {"source": "source1", "emails": ["test@example.com"], "error": "Some error"},
            {"source": "source2", "emails": ["test2@example.com"]}
        ]
        score = osint_engine._calculate_confidence_score(results)
        assert score < 1.0  # Should be lower with errors
    
    # Test TheHarvester integration
    @pytest.mark.asyncio
    @patch('asyncio.create_subprocess_exec')
    async def test_run_theharvester_email_success(self, mock_subprocess, osint_engine):
        """Test successful TheHarvester run with email query."""
        # Mock subprocess
        mock_process = AsyncMock()
        mock_process.communicate.return_value = (
            b"test@example.com\nuser@example.com\n192.168.1.1\nexample.com",
            b""
        )
        mock_subprocess.return_value = mock_process
        
        result = await osint_engine.run_theharvester("test@example.com", QueryType.EMAIL)
        
        assert result["source"] == "theharvester"
        assert "test@example.com" in result["emails"]
        assert "user@example.com" in result["emails"]
        assert "192.168.1.1" in result["ips"]
        assert "example.com" in result["hosts"]
        assert "error" not in result
    
    @pytest.mark.asyncio
    @patch('asyncio.create_subprocess_exec')
    async def test_run_theharvester_name_query(self, mock_subprocess, osint_engine):
        """Test TheHarvester with name query."""
        # Mock subprocess
        mock_process = AsyncMock()
        mock_process.communicate.return_value = (
            b"john.doe@gmail.com\njohndoe@yahoo.com\n",
            b""
        )
        mock_subprocess.return_value = mock_process
        
        result = await osint_engine.run_theharvester("John Doe", QueryType.NAME)
        
        assert result["source"] == "theharvester"
        assert len(result["emails"]) > 0
    
    @pytest.mark.asyncio
    @patch('asyncio.create_subprocess_exec')
    async def test_run_theharvester_error_handling(self, mock_subprocess, osint_engine):
        """Test TheHarvester error handling."""
        # Mock subprocess to raise exception
        mock_subprocess.side_effect = Exception("Command failed")
        
        result = await osint_engine.run_theharvester("test@example.com", QueryType.EMAIL)
        
        assert result["source"] == "theharvester"
        assert "error" in result
        assert result["error"] == "Command failed"
    
    # Test Sherlock integration
    @pytest.mark.asyncio
    @patch('asyncio.create_subprocess_exec')
    @patch('builtins.open', create=True)
    async def test_run_sherlock_success(self, mock_open, mock_subprocess, osint_engine):
        """Test successful Sherlock run."""
        # Mock subprocess
        mock_process = AsyncMock()
        mock_process.communicate.return_value = (b"", b"")
        mock_subprocess.return_value = mock_process
        
        # Mock file read
        mock_file = MagicMock()
        mock_file.read.return_value = '''
        {
            "testuser": {
                "Twitter": {
                    "status": "Claimed",
                    "url_user": "https://twitter.com/testuser"
                },
                "GitHub": {
                    "status": "Claimed",
                    "url_user": "https://github.com/testuser"
                }
            }
        }
        '''
        mock_open.return_value.__enter__.return_value = mock_file
        
        result = await osint_engine.run_sherlock("testuser")
        
        assert result["source"] == "sherlock"
        assert len(result["profiles"]) == 2
        assert any(p["platform"] == "Twitter" for p in result["profiles"])
        assert any(p["platform"] == "GitHub" for p in result["profiles"])
    
    @pytest.mark.asyncio
    @patch('asyncio.create_subprocess_exec')
    async def test_run_sherlock_fallback_parsing(self, mock_subprocess, osint_engine):
        """Test Sherlock fallback parsing from stdout."""
        # Mock subprocess
        mock_process = AsyncMock()
        mock_process.communicate.return_value = (
            b"https://twitter.com/testuser\nhttps://github.com/testuser\n",
            b""
        )
        mock_subprocess.return_value = mock_process
        
        # Mock file open to fail
        with patch('builtins.open', side_effect=FileNotFoundError):
            result = await osint_engine.run_sherlock("testuser")
        
        assert result["source"] == "sherlock"
        assert len(result["profiles"]) == 2
        assert all(p["platform"] == "unknown" for p in result["profiles"])
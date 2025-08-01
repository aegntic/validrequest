"""
Unit tests for TheHarvester integration
"""
import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime

from app.services.osint_tools.theharvester import TheHarvesterWrapper


class TestTheHarvesterWrapper:
    """Test suite for TheHarvester wrapper"""
    
    @pytest.fixture
    def harvester(self):
        """Create TheHarvesterWrapper instance"""
        return TheHarvesterWrapper(timeout=10, max_results=100)
    
    def test_domain_validation(self, harvester):
        """Test domain validation"""
        # Valid domains
        assert harvester.validate_domain("example.com")
        assert harvester.validate_domain("sub.example.com")
        assert harvester.validate_domain("test-domain.co.uk")
        assert harvester.validate_domain("123.example.org")
        
        # Invalid domains
        assert not harvester.validate_domain("not a domain")
        assert not harvester.validate_domain("http://example.com")
        assert not harvester.validate_domain("example.")
        assert not harvester.validate_domain(".com")
        assert not harvester.validate_domain("")
    
    @pytest.mark.asyncio
    async def test_run_harvester_success(self, harvester):
        """Test successful TheHarvester execution"""
        # Mock subprocess execution
        with patch('asyncio.create_subprocess_exec') as mock_subprocess:
            # Create mock process
            mock_process = AsyncMock()
            mock_process.communicate.return_value = (
                b"[*] Emails found:\ntest@example.com\nadmin@example.com\n[*] Hosts found:\nwww.example.com\nmail.example.com",
                b""
            )
            mock_subprocess.return_value = mock_process
            
            # Mock file operations for JSON output
            with patch('tempfile.NamedTemporaryFile'), \
                 patch('pathlib.Path.exists', return_value=True), \
                 patch('pathlib.Path.unlink'), \
                 patch('aiofiles.open', create=True) as mock_open:
                
                # Mock JSON file content
                mock_file = AsyncMock()
                mock_file.read.return_value = '{"emails": ["test@example.com"], "hosts": ["www.example.com"]}'
                mock_open.return_value.__aenter__.return_value = mock_file
                
                # Run harvester
                result = await harvester.run_harvester("example.com", sources=["bing"])
                
                # Verify results
                assert result["domain"] == "example.com"
                assert "test@example.com" in result["emails"]
                assert "www.example.com" in result["hosts"]
                assert "bing" in result["sources_used"]
                assert result["execution_time"] > 0
    
    @pytest.mark.asyncio
    async def test_run_harvester_timeout(self, harvester):
        """Test TheHarvester timeout handling"""
        with patch('asyncio.create_subprocess_exec') as mock_subprocess:
            # Create mock process that times out
            mock_process = AsyncMock()
            mock_process.communicate.side_effect = asyncio.TimeoutError()
            mock_subprocess.return_value = mock_process
            
            with patch('tempfile.NamedTemporaryFile'), \
                 patch('pathlib.Path.unlink'):
                
                # Should raise TimeoutError
                with pytest.raises(TimeoutError):
                    await harvester._run_single_source("example.com", "bing")
    
    @pytest.mark.asyncio
    async def test_parse_output(self, harvester):
        """Test output parsing"""
        # Test stdout parsing
        stdout = """
        [*] Emails found:
        john.doe@example.com
        jane.smith@example.com
        admin@mail.example.com
        
        [*] IPs found:
        192.168.1.1
        10.0.0.1
        
        [*] Hosts found:
        www.example.com
        mail.example.com
        ftp.example.com
        """
        
        with patch('pathlib.Path.exists', return_value=False):
            result = await harvester._parse_output(stdout, "nonexistent.json")
            
            assert "john.doe@example.com" in result["emails"]
            assert "192.168.1.1" in result["ips"]
            assert "www.example.com" in result["hosts"]
    
    def test_validate_emails(self, harvester):
        """Test email validation"""
        emails = [
            "valid@example.com",
            "also.valid@example.com",
            "UPPERCASE@EXAMPLE.COM",
            "invalid@",
            "@invalid.com",
            "not-an-email",
            "test@sub.example.com"
        ]
        
        validated = harvester._validate_emails(emails, "example.com")
        
        assert "valid@example.com" in validated
        assert "also.valid@example.com" in validated
        assert "uppercase@example.com" in validated  # Should be lowercased
        assert "test@sub.example.com" in validated
        assert len(validated) == 4  # Only valid emails
    
    @pytest.mark.asyncio
    async def test_verify_email_existence(self, harvester):
        """Test email existence verification"""
        with patch('asyncio.create_subprocess_exec') as mock_subprocess:
            # Mock successful MX lookup
            mock_process = AsyncMock()
            mock_process.communicate.return_value = (
                b"example.com mail exchanger = 10 mail.example.com.",
                b""
            )
            mock_subprocess.return_value = mock_process
            
            result = await harvester.verify_email_existence("test@example.com")
            
            assert result["email"] == "test@example.com"
            assert result["mx_exists"] is True
            assert result["domain"] == "example.com"
            assert result["verified"] is True
    
    @pytest.mark.asyncio
    async def test_multiple_sources_aggregation(self, harvester):
        """Test aggregation from multiple sources"""
        with patch.object(harvester, '_run_single_source') as mock_run:
            # Mock different results from different sources
            async def mock_source_results(domain, source):
                if source == "bing":
                    return {
                        "emails": {"test1@example.com", "test2@example.com"},
                        "hosts": {"www.example.com"},
                        "ips": {"192.168.1.1"},
                        "urls": set()
                    }
                elif source == "google":
                    return {
                        "emails": {"test2@example.com", "test3@example.com"},
                        "hosts": {"mail.example.com"},
                        "ips": {"192.168.1.2"},
                        "urls": set()
                    }
                else:
                    raise Exception("Source failed")
            
            mock_run.side_effect = mock_source_results
            
            result = await harvester.run_harvester("example.com", sources=["bing", "google", "yahoo"])
            
            # Check aggregated results
            assert len(result["emails"]) == 3  # test1, test2, test3 (deduplicated)
            assert len(result["hosts"]) == 2  # www and mail
            assert len(result["ips"]) == 2  # Two different IPs
            assert "bing" in result["sources_used"]
            assert "google" in result["sources_used"]
            assert "yahoo" in result["sources_failed"]  # This one failed
    
    @pytest.mark.asyncio
    async def test_invalid_domain_error(self, harvester):
        """Test error handling for invalid domain"""
        with pytest.raises(ValueError, match="Invalid domain format"):
            await harvester.run_harvester("not a valid domain!")
    
    def test_sources_list(self, harvester):
        """Test that harvester has proper sources configured"""
        assert len(harvester.sources) > 10  # Should have multiple sources
        assert "bing" in harvester.sources
        assert "google" not in harvester.sources  # Google requires API key
        assert "virustotal" in harvester.sources
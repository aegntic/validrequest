"""
Unit tests for Email Permutation Engine
"""
import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock, MagicMock
import json
import dns.resolver
from datetime import datetime

from app.services.email_permutator import EmailPermutationEngine, EmailPermutation


class TestEmailPermutationEngine:
    """Test suite for Email Permutation Engine"""
    
    @pytest.fixture
    def engine(self):
        """Create EmailPermutationEngine instance"""
        return EmailPermutationEngine()
    
    def test_load_default_patterns(self, engine):
        """Test default pattern loading"""
        patterns = engine.patterns
        
        # Check we have patterns
        assert len(patterns) > 10
        
        # Check pattern structure
        for pattern in patterns:
            assert "pattern" in pattern
            assert "confidence" in pattern
            assert "name" in pattern
            assert 0 <= pattern["confidence"] <= 1
        
        # Check specific patterns exist
        pattern_names = [p["name"] for p in patterns]
        assert "first.last" in pattern_names
        assert "firstlast" in pattern_names
        assert "flast" in pattern_names
    
    def test_load_common_domains(self, engine):
        """Test common domains loading"""
        domains = engine.common_domains
        
        # Check we have domains
        assert len(domains) > 10
        
        # Check major providers
        assert "gmail.com" in domains
        assert "yahoo.com" in domains
        assert "outlook.com" in domains
        assert "hotmail.com" in domains
    
    def test_disposable_domains(self, engine):
        """Test disposable domain detection"""
        disposable = engine.disposable_domains
        
        assert "tempmail.com" in disposable
        assert "mailinator.com" in disposable
        assert "gmail.com" not in disposable
    
    @pytest.mark.asyncio
    async def test_generate_permutations_basic(self, engine):
        """Test basic email permutation generation"""
        perms = await engine.generate_permutations(
            first_name="John",
            last_name="Doe",
            domain="example.com"
        )
        
        # Check we got results
        assert len(perms) > 5
        
        # Check EmailPermutation objects
        for perm in perms:
            assert isinstance(perm, EmailPermutation)
            assert "@example.com" in perm.email
            assert perm.confidence > 0
            assert perm.pattern
        
        # Check specific patterns exist
        emails = [p.email for p in perms]
        assert "john.doe@example.com" in emails
        assert "johndoe@example.com" in emails
        assert "jdoe@example.com" in emails
        assert "john@example.com" in emails
        
        # Check sorting by confidence
        confidences = [p.confidence for p in perms]
        assert confidences == sorted(confidences, reverse=True)
    
    @pytest.mark.asyncio
    async def test_generate_permutations_with_numbers(self, engine):
        """Test permutations with number patterns"""
        perms = await engine.generate_permutations(
            first_name="John",
            last_name="Doe",
            domain="example.com"
        )
        
        # Find numbered patterns
        numbered_emails = [p for p in perms if any(c.isdigit() for c in p.email)]
        assert len(numbered_emails) > 0
        
        # Check specific numbered patterns
        emails = [p.email for p in numbered_emails]
        assert any("john1@example.com" in e for e in emails)
        assert any("john123@example.com" in e for e in emails)
    
    @pytest.mark.asyncio
    async def test_generate_permutations_with_year(self, engine):
        """Test permutations with year patterns"""
        perms = await engine.generate_permutations(
            first_name="John",
            last_name="Doe",
            domain="example.com",
            year=2023
        )
        
        # Find year patterns
        year_emails = [p for p in perms if "2023" in p.email or "23" in p.email]
        assert len(year_emails) > 0
        
        # Check year patterns have lower confidence
        for perm in year_emails:
            assert perm.confidence < 0.8
    
    @pytest.mark.asyncio
    async def test_generate_permutations_multiple_domains(self, engine):
        """Test permutations with multiple domains"""
        perms = await engine.generate_permutations(
            first_name="John",
            last_name="Doe"
            # No domain specified - should use common domains
        )
        
        # Check we got results from multiple domains
        domains = set(p.email.split('@')[1] for p in perms)
        assert len(domains) >= 3
        assert "gmail.com" in domains
    
    @pytest.mark.asyncio
    async def test_company_domain_generation(self, engine):
        """Test company domain generation"""
        domains = await engine._get_company_domains("Acme Corporation Inc")
        
        assert len(domains) > 0
        assert "acmecorporation.com" in domains
        assert "acme-corporation.com" in domains
        assert "acme.com" in domains
        assert "aci.com" in domains  # Acronym
        
        # Test caching
        domains2 = await engine._get_company_domains("Acme Corporation Inc")
        assert domains == domains2
    
    def test_valid_domain_format(self, engine):
        """Test domain format validation"""
        assert engine._is_valid_domain_format("example.com")
        assert engine._is_valid_domain_format("sub.example.com")
        assert engine._is_valid_domain_format("test-domain.co.uk")
        
        assert not engine._is_valid_domain_format("not a domain")
        assert not engine._is_valid_domain_format("example.")
        assert not engine._is_valid_domain_format(".com")
        assert not engine._is_valid_domain_format("")
    
    @pytest.mark.asyncio
    async def test_validate_emails(self, engine):
        """Test email validation with MX records"""
        # Mock DNS resolver
        with patch('dns.resolver.resolve') as mock_resolve:
            # Mock MX records exist
            mock_resolve.return_value = [Mock()]
            
            emails = ["test@example.com", "admin@example.com"]
            results = await engine.validate_emails(emails)
            
            assert len(results) == 2
            for result in results:
                assert isinstance(result, EmailPermutation)
                assert result.mx_valid is True
                assert result.deliverable is True
                assert result.confidence > 0.5
    
    @pytest.mark.asyncio
    async def test_validate_emails_no_mx(self, engine):
        """Test email validation without MX records"""
        with patch('dns.resolver.resolve') as mock_resolve:
            # Mock no MX records
            mock_resolve.side_effect = dns.resolver.NXDOMAIN()
            
            results = await engine.validate_emails(["test@nodomain.com"])
            
            assert len(results) == 1
            assert results[0].mx_valid is False
            assert results[0].deliverable is False
            assert results[0].confidence < 0.5
    
    @pytest.mark.asyncio
    async def test_validate_disposable_email(self, engine):
        """Test validation flags disposable emails"""
        with patch('dns.resolver.resolve') as mock_resolve:
            mock_resolve.return_value = [Mock()]
            
            results = await engine.validate_emails(["test@tempmail.com"])
            
            assert len(results) == 1
            assert results[0].mx_valid is True
            assert results[0].deliverable is False  # Disposable domain
            assert results[0].domain_info["disposable"] is True
    
    @pytest.mark.asyncio
    async def test_mx_record_caching(self, engine):
        """Test MX record lookup caching"""
        with patch('dns.resolver.resolve') as mock_resolve:
            mock_resolve.return_value = [Mock()]
            
            # First lookup
            result1 = await engine._check_mx_records("example.com")
            assert result1 is True
            assert mock_resolve.call_count == 1
            
            # Second lookup should use cache
            result2 = await engine._check_mx_records("example.com")
            assert result2 is True
            assert mock_resolve.call_count == 1  # No additional call
    
    @pytest.mark.asyncio
    async def test_custom_rules(self, engine):
        """Test custom rules application"""
        custom_rules = {
            "confidence_multiplier": 0.5,
            "max_results": 10
        }
        
        perms = await engine.generate_permutations(
            first_name="John",
            last_name="Doe",
            domain="example.com",
            custom_rules=custom_rules
        )
        
        # Check max results limit
        assert len(perms) <= 10
        
        # Check confidence adjustment
        for perm in perms:
            assert perm.confidence <= 0.5  # All confidences should be reduced
    
    @pytest.mark.asyncio
    async def test_check_email_breach(self, engine):
        """Test email breach checking (placeholder)"""
        result = await engine.check_email_breach("test@example.com")
        
        assert result["email"] == "test@example.com"
        assert "breached" in result
        assert "hash" in result
        assert result["note"] == "Breach checking requires API integration"
    
    def test_export_patterns(self, engine, tmp_path):
        """Test pattern export functionality"""
        output_file = tmp_path / "patterns.json"
        
        engine.export_patterns(str(output_file))
        
        # Check file was created
        assert output_file.exists()
        
        # Check content
        with open(output_file, 'r') as f:
            data = json.load(f)
        
        assert "patterns" in data
        assert "common_domains" in data
        assert "timestamp" in data
        assert len(data["patterns"]) == len(engine.patterns)
    
    @pytest.mark.asyncio
    async def test_edge_cases(self, engine):
        """Test edge cases in permutation generation"""
        # Empty names
        perms = await engine.generate_permutations("", "", domain="example.com")
        assert len(perms) > 0  # Should still generate some patterns
        
        # Single letter names
        perms = await engine.generate_permutations("A", "B", domain="example.com")
        assert len(perms) > 0
        emails = [p.email for p in perms]
        assert "ab@example.com" in emails
        
        # Special characters in names (should be cleaned)
        perms = await engine.generate_permutations("John-Paul", "O'Brien", domain="example.com")
        assert len(perms) > 0
        # Names should be normalized
        emails = [p.email for p in perms]
        assert all("'" not in email for email in emails)
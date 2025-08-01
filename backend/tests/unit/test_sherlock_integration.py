"""
Unit tests for Sherlock integration
"""
import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock, MagicMock
from datetime import datetime, timedelta
import json

from app.services.osint_tools.sherlock import SherlockWrapper, PlatformCategory, SocialProfile


class TestSherlockWrapper:
    """Test suite for Sherlock wrapper"""
    
    @pytest.fixture
    def sherlock_wrapper(self):
        """Create SherlockWrapper instance"""
        return SherlockWrapper(timeout=10, max_retries=2)
    
    def test_username_validation(self, sherlock_wrapper):
        """Test username validation"""
        # Valid usernames
        assert sherlock_wrapper._validate_username("johndoe")
        assert sherlock_wrapper._validate_username("john_doe")
        assert sherlock_wrapper._validate_username("john.doe")
        assert sherlock_wrapper._validate_username("johndoe123")
        assert sherlock_wrapper._validate_username("john-doe")
        
        # Invalid usernames
        assert not sherlock_wrapper._validate_username("ab")  # Too short
        assert not sherlock_wrapper._validate_username("a" * 31)  # Too long
        assert not sherlock_wrapper._validate_username("john@doe")  # Invalid char
        assert not sherlock_wrapper._validate_username("john doe")  # Space
        assert not sherlock_wrapper._validate_username("")  # Empty
    
    def test_cache_key_generation(self, sherlock_wrapper):
        """Test cache key generation"""
        key1 = sherlock_wrapper._get_cache_key("johndoe")
        key2 = sherlock_wrapper._get_cache_key("johndoe", ["twitter", "github"])
        key3 = sherlock_wrapper._get_cache_key("johndoe", ["github", "twitter"])
        
        assert key1 == "johndoe:all"
        assert key2 == key3  # Order shouldn't matter
        assert key2 == "johndoe:github,twitter"
    
    def test_cache_validity(self, sherlock_wrapper):
        """Test cache validity checking"""
        # Valid cache entry
        valid_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "data": {"test": "data"}
        }
        assert sherlock_wrapper._is_cache_valid(valid_entry)
        
        # Expired cache entry
        expired_entry = {
            "timestamp": (datetime.utcnow() - timedelta(hours=2)).isoformat(),
            "data": {"test": "data"}
        }
        assert not sherlock_wrapper._is_cache_valid(expired_entry)
        
        # Invalid cache entry
        assert not sherlock_wrapper._is_cache_valid(None)
        assert not sherlock_wrapper._is_cache_valid({})
    
    @pytest.mark.asyncio
    async def test_rate_limiting(self, sherlock_wrapper):
        """Test rate limiting functionality"""
        # Reset rate limits
        sherlock_wrapper.rate_limits = {}
        
        # Should allow initial requests
        for i in range(10):
            assert await sherlock_wrapper._check_rate_limit()
        
        # Should block after limit
        assert not await sherlock_wrapper._check_rate_limit()
        
        # Test cleanup of old entries
        sherlock_wrapper.rate_limits = {
            (datetime.utcnow() - timedelta(minutes=2)).isoformat(): 
            datetime.utcnow() - timedelta(minutes=2)
        }
        assert await sherlock_wrapper._check_rate_limit()  # Should work after cleanup
    
    @pytest.mark.asyncio
    async def test_search_username_success(self, sherlock_wrapper):
        """Test successful username search"""
        # Mock the Sherlock subprocess
        with patch('asyncio.create_subprocess_exec') as mock_subprocess:
            # Create mock process
            mock_process = AsyncMock()
            mock_process.communicate.return_value = (b"", b"")
            mock_subprocess.return_value = mock_process
            
            # Mock JSON output parsing
            mock_json_data = {
                "johndoe": {
                    "twitter": {
                        "url": "https://twitter.com/johndoe",
                        "status": "Claimed",
                        "response_time": 0.5
                    },
                    "github": {
                        "url": "https://github.com/johndoe",
                        "status": "Claimed",
                        "response_time": 0.3
                    },
                    "instagram": {
                        "url": "",
                        "status": "Not Found",
                        "error_type": "Not Found"
                    }
                }
            }
            
            with patch('tempfile.NamedTemporaryFile'), \
                 patch('pathlib.Path.unlink'), \
                 patch('builtins.open', MagicMock()) as mock_open, \
                 patch('json.load', return_value=mock_json_data):
                
                result = await sherlock_wrapper.search_username("johndoe")
                
                # Verify results
                assert result["username"] == "johndoe"
                assert result["total_sites_checked"] == 3
                assert result["total_profiles_found"] == 2
                assert len(result["profiles_found"]) == 2
                assert len(result["profiles_not_found"]) == 1
                
                # Check specific profiles
                twitter_profile = next(p for p in result["profiles_found"] if p["platform"] == "twitter")
                assert twitter_profile["url"] == "https://twitter.com/johndoe"
                assert twitter_profile["category"] == "social"
                assert twitter_profile["confidence_score"] == 0.7
    
    @pytest.mark.asyncio
    async def test_search_username_with_cache(self, sherlock_wrapper):
        """Test username search with caching"""
        # Pre-populate cache
        cache_key = sherlock_wrapper._get_cache_key("cacheduser")
        sherlock_wrapper.cache[cache_key] = {
            "timestamp": datetime.utcnow().isoformat(),
            "data": {
                "username": "cacheduser",
                "profiles_found": [{"platform": "twitter", "url": "cached"}],
                "from_cache": True
            }
        }
        
        # Search should return cached result
        result = await sherlock_wrapper.search_username("cacheduser")
        assert result["from_cache"] is True
        assert result["profiles_found"][0]["url"] == "cached"
    
    @pytest.mark.asyncio
    async def test_retry_logic(self, sherlock_wrapper):
        """Test retry logic on failure"""
        call_count = 0
        
        async def mock_subprocess(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            
            mock_process = AsyncMock()
            if call_count < 2:
                # First attempt fails
                mock_process.communicate.side_effect = asyncio.TimeoutError()
            else:
                # Second attempt succeeds
                mock_process.communicate.return_value = (b"", b"")
            
            return mock_process
        
        with patch('asyncio.create_subprocess_exec', side_effect=mock_subprocess), \
             patch('tempfile.NamedTemporaryFile'), \
             patch('pathlib.Path.unlink'), \
             patch('builtins.open', MagicMock()), \
             patch('json.load', return_value={"johndoe": {}}):
            
            result = await sherlock_wrapper._run_sherlock("johndoe")
            assert call_count == 2  # Should retry once
    
    def test_profile_categorization(self, sherlock_wrapper):
        """Test platform categorization and confidence scoring"""
        # Test known platforms
        github_cat, github_conf = sherlock_wrapper.platform_confidence["github"]
        assert github_cat == PlatformCategory.CODING
        assert github_conf == 0.9
        
        linkedin_cat, linkedin_conf = sherlock_wrapper.platform_confidence["linkedin"]
        assert linkedin_cat == PlatformCategory.PROFESSIONAL
        assert linkedin_conf == 0.9
        
        tinder_cat, tinder_conf = sherlock_wrapper.platform_confidence["tinder"]
        assert tinder_cat == PlatformCategory.DATING
        assert tinder_conf == 0.3
        
        # Test default
        default_cat, default_conf = sherlock_wrapper.platform_confidence["default"]
        assert default_cat == PlatformCategory.OTHER
        assert default_conf == 0.4
    
    def test_process_results(self, sherlock_wrapper):
        """Test result processing and enhancement"""
        raw_results = {
            "github": {
                "url": "https://github.com/testuser",
                "status": "Claimed",
                "response_time": 0.5
            },
            "twitter": {
                "url": "https://twitter.com/testuser",
                "status": "Claimed",
                "response_time": 0.7
            },
            "instagram": {
                "url": "",
                "status": "Not Found",
                "error_type": "Not Found"
            },
            "unknownsite": {
                "url": "https://unknownsite.com/testuser",
                "status": "Claimed",
                "response_time": 1.2
            },
            "execution_time": 5.5
        }
        
        result = sherlock_wrapper._process_results(raw_results, "testuser")
        
        # Check overall structure
        assert result["username"] == "testuser"
        assert result["total_sites_checked"] == 4
        assert result["total_profiles_found"] == 3
        assert len(result["profiles_not_found"]) == 1
        
        # Check confidence scoring
        github_profile = next(p for p in result["profiles_found"] if p["platform"] == "github")
        assert github_profile["confidence_score"] == 0.9
        
        unknown_profile = next(p for p in result["profiles_found"] if p["platform"] == "unknownsite")
        assert unknown_profile["confidence_score"] == 0.4  # Default confidence
        
        # Check aggregate confidence
        assert result["aggregate_confidence"] > 0.5
    
    @pytest.mark.asyncio
    async def test_invalid_username_error(self, sherlock_wrapper):
        """Test error handling for invalid username"""
        with pytest.raises(ValueError, match="Invalid username format"):
            await sherlock_wrapper.search_username("user@name")
    
    def test_profile_to_dict_conversion(self, sherlock_wrapper):
        """Test SocialProfile to dictionary conversion"""
        profile = SocialProfile(
            platform="Twitter",
            url="https://twitter.com/test",
            username="test",
            exists=True,
            category=PlatformCategory.SOCIAL,
            confidence_score=0.7,
            response_time=0.5
        )
        
        dict_result = sherlock_wrapper._profile_to_dict(profile)
        
        assert dict_result["platform"] == "Twitter"
        assert dict_result["url"] == "https://twitter.com/test"
        assert dict_result["category"] == "social"
        assert dict_result["confidence_score"] == 0.7
        assert dict_result["response_time"] == 0.5
        assert dict_result["error"] is None
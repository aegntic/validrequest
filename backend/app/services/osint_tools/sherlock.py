"""
Sherlock integration for social media username searches.
"""
import asyncio
import json
import logging
import re
import subprocess
from typing import Dict, List, Optional, Any, Set
from pathlib import Path
import tempfile
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class PlatformCategory(Enum):
    """Categories of social platforms with confidence weights"""
    PROFESSIONAL = "professional"  # LinkedIn, GitHub, etc. (high confidence)
    SOCIAL = "social"  # Facebook, Twitter, Instagram (medium confidence)
    GAMING = "gaming"  # Steam, Xbox, PlayStation (medium confidence)
    DATING = "dating"  # Tinder, Bumble (low confidence)
    FORUMS = "forums"  # Reddit, HackerNews (medium confidence)
    CREATIVE = "creative"  # DeviantArt, Behance (medium confidence)
    CODING = "coding"  # GitLab, Bitbucket (high confidence)
    OTHER = "other"  # Everything else (low confidence)


@dataclass
class SocialProfile:
    """Data class for social media profile results"""
    platform: str
    url: str
    username: str
    exists: bool
    category: PlatformCategory
    confidence_score: float
    response_time: Optional[float] = None
    error: Optional[str] = None


class SherlockWrapper:
    """
    Wrapper for Sherlock tool with async execution, caching, and retry logic.
    """
    
    def __init__(self, timeout: int = 30, max_retries: int = 2):
        self.timeout = timeout
        self.max_retries = max_retries
        self.sherlock_path = "/opt/osint-tools/sherlock/sherlock.py"
        self.cache = {}  # Simple in-memory cache
        self.cache_ttl = timedelta(hours=1)
        
        # Platform confidence mapping
        self.platform_confidence = {
            # Professional (0.9)
            "linkedin": (PlatformCategory.PROFESSIONAL, 0.9),
            "github": (PlatformCategory.CODING, 0.9),
            "gitlab": (PlatformCategory.CODING, 0.8),
            "bitbucket": (PlatformCategory.CODING, 0.8),
            "stackoverflow": (PlatformCategory.CODING, 0.8),
            
            # Social Media (0.7)
            "twitter": (PlatformCategory.SOCIAL, 0.7),
            "instagram": (PlatformCategory.SOCIAL, 0.7),
            "facebook": (PlatformCategory.SOCIAL, 0.6),
            "tiktok": (PlatformCategory.SOCIAL, 0.7),
            "snapchat": (PlatformCategory.SOCIAL, 0.6),
            "youtube": (PlatformCategory.SOCIAL, 0.8),
            
            # Forums (0.6)
            "reddit": (PlatformCategory.FORUMS, 0.7),
            "hackernews": (PlatformCategory.FORUMS, 0.7),
            "medium": (PlatformCategory.FORUMS, 0.7),
            
            # Gaming (0.5)
            "steam": (PlatformCategory.GAMING, 0.5),
            "xbox": (PlatformCategory.GAMING, 0.5),
            "playstation": (PlatformCategory.GAMING, 0.5),
            "twitch": (PlatformCategory.GAMING, 0.6),
            
            # Creative (0.6)
            "deviantart": (PlatformCategory.CREATIVE, 0.6),
            "behance": (PlatformCategory.CREATIVE, 0.6),
            "dribbble": (PlatformCategory.CREATIVE, 0.6),
            "pinterest": (PlatformCategory.CREATIVE, 0.5),
            
            # Dating (0.3)
            "tinder": (PlatformCategory.DATING, 0.3),
            "bumble": (PlatformCategory.DATING, 0.3),
            
            # Default
            "default": (PlatformCategory.OTHER, 0.4)
        }
        
        # Rate limit tracking
        self.rate_limits = {}
        self.rate_limit_window = timedelta(minutes=1)
        self.max_requests_per_window = 10
    
    def _get_cache_key(self, username: str, sites: Optional[List[str]] = None) -> str:
        """Generate cache key for username search"""
        sites_str = ",".join(sorted(sites)) if sites else "all"
        return f"{username}:{sites_str}"
    
    def _is_cache_valid(self, cache_entry: Dict) -> bool:
        """Check if cache entry is still valid"""
        if not cache_entry:
            return False
        
        cached_time = datetime.fromisoformat(cache_entry["timestamp"])
        return datetime.utcnow() - cached_time < self.cache_ttl
    
    async def search_username(self, username: str, sites: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Search for username across social media platforms.
        
        Args:
            username: Username to search for
            sites: Specific sites to search (default: all)
            
        Returns:
            Dict containing found profiles and metadata
        """
        # Validate username
        if not self._validate_username(username):
            raise ValueError(f"Invalid username format: {username}")
        
        # Check cache
        cache_key = self._get_cache_key(username, sites)
        if cache_key in self.cache and self._is_cache_valid(self.cache[cache_key]):
            logger.info(f"Returning cached results for {username}")
            return self.cache[cache_key]["data"]
        
        # Check rate limits
        if not await self._check_rate_limit():
            raise Exception("Rate limit exceeded. Please try again later.")
        
        # Run Sherlock
        results = await self._run_sherlock(username, sites)
        
        # Process and enhance results
        processed_results = self._process_results(results, username)
        
        # Cache results
        self.cache[cache_key] = {
            "timestamp": datetime.utcnow().isoformat(),
            "data": processed_results
        }
        
        return processed_results
    
    def _validate_username(self, username: str) -> bool:
        """Validate username format"""
        # Username should be alphanumeric with some special chars
        pattern = re.compile(r'^[a-zA-Z0-9._\-]{3,30}$')
        return bool(pattern.match(username))
    
    async def _check_rate_limit(self) -> bool:
        """Check if we're within rate limits"""
        now = datetime.utcnow()
        window_start = now - self.rate_limit_window
        
        # Clean old entries
        self.rate_limits = {
            k: v for k, v in self.rate_limits.items()
            if v > window_start
        }
        
        # Check count
        if len(self.rate_limits) >= self.max_requests_per_window:
            return False
        
        # Add current request
        self.rate_limits[now.isoformat()] = now
        return True
    
    async def _run_sherlock(self, username: str, sites: Optional[List[str]] = None) -> Dict[str, Any]:
        """Execute Sherlock subprocess with retry logic"""
        for attempt in range(self.max_retries):
            try:
                # Create temp file for JSON output
                with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp:
                    output_file = tmp.name
                
                # Build command
                cmd = [
                    "python3",
                    self.sherlock_path,
                    username,
                    "--json", output_file,
                    "--timeout", str(self.timeout)
                ]
                
                # Add specific sites if provided
                if sites:
                    cmd.extend(["--site"] + sites)
                
                # Run subprocess
                start_time = asyncio.get_event_loop().time()
                process = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                
                try:
                    stdout, stderr = await asyncio.wait_for(
                        process.communicate(),
                        timeout=self.timeout + 10  # Extra buffer
                    )
                except asyncio.TimeoutError:
                    process.kill()
                    await process.wait()
                    if attempt < self.max_retries - 1:
                        await asyncio.sleep(2 ** attempt)  # Exponential backoff
                        continue
                    raise TimeoutError(f"Sherlock timed out after {self.max_retries} attempts")
                
                execution_time = asyncio.get_event_loop().time() - start_time
                
                # Parse JSON output
                results = await self._parse_json_output(output_file)
                results["execution_time"] = execution_time
                
                # Clean up
                Path(output_file).unlink(missing_ok=True)
                
                return results
                
            except Exception as e:
                if attempt < self.max_retries - 1:
                    logger.warning(f"Attempt {attempt + 1} failed: {str(e)}")
                    await asyncio.sleep(2 ** attempt)
                    continue
                raise
    
    async def _parse_json_output(self, json_file: str) -> Dict[str, Any]:
        """Parse Sherlock JSON output"""
        try:
            with open(json_file, 'r') as f:
                data = json.load(f)
            
            # Sherlock outputs results keyed by username
            if isinstance(data, dict) and len(data) == 1:
                username = list(data.keys())[0]
                return data[username]
            
            return data
            
        except Exception as e:
            logger.error(f"Failed to parse Sherlock JSON output: {e}")
            return {}
    
    def _process_results(self, raw_results: Dict[str, Any], username: str) -> Dict[str, Any]:
        """Process and enhance Sherlock results"""
        profiles = []
        categories_found = set()
        total_confidence = 0.0
        
        for platform, result in raw_results.items():
            if platform == "execution_time":
                continue
                
            # Skip if not found
            if isinstance(result, dict):
                url = result.get("url", "")
                status = result.get("status", "")
                response_time = result.get("response_time")
                error = result.get("error_type")
                
                exists = status == "Claimed" or (url and not error)
            else:
                # Handle different output formats
                exists = False
                url = ""
                response_time = None
                error = str(result)
            
            # Get platform category and confidence
            platform_lower = platform.lower()
            category, confidence = self.platform_confidence.get(
                platform_lower,
                self.platform_confidence["default"]
            )
            
            # Create profile object
            profile = SocialProfile(
                platform=platform,
                url=url,
                username=username,
                exists=exists,
                category=category,
                confidence_score=confidence if exists else 0.0,
                response_time=response_time,
                error=error if not exists else None
            )
            
            profiles.append(profile)
            
            if exists:
                categories_found.add(category)
                total_confidence += confidence
        
        # Calculate aggregate confidence
        if profiles:
            avg_confidence = total_confidence / len([p for p in profiles if p.exists])
        else:
            avg_confidence = 0.0
        
        # Build response
        return {
            "username": username,
            "profiles_found": [self._profile_to_dict(p) for p in profiles if p.exists],
            "profiles_not_found": [self._profile_to_dict(p) for p in profiles if not p.exists],
            "total_sites_checked": len(profiles),
            "total_profiles_found": len([p for p in profiles if p.exists]),
            "categories_found": list(categories_found),
            "aggregate_confidence": round(avg_confidence, 2),
            "execution_time": raw_results.get("execution_time", 0),
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def _profile_to_dict(self, profile: SocialProfile) -> Dict[str, Any]:
        """Convert SocialProfile to dictionary"""
        return {
            "platform": profile.platform,
            "url": profile.url,
            "username": profile.username,
            "category": profile.category.value,
            "confidence_score": profile.confidence_score,
            "response_time": profile.response_time,
            "error": profile.error
        }
    
    async def get_profile_details(self, profile_url: str) -> Dict[str, Any]:
        """
        Get additional details about a specific profile (placeholder for future enhancement).
        This could be expanded to scrape profile details with appropriate permissions.
        """
        return {
            "url": profile_url,
            "details": "Profile scraping not implemented for privacy reasons",
            "note": "Consider using official APIs for profile data"
        }


# Singleton instance
sherlock = SherlockWrapper()
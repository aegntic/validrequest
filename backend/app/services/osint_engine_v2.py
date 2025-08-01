"""
Enhanced OSINT Engine v2 with integrated TheHarvester, Sherlock, and Email Permutation
"""
import asyncio
import logging
from typing import Dict, List, Optional, Any, Set
from datetime import datetime
import hashlib
import os

from app.services.osint_tools import theharvester, sherlock
from app.services.email_permutator import email_permutator

logger = logging.getLogger(__name__)


class OSINTEngineV2:
    """
    Enhanced OSINT Engine that integrates TheHarvester, Sherlock, 
    and sophisticated email permutation algorithms.
    """
    
    def __init__(self):
        self.theharvester = theharvester
        self.sherlock = sherlock
        self.email_permutator = email_permutator
        self.osint_tools_host = os.environ.get("OSINT_TOOLS_HOST", "osint-tools")
        
    def detect_query_type(self, query: str) -> str:
        """Detect the type of input query"""
        import re
        
        email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        phone_pattern = r'^\+?[\d\s\-\(\)]+$'
        linkedin_pattern = r'linkedin\.com/in/[\w\-]+'
        
        if re.match(email_pattern, query):
            return "email"
        elif re.match(phone_pattern, query):
            return "phone"
        elif re.search(linkedin_pattern, query):
            return "linkedin"
        else:
            return "name"
    
    async def aggregate_results(
        self,
        query: str,
        deep_search: bool = False,
        sources: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Aggregate results from multiple OSINT sources including
        TheHarvester, Sherlock, and email permutation.
        """
        query_type = self.detect_query_type(query)
        
        result = {
            "query": query,
            "query_type": query_type,
            "full_name": None,
            "email_addresses": [],
            "phone_numbers": [],
            "social_profiles": {},
            "company": None,
            "job_title": None,
            "location": None,
            "websites": [],
            "additional_info": {},
            "confidence_score": 0.0,
            "sources_used": [],
            "sources_failed": [],
            "timestamp": datetime.utcnow().isoformat(),
            "deep_search": deep_search
        }
        
        # Execute different strategies based on query type
        tasks = []
        
        if query_type == "name":
            tasks.extend(await self._search_by_name(query, deep_search))
        elif query_type == "email":
            tasks.extend(await self._search_by_email(query, deep_search))
        elif query_type == "linkedin":
            tasks.extend(await self._search_by_linkedin(query, deep_search))
        elif query_type == "phone":
            tasks.extend(await self._search_by_phone(query, deep_search))
        
        # Execute all tasks concurrently
        if tasks:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results
            for task_result in results:
                if isinstance(task_result, Exception):
                    logger.error(f"Task failed: {str(task_result)}")
                    result["sources_failed"].append(str(task_result))
                else:
                    await self._merge_results(result, task_result)
        
        # Calculate final confidence score
        result["confidence_score"] = self._calculate_confidence(result)
        
        # Remove duplicates and clean data
        result["email_addresses"] = list(set(result["email_addresses"]))
        result["websites"] = list(set(result["websites"]))
        
        return result
    
    async def _search_by_name(self, name: str, deep_search: bool) -> List:
        """Search strategies for name queries"""
        tasks = []
        
        # Parse name
        name_parts = name.strip().split()
        if len(name_parts) >= 2:
            first_name = name_parts[0]
            last_name = name_parts[-1]
            
            # 1. Generate email permutations
            async def generate_emails():
                perms = await self.email_permutator.generate_permutations(
                    first_name=first_name,
                    last_name=last_name
                )
                return {
                    "source": "email_permutator",
                    "emails": [p.email for p in perms[:20]],  # Top 20
                    "email_details": [
                        {
                            "email": p.email,
                            "pattern": p.pattern,
                            "confidence": p.confidence
                        } for p in perms[:20]
                    ]
                }
            
            tasks.append(generate_emails())
            
            # 2. Search social profiles with Sherlock
            username_variations = [
                f"{first_name}{last_name}".lower(),
                f"{first_name}.{last_name}".lower(),
                f"{first_name}_{last_name}".lower(),
                f"{first_name[0]}{last_name}".lower()
            ]
            
            for username in username_variations[:2]:  # Limit to 2 variations
                async def search_social(u=username):
                    try:
                        return await self.sherlock.search_username(u)
                    except Exception as e:
                        logger.error(f"Sherlock search failed for {u}: {e}")
                        return {"source": "sherlock", "error": str(e)}
                
                tasks.append(search_social())
            
            # 3. If deep search, try to find company domains and search with TheHarvester
            if deep_search:
                # This would require additional company detection logic
                pass
        
        return tasks
    
    async def _search_by_email(self, email: str, deep_search: bool) -> List:
        """Search strategies for email queries"""
        tasks = []
        
        # Extract domain
        domain = email.split('@')[1] if '@' in email else None
        
        if domain:
            # 1. Run TheHarvester on the domain
            async def harvest_domain():
                try:
                    harvester_results = await self.theharvester.run_harvester(
                        domain=domain,
                        sources=["anubis", "bing", "crtsh", "dnsdumpster"] if deep_search else ["bing"]
                    )
                    return {
                        "source": "theharvester",
                        "emails": harvester_results.get("emails", []),
                        "hosts": harvester_results.get("hosts", []),
                        "ips": harvester_results.get("ips", [])
                    }
                except Exception as e:
                    logger.error(f"TheHarvester failed for {domain}: {e}")
                    return {"source": "theharvester", "error": str(e)}
            
            tasks.append(harvest_domain())
        
        # 2. Extract potential username from email
        username = email.split('@')[0]
        
        # Clean username for social search
        clean_username = username.replace('.', '').replace('_', '').replace('-', '')
        
        async def search_username():
            try:
                return await self.sherlock.search_username(clean_username)
            except Exception as e:
                logger.error(f"Sherlock search failed for {clean_username}: {e}")
                return {"source": "sherlock", "error": str(e)}
        
        tasks.append(search_username())
        
        # 3. Validate the email
        async def validate_email():
            try:
                validation_results = await self.email_permutator.validate_emails([email])
                if validation_results:
                    return {
                        "source": "email_validator",
                        "email_validation": {
                            "email": email,
                            "mx_valid": validation_results[0].mx_valid,
                            "deliverable": validation_results[0].deliverable
                        }
                    }
            except Exception as e:
                logger.error(f"Email validation failed: {e}")
                return {"source": "email_validator", "error": str(e)}
        
        tasks.append(validate_email())
        
        return tasks
    
    async def _search_by_linkedin(self, linkedin_url: str, deep_search: bool) -> List:
        """Search strategies for LinkedIn queries"""
        tasks = []
        
        # Extract username from LinkedIn URL
        import re
        username_match = re.search(r'linkedin\.com/in/([\w\-]+)', linkedin_url)
        
        if username_match:
            username = username_match.group(1)
            
            # Search for the same username on other platforms
            async def search_username():
                try:
                    return await self.sherlock.search_username(username)
                except Exception as e:
                    logger.error(f"Sherlock search failed for {username}: {e}")
                    return {"source": "sherlock", "error": str(e)}
            
            tasks.append(search_username())
            
            # Try to extract name from username
            if '-' in username:
                parts = username.split('-')
                if len(parts) >= 2:
                    # Generate email permutations
                    async def generate_emails():
                        perms = await self.email_permutator.generate_permutations(
                            first_name=parts[0],
                            last_name=parts[1]
                        )
                        return {
                            "source": "email_permutator",
                            "emails": [p.email for p in perms[:10]]
                        }
                    
                    tasks.append(generate_emails())
        
        return tasks
    
    async def _search_by_phone(self, phone: str, deep_search: bool) -> List:
        """Search strategies for phone queries"""
        # Phone number OSINT is limited without specialized APIs
        # This is a placeholder for future enhancement
        return []
    
    async def _merge_results(self, main_result: Dict, source_result: Dict):
        """Merge results from a source into the main result"""
        if "error" in source_result:
            main_result["sources_failed"].append(f"{source_result.get('source', 'unknown')}: {source_result['error']}")
            return
        
        source = source_result.get("source", "unknown")
        main_result["sources_used"].append(source)
        
        # Merge emails
        if "emails" in source_result:
            main_result["email_addresses"].extend(source_result["emails"])
        
        # Merge social profiles
        if "profiles_found" in source_result:
            for profile in source_result["profiles_found"]:
                platform = profile.get("platform", "").lower()
                main_result["social_profiles"][platform] = profile.get("url", "")
        
        # Merge hosts/websites
        if "hosts" in source_result:
            main_result["websites"].extend(source_result["hosts"])
        
        # Store additional info
        if "email_details" in source_result:
            main_result["additional_info"]["email_patterns"] = source_result["email_details"]
        
        if "email_validation" in source_result:
            main_result["additional_info"]["email_validation"] = source_result["email_validation"]
        
        if "aggregate_confidence" in source_result:
            main_result["additional_info"][f"{source}_confidence"] = source_result["aggregate_confidence"]
    
    def _calculate_confidence(self, result: Dict) -> float:
        """Calculate overall confidence score based on findings"""
        score = 0.0
        
        # Name contributes 20%
        if result["full_name"]:
            score += 0.2
        
        # Emails contribute 30%
        if result["email_addresses"]:
            email_score = min(len(result["email_addresses"]) * 0.1, 0.3)
            score += email_score
        
        # Social profiles contribute 30%
        if result["social_profiles"]:
            social_score = min(len(result["social_profiles"]) * 0.1, 0.3)
            score += social_score
        
        # Phone numbers contribute 10%
        if result["phone_numbers"]:
            score += 0.1
        
        # Successful sources contribute 10%
        if result["sources_used"]:
            source_score = min(len(result["sources_used"]) * 0.05, 0.1)
            score += source_score
        
        return min(score, 1.0)


# Create singleton instance
osint_engine_v2 = OSINTEngineV2()
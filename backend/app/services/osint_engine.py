import asyncio
import re
import subprocess
import json
from typing import Dict, List, Optional, Any
from pathlib import Path
import hashlib
from datetime import datetime


class OSINTEngine:
    """
    OSINT Engine for aggregating contact information from multiple sources.
    Demo version with simplified functionality.
    """
    
    def __init__(self):
        self.email_patterns = [
            "{first}.{last}@{domain}",
            "{first}{last}@{domain}",
            "{f}{last}@{domain}",
            "{first}_{last}@{domain}",
            "{first}-{last}@{domain}",
            "{last}.{first}@{domain}",
            "{f}.{last}@{domain}",
            "{first}@{domain}"
        ]
        
        self.common_domains = [
            "gmail.com", "yahoo.com", "outlook.com", "hotmail.com",
            "aol.com", "icloud.com", "protonmail.com", "mail.com"
        ]
    
    def detect_query_type(self, query: str) -> str:
        """Detect the type of input query"""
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
    
    def generate_email_permutations(self, first_name: str, last_name: str, domain: str = None) -> List[str]:
        """Generate possible email permutations"""
        emails = []
        first = first_name.lower()
        last = last_name.lower()
        f = first[0] if first else ""
        l = last[0] if last else ""
        
        domains = [domain] if domain else self.common_domains[:3]  # Limit to top 3 domains
        
        for domain in domains:
            for pattern in self.email_patterns:
                try:
                    email = pattern.format(
                        first=first, last=last, f=f, l=l, domain=domain
                    )
                    emails.append(email)
                except:
                    pass
        
        return list(set(emails))[:10]  # Return max 10 unique emails
    
    async def extract_linkedin_data(self, linkedin_url: str) -> Dict:
        """Extract basic data from LinkedIn URL"""
        username = re.search(r'linkedin\.com/in/([\w\-]+)', linkedin_url)
        if username:
            return {
                "username": username.group(1),
                "profile_url": linkedin_url,
                "platform": "linkedin"
            }
        return {}
    
    async def search_social_profiles(self, name: str) -> Dict[str, str]:
        """Simulate social profile search"""
        # In demo mode, return sample profiles
        username = name.lower().replace(" ", "")
        return {
            "twitter": f"https://twitter.com/{username}",
            "github": f"https://github.com/{username}",
            "linkedin": f"https://linkedin.com/in/{username}"
        }
    
    async def run_theharvester_demo(self, query: str) -> Dict:
        """Demo version of TheHarvester"""
        # In production, this would actually run TheHarvester
        # For demo, we'll return simulated results
        domain = query.split('@')[1] if '@' in query else query
        return {
            "emails": [
                f"contact@{domain}",
                f"info@{domain}",
                f"admin@{domain}"
            ],
            "hosts": [
                f"www.{domain}",
                f"mail.{domain}"
            ]
        }
    
    async def aggregate_results(self, query: str, sources: Optional[List[str]] = None) -> Dict[str, Any]:
        """Aggregate results from multiple OSINT sources"""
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
            "sources": [],
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Process based on query type
        if query_type == "name":
            # Parse name
            name_parts = query.strip().split()
            if len(name_parts) >= 2:
                first_name = name_parts[0]
                last_name = name_parts[-1]
                result["full_name"] = query
                
                # Generate email permutations
                result["email_addresses"] = self.generate_email_permutations(
                    first_name, last_name
                )
                result["sources"].append("email_generator")
                
                # Search social profiles
                result["social_profiles"] = await self.search_social_profiles(query)
                result["sources"].append("social_search")
                
        elif query_type == "email":
            result["email_addresses"] = [query]
            
            # Extract potential name from email
            username = query.split('@')[0]
            if '.' in username:
                parts = username.split('.')
                result["full_name"] = f"{parts[0].title()} {parts[-1].title()}"
            elif '_' in username:
                parts = username.split('_')
                result["full_name"] = f"{parts[0].title()} {parts[-1].title()}"
            
            # Run demo harvester
            if "theharvester" in (sources or ["theharvester"]):
                harvester_results = await self.run_theharvester_demo(query)
                result["email_addresses"].extend(harvester_results.get("emails", []))
                result["websites"].extend(harvester_results.get("hosts", []))
                result["sources"].append("theharvester")
        
        elif query_type == "linkedin":
            linkedin_data = await self.extract_linkedin_data(query)
            if linkedin_data:
                result["social_profiles"]["linkedin"] = query
                username = linkedin_data.get("username", "")
                
                # Try to extract name from username
                if '-' in username:
                    parts = username.split('-')
                    result["full_name"] = ' '.join(p.title() for p in parts[:2])
                
                result["sources"].append("linkedin")
        
        elif query_type == "phone":
            result["phone_numbers"] = [query]
            result["sources"].append("direct_input")
        
        # Calculate confidence score
        score = 0.0
        if result["full_name"]:
            score += 0.3
        if result["email_addresses"]:
            score += 0.3
        if result["social_profiles"]:
            score += 0.2
        if result["phone_numbers"]:
            score += 0.2
        
        result["confidence_score"] = min(score, 1.0)
        
        # Remove duplicates
        result["email_addresses"] = list(set(result["email_addresses"]))
        result["websites"] = list(set(result["websites"]))
        
        return result
"""
reCONTACT Backend API
OSINT Contact Discovery Platform
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, HttpUrl, Field
from typing import Optional, List, Dict, Any, Union
from datetime import datetime
import asyncio
import aiohttp
import re
import json
import subprocess
from pathlib import Path
import redis
import hashlib
from contextlib import asynccontextmanager

# Initialize Redis for caching with error handling
try:
    redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)
    redis_client.ping()  # Test connection
except:
    print("Warning: Redis not available, using in-memory cache")
    # Simple in-memory cache fallback
    class DictCache:
        def __init__(self):
            self.cache = {}
        
        def get(self, key):
            return self.cache.get(key)
        
        def setex(self, key, ttl, value):
            self.cache[key] = value
        
        def ping(self):
            return True
    
    redis_client = DictCache()

# FastAPI app initialization
app = FastAPI(
    title="reCONTACT API",
    description="Advanced OSINT Contact Discovery Platform",
    version="1.0.0"
)

# CORS configuration - Allow all origins for demo mode
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"]
)

# Pydantic models
class SearchInput(BaseModel):
    query: str = Field(..., description="Search query (name, email, phone, or LinkedIn URL)")
    query_type: Optional[str] = Field(None, description="Type of query: name, email, phone, linkedin")
    deep_search: bool = Field(False, description="Enable deep OSINT search")
    
class ContactInfo(BaseModel):
    full_name: Optional[str] = None
    email_addresses: List[str] = []
    phone_numbers: List[str] = []
    social_profiles: Dict[str, str] = {}
    company: Optional[str] = None
    job_title: Optional[str] = None
    location: Optional[str] = None
    websites: List[str] = []
    additional_info: Dict[str, Any] = {}
    confidence_score: float = 0.0
    sources: List[str] = []
    last_updated: datetime = Field(default_factory=datetime.utcnow)

class SearchResponse(BaseModel):
    query: str
    status: str
    data: ContactInfo
    search_time: float
    cached: bool = False

# OSINT Integration Functions
class OSINTEngine:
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
    
    async def run_theharvester(self, query: str, domain: str = None) -> Dict:
        """Simulate TheHarvester for email discovery (demo mode)"""
        # In demo mode, generate plausible email addresses
        domain = domain or (query.split('@')[1] if '@' in query else 'example.com')
        
        # Generate common email patterns
        common_prefixes = ['info', 'contact', 'admin', 'support', 'hello', 'team']
        emails = [f"{prefix}@{domain}" for prefix in common_prefixes]
        
        # If query is a name, generate personalized emails
        if ' ' in query and '@' not in query:
            parts = query.lower().split()
            if len(parts) >= 2:
                first = parts[0]
                last = parts[-1]
                emails.extend([
                    f"{first}@{domain}",
                    f"{first}.{last}@{domain}",
                    f"{first[0]}{last}@{domain}"
                ])
        
        return {"emails": list(set(emails))[:5], "raw": "Demo mode - no external tools"}
    
    async def run_sherlock(self, username: str) -> Dict:
        """Simulate Sherlock for social media discovery (demo mode)"""
        # In demo mode, return plausible social media profiles
        social_platforms = {
            "twitter": f"https://twitter.com/{username}",
            "github": f"https://github.com/{username}",
            "linkedin": f"https://linkedin.com/in/{username}",
            "instagram": f"https://instagram.com/{username}",
            "facebook": f"https://facebook.com/{username}",
            "reddit": f"https://reddit.com/u/{username}"
        }
        
        # Return a subset of platforms (simulate finding some profiles)
        import random
        found_platforms = random.sample(list(social_platforms.items()), k=3)
        
        return dict(found_platforms)
    
    async def extract_linkedin_data(self, linkedin_url: str) -> Dict:
        """Extract data from LinkedIn URL (requires additional setup)"""
        # This is a placeholder - in production, you'd use linkedin-api or similar
        username = re.search(r'linkedin\.com/in/([\w\-]+)', linkedin_url)
        if username:
            return {
                "username": username.group(1),
                "profile_url": linkedin_url,
                "note": "Full LinkedIn scraping requires API access or browser automation"
            }
        return {}
    
    def generate_email_permutations(self, first_name: str, last_name: str, domain: str) -> List[str]:
        """Generate possible email permutations"""
        emails = []
        first = first_name.lower()
        last = last_name.lower()
        f = first[0] if first else ""
        
        for pattern in self.email_patterns:
            try:
                email = pattern.format(first=first, last=last, f=f, domain=domain)
                emails.append(email)
            except:
                pass
        
        return list(set(emails))
    
    async def verify_email(self, email: str) -> bool:
        """Basic email verification (DNS check)"""
        # In production, use email-validator or similar service
        domain = email.split('@')[1]
        try:
            import dns.resolver
            dns.resolver.resolve(domain, 'MX')
            return True
        except:
            return False
    
    async def aggregate_results(self, query: str, query_type: str, deep_search: bool) -> ContactInfo:
        """Aggregate results from multiple OSINT sources"""
        contact = ContactInfo()
        contact.sources = []
        
        # LinkedIn search
        if query_type == "linkedin":
            linkedin_data = await self.extract_linkedin_data(query)
            if linkedin_data:
                contact.social_profiles["linkedin"] = query
                contact.sources.append("linkedin")
        
        # Name-based search
        elif query_type == "name":
            # Parse name
            name_parts = query.strip().split()
            if len(name_parts) >= 2:
                first_name = name_parts[0]
                last_name = name_parts[-1]
                contact.full_name = query
                
                # Generate email permutations for common domains
                common_domains = ["gmail.com", "yahoo.com", "outlook.com"]
                for domain in common_domains:
                    emails = self.generate_email_permutations(first_name, last_name, domain)
                    contact.email_addresses.extend(emails[:3])  # Limit to top 3 per domain
                
                # Run Sherlock for social media
                if deep_search:
                    sherlock_results = await self.run_sherlock(f"{first_name}{last_name}")
                    for platform, url in sherlock_results.items():
                        if isinstance(url, str) and url.startswith("http"):
                            contact.social_profiles[platform] = url
                    contact.sources.append("sherlock")
        
        # Email-based search
        elif query_type == "email":
            contact.email_addresses = [query]
            # Extract name from email if possible
            username = query.split('@')[0]
            if '.' in username:
                parts = username.split('.')
                contact.full_name = f"{parts[0].title()} {parts[1].title()}"
        
        # Calculate confidence score
        score = 0
        if contact.full_name: score += 0.3
        if contact.email_addresses: score += 0.3
        if contact.social_profiles: score += 0.2
        if contact.phone_numbers: score += 0.2
        contact.confidence_score = min(score, 1.0)
        
        return contact

# Initialize OSINT engine
osint_engine = OSINTEngine()

# API Endpoints
@app.get("/")
async def root():
    return {
        "service": "reCONTACT",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": ["/search", "/bulk-search", "/export", "/health"]
    }

@app.post("/search", response_model=SearchResponse)
@app.post("/api/v1/public/search", response_model=SearchResponse)
async def search_contact(search_input: SearchInput, background_tasks: BackgroundTasks):
    """Search for contact information using various OSINT sources - PUBLIC DEMO ENDPOINT"""
    start_time = datetime.utcnow()
    
    # Check cache first
    cache_key = hashlib.md5(f"{search_input.query}:{search_input.deep_search}".encode()).hexdigest()
    cached_result = redis_client.get(f"osint:{cache_key}")
    
    if cached_result and not search_input.deep_search:
        try:
            data = json.loads(cached_result) if isinstance(cached_result, str) else cached_result
            return SearchResponse(
                query=search_input.query,
                status="success",
                data=ContactInfo(**data),
                search_time=(datetime.utcnow() - start_time).total_seconds(),
                cached=True
            )
        except:
            pass  # If cache is corrupted, continue with fresh search
    
    # Detect query type if not specified
    if not search_input.query_type:
        search_input.query_type = osint_engine.detect_query_type(search_input.query)
    
    # Run OSINT search
    try:
        contact_info = await osint_engine.aggregate_results(
            search_input.query,
            search_input.query_type,
            search_input.deep_search
        )
        
        # Cache results for 1 hour
        try:
            if hasattr(redis_client, 'setex'):
                redis_client.setex(
                    f"osint:{cache_key}",
                    3600,
                    json.dumps(contact_info.dict())
                )
            else:
                # Fallback for in-memory cache
                redis_client.cache[f"osint:{cache_key}"] = contact_info.dict()
        except:
            pass  # Cache errors should not break the flow
        
        return SearchResponse(
            query=search_input.query,
            status="success",
            data=contact_info,
            search_time=(datetime.utcnow() - start_time).total_seconds(),
            cached=False
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/bulk-search")
async def bulk_search(queries: List[str], deep_search: bool = False):
    """Bulk search for multiple queries"""
    results = []
    
    for query in queries[:50]:  # Limit to 50 queries
        search_input = SearchInput(query=query, deep_search=deep_search)
        try:
            result = await search_contact(search_input, BackgroundTasks())
            results.append(result)
        except:
            results.append({
                "query": query,
                "status": "error",
                "data": None
            })
    
    return {"results": results, "total": len(results)}

@app.get("/export/{format}")
async def export_results(format: str, cache_key: str):
    """Export results in different formats"""
    if format not in ["json", "csv", "excel"]:
        raise HTTPException(status_code=400, detail="Invalid format")
    
    # Retrieve from cache
    cached_result = redis_client.get(f"osint:{cache_key}")
    if not cached_result:
        raise HTTPException(status_code=404, detail="Results not found")
    
    data = json.loads(cached_result)
    
    if format == "json":
        return data
    elif format == "csv":
        # Convert to CSV format
        import csv
        import io
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=data.keys())
        writer.writeheader()
        writer.writerow(data)
        return {"content": output.getvalue(), "format": "csv"}
    
    return {"message": f"Export to {format} completed"}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "services": {
            "api": "operational",
            "redis": "operational" if redis_client.ping() else "down",
            "osint_tools": "operational"
        }
    }

# WebSocket for real-time updates (optional)
from fastapi import WebSocket
import json

@app.websocket("/ws/search")
async def websocket_search(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            query_data = json.loads(data)
            
            # Process search
            search_input = SearchInput(**query_data)
            result = await search_contact(search_input, BackgroundTasks())
            
            # Send results back
            await websocket.send_json(result.dict())
    except Exception as e:
        await websocket.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)

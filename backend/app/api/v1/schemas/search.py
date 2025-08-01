from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class ExportFormat(str, Enum):
    JSON = "json"
    CSV = "csv"
    PDF = "pdf"


class SearchRequest(BaseModel):
    query: str = Field(..., description="Search query (email, phone, name, etc.)")
    deep_search: bool = Field(
        False,
        description="Enable deep search for more comprehensive results"
    )
    sources: Optional[List[str]] = Field(
        None,
        description="Specific sources to use (theharvester, sherlock, etc.)"
    )
    force_refresh: bool = Field(
        False,
        description="Force refresh bypassing cache"
    )
    
    @field_validator("query")
    @classmethod
    def validate_query(cls, v):
        if not v or len(v.strip()) < 2:
            raise ValueError("Query must be at least 2 characters long")
        return v.strip()


class BulkSearchRequest(BaseModel):
    queries: List[str] = Field(
        ...,
        description="List of queries to search (max 10)"
    )
    sources: Optional[List[str]] = None
    force_refresh: bool = False
    
    @field_validator("queries")
    @classmethod
    def validate_queries(cls, v):
        if not v:
            raise ValueError("At least one query is required")
        if len(v) > 10:
            raise ValueError("Maximum 10 queries allowed")
        return [q.strip() for q in v if q.strip()]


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


class SearchResult(BaseModel):
    source: str
    emails: List[str] = []
    profiles: List[Dict[str, Any]] = []
    hosts: List[str] = []
    ips: List[str] = []
    error: Optional[str] = None
    timestamp: str


class SearchSummary(BaseModel):
    total_emails: int
    total_profiles: int
    total_hosts: int
    sources_used: List[str]


class SearchResponse(BaseModel):
    search_id: str
    query: str
    query_type: Optional[str] = None
    status: str
    confidence_score: Optional[float] = None
    timestamp: Optional[str] = None
    results: Optional[List[SearchResult]] = None
    summary: Optional[SearchSummary] = None
    cached: bool = False
    message: Optional[str] = None


class SearchExportResponse(BaseModel):
    format: ExportFormat
    data: List[Dict[str, Any]]
    filename: str
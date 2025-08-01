from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, JSON, Text, Enum as SQLEnum, Boolean, func
from sqlalchemy.orm import relationship
from app.db.base_class import Base
from datetime import datetime
import enum
import uuid


class SearchStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CACHED = "cached"


class Search(Base):
    __tablename__ = "searches"
    
    id = Column(Integer, primary_key=True, index=True)
    search_id = Column(String(255), unique=True, index=True, nullable=False, default=lambda: str(uuid.uuid4()))
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Search details
    query = Column(Text, nullable=False, index=True)
    query_type = Column(String(50), nullable=False)
    status = Column(SQLEnum(SearchStatus), default=SearchStatus.PENDING, index=True)
    confidence_score = Column(Float, default=0.0)
    
    # Search parameters
    deep_search = Column(Boolean, default=False)
    sources_requested = Column(JSON, default=list)
    filters = Column(JSON, default=dict)
    
    # Timing
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    processing_time_ms = Column(Integer)
    
    # Results summary
    total_emails = Column(Integer, default=0)
    total_profiles = Column(Integer, default=0)
    total_hosts = Column(Integer, default=0)
    total_phones = Column(Integer, default=0)
    sources_used = Column(JSON, default=list)
    
    # Cache control
    cache_key = Column(String(255), index=True)
    cached_until = Column(DateTime(timezone=True))
    
    # Cost tracking
    credits_used = Column(Integer, default=0)
    
    # Relationships
    user = relationship("User", back_populates="searches")
    results = relationship("SearchResult", back_populates="search", cascade="all, delete-orphan")
    saved_searches = relationship("SavedSearch", back_populates="search")
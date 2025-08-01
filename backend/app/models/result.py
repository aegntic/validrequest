from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, JSON, Text, Boolean, func, Enum as SQLEnum, CheckConstraint
from sqlalchemy.orm import relationship
from app.db.base_class import Base
from datetime import datetime
import enum


class SearchResultType(str, enum.Enum):
    EMAIL = "email"
    PROFILE = "profile"
    HOST = "host"
    IP = "ip"
    PHONE = "phone"
    ADDRESS = "address"


class SearchResult(Base):
    __tablename__ = "search_results"
    
    id = Column(Integer, primary_key=True, index=True)
    search_id = Column(Integer, ForeignKey("searches.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Result details
    source = Column(String(100), nullable=False, index=True)
    result_type = Column(SQLEnum(SearchResultType), nullable=False, index=True)
    value = Column(Text, nullable=False, index=True)
    display_name = Column(String(255))
    
    # Result metadata (JSON)
    result_metadata = Column("metadata", JSON, default=dict)
    
    # Verification
    is_verified = Column(Boolean, default=False)
    verification_method = Column(String(100))
    verified_at = Column(DateTime(timezone=True))
    confidence = Column(Integer, default=50, index=True)
    
    # Enrichment data
    enrichment_data = Column(JSON, default=dict)
    enriched_at = Column(DateTime(timezone=True))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Constraints
    __table_args__ = (
        CheckConstraint('confidence >= 0 AND confidence <= 100', name='check_confidence_range'),
    )
    
    # Relationships
    search = relationship("Search", back_populates="results")
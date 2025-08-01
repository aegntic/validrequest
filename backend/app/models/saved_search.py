from sqlalchemy import Column, Integer, String, Boolean, DateTime, func, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship
from app.db.base_class import Base
from datetime import datetime


class SavedSearch(Base):
    __tablename__ = "saved_searches"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    search_id = Column(Integer, ForeignKey("searches.id", ondelete="SET NULL"))
    
    # Saved search details
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    query = Column(Text, nullable=False)
    query_type = Column(String(50), nullable=False)
    filters = Column(JSON, default=dict)
    
    # Organization
    folder = Column(String(255))
    tags = Column(JSON, default=list)
    is_favorite = Column(Boolean, default=False, index=True)
    
    # Sharing
    is_public = Column(Boolean, default=False)
    share_token = Column(String(255), unique=True, index=True)
    shared_at = Column(DateTime(timezone=True))
    
    # Notifications
    alert_enabled = Column(Boolean, default=False)
    alert_frequency = Column(String(50))  # 'daily', 'weekly', 'monthly'
    last_alert_sent = Column(DateTime(timezone=True))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_run_at = Column(DateTime(timezone=True))
    
    # Relationships
    user = relationship("User", back_populates="saved_searches")
    search = relationship("Search")
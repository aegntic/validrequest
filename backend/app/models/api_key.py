from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean, JSON, Text, func
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import INET
from app.db.base_class import Base
from datetime import datetime
import secrets


class APIKey(Base):
    __tablename__ = "api_keys"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Key details
    key = Column(String(255), unique=True, index=True, nullable=False)
    key_prefix = Column(String(10), index=True)  # Will be populated in the application layer
    name = Column(String(255), nullable=False)
    description = Column(Text)
    
    # Status
    is_active = Column(Boolean, default=True, index=True)
    
    # Usage tracking
    last_used_at = Column(DateTime(timezone=True))
    usage_count = Column(Integer, default=0)
    last_ip_address = Column(INET)
    
    # Permissions
    scopes = Column(JSON, default=["read"])
    allowed_ips = Column(JSON, default=list)
    allowed_origins = Column(JSON, default=list)
    
    # Rate limiting
    rate_limit_override = Column(Integer)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), index=True)
    rotated_at = Column(DateTime(timezone=True))
    
    # Relationships
    user = relationship("User", back_populates="api_keys")
    audit_logs = relationship("AuditLog", back_populates="api_key")
    
    @staticmethod
    def generate_key():
        """Generate a secure API key"""
        return f"rlv_{secrets.token_urlsafe(32)}"
from sqlalchemy import Column, Integer, String, DateTime, func, ForeignKey, JSON, Text, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import INET
from app.db.base_class import Base
from datetime import datetime
import enum


class AuditAction(str, enum.Enum):
    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"
    LOGIN = "login"
    LOGOUT = "logout"
    API_CALL = "api_call"


class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Actor information
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), index=True)
    api_key_id = Column(Integer, ForeignKey("api_keys.id", ondelete="SET NULL"))
    ip_address = Column(INET, index=True)
    user_agent = Column(Text)
    
    # Action details
    action = Column(SQLEnum(AuditAction), nullable=False, index=True)
    resource_type = Column(String(100), nullable=False, index=True)
    resource_id = Column(String(255))
    
    # Request details
    request_method = Column(String(10))
    request_path = Column(Text)
    request_body = Column(JSON)
    response_status = Column(Integer)
    
    # Changes
    old_values = Column(JSON)
    new_values = Column(JSON)
    
    # Additional context
    audit_metadata = Column("metadata", JSON, default=dict)
    
    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Relationships
    user = relationship("User")
    api_key = relationship("APIKey")
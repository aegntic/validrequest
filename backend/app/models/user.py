from sqlalchemy import Column, Integer, String, Boolean, DateTime, func, Text, JSON
from sqlalchemy.orm import relationship
from app.db.base_class import Base
from datetime import datetime


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String)
    hashed_password = Column(String, nullable=True)  # Nullable for OAuth users
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)
    
    # Profile information
    bio = Column(Text)
    avatar_url = Column(String)
    phone_number = Column(String)
    company = Column(String)
    location = Column(String)
    
    # Authentication tracking
    last_login = Column(DateTime(timezone=True))
    failed_login_attempts = Column(Integer, default=0)
    locked_until = Column(DateTime(timezone=True))
    email_verified_at = Column(DateTime(timezone=True))
    password_changed_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # OAuth information
    oauth_provider = Column(String)  # google, github, linkedin, twitter
    oauth_id = Column(String)  # ID from OAuth provider
    oauth_data = Column(JSON)  # Additional OAuth profile data
    
    # Two-factor authentication
    two_factor_enabled = Column(Boolean, default=False)
    two_factor_secret = Column(String)
    
    # API rate limiting
    api_calls_today = Column(Integer, default=0)
    last_api_call = Column(DateTime(timezone=True))
    rate_limit_tier = Column(String, default="free")  # free, basic, premium
    
    # User preferences
    preferences = Column(JSON, default={})
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    searches = relationship("Search", back_populates="user")
    api_keys = relationship("APIKey", back_populates="user")
    roles = relationship("UserRole", 
                        foreign_keys="UserRole.user_id",
                        back_populates="user", 
                        cascade="all, delete-orphan")
    saved_searches = relationship("SavedSearch", back_populates="user", cascade="all, delete-orphan")
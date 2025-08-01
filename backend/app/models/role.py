from sqlalchemy import Column, Integer, String, Boolean, DateTime, func, Table, ForeignKey, JSON, Enum
from sqlalchemy.orm import relationship
from app.db.base_class import Base
from datetime import datetime
import enum


class RoleType(str, enum.Enum):
    ADMIN = "admin"
    USER = "user"
    PREMIUM = "premium"
    MODERATOR = "moderator"
    VIEWER = "viewer"


class PermissionScope(str, enum.Enum):
    # User management
    USER_READ = "user:read"
    USER_WRITE = "user:write"
    USER_DELETE = "user:delete"
    
    # Search operations
    SEARCH_BASIC = "search:basic"
    SEARCH_ADVANCED = "search:advanced"
    SEARCH_BULK = "search:bulk"
    SEARCH_EXPORT = "search:export"
    
    # API management
    API_KEY_CREATE = "api_key:create"
    API_KEY_DELETE = "api_key:delete"
    
    # Admin operations
    ADMIN_PANEL = "admin:panel"
    ADMIN_USERS = "admin:users"
    ADMIN_ROLES = "admin:roles"
    ADMIN_ANALYTICS = "admin:analytics"
    
    # Premium features
    PREMIUM_FEATURES = "premium:features"
    PREMIUM_EXPORT = "premium:export"
    PREMIUM_API = "premium:api"


class Role(Base):
    __tablename__ = "roles"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    role_type = Column(Enum(RoleType), nullable=False, default=RoleType.USER)
    description = Column(String)
    permissions = Column(JSON, default=list)
    
    # Rate limiting specific to role
    rate_limit_multiplier = Column(Integer, default=1)  # Multiplies base rate limits
    max_api_keys = Column(Integer, default=5)
    max_searches_per_day = Column(Integer, default=100)
    max_bulk_searches = Column(Integer, default=10)
    
    # Feature flags
    can_export = Column(Boolean, default=True)
    can_use_api = Column(Boolean, default=True)
    can_bulk_search = Column(Boolean, default=False)
    requires_email_verification = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    users = relationship("UserRole", back_populates="role")


class UserRole(Base):
    __tablename__ = "user_roles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role_id = Column(Integer, ForeignKey("roles.id", ondelete="CASCADE"), nullable=False)
    
    # Additional permissions specific to this user-role assignment
    extra_permissions = Column(JSON, default=list)
    
    # Time-based role assignment
    granted_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True))  # For temporary roles
    granted_by = Column(Integer, ForeignKey("users.id"))
    
    # Relationships
    user = relationship("User", back_populates="roles", foreign_keys=[user_id])
    role = relationship("Role", back_populates="users")
    granter = relationship("User", foreign_keys=[granted_by])


# Default role configurations
DEFAULT_ROLES = {
    RoleType.ADMIN: {
        "description": "Full system administrator with all permissions",
        "permissions": [perm.value for perm in PermissionScope],
        "rate_limit_multiplier": 10,
        "max_api_keys": 50,
        "max_searches_per_day": 10000,
        "max_bulk_searches": 100,
        "can_bulk_search": True,
        "requires_email_verification": False
    },
    RoleType.PREMIUM: {
        "description": "Premium user with enhanced features and limits",
        "permissions": [
            PermissionScope.SEARCH_BASIC.value,
            PermissionScope.SEARCH_ADVANCED.value,
            PermissionScope.SEARCH_BULK.value,
            PermissionScope.SEARCH_EXPORT.value,
            PermissionScope.API_KEY_CREATE.value,
            PermissionScope.API_KEY_DELETE.value,
            PermissionScope.PREMIUM_FEATURES.value,
            PermissionScope.PREMIUM_EXPORT.value,
            PermissionScope.PREMIUM_API.value,
        ],
        "rate_limit_multiplier": 5,
        "max_api_keys": 20,
        "max_searches_per_day": 1000,
        "max_bulk_searches": 50,
        "can_bulk_search": True
    },
    RoleType.USER: {
        "description": "Standard user with basic features",
        "permissions": [
            PermissionScope.SEARCH_BASIC.value,
            PermissionScope.SEARCH_EXPORT.value,
            PermissionScope.API_KEY_CREATE.value,
            PermissionScope.API_KEY_DELETE.value,
        ],
        "rate_limit_multiplier": 1,
        "max_api_keys": 5,
        "max_searches_per_day": 100,
        "max_bulk_searches": 10,
        "can_bulk_search": False
    },
    RoleType.MODERATOR: {
        "description": "Moderator with user management capabilities",
        "permissions": [
            PermissionScope.USER_READ.value,
            PermissionScope.USER_WRITE.value,
            PermissionScope.SEARCH_BASIC.value,
            PermissionScope.SEARCH_ADVANCED.value,
            PermissionScope.ADMIN_PANEL.value,
            PermissionScope.ADMIN_USERS.value,
        ],
        "rate_limit_multiplier": 3,
        "max_api_keys": 10,
        "max_searches_per_day": 500,
        "max_bulk_searches": 25,
        "can_bulk_search": True
    },
    RoleType.VIEWER: {
        "description": "Read-only viewer with limited access",
        "permissions": [
            PermissionScope.SEARCH_BASIC.value,
        ],
        "rate_limit_multiplier": 1,
        "max_api_keys": 1,
        "max_searches_per_day": 50,
        "max_bulk_searches": 0,
        "can_bulk_search": False,
        "can_export": False
    }
}
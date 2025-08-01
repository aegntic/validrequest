from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, List
from datetime import datetime


class UserCreate(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field("", min_length=0)  # Optional for OAuth users
    full_name: Optional[str] = None
    oauth_provider: Optional[str] = None
    oauth_id: Optional[str] = None
    
    @field_validator("username")
    @classmethod
    def validate_username(cls, v):
        if not v.replace("_", "").replace("-", "").isalnum():
            raise ValueError("Username must be alphanumeric with optional _ or -")
        return v.lower()


class UserLogin(BaseModel):
    username: str  # Can be email or username
    password: str
    totp_code: Optional[str] = None  # For 2FA


class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    full_name: Optional[str]
    is_active: bool
    is_verified: bool = False
    rate_limit_tier: str
    created_at: datetime
    api_calls_today: Optional[int] = 0
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None
    two_factor_enabled: bool = False


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    full_name: Optional[str] = None
    bio: Optional[str] = Field(None, max_length=500)
    avatar_url: Optional[str] = None
    phone_number: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None


class PasswordChange(BaseModel):
    old_password: str
    new_password: str = Field(..., min_length=8)


class Token(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"


class TokenRefresh(BaseModel):
    refresh_token: str


class TwoFactorEnable(BaseModel):
    password: str  # Require password to enable 2FA


class TwoFactorVerify(BaseModel):
    code: str = Field(..., min_length=6, max_length=6)


class APIKeyCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    scopes: Optional[str] = "read"
    expires_in_days: Optional[int] = None


class APIKeyResponse(BaseModel):
    id: int
    name: str
    key: str
    scopes: str
    created_at: datetime
    expires_at: Optional[datetime]
    is_active: bool = True
    last_used_at: Optional[datetime] = None
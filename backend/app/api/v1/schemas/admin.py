from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict
from datetime import datetime
from app.models.role import RoleType


class UserAdminResponse(BaseModel):
    id: int
    email: str
    username: str
    full_name: Optional[str]
    is_active: bool
    is_superuser: bool
    is_verified: bool
    rate_limit_tier: str
    created_at: datetime
    last_login: Optional[datetime]
    api_calls_today: int
    roles: List[str]
    locked_until: Optional[datetime]


class UserAdminUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    full_name: Optional[str] = None
    is_active: Optional[bool] = None
    is_superuser: Optional[bool] = None
    is_verified: Optional[bool] = None
    rate_limit_tier: Optional[str] = None
    locked_until: Optional[datetime] = None


class RoleResponse(BaseModel):
    id: int
    name: str
    role_type: RoleType
    description: Optional[str]
    permissions: List[str]
    rate_limit_multiplier: int
    max_api_keys: int
    max_searches_per_day: int
    user_count: int = 0


class RoleAssignment(BaseModel):
    role_id: int
    expires_at: Optional[datetime] = None
    extra_permissions: Optional[List[str]] = None


class UserStats(BaseModel):
    total: int
    active: int
    verified: int
    by_tier: Dict[str, int]
    recent_signups: int


class SearchStats(BaseModel):
    total: int
    today: int
    average_per_user: float


class SystemStats(BaseModel):
    total_api_keys: int
    active_api_keys: int
    redis_status: str
    uptime_hours: float


class AdminDashboard(BaseModel):
    user_stats: UserStats
    search_stats: SearchStats
    system_stats: SystemStats
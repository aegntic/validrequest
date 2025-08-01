from typing import Any, Dict, List, Optional, Union
from pydantic import AnyHttpUrl, field_validator, PostgresDsn
from pydantic_settings import BaseSettings
import secrets
from functools import lru_cache


class Settings(BaseSettings):
    PROJECT_NAME: str = "VALID REQUEST - Advanced OSINT Platform"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Security
    SECRET_KEY: str = secrets.token_urlsafe(32)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30  # 30 minutes
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7  # 7 days
    ALGORITHM: str = "HS256"
    
    # CORS
    BACKEND_CORS_ORIGINS: str = "http://localhost:3000,http://localhost"
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_MAX_AGE: int = 86400  # 24 hours
    
    # Database
    POSTGRES_USER: str = "validrequest"
    POSTGRES_PASSWORD: str = "secure_password"
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_PORT: str = "5432"
    POSTGRES_DB: str = "validrequest_db"
    DATABASE_URL: Optional[str] = None
    
    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def assemble_db_connection(cls, v: Optional[str], info) -> Any:
        if isinstance(v, str):
            return v
        values = info.data if hasattr(info, 'data') else {}
        return PostgresDsn.build(
            scheme="postgresql+asyncpg",
            username=values.get("POSTGRES_USER", "validrequest"),
            password=values.get("POSTGRES_PASSWORD", "secure_password"),
            host=values.get("POSTGRES_SERVER", "localhost"),
            port=int(values.get("POSTGRES_PORT", "5432")),
            path=f"{values.get('POSTGRES_DB', 'validrequest_db') or ''}",
        ).unicode_string()
    
    # Redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: Optional[str] = None
    REDIS_DB: int = 0
    CACHE_TTL: int = 3600  # 1 hour default cache
    
    # ElasticSearch
    ELASTICSEARCH_HOST: str = "localhost"
    ELASTICSEARCH_PORT: int = 9200
    ELASTICSEARCH_INDEX: str = "validrequest_searches"
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_PER_HOUR: int = 1000
    RATE_LIMIT_PER_DAY: int = 10000
    
    # Rate limit tiers
    RATE_LIMITS: Dict[str, Dict[str, int]] = {
        "free": {"minute": 10, "hour": 100, "day": 500},
        "basic": {"minute": 30, "hour": 500, "day": 5000},
        "premium": {"minute": 60, "hour": 1000, "day": 10000},
    }
    
    # Email settings (for notifications)
    SMTP_TLS: bool = True
    SMTP_PORT: Optional[int] = None
    SMTP_HOST: Optional[str] = None
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    EMAILS_FROM_EMAIL: Optional[str] = None
    EMAILS_FROM_NAME: Optional[str] = None
    
    # First superuser
    FIRST_SUPERUSER: str = "admin@validre.quest"
    FIRST_SUPERUSER_PASSWORD: str = "changeme"
    
    # OAuth Provider Settings
    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None
    GITHUB_CLIENT_ID: Optional[str] = None
    GITHUB_CLIENT_SECRET: Optional[str] = None
    LINKEDIN_CLIENT_ID: Optional[str] = None
    LINKEDIN_CLIENT_SECRET: Optional[str] = None
    TWITTER_CLIENT_ID: Optional[str] = None
    TWITTER_CLIENT_SECRET: Optional[str] = None
    FRONTEND_URL: str = "http://localhost"
    
    # Supabase Configuration
    SUPABASE_URL: Optional[str] = None
    SUPABASE_ANON_KEY: Optional[str] = None
    SUPABASE_SERVICE_ROLE_KEY: Optional[str] = None
    
    # External APIs (if needed)
    THEHARVESTER_PATH: str = "theHarvester"
    SHERLOCK_PATH: str = "sherlock"
    
    # Development
    DEBUG: bool = False
    
    # Logging Configuration
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"  # "json" or "text"
    LOG_TO_FILE: bool = True
    LOG_FILE_MAX_BYTES: int = 10 * 1024 * 1024  # 10MB
    LOG_FILE_BACKUP_COUNT: int = 5
    LOG_PERFORMANCE_METRICS: bool = True
    LOG_SENSITIVE_DATA_MASKING: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings():
    return Settings()


settings = get_settings()
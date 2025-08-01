"""
Test configuration and fixtures for RECONTACTICAL backend testing.
"""
import os
import asyncio
import pytest
from typing import Generator, AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
from httpx import AsyncClient
from unittest.mock import AsyncMock, MagicMock
import redis.asyncio as redis

from app.main import app
from app.core.config import settings
from app.db.session import Base
from app.api.deps import get_db, get_redis_client
from app.models.user import User
from app.models.api_key import APIKey
from app.core.security import create_access_token, hash_password


# Test database URL
TEST_DATABASE_URL = f"postgresql+asyncpg://test_user:test_pass@localhost:5432/test_recontactical"

# Override settings for testing
settings.DATABASE_URL = TEST_DATABASE_URL
settings.REDIS_URL = "redis://localhost:6379/1"  # Use database 1 for tests
settings.ENVIRONMENT = "test"


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def test_engine():
    """Create test database engine."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        poolclass=NullPool,
    )
    
    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    # Clean up
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await engine.dispose()


@pytest.fixture(scope="function")
async def db_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """Create a test database session."""
    TestSessionLocal = sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )
    
    async with TestSessionLocal() as session:
        yield session
        await session.rollback()


@pytest.fixture(scope="function")
async def redis_client() -> AsyncGenerator:
    """Create a test Redis client."""
    client = await redis.from_url(
        settings.REDIS_URL,
        encoding="utf-8",
        decode_responses=True
    )
    
    # Clear test database
    await client.flushdb()
    
    yield client
    
    # Clean up
    await client.flushdb()
    await client.close()


@pytest.fixture(scope="function")
async def client(db_session: AsyncSession, redis_client) -> AsyncGenerator[AsyncClient, None]:
    """Create a test HTTP client."""
    
    async def override_get_db():
        yield db_session
    
    async def override_get_redis():
        yield redis_client
    
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_redis_client] = override_get_redis
    
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
    
    app.dependency_overrides.clear()


@pytest.fixture
async def test_user(db_session: AsyncSession) -> User:
    """Create a test user."""
    user = User(
        username="testuser",
        email="test@example.com",
        full_name="Test User",
        hashed_password=hash_password("testpassword123"),
        is_active=True,
        is_superuser=False,
        rate_limit_tier="basic"
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest.fixture
async def test_api_key(db_session: AsyncSession, test_user: User) -> APIKey:
    """Create a test API key."""
    api_key = APIKey(
        user_id=test_user.id,
        key="test_api_key_123456",
        name="Test API Key",
        is_active=True
    )
    db_session.add(api_key)
    await db_session.commit()
    await db_session.refresh(api_key)
    return api_key


@pytest.fixture
def auth_headers(test_user: User) -> dict:
    """Create authentication headers with JWT token."""
    token = create_access_token(subject=str(test_user.id))
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def api_key_headers(test_api_key: APIKey) -> dict:
    """Create authentication headers with API key."""
    return {"X-API-Key": test_api_key.key}


@pytest.fixture
def mock_osint_engine():
    """Mock OSINTEngine for testing."""
    mock = AsyncMock()
    
    # Mock detect_query_type
    mock.detect_query_type = AsyncMock(return_value="email")
    
    # Mock aggregate_results
    mock.aggregate_results = AsyncMock(return_value={
        "query": "test@example.com",
        "query_type": "email",
        "confidence_score": 0.85,
        "timestamp": "2024-01-01T00:00:00",
        "search_id": "test_search_id",
        "results": [
            {
                "source": "theharvester",
                "query": "test@example.com",
                "emails": ["test@example.com", "test2@example.com"],
                "hosts": ["example.com"],
                "ips": ["192.168.1.1"],
                "timestamp": "2024-01-01T00:00:00"
            }
        ],
        "summary": {
            "total_emails": 2,
            "total_profiles": 0,
            "total_hosts": 1,
            "sources_used": ["theharvester"]
        }
    })
    
    return mock


@pytest.fixture
def mock_redis_service():
    """Mock Redis service for testing."""
    mock = AsyncMock()
    mock.get = AsyncMock(return_value=None)
    mock.set = AsyncMock(return_value=True)
    mock.delete = AsyncMock(return_value=True)
    mock.exists = AsyncMock(return_value=False)
    mock.generate_cache_key = MagicMock(return_value="test_cache_key")
    return mock


# Test data fixtures
@pytest.fixture
def sample_search_request():
    """Sample search request data."""
    return {
        "query": "john.doe@example.com",
        "sources": ["theharvester", "sherlock"],
        "force_refresh": False
    }


@pytest.fixture
def sample_bulk_search_request():
    """Sample bulk search request data."""
    return {
        "queries": [
            "john.doe@example.com",
            "jane.smith@example.com",
            "testuser"
        ],
        "sources": ["theharvester", "sherlock"],
        "force_refresh": False
    }


@pytest.fixture
def sample_osint_response():
    """Sample OSINT engine response."""
    return {
        "query": "john.doe@example.com",
        "query_type": "email",
        "confidence_score": 0.85,
        "timestamp": "2024-01-01T00:00:00",
        "search_id": "abc123def456",
        "results": [
            {
                "source": "theharvester",
                "query": "john.doe@example.com",
                "emails": ["john.doe@example.com", "jdoe@example.com"],
                "hosts": ["example.com", "mail.example.com"],
                "ips": ["192.168.1.1", "192.168.1.2"],
                "urls": [],
                "timestamp": "2024-01-01T00:00:00"
            },
            {
                "source": "sherlock",
                "query": "johndoe",
                "profiles": [
                    {
                        "platform": "Twitter",
                        "url": "https://twitter.com/johndoe",
                        "status": "found"
                    },
                    {
                        "platform": "GitHub",
                        "url": "https://github.com/johndoe",
                        "status": "found"
                    }
                ],
                "timestamp": "2024-01-01T00:00:00"
            }
        ],
        "summary": {
            "total_emails": 2,
            "total_profiles": 2,
            "total_hosts": 2,
            "sources_used": ["theharvester", "sherlock"]
        }
    }
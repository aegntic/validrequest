"""
Unit tests for authentication functionality.
"""
import pytest
from datetime import datetime, timedelta
from jose import jwt

from app.core.security import (
    create_access_token, verify_password, hash_password,
    sanitize_input, validate_api_key_format
)
from app.core.config import settings
from app.models.user import User
from app.models.api_key import APIKey


class TestAuthentication:
    """Test cases for authentication and security functions."""
    
    def test_password_hashing(self):
        """Test password hashing and verification."""
        password = "testpassword123"
        hashed = hash_password(password)
        
        assert hashed != password
        assert verify_password(password, hashed)
        assert not verify_password("wrongpassword", hashed)
    
    def test_password_hashing_unique(self):
        """Test that same password produces different hashes."""
        password = "testpassword123"
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        
        assert hash1 != hash2  # Due to random salt
        assert verify_password(password, hash1)
        assert verify_password(password, hash2)
    
    def test_create_access_token(self):
        """Test JWT token creation."""
        user_id = "123"
        token = create_access_token(subject=user_id)
        
        # Decode token
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        
        assert payload["sub"] == user_id
        assert "exp" in payload
        assert payload["type"] == "access"
    
    def test_create_access_token_with_expiry(self):
        """Test JWT token with custom expiry."""
        user_id = "123"
        expires_delta = timedelta(minutes=5)
        token = create_access_token(subject=user_id, expires_delta=expires_delta)
        
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        
        # Check expiry is approximately 5 minutes from now
        exp_time = datetime.fromtimestamp(payload["exp"])
        expected_exp = datetime.utcnow() + expires_delta
        assert abs((exp_time - expected_exp).total_seconds()) < 10
    
    def test_sanitize_input_basic(self):
        """Test basic input sanitization."""
        assert sanitize_input("normal text") == "normal text"
        assert sanitize_input("test@example.com") == "test@example.com"
        assert sanitize_input("John Doe") == "John Doe"
    
    def test_sanitize_input_dangerous(self):
        """Test sanitization of dangerous inputs."""
        assert sanitize_input("<script>alert('xss')</script>") == "alert('xss')"
        assert sanitize_input("'; DROP TABLE users; --") == "'; DROP TABLE users; --"
        assert sanitize_input("<img src=x onerror=alert(1)>") == ""
    
    def test_sanitize_input_special_chars(self):
        """Test sanitization preserves allowed special characters."""
        assert sanitize_input("user_name-123") == "user_name-123"
        assert sanitize_input("test+tag@example.com") == "test+tag@example.com"
        assert sanitize_input("O'Connor") == "O'Connor"
    
    def test_sanitize_input_whitespace(self):
        """Test whitespace handling."""
        assert sanitize_input("  test  ") == "test"
        assert sanitize_input("\ntest\n") == "test"
        assert sanitize_input("test\tvalue") == "testvalue"
    
    def test_validate_api_key_format(self):
        """Test API key format validation."""
        assert validate_api_key_format("sk_live_abcdef123456789012345678901234567890")
        assert validate_api_key_format("sk_test_abcdef123456789012345678901234567890")
        assert not validate_api_key_format("invalid_key")
        assert not validate_api_key_format("sk_live_short")
        assert not validate_api_key_format("")
    
    @pytest.mark.asyncio
    async def test_login_success(self, client, test_user):
        """Test successful login."""
        response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": "testuser",
                "password": "testpassword123"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["user"]["username"] == "testuser"
    
    @pytest.mark.asyncio
    async def test_login_invalid_password(self, client, test_user):
        """Test login with invalid password."""
        response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": "testuser",
                "password": "wrongpassword"
            }
        )
        
        assert response.status_code == 401
        assert "Incorrect username or password" in response.json()["detail"]
    
    @pytest.mark.asyncio
    async def test_login_nonexistent_user(self, client):
        """Test login with non-existent user."""
        response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": "nonexistent",
                "password": "password123"
            }
        )
        
        assert response.status_code == 401
        assert "Incorrect username or password" in response.json()["detail"]
    
    @pytest.mark.asyncio
    async def test_login_inactive_user(self, client, db_session):
        """Test login with inactive user."""
        # Create inactive user
        user = User(
            username="inactive",
            email="inactive@example.com",
            hashed_password=hash_password("password123"),
            is_active=False
        )
        db_session.add(user)
        await db_session.commit()
        
        response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": "inactive",
                "password": "password123"
            }
        )
        
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_get_current_user(self, client, auth_headers):
        """Test getting current user info."""
        response = await client.get(
            "/api/v1/auth/me",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "testuser"
        assert data["email"] == "test@example.com"
    
    @pytest.mark.asyncio
    async def test_get_current_user_invalid_token(self, client):
        """Test getting user with invalid token."""
        response = await client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer invalid_token"}
        )
        
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_api_key_authentication(self, client, test_api_key):
        """Test API key authentication."""
        response = await client.get(
            "/api/v1/auth/me",
            headers={"X-API-Key": test_api_key.key}
        )
        
        assert response.status_code == 200
    
    @pytest.mark.asyncio
    async def test_api_key_invalid(self, client):
        """Test invalid API key authentication."""
        response = await client.get(
            "/api/v1/auth/me",
            headers={"X-API-Key": "invalid_key"}
        )
        
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_api_key_inactive(self, client, db_session, test_user):
        """Test inactive API key authentication."""
        # Create inactive API key
        api_key = APIKey(
            user_id=test_user.id,
            key="sk_test_inactive123456789012345678901234567890",
            name="Inactive Key",
            is_active=False
        )
        db_session.add(api_key)
        await db_session.commit()
        
        response = await client.get(
            "/api/v1/auth/me",
            headers={"X-API-Key": api_key.key}
        )
        
        assert response.status_code == 401
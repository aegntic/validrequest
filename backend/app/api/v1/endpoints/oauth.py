"""
OAuth authentication endpoints for social login providers
"""
from fastapi import APIRouter, Request, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from urllib.parse import urlencode
import httpx
import secrets
import logging
from typing import Dict, Any

from app.core.config import settings
from app.api.deps import get_db
from app.core.security import create_access_token, create_refresh_token
from app.crud.crud_user import user
from app.models.user import User
from app.api.v1.schemas.auth import UserCreate

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/oauth/providers")
async def get_available_providers():
    """Get list of configured OAuth providers"""
    providers = {
        "google": bool(settings.GOOGLE_CLIENT_ID and settings.GOOGLE_CLIENT_SECRET and 
                      settings.GOOGLE_CLIENT_ID != "your_google_client_id"),
        "github": bool(settings.GITHUB_CLIENT_ID and settings.GITHUB_CLIENT_SECRET and 
                      settings.GITHUB_CLIENT_ID != "your_github_client_id"),
        "linkedin": bool(settings.LINKEDIN_CLIENT_ID and settings.LINKEDIN_CLIENT_SECRET and 
                        settings.LINKEDIN_CLIENT_ID != "your_linkedin_client_id"),
        "twitter": bool(settings.TWITTER_CLIENT_ID and settings.TWITTER_CLIENT_SECRET and 
                       settings.TWITTER_CLIENT_ID != "your_twitter_client_id"),
    }
    
    return {
        "providers": providers,
        "available_count": sum(providers.values()),
        "total_count": len(providers)
    }

# OAuth provider configurations
OAUTH_PROVIDERS = {
    "google": {
        "auth_url": "https://accounts.google.com/o/oauth2/v2/auth",
        "token_url": "https://oauth2.googleapis.com/token",
        "user_info_url": "https://www.googleapis.com/oauth2/v2/userinfo",
        "scope": "openid email profile",
        "client_id": settings.GOOGLE_CLIENT_ID if hasattr(settings, 'GOOGLE_CLIENT_ID') else None,
        "client_secret": settings.GOOGLE_CLIENT_SECRET if hasattr(settings, 'GOOGLE_CLIENT_SECRET') else None,
    },
    "github": {
        "auth_url": "https://github.com/login/oauth/authorize",
        "token_url": "https://github.com/login/oauth/access_token",
        "user_info_url": "https://api.github.com/user",
        "scope": "user:email",
        "client_id": settings.GITHUB_CLIENT_ID if hasattr(settings, 'GITHUB_CLIENT_ID') else None,
        "client_secret": settings.GITHUB_CLIENT_SECRET if hasattr(settings, 'GITHUB_CLIENT_SECRET') else None,
    },
    "linkedin": {
        "auth_url": "https://www.linkedin.com/oauth/v2/authorization",
        "token_url": "https://www.linkedin.com/oauth/v2/accessToken",
        "user_info_url": "https://api.linkedin.com/v2/people/~:(id,firstName,lastName,emailAddress)",
        "scope": "r_liteprofile r_emailaddress",
        "client_id": settings.LINKEDIN_CLIENT_ID if hasattr(settings, 'LINKEDIN_CLIENT_ID') else None,
        "client_secret": settings.LINKEDIN_CLIENT_SECRET if hasattr(settings, 'LINKEDIN_CLIENT_SECRET') else None,
    },
    "twitter": {
        "auth_url": "https://twitter.com/i/oauth2/authorize",
        "token_url": "https://api.twitter.com/2/oauth2/token",
        "user_info_url": "https://api.twitter.com/2/users/me",
        "scope": "tweet.read users.read",
        "client_id": settings.TWITTER_CLIENT_ID if hasattr(settings, 'TWITTER_CLIENT_ID') else None,
        "client_secret": settings.TWITTER_CLIENT_SECRET if hasattr(settings, 'TWITTER_CLIENT_SECRET') else None,
    }
}


@router.get("/oauth/{provider}")
async def oauth_login(provider: str, request: Request):
    """Initiate OAuth login with provider"""
    if provider not in OAUTH_PROVIDERS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported OAuth provider: {provider}"
        )
    
    config = OAUTH_PROVIDERS[provider]
    if not config["client_id"]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"{provider.title()} OAuth is not configured"
        )
    
    # Generate state for CSRF protection
    state = secrets.token_urlsafe(32)
    
    # Store state in session/cache (simplified for demo)
    # In production, use proper session management
    
    # Build authorization URL
    params = {
        "client_id": config["client_id"],
        "redirect_uri": f"{request.base_url}api/v1/auth/oauth/{provider}/callback",
        "scope": config["scope"],
        "response_type": "code",
        "state": state,
    }
    
    # Provider-specific parameters
    if provider == "google":
        params["access_type"] = "offline"
        params["prompt"] = "consent"
    elif provider == "linkedin":
        params["response_type"] = "code"
    
    auth_url = f"{config['auth_url']}?{urlencode(params)}"
    return RedirectResponse(url=auth_url)


@router.get("/oauth/{provider}/callback")
async def oauth_callback(
    provider: str,
    code: str,
    state: str = None,
    request: Request = None,
    db: AsyncSession = Depends(get_db)
):
    """Handle OAuth callback and create/login user"""
    if provider not in OAUTH_PROVIDERS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported OAuth provider: {provider}"
        )
    
    config = OAUTH_PROVIDERS[provider]
    
    try:
        # Exchange code for access token
        token_data = {
            "client_id": config["client_id"],
            "client_secret": config["client_secret"],
            "code": code,
            "grant_type": "authorization_code",
            "redirect_uri": f"{request.base_url}api/v1/auth/oauth/{provider}/callback",
        }
        
        async with httpx.AsyncClient() as client:
            # Get access token
            token_response = await client.post(
                config["token_url"],
                data=token_data,
                headers={"Accept": "application/json"}
            )
            token_response.raise_for_status()
            token_info = token_response.json()
            
            access_token = token_info.get("access_token")
            if not access_token:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Failed to get access token"
                )
            
            # Get user info
            headers = {"Authorization": f"Bearer {access_token}"}
            user_response = await client.get(config["user_info_url"], headers=headers)
            user_response.raise_for_status()
            user_info = user_response.json()
            
            # Extract user data based on provider
            email, username, full_name = extract_user_data(provider, user_info)
            
            if not email:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email not provided by OAuth provider"
                )
            
            # Check if user exists
            existing_user = await user_crud.get_by_email(db, email=email)
            
            if existing_user:
                # Login existing user
                user = existing_user
            else:
                # Create new user
                user_create = UserCreate(
                    email=email,
                    username=username,
                    full_name=full_name,
                    password="",  # OAuth users don't have passwords
                    oauth_provider=provider,
                    oauth_id=str(user_info.get("id", ""))
                )
                user = await user_crud.create(db, obj_in=user_create)
            
            # Generate tokens
            access_token_jwt = create_access_token(subject=str(user.id))
            refresh_token_jwt = create_refresh_token(subject=str(user.id))
            
            # Redirect to frontend with tokens
            frontend_url = settings.FRONTEND_URL if hasattr(settings, 'FRONTEND_URL') else "http://localhost:3000"
            redirect_url = f"{frontend_url}?access_token={access_token_jwt}&refresh_token={refresh_token_jwt}"
            
            return RedirectResponse(url=redirect_url)
            
    except httpx.HTTPStatusError as e:
        logger.error(f"OAuth {provider} HTTP error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"OAuth authentication failed: {str(e)}"
        )
    except Exception as e:
        logger.error(f"OAuth {provider} error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="OAuth authentication failed"
        )


def extract_user_data(provider: str, user_info: Dict[str, Any]) -> tuple[str, str, str]:
    """Extract email, username, and full name from provider user info"""
    email = ""
    username = ""
    full_name = ""
    
    if provider == "google":
        email = user_info.get("email", "")
        username = email.split("@")[0] if email else ""
        full_name = user_info.get("name", "")
        
    elif provider == "github":
        email = user_info.get("email", "")
        username = user_info.get("login", "")
        full_name = user_info.get("name", "")
        
    elif provider == "linkedin":
        email = user_info.get("emailAddress", "")
        first_name = user_info.get("firstName", {}).get("localized", {}).get("en_US", "")
        last_name = user_info.get("lastName", {}).get("localized", {}).get("en_US", "")
        full_name = f"{first_name} {last_name}".strip()
        username = email.split("@")[0] if email else ""
        
    elif provider == "twitter":
        email = user_info.get("email", "")  # May not be available
        username = user_info.get("username", "")
        full_name = user_info.get("name", "")
        
        # Twitter often doesn't provide email, so we'll use username
        if not email and username:
            email = f"{username}@twitter.local"  # Placeholder email
    
    return email, username, full_name


@router.get("/oauth/providers")
async def get_oauth_providers():
    """Get list of available OAuth providers"""
    available_providers = []
    
    for provider, config in OAUTH_PROVIDERS.items():
        if config["client_id"]:
            available_providers.append({
                "name": provider,
                "display_name": provider.title(),
                "available": True
            })
        else:
            available_providers.append({
                "name": provider,
                "display_name": provider.title(),
                "available": False,
                "reason": "Not configured"
            })
    
    return {"providers": available_providers}
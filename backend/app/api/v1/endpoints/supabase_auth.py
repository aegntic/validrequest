"""
Supabase Authentication Endpoints for reCONTACT
"""
from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel, EmailStr
from typing import Optional
import os
from app.core.supabase import get_supabase_client, verify_user_token

router = APIRouter()

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class SignupRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict

@router.post("/signup", response_model=TokenResponse)
async def signup(data: SignupRequest):
    """Register a new user"""
    client = get_supabase_client()
    
    try:
        # Sign up with Supabase
        response = client.auth.sign_up({
            "email": data.email,
            "password": data.password,
            "options": {
                "data": {
                    "full_name": data.full_name
                }
            }
        })
        
        if response.user:
            return TokenResponse(
                access_token=response.session.access_token,
                user={
                    "id": response.user.id,
                    "email": response.user.email,
                    "full_name": data.full_name
                }
            )
        else:
            raise HTTPException(status_code=400, detail="Signup failed")
            
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest):
    """Login with email and password"""
    client = get_supabase_client()
    
    try:
        # Sign in with Supabase
        response = client.auth.sign_in_with_password({
            "email": data.email,
            "password": data.password
        })
        
        if response.user and response.session:
            return TokenResponse(
                access_token=response.session.access_token,
                user={
                    "id": response.user.id,
                    "email": response.user.email
                }
            )
        else:
            raise HTTPException(status_code=401, detail="Invalid credentials")
            
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid credentials")

@router.post("/logout")
async def logout(request: Request):
    """Logout user"""
    # Get token from header
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    token = auth_header.split(" ")[1]
    
    client = get_supabase_client()
    try:
        # Sign out from Supabase
        client.auth.sign_out()
        return {"message": "Successfully logged out"}
    except Exception as e:
        return {"message": "Logout processed"}

@router.get("/me")
async def get_current_user(request: Request):
    """Get current user info"""
    # Get token from header
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    token = auth_header.split(" ")[1]
    
    # Verify token
    user_info = await verify_user_token(token)
    if not user_info.get("authenticated"):
        raise HTTPException(status_code=401, detail="Invalid token")
    
    return {
        "id": user_info.get("id"),
        "email": user_info.get("email"),
        "role": user_info.get("role")
    }

@router.post("/oauth/{provider}")
async def oauth_login(provider: str):
    """Get OAuth URL for provider"""
    client = get_supabase_client()
    
    if provider not in ["github", "google", "linkedin"]:
        raise HTTPException(status_code=400, detail="Invalid provider")
    
    try:
        # Get OAuth URL
        response = client.auth.sign_in_with_oauth({
            "provider": provider,
            "options": {
                "redirect_to": f"{os.getenv('FRONTEND_URL', 'http://localhost:3000')}/auth/callback"
            }
        })
        
        return {
            "url": response.url,
            "provider": provider
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
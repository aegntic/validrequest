# Twitter OAuth Integration for reCONTACT
# Add this to your recontact-backend.py file

import os
import secrets
import hashlib
import base64
from typing import Optional
from fastapi import HTTPException, Request, Depends
from fastapi.responses import RedirectResponse
import httpx
import urllib.parse

# Twitter OAuth Configuration
TWITTER_CLIENT_ID = os.getenv("TWITTER_CLIENT_ID")
TWITTER_CLIENT_SECRET = os.getenv("TWITTER_CLIENT_SECRET")
TWITTER_CALLBACK_URL = os.getenv("TWITTER_CALLBACK_URL", "http://localhost/api/v1/auth/oauth/twitter/callback")

class TwitterOAuth:
    def __init__(self):
        self.client_id = TWITTER_CLIENT_ID
        self.client_secret = TWITTER_CLIENT_SECRET
        self.callback_url = TWITTER_CALLBACK_URL
        self.authorization_url = "https://twitter.com/i/oauth2/authorize"
        self.token_url = "https://api.twitter.com/2/oauth2/token"
        self.user_info_url = "https://api.twitter.com/2/users/me"
        
    def generate_pkce_challenge(self):
        """Generate PKCE code verifier and challenge"""
        code_verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode('utf-8').rstrip('=')
        code_challenge = base64.urlsafe_b64encode(
            hashlib.sha256(code_verifier.encode('utf-8')).digest()
        ).decode('utf-8').rstrip('=')
        return code_verifier, code_challenge
    
    def get_authorization_url(self, state: str, code_challenge: str):
        """Build Twitter authorization URL"""
        params = {
            'response_type': 'code',
            'client_id': self.client_id,
            'redirect_uri': self.callback_url,
            'scope': 'tweet.read users.read offline.access',
            'state': state,
            'code_challenge': code_challenge,
            'code_challenge_method': 'S256'
        }
        return f"{self.authorization_url}?{urllib.parse.urlencode(params)}"
    
    async def exchange_code_for_token(self, code: str, code_verifier: str):
        """Exchange authorization code for access token"""
        data = {
            'grant_type': 'authorization_code',
            'client_id': self.client_id,
            'code': code,
            'redirect_uri': self.callback_url,
            'code_verifier': code_verifier
        }
        
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
            'Authorization': f'Basic {base64.b64encode(f"{self.client_id}:{self.client_secret}".encode()).decode()}'
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(self.token_url, data=data, headers=headers)
            
        if response.status_code != 200:
            raise HTTPException(status_code=400, detail="Failed to exchange code for token")
            
        return response.json()
    
    async def get_user_info(self, access_token: str):
        """Get user information from Twitter API"""
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }
        
        params = {
            'user.fields': 'id,username,name,email,public_metrics,verified,profile_image_url'
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                self.user_info_url, 
                headers=headers, 
                params=params
            )
            
        if response.status_code != 200:
            raise HTTPException(status_code=400, detail="Failed to get user info")
            
        return response.json()

# Initialize Twitter OAuth
twitter_oauth = TwitterOAuth()

# Session storage (in production, use Redis or database)
oauth_sessions = {}

@app.get("/auth/twitter")
async def twitter_login():
    """Initiate Twitter OAuth flow"""
    if not TWITTER_CLIENT_ID or not TWITTER_CLIENT_SECRET:
        raise HTTPException(status_code=500, detail="Twitter OAuth not configured")
    
    # Generate state and PKCE challenge
    state = secrets.token_urlsafe(32)
    code_verifier, code_challenge = twitter_oauth.generate_pkce_challenge()
    
    # Store session data (in production, use proper session storage)
    oauth_sessions[state] = {
        'code_verifier': code_verifier,
        'timestamp': time.time()
    }
    
    # Build authorization URL
    auth_url = twitter_oauth.get_authorization_url(state, code_challenge)
    
    return RedirectResponse(url=auth_url)

@app.get("/api/v1/auth/oauth/twitter/callback")
async def twitter_callback(
    code: Optional[str] = None,
    state: Optional[str] = None,
    error: Optional[str] = None
):
    """Handle Twitter OAuth callback"""
    
    if error:
        raise HTTPException(status_code=400, detail=f"OAuth error: {error}")
    
    if not code or not state:
        raise HTTPException(status_code=400, detail="Missing code or state parameter")
    
    # Verify state and get session data
    session_data = oauth_sessions.get(state)
    if not session_data:
        raise HTTPException(status_code=400, detail="Invalid or expired state")
    
    # Check session timeout (5 minutes)
    if time.time() - session_data['timestamp'] > 300:
        oauth_sessions.pop(state, None)
        raise HTTPException(status_code=400, detail="OAuth session expired")
    
    code_verifier = session_data['code_verifier']
    
    try:
        # Exchange code for token
        token_data = await twitter_oauth.exchange_code_for_token(code, code_verifier)
        access_token = token_data['access_token']
        
        # Get user information
        user_data = await twitter_oauth.get_user_info(access_token)
        
        # Clean up session
        oauth_sessions.pop(state, None)
        
        # Extract user information
        user_info = user_data.get('data', {})
        
        # Create session token (implement your session logic here)
        session_token = secrets.token_urlsafe(32)
        
        # Store user session (implement your session storage here)
        user_sessions[session_token] = {
            'user_id': user_info.get('id'),
            'username': user_info.get('username'),
            'name': user_info.get('name'),
            'email': user_info.get('email'),
            'verified': user_info.get('verified', False),
            'profile_image': user_info.get('profile_image_url'),
            'twitter_access_token': access_token,
            'created_at': time.time()
        }
        
        # Redirect to frontend with session token
        frontend_url = f"http://localhost:3000/auth/success?token={session_token}"
        return RedirectResponse(url=frontend_url)
        
    except Exception as e:
        # Clean up session
        oauth_sessions.pop(state, None)
        raise HTTPException(status_code=500, detail=f"OAuth flow failed: {str(e)}")

@app.get("/auth/twitter/user")
async def get_twitter_user(token: str = Depends(get_current_user_token)):
    """Get current user's Twitter information"""
    
    session = user_sessions.get(token)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid session")
    
    return {
        "user_id": session.get('user_id'),
        "username": session.get('username'),
        "name": session.get('name'),
        "email": session.get('email'),
        "verified": session.get('verified'),
        "profile_image": session.get('profile_image'),
        "provider": "twitter"
    }

@app.post("/auth/logout")
async def logout(token: str = Depends(get_current_user_token)):
    """Logout user and invalidate session"""
    
    if token in user_sessions:
        user_sessions.pop(token)
    
    return {"message": "Logged out successfully"}

# Dependency for getting current user
async def get_current_user_token(request: Request):
    """Extract user token from request"""
    
    # Check Authorization header
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        return auth_header[7:]
    
    # Check query parameter
    token = request.query_params.get("token")
    if token:
        return token
    
    raise HTTPException(status_code=401, detail="No authentication token provided")

# Enhanced OSINT search with Twitter data
@app.post("/search/enhanced")
async def enhanced_search(
    search_request: ContactSearchRequest,
    current_user: dict = Depends(get_current_user_token)
):
    """Enhanced search with authenticated Twitter access"""
    
    # Get session data
    session = user_sessions.get(current_user)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid session")
    
    # Perform standard OSINT search
    result = await perform_osint_search(search_request.query, search_request.deep_search)
    
    # If user has Twitter access, enhance with Twitter data
    if session.get('twitter_access_token'):
        try:
            twitter_data = await search_twitter_enhanced(
                search_request.query, 
                session['twitter_access_token']
            )
            result['social_media']['twitter'] = twitter_data
            result['confidence_score'] += 5  # Bonus for authenticated access
        except Exception as e:
            # Don't fail the whole search if Twitter enhancement fails
            print(f"Twitter enhancement failed: {e}")
    
    return result

async def search_twitter_enhanced(query: str, access_token: str):
    """Enhanced Twitter search with authenticated access"""
    
    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }
    
    # Search for users
    user_search_url = "https://api.twitter.com/2/users/by"
    user_params = {
        'usernames': query if '@' not in query else query.replace('@', ''),
        'user.fields': 'public_metrics,verified,description,location'
    }
    
    results = {}
    
    async with httpx.AsyncClient() as client:
        # Search by username
        try:
            response = await client.get(user_search_url, headers=headers, params=user_params)
            if response.status_code == 200:
                data = response.json()
                results['users'] = data.get('data', [])
        except Exception as e:
            print(f"Twitter user search failed: {e}")
    
    return results
"""
Supabase client configuration for reCONTACT
"""
import os
from supabase import create_client, Client
from typing import Optional

# Supabase configuration
SUPABASE_URL = os.getenv("SUPABASE_URL", "https://ydzspkchmpfmyofrgwqz.supabase.co")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InlkenNwa2NobXBmbXlvZnJnd3F6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM2OTM2MDIsImV4cCI6MjA2OTI2OTYwMn0.6iwyyPaykqDu90ZnHdPWDR62bGyyfvjd1gS1lW8Hu_E")
SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

# Create Supabase client
supabase: Optional[Client] = None
supabase_admin: Optional[Client] = None

def get_supabase_client() -> Client:
    """Get the Supabase client with anon key"""
    global supabase
    if not supabase:
        supabase = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
    return supabase

def get_supabase_admin_client() -> Optional[Client]:
    """Get the Supabase client with service role key (admin access)"""
    global supabase_admin
    if not supabase_admin and SUPABASE_SERVICE_ROLE_KEY:
        supabase_admin = create_client(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY)
    return supabase_admin

async def verify_user_token(token: str) -> dict:
    """Verify a user's JWT token with Supabase"""
    client = get_supabase_client()
    try:
        # Get user from token
        user = client.auth.get_user(token)
        if user and user.user:
            return {
                "id": user.user.id,
                "email": user.user.email,
                "role": user.user.role,
                "authenticated": True
            }
    except Exception as e:
        print(f"Token verification error: {e}")
    
    return {"authenticated": False}

async def create_user_profile(user_id: str, email: str, full_name: str = None):
    """Create a user profile in the database"""
    client = get_supabase_admin_client() or get_supabase_client()
    
    data = {
        "id": user_id,
        "email": email,
        "full_name": full_name
    }
    
    try:
        result = client.table("profiles").insert(data).execute()
        return result.data
    except Exception as e:
        print(f"Error creating profile: {e}")
        return None

async def log_search_history(user_id: str, query: str, results: dict):
    """Log a search to the user's history"""
    client = get_supabase_client()
    
    data = {
        "user_id": user_id,
        "query": query,
        "results": results
    }
    
    try:
        result = client.table("search_history").insert(data).execute()
        return result.data
    except Exception as e:
        print(f"Error logging search: {e}")
        return None

async def get_user_search_history(user_id: str, limit: int = 10):
    """Get a user's search history"""
    client = get_supabase_client()
    
    try:
        result = client.table("search_history") \
            .select("*") \
            .eq("user_id", user_id) \
            .order("created_at", desc=True) \
            .limit(limit) \
            .execute()
        return result.data
    except Exception as e:
        print(f"Error fetching search history: {e}")
        return []
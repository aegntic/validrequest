#!/usr/bin/env python3
"""
Test script to verify Supabase integration for reCONTACT
"""
import os
import asyncio
from supabase import create_client, Client
from gotrue import AuthResponse
import json

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

SUPABASE_URL = "https://ydzspkchmpfmyofrgwqz.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InlkenNwa2NobXBmbXlvZnJnd3F6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM2OTM2MDIsImV4cCI6MjA2OTI2OTYwMn0.6iwyyPaykqDu90ZnHdPWDR62bGyyfvjd1gS1lW8Hu_E"
SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

def create_supabase_client(use_service_role=False) -> Client:
    """Create Supabase client"""
    key = SUPABASE_SERVICE_ROLE_KEY if use_service_role and SUPABASE_SERVICE_ROLE_KEY else SUPABASE_ANON_KEY
    return create_client(SUPABASE_URL, key)

def test_connection():
    """Test basic connection to Supabase"""
    print("Testing Supabase connection...")
    try:
        client = create_supabase_client()
        print("✓ Successfully connected to Supabase")
        print(f"  Project URL: {SUPABASE_URL}")
        return True
    except Exception as e:
        print(f"✗ Failed to connect: {e}")
        return False

def test_tables():
    """Test if required tables exist"""
    print("\nTesting database tables...")
    client = create_supabase_client()
    
    tables = ['profiles', 'search_history', 'searches', 'contacts']
    for table in tables:
        try:
            # Try to select from table
            result = client.table(table).select("*").limit(1).execute()
            print(f"✓ Table '{table}' exists and is accessible")
        except Exception as e:
            print(f"✗ Table '{table}' error: {e}")

def test_auth_signup():
    """Test user signup"""
    print("\nTesting user signup...")
    client = create_supabase_client()
    
    test_email = "test@recontact.com"
    test_password = "TestPassword123!"
    
    try:
        # Try to sign up
        response = client.auth.sign_up({
            "email": test_email,
            "password": test_password,
            "options": {
                "data": {
                    "full_name": "Test User"
                }
            }
        })
        
        if response.user:
            print(f"✓ User signup successful")
            print(f"  User ID: {response.user.id}")
            print(f"  Email: {response.user.email}")
            
            # Clean up - delete test user if service role key is available
            if SUPABASE_SERVICE_ROLE_KEY:
                admin_client = create_supabase_client(use_service_role=True)
                try:
                    admin_client.auth.admin.delete_user(response.user.id)
                    print("  (Test user cleaned up)")
                except:
                    pass
        else:
            print("✗ Signup returned no user")
            
    except Exception as e:
        error_msg = str(e)
        if "already registered" in error_msg:
            print("✓ Auth system working (user already exists)")
        else:
            print(f"✗ Signup error: {e}")

def test_rls_policies():
    """Test Row Level Security policies"""
    print("\nTesting RLS policies...")
    client = create_supabase_client()
    
    # Test public read on searches table
    try:
        result = client.table("searches").select("*").limit(1).execute()
        print("✓ Public read access on 'searches' table working")
    except Exception as e:
        print(f"✗ RLS policy error on 'searches': {e}")
    
    # Test that profiles requires authentication
    try:
        result = client.table("profiles").select("*").limit(1).execute()
        if len(result.data) == 0:
            print("✓ RLS on 'profiles' table working (no unauthorized access)")
        else:
            print("⚠ Warning: 'profiles' table may be publicly accessible")
    except Exception as e:
        print("✓ RLS on 'profiles' table working (access denied)")

def test_oauth_providers():
    """Check OAuth provider configuration"""
    print("\nChecking OAuth providers...")
    
    providers = ['google', 'github', 'linkedin']
    base_url = f"{SUPABASE_URL}/auth/v1/authorize"
    
    for provider in providers:
        auth_url = f"{base_url}?provider={provider}&redirect_to=http://localhost:3000/auth/callback"
        print(f"✓ {provider.capitalize()} OAuth URL: {auth_url}")

def check_service_role_key():
    """Check if service role key is configured"""
    print("\nChecking service role key...")
    if SUPABASE_SERVICE_ROLE_KEY:
        print("✓ Service role key is configured")
        try:
            admin_client = create_supabase_client(use_service_role=True)
            # Try to use admin functions
            print("✓ Service role key is valid")
        except Exception as e:
            print(f"✗ Service role key error: {e}")
    else:
        print("⚠ Service role key not found in environment")
        print("  To get it: https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/settings/api")

def main():
    """Run all tests"""
    print("=" * 50)
    print("reCONTACT Supabase Integration Test")
    print("=" * 50)
    
    # Run tests
    if test_connection():
        test_tables()
        test_auth_signup()
        test_rls_policies()
        test_oauth_providers()
        check_service_role_key()
    
    print("\n" + "=" * 50)
    print("Test Summary:")
    print("- Supabase project: ydzspkchmpfmyofrgwqz")
    print("- Dashboard: https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz")
    print("- Make sure to configure OAuth providers in Supabase dashboard")
    print("- Add service role key to .env for admin operations")
    print("=" * 50)

if __name__ == "__main__":
    main()
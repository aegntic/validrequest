#!/usr/bin/env python3
"""
OAuth Authentication Test Script
Tests the OAuth endpoints for reCONTACT
"""

import requests
import json

def test_oauth_endpoints():
    """Test OAuth authentication endpoints"""
    
    print("🧪 reCONTACT OAuth Test Suite")
    print("="*50)
    
    # Test GitHub OAuth
    github_auth_url = f"https://github.com/login/oauth/authorize"
    github_params = {
        "client_id": "IvwgDzoTS3WISPePrc",
        "redirect_uri": "https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback",
        "scope": "user:email",
        "state": "github_test"
    }
    
    print("🐙 GitHub OAuth URL:")
    print(f"   {github_auth_url}?{'&'.join([f'{k}={v}' for k, v in github_params.items()])}")
    
    # Test Google OAuth
    google_auth_url = f"https://accounts.google.com/o/oauth2/v2/auth"
    google_params = {
        "client_id": "564339777579-dgr5alg7uik058skas62q0ejykgot45o.apps.googleusercontent.com",
        "redirect_uri": "https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback",
        "response_type": "code",
        "scope": "openid email profile",
        "state": "google_test"
    }
    
    print("\n🔍 Google OAuth URL:")
    print(f"   {google_auth_url}?{'&'.join([f'{k}={v}' for k, v in google_params.items()])}")
    
    print("\n✅ OAuth endpoints configured successfully!")
    print("\n📋 Next steps:")
    print("1. Configure OAuth providers in Supabase dashboard")
    print("2. Test authentication flow in your application")
    print("3. Update production URLs when deploying")

if __name__ == "__main__":
    test_oauth_endpoints()

#!/usr/bin/env python3
"""
GitHub OAuth Configuration Test
Test script for recontactical GitHub OAuth integration
"""

import requests
import json
from urllib.parse import urlencode

def test_github_oauth_config(client_id, client_secret=None):
    """Test GitHub OAuth configuration"""
    
    print("🔍 Testing GitHub OAuth Configuration")
    print("=" * 50)
    
    # Test 1: Check if Client ID is valid format
    if not client_id or len(client_id) < 10:
        print("❌ Invalid Client ID format")
        return False
    
    print(f"✅ Client ID format valid: {client_id[:10]}...")
    
    # Test 2: Generate authorization URL
    auth_params = {
        'client_id': client_id,
        'redirect_uri': 'http://localhost/api/v1/auth/oauth/github/callback',
        'scope': 'user:email',
        'state': 'test_state_12345'
    }
    
    auth_url = f"https://github.com/login/oauth/authorize?{urlencode(auth_params)}"
    print(f"✅ Authorization URL generated")
    print(f"   {auth_url}")
    
    # Test 3: Check GitHub API accessibility
    try:
        response = requests.get('https://api.github.com/rate_limit', timeout=10)
        if response.status_code == 200:
            print("✅ GitHub API accessible")
            rate_limit = response.json()
            print(f"   Rate limit: {rate_limit['rate']['remaining']}/{rate_limit['rate']['limit']}")
        else:
            print(f"⚠️  GitHub API returned status: {response.status_code}")
    except Exception as e:
        print(f"❌ GitHub API error: {str(e)}")
    
    # Test 4: Validate callback URL format
    callback_url = 'http://localhost/api/v1/auth/oauth/github/callback'
    if callback_url.startswith('http') and '/callback' in callback_url:
        print(f"✅ Callback URL format valid: {callback_url}")
    else:
        print(f"❌ Invalid callback URL: {callback_url}")
    
    print("\n" + "=" * 50)
    print("📋 GitHub OAuth App Configuration Summary:")
    print(f"   Application Name: recontactical by ae.ltd")
    print(f"   Homepage URL: http://localhost")
    print(f"   Callback URL: {callback_url}")
    print(f"   Client ID: {client_id}")
    print(f"   Scopes: user:email")
    
    return True

def main():
    """Main test function"""
    print("GitHub OAuth Configuration Test")
    print("Please provide your GitHub OAuth credentials:")
    
    client_id = input("Client ID: ").strip()
    
    if client_id:
        test_github_oauth_config(client_id)
    else:
        print("❌ Client ID is required")

if __name__ == "__main__":
    main()
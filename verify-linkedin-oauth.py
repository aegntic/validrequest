#!/usr/bin/env python3
"""
LinkedIn OAuth Setup Verification Script
Verifies LinkedIn OAuth app configuration and tests the authorization flow.
"""

import os
import sys
import json
import requests
import urllib.parse
from typing import Dict, Any

def load_config() -> Dict[str, Any]:
    """Load LinkedIn OAuth configuration"""
    try:
        with open('linkedin-oauth-config.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print("❌ linkedin-oauth-config.json not found")
        sys.exit(1)

def check_environment_variables(config: Dict[str, Any]) -> bool:
    """Check if required environment variables are set"""
    print("🔍 Checking environment variables...")
    
    required_vars = config['environment_variables'].keys()
    missing_vars = []
    
    for var in required_vars:
        value = os.getenv(var)
        if not value or value == "[TO_BE_FILLED]":
            missing_vars.append(var)
        else:
            print(f"✅ {var}: {'*' * 8}...{value[-4:]}")
    
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        print("\n📝 Add these to your .env file:")
        for var in missing_vars:
            print(f"{var}=[YOUR_VALUE_HERE]")
        return False
    
    return True

def generate_authorization_url(config: Dict[str, Any]) -> str:
    """Generate LinkedIn authorization URL"""
    client_id = os.getenv('LINKEDIN_CLIENT_ID')
    callback_url = os.getenv('LINKEDIN_CALLBACK_URL')
    
    params = {
        'response_type': 'code',
        'client_id': client_id,
        'redirect_uri': callback_url,
        'scope': 'openid profile email',
        'state': 'test_state_123'  # Use a proper state in production
    }
    
    base_url = config['endpoints']['authorization_url']
    return f"{base_url}?{urllib.parse.urlencode(params)}"

def test_client_credentials(config: Dict[str, Any]) -> bool:
    """Test if client credentials are valid by making a test request"""
    print("\n🧪 Testing client credentials...")
    
    client_id = os.getenv('LINKEDIN_CLIENT_ID')
    client_secret = os.getenv('LINKEDIN_CLIENT_SECRET')
    
    # Test with LinkedIn's token endpoint (this will fail but should give us info about the client)
    token_url = config['endpoints']['token_url']
    
    data = {
        'grant_type': 'client_credentials',
        'client_id': client_id,
        'client_secret': client_secret
    }
    
    try:
        response = requests.post(token_url, data=data, timeout=10)
        
        if response.status_code == 400:
            error_data = response.json()
            if error_data.get('error') == 'unsupported_grant_type':
                print("✅ Client credentials appear valid (unsupported_grant_type is expected)")
                return True
            else:
                print(f"⚠️  Unexpected error: {error_data}")
                return False
        else:
            print(f"⚠️  Unexpected response: {response.status_code}")
            return False
            
    except requests.RequestException as e:
        print(f"❌ Network error: {e}")
        return False

def validate_redirect_urls(config: Dict[str, Any]) -> None:
    """Validate redirect URLs format"""
    print("\n🔗 Validating redirect URLs...")
    
    redirect_urls = config['oauth_settings']['redirect_urls']
    
    for url in redirect_urls:
        try:
            parsed = urllib.parse.urlparse(url)
            if parsed.scheme and parsed.netloc:
                print(f"✅ {url}")
            else:
                print(f"⚠️  Invalid URL format: {url}")
        except Exception as e:
            print(f"❌ Error parsing URL {url}: {e}")

def main():
    """Main verification function"""
    print("🔐 LinkedIn OAuth Setup Verification")
    print("=" * 40)
    
    # Load configuration
    config = load_config()
    print("✅ Configuration loaded")
    
    # Check environment variables
    if not check_environment_variables(config):
        return
    
    # Validate redirect URLs
    validate_redirect_urls(config)
    
    # Test client credentials
    test_client_credentials(config)
    
    # Generate authorization URL for testing
    print("\n🌐 Test Authorization URL:")
    auth_url = generate_authorization_url(config)
    print(f"📋 {auth_url}")
    
    print("\n📝 Next Steps:")
    print("1. Open the authorization URL in a browser")
    print("2. Log in with LinkedIn and authorize the app")
    print("3. Check that the callback URL receives the authorization code")
    print("4. Implement token exchange in your application")
    
    print("\n✅ Verification complete!")

if __name__ == "__main__":
    main()
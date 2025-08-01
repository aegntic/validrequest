#!/usr/bin/env python3
"""
Verify OAuth setup for reCONTACT
"""
import webbrowser
from urllib.parse import urlencode

SUPABASE_URL = "https://ydzspkchmpfmyofrgwqz.supabase.co"
REDIRECT_URL = "http://localhost:3000/auth/callback"

def generate_oauth_urls():
    """Generate OAuth URLs for testing"""
    providers = ['google', 'github', 'linkedin']
    
    print("OAuth Test URLs")
    print("=" * 50)
    print("\nClick these URLs to test OAuth login:")
    print("(Make sure your frontend is running on http://localhost:3000)\n")
    
    for provider in providers:
        params = {
            'provider': provider,
            'redirect_to': REDIRECT_URL
        }
        url = f"{SUPABASE_URL}/auth/v1/authorize?{urlencode(params)}"
        
        print(f"{provider.capitalize()}:")
        print(f"  {url}")
        print()
    
    print("\nTo test:")
    print("1. Start your frontend: cd frontend && npm start")
    print("2. Click one of the URLs above")
    print("3. Complete the OAuth flow")
    print("4. Verify you're redirected back to your app")
    print("\nIf you get an error, check the provider configuration in Supabase dashboard")

if __name__ == "__main__":
    generate_oauth_urls()
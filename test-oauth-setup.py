#!/usr/bin/env python3
"""
OAuth Setup Testing Script for Recontactical Platform
This script tests OAuth configuration and validates provider setup
"""

import os
import sys
import asyncio
import aiohttp
import json
from typing import Dict, List, Tuple
from urllib.parse import urlparse
import time

# ANSI color codes for terminal output
class Colors:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    PURPLE = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'

def print_header(text: str):
    """Print a styled header"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'=' * 60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.WHITE}{text:^60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'=' * 60}{Colors.END}\n")

def print_success(text: str):
    """Print success message"""
    print(f"{Colors.GREEN}✅ {text}{Colors.END}")

def print_warning(text: str):
    """Print warning message"""
    print(f"{Colors.YELLOW}⚠️  {text}{Colors.END}")

def print_error(text: str):
    """Print error message"""
    print(f"{Colors.RED}❌ {text}{Colors.END}")

def print_info(text: str):
    """Print info message"""
    print(f"{Colors.CYAN}ℹ️  {text}{Colors.END}")

def load_env_file() -> Dict[str, str]:
    """Load environment variables from .env file"""
    env_vars = {}
    
    if not os.path.exists('.env'):
        print_error(".env file not found")
        return env_vars
    
    with open('.env', 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                env_vars[key.strip()] = value.strip()
    
    return env_vars

def validate_oauth_config(env_vars: Dict[str, str]) -> Dict[str, bool]:
    """Validate OAuth configuration for all providers"""
    providers = {
        'google': ('GOOGLE_CLIENT_ID', 'GOOGLE_CLIENT_SECRET'),
        'github': ('GITHUB_CLIENT_ID', 'GITHUB_CLIENT_SECRET'),
        'linkedin': ('LINKEDIN_CLIENT_ID', 'LINKEDIN_CLIENT_SECRET'),
        'twitter': ('TWITTER_CLIENT_ID', 'TWITTER_CLIENT_SECRET')
    }
    
    results = {}
    
    print_header("OAuth Configuration Validation")
    
    for provider, (client_id_key, client_secret_key) in providers.items():
        client_id = env_vars.get(client_id_key, '')
        client_secret = env_vars.get(client_secret_key, '')
        
        # Check if values exist and are not placeholder values
        valid_id = client_id and not client_id.startswith('your_')
        valid_secret = client_secret and not client_secret.startswith('your_')
        
        is_configured = valid_id and valid_secret
        results[provider] = is_configured
        
        if is_configured:
            print_success(f"{provider.title()}: Configured ✓")
            print_info(f"  Client ID: {client_id[:10]}...{client_id[-10:] if len(client_id) > 20 else client_id}")
            print_info(f"  Secret: {'*' * len(client_secret)}")
        else:
            print_warning(f"{provider.title()}: Not configured")
            if not valid_id:
                print_error(f"  Missing or invalid {client_id_key}")
            if not valid_secret:
                print_error(f"  Missing or invalid {client_secret_key}")
    
    return results

async def test_api_health(base_url: str) -> bool:
    """Test if the API is running and healthy"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{base_url}/health", timeout=5) as response:
                if response.status == 200:
                    data = await response.json()
                    print_success(f"API Health Check: {data.get('status', 'OK')}")
                    return True
                else:
                    print_error(f"API Health Check failed: HTTP {response.status}")
                    return False
    except Exception as e:
        print_error(f"API Health Check failed: {str(e)}")
        return False

async def test_oauth_providers_endpoint(base_url: str) -> Dict[str, bool]:
    """Test the OAuth providers endpoint"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{base_url}/v1/auth/oauth/providers", timeout=5) as response:
                if response.status == 200:
                    data = await response.json()
                    providers = data.get('providers', {})
                    
                    print_success("OAuth Providers API Response:")
                    for provider, available in providers.items():
                        if available:
                            print_success(f"  {provider.title()}: Available ✓")
                        else:
                            print_warning(f"  {provider.title()}: Not available")
                    
                    return providers
                else:
                    print_error(f"OAuth providers endpoint failed: HTTP {response.status}")
                    return {}
    except Exception as e:
        print_error(f"OAuth providers test failed: {str(e)}")
        return {}

async def test_oauth_redirect_urls(base_url: str, configured_providers: List[str]) -> Dict[str, bool]:
    """Test OAuth redirect URLs for configured providers"""
    results = {}
    
    for provider in configured_providers:
        try:
            oauth_url = f"{base_url}/v1/auth/oauth/{provider}"
            
            async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=False)) as session:
                async with session.get(oauth_url, allow_redirects=False, timeout=5) as response:
                    if response.status in [302, 307, 308]:  # Redirect responses
                        location = response.headers.get('Location', '')
                        if location:
                            print_success(f"{provider.title()}: OAuth redirect working ✓")
                            print_info(f"  Redirects to: {urlparse(location).netloc}")
                            results[provider] = True
                        else:
                            print_error(f"{provider.title()}: No redirect location")
                            results[provider] = False
                    else:
                        print_error(f"{provider.title()}: Unexpected status {response.status}")
                        results[provider] = False
        except Exception as e:
            print_error(f"{provider.title()}: OAuth test failed - {str(e)}")
            results[provider] = False
    
    return results

def generate_test_report(config_results: Dict[str, bool], api_results: Dict[str, bool], redirect_results: Dict[str, bool]):
    """Generate a comprehensive test report"""
    print_header("OAuth Setup Test Report")
    
    total_providers = len(config_results)
    configured_providers = sum(config_results.values())
    working_redirects = sum(redirect_results.values())
    
    print_info(f"Total Providers: {total_providers}")
    print_info(f"Configured Providers: {configured_providers}")
    print_info(f"Working OAuth Redirects: {working_redirects}")
    
    print(f"\n{Colors.BOLD}Provider Status Summary:{Colors.END}")
    print("-" * 40)
    
    for provider in config_results.keys():
        config_status = "✅" if config_results[provider] else "❌"
        api_status = "✅" if api_results.get(provider, False) else "❌"
        redirect_status = "✅" if redirect_results.get(provider, False) else "❌"
        
        print(f"{provider.title():10} | Config: {config_status} | API: {api_status} | OAuth: {redirect_status}")
    
    # Overall status
    if configured_providers == total_providers:
        print_success(f"\n🎉 All {total_providers} OAuth providers are fully configured!")
    elif configured_providers > 0:
        print_warning(f"\n⚠️  {configured_providers} out of {total_providers} providers configured")
    else:
        print_error(f"\n❌ No OAuth providers are configured")
    
    # Recommendations
    print(f"\n{Colors.BOLD}Recommendations:{Colors.END}")
    
    if configured_providers < total_providers:
        print("• Complete OAuth app setup for remaining providers")
        print("• Run update-oauth-credentials.sh to add missing credentials")
    
    if working_redirects < configured_providers:
        print("• Check API server is running (docker-compose up -d)")
        print("• Verify callback URLs in provider consoles match exactly")
        print("• Check for CORS or network connectivity issues")
    
    if configured_providers > 0 and working_redirects == configured_providers:
        print("• Test actual OAuth login flow in the browser")
        print("• Monitor application logs for OAuth authentication errors")
        print("• Consider setting up production OAuth configurations")

async def main():
    """Main test function"""
    print_header("🔐 Recontactical OAuth Setup Validator")
    
    # Load environment variables
    print_info("Loading environment configuration...")
    env_vars = load_env_file()
    
    if not env_vars:
        print_error("Failed to load .env file")
        sys.exit(1)
    
    # Validate OAuth configuration
    config_results = validate_oauth_config(env_vars)
    
    # Determine base URL
    base_url = env_vars.get('REACT_APP_API_URL', 'http://localhost/api')
    if base_url.endswith('/api'):
        base_url = base_url[:-4]  # Remove /api suffix for health check
    
    print_info(f"Testing API at: {base_url}")
    
    # Test API health
    print_header("API Health Check")
    api_healthy = await test_api_health(base_url)
    
    if not api_healthy:
        print_warning("API is not responding. Some tests will be skipped.")
        print_info("To start the API: docker-compose up -d")
        return
    
    # Test OAuth providers endpoint
    print_header("OAuth Providers API Test")
    api_results = await test_oauth_providers_endpoint(base_url)
    
    # Test OAuth redirects for configured providers
    configured_providers = [p for p, configured in config_results.items() if configured]
    
    if configured_providers:
        print_header("OAuth Redirect URL Testing")
        redirect_results = await test_oauth_redirect_urls(base_url, configured_providers)
    else:
        redirect_results = {}
    
    # Generate final report
    generate_test_report(config_results, api_results, redirect_results)
    
    print(f"\n{Colors.BOLD}🎯 Test completed at {time.strftime('%Y-%m-%d %H:%M:%S')}{Colors.END}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Test interrupted by user{Colors.END}")
        sys.exit(1)
    except Exception as e:
        print_error(f"Test failed with error: {str(e)}")
        sys.exit(1)
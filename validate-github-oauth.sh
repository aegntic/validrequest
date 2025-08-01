#!/bin/bash

# GitHub OAuth Validation Script for recontactical
# Validates GitHub OAuth app configuration and connectivity

echo "🔍 GitHub OAuth Configuration Validator"
echo "========================================"

# Check if running in third browser session
echo "⚠️  REMINDER: Ensure you're using a THIRD separate browser session!"
echo "   - Different from LinkedIn OAuth setup"
echo "   - Different from Twitter OAuth setup"
echo "   - Use different browser or unique profile"
echo ""

# Function to validate Client ID format
validate_client_id() {
    local client_id="$1"
    
    if [[ -z "$client_id" ]]; then
        echo "❌ Client ID is empty"
        return 1
    fi
    
    if [[ ${#client_id} -lt 10 ]]; then
        echo "❌ Client ID too short (should be 20+ characters)"
        return 1
    fi
    
    if [[ "$client_id" =~ ^Iv[0-9]\. ]]; then
        echo "✅ Client ID format appears valid"
        return 0
    else
        echo "⚠️  Client ID format unusual (GitHub format is usually Iv1.xxxxx)"
        return 0
    fi
}

# Function to test GitHub API connectivity
test_github_api() {
    echo "🌐 Testing GitHub API connectivity..."
    
    local response=$(curl -s -w "%{http_code}" -o /dev/null https://api.github.com/rate_limit)
    
    if [[ "$response" == "200" ]]; then
        echo "✅ GitHub API accessible"
        
        # Get rate limit info
        local rate_info=$(curl -s https://api.github.com/rate_limit | jq -r '.rate | "Remaining: \(.remaining)/\(.limit)"' 2>/dev/null)
        if [[ -n "$rate_info" ]]; then
            echo "   Rate limit: $rate_info"
        fi
    else
        echo "❌ GitHub API not accessible (HTTP $response)"
        return 1
    fi
}

# Function to generate OAuth URLs
generate_oauth_urls() {
    local client_id="$1"
    
    if [[ -z "$client_id" ]]; then
        echo "❌ Client ID required to generate OAuth URLs"
        return 1
    fi
    
    echo "🔗 OAuth URLs for recontactical:"
    echo ""
    
    # Authorization URL
    local auth_url="https://github.com/login/oauth/authorize"
    auth_url+="?client_id=${client_id}"
    auth_url+="&redirect_uri=http://localhost/api/v1/auth/oauth/github/callback"
    auth_url+="&scope=user:email"
    auth_url+="&state=recontactical_$(date +%s)"
    
    echo "Authorization URL:"
    echo "$auth_url"
    echo ""
    
    # Token exchange URL (for backend use)
    echo "Token Exchange URL (POST):"
    echo "https://github.com/login/oauth/access_token"
    echo ""
    
    echo "Callback URL:"
    echo "http://localhost/api/v1/auth/oauth/github/callback"
}

# Main validation process
main() {
    echo "Starting GitHub OAuth validation..."
    echo ""
    
    # Test GitHub API connectivity first
    test_github_api
    echo ""
    
    # Get Client ID from user
    read -p "Enter your GitHub Client ID: " client_id
    echo ""
    
    if [[ -n "$client_id" ]]; then
        validate_client_id "$client_id"
        echo ""
        generate_oauth_urls "$client_id"
        echo ""
        
        echo "✅ Configuration Summary:"
        echo "   App Name: recontactical by ae.ltd"
        echo "   Homepage: http://localhost"
        echo "   Callback: http://localhost/api/v1/auth/oauth/github/callback"
        echo "   Client ID: ${client_id:0:10}..."
        echo ""
        
        echo "🔒 Remember to:"
        echo "   - Generate and securely store Client Secret"
        echo "   - Test OAuth flow in your application"
        echo "   - Configure environment variables"
        echo "   - Implement proper error handling"
        
    else
        echo "❌ No Client ID provided. Please create GitHub OAuth app first."
        echo ""
        echo "📖 Follow instructions in: github-oauth-instructions.md"
    fi
}

# Check dependencies
if ! command -v curl &> /dev/null; then
    echo "❌ curl is required but not installed"
    exit 1
fi

if ! command -v jq &> /dev/null; then
    echo "⚠️  jq not installed - some features will be limited"
fi

# Run main function
main "$@"
#!/bin/bash

# Quick OAuth Status Check Script
echo "🔐 Recontactical OAuth Configuration Status"
echo "==========================================="
echo ""

# Check if .env file exists
if [[ ! -f ".env" ]]; then
    echo "❌ .env file not found"
    exit 1
fi

echo "📋 Current OAuth Configuration:"
echo "-------------------------------"

# Function to check OAuth provider status
check_provider() {
    local provider=$1
    local client_id_var="${provider}_CLIENT_ID"
    local client_secret_var="${provider}_CLIENT_SECRET"
    
    client_id=$(grep "^${client_id_var}=" .env 2>/dev/null | cut -d'=' -f2-)
    client_secret=$(grep "^${client_secret_var}=" .env 2>/dev/null | cut -d'=' -f2-)
    
    if [[ -n "$client_id" && "$client_id" != "your_${provider,,}_client_id" && -n "$client_secret" && "$client_secret" != "your_${provider,,}_client_secret" ]]; then
        echo "✅ $provider: Configured"
        return 0
    else
        echo "⚠️  $provider: Not configured (using placeholders)"
        return 1
    fi
}

# Check all providers
providers=("GOOGLE" "GITHUB" "LINKEDIN" "TWITTER")
configured_count=0

for provider in "${providers[@]}"; do
    if check_provider "$provider"; then
        ((configured_count++))
    fi
done

echo ""
echo "📊 Summary: $configured_count out of ${#providers[@]} providers configured"

# Check API URL
echo ""
echo "🌐 API Configuration:"
echo "--------------------"
frontend_url=$(grep "^FRONTEND_URL=" .env 2>/dev/null | cut -d'=' -f2-)
api_url=$(grep "^REACT_APP_API_URL=" .env 2>/dev/null | cut -d'=' -f2-)

echo "Frontend URL: ${frontend_url:-'Not set'}"
echo "API URL: ${api_url:-'Not set'}"

echo ""

if [[ $configured_count -eq 0 ]]; then
    echo "🚀 Next Steps:"
    echo "1. Follow the oauth-setup-guide.md to create OAuth applications"
    echo "2. Run ./update-oauth-credentials.sh to update credentials"
    echo "3. Test with ./test-oauth-setup.py"
elif [[ $configured_count -lt ${#providers[@]} ]]; then
    echo "🔧 Partial Setup Complete:"
    echo "1. Complete remaining provider setups using oauth-setup-guide.md"
    echo "2. Update credentials with ./update-oauth-credentials.sh"
    echo "3. Test all providers with ./test-oauth-setup.py"
else
    echo "🎉 All OAuth providers configured!"
    echo "1. Test your setup: python3 test-oauth-setup.py"
    echo "2. Start the application: docker-compose up -d"
    echo "3. Visit http://localhost to test OAuth login"
fi

echo ""
#!/bin/bash

# OAuth Credentials Update Script for Recontactical Platform
# This script helps you securely update your .env file with OAuth credentials

set -e

echo "🔐 OAuth Credentials Update Script for Recontactical Platform"
echo "============================================================="
echo ""

# Check if .env file exists
if [[ ! -f ".env" ]]; then
    echo "❌ Error: .env file not found in current directory"
    echo "Please run this script from the project root directory"
    exit 1
fi

# Create backup of current .env
backup_file=".env.backup.$(date +%Y%m%d_%H%M%S)"
cp .env "$backup_file"
echo "✅ Created backup: $backup_file"
echo ""

# Function to update or add environment variable
update_env_var() {
    local var_name=$1
    local var_value=$2
    
    if grep -q "^${var_name}=" .env; then
        # Update existing variable
        sed -i "s|^${var_name}=.*|${var_name}=${var_value}|" .env
        echo "✅ Updated $var_name"
    else
        # Add new variable
        echo "${var_name}=${var_value}" >> .env
        echo "✅ Added $var_name"
    fi
}

# Function to securely read input
read_credential() {
    local provider=$1
    local credential_type=$2
    local var_name=$3
    
    echo "📝 Enter $provider $credential_type:"
    echo "   (Leave empty to skip)"
    read -r credential
    
    if [[ -n "$credential" ]]; then
        update_env_var "$var_name" "$credential"
    else
        echo "⏭️  Skipped $var_name"
    fi
    echo ""
}

echo "🚀 Starting OAuth credentials update..."
echo "💡 Tip: You can skip any provider by pressing Enter without typing anything"
echo ""

# Google OAuth Credentials
echo "🔵 Google OAuth Setup"
echo "----------------------"
read_credential "Google" "Client ID" "GOOGLE_CLIENT_ID"
read_credential "Google" "Client Secret" "GOOGLE_CLIENT_SECRET"

# GitHub OAuth Credentials
echo "⚫ GitHub OAuth Setup"
echo "---------------------"
read_credential "GitHub" "Client ID" "GITHUB_CLIENT_ID"
read_credential "GitHub" "Client Secret" "GITHUB_CLIENT_SECRET"

# LinkedIn OAuth Credentials
echo "🔷 LinkedIn OAuth Setup"
echo "------------------------"
read_credential "LinkedIn" "Client ID" "LINKEDIN_CLIENT_ID"
read_credential "LinkedIn" "Client Secret" "LINKEDIN_CLIENT_SECRET"

# Twitter OAuth Credentials
echo "🐦 Twitter/X OAuth Setup"
echo "-------------------------"
read_credential "Twitter" "API Key (Client ID)" "TWITTER_CLIENT_ID"
read_credential "Twitter" "API Secret (Client Secret)" "TWITTER_CLIENT_SECRET"

# Update Frontend URL if needed
echo "🌐 Frontend URL Configuration"
echo "------------------------------"
echo "📝 Current FRONTEND_URL (press Enter to keep current, or type new URL):"
current_frontend_url=$(grep "^FRONTEND_URL=" .env | cut -d'=' -f2-)
echo "   Current: $current_frontend_url"
read -r new_frontend_url

if [[ -n "$new_frontend_url" ]]; then
    update_env_var "FRONTEND_URL" "$new_frontend_url"
else
    echo "⏭️  Keeping current FRONTEND_URL"
fi
echo ""

echo "🎉 OAuth credentials update completed!"
echo ""

# Validate the setup
echo "🔍 Validating OAuth configuration..."
echo "======================================"

providers=("GOOGLE" "GITHUB" "LINKEDIN" "TWITTER")
configured_count=0

for provider in "${providers[@]}"; do
    client_id_var="${provider}_CLIENT_ID"
    client_secret_var="${provider}_CLIENT_SECRET"
    
    client_id=$(grep "^${client_id_var}=" .env | cut -d'=' -f2-)
    client_secret=$(grep "^${client_secret_var}=" .env | cut -d'=' -f2-)
    
    if [[ -n "$client_id" && "$client_id" != "your_${provider,,}_client_id" && -n "$client_secret" && "$client_secret" != "your_${provider,,}_client_secret" ]]; then
        echo "✅ $provider: Configured"
        ((configured_count++))
    else
        echo "⚠️  $provider: Not configured (using placeholder values)"
    fi
done

echo ""
echo "📊 Summary: $configured_count out of 4 providers configured"
echo ""

if [[ $configured_count -gt 0 ]]; then
    echo "🚀 Next Steps:"
    echo "1. Restart your application: docker-compose down && docker-compose up -d"
    echo "2. Test OAuth login at: http://localhost"
    echo "3. Check application logs for any OAuth errors"
    echo "4. Verify each provider works by attempting login"
    echo ""
    
    echo "🔧 Quick test command:"
    echo "curl http://localhost/api/v1/auth/oauth/providers"
    echo ""
else
    echo "⚠️  No OAuth providers were configured."
    echo "Please run the setup guide manually or try this script again."
    echo ""
fi

echo "💾 Backup file created: $backup_file"
echo "🔒 Keep your credentials secure and never commit them to version control!"
echo ""
echo "✨ OAuth setup complete! Happy coding! 🎯"
#!/bin/bash

# Interactive OAuth Setup Guide for recontactical
# This script guides you through setting up OAuth for all 4 providers

echo "🚀 OAuth Setup Guide for recontactical by ae.ltd"
echo "=============================================="
echo ""
echo "You have 4 Chrome windows open with OAuth provider portals."
echo "Let's set them up one by one!"
echo ""

# Function to prompt for credentials
get_credentials() {
    local provider=$1
    local client_id=""
    local client_secret=""
    
    echo ""
    echo "📋 $provider OAuth Setup"
    echo "------------------------"
    
    read -p "Enter $provider Client ID: " client_id
    read -s -p "Enter $provider Client Secret: " client_secret
    echo ""
    
    # Export for later use
    export "${provider}_CLIENT_ID=$client_id"
    export "${provider}_CLIENT_SECRET=$client_secret"
}

# Google OAuth Setup
echo "1️⃣ GOOGLE CLOUD CONSOLE"
echo "========================"
echo ""
echo "Steps to complete in the Google Cloud Console window:"
echo "1. Click 'Create a Google Cloud Project' button"
echo "2. Project name: recontactical-oauth"
echo "3. Once created, go to 'APIs & Services' → 'Credentials'"
echo "4. Click '+ CREATE CREDENTIALS' → 'OAuth client ID'"
echo "5. Application type: Web application"
echo "6. Name: recontactical-web-client"
echo "7. Authorized JavaScript origins: http://localhost"
echo "8. Authorized redirect URIs: http://localhost/api/v1/auth/oauth/google/callback"
echo "9. Click 'CREATE'"
echo ""
read -p "Press Enter when you've completed Google OAuth setup..."
get_credentials "GOOGLE"

# GitHub OAuth Setup  
echo ""
echo "2️⃣ GITHUB DEVELOPER SETTINGS"
echo "============================="
echo ""
echo "Steps to complete in the GitHub window:"
echo "1. Click 'New OAuth App' button"
echo "2. Application name: recontactical by ae.ltd"
echo "3. Homepage URL: http://localhost"
echo "4. Application description: Advanced OSINT Contact Discovery Platform - Social Login Integration"
echo "5. Authorization callback URL: http://localhost/api/v1/auth/oauth/github/callback"
echo "6. Click 'Register application'"
echo "7. Click 'Generate a new client secret'"
echo ""
read -p "Press Enter when you've completed GitHub OAuth setup..."
get_credentials "GITHUB"

# LinkedIn OAuth Setup
echo ""
echo "3️⃣ LINKEDIN DEVELOPER PORTAL"
echo "============================="
echo ""
echo "Steps to complete in the LinkedIn window:"
echo "1. Click 'Create app' button"
echo "2. App name: recontactical by ae.ltd"
echo "3. LinkedIn Page: Select or create a company page"
echo "4. Privacy policy URL: http://localhost/privacy"
echo "5. App logo: Upload if available (optional)"
echo "6. Click 'Create app'"
echo "7. Go to 'Auth' tab"
echo "8. Add redirect URL: http://localhost/api/v1/auth/oauth/linkedin/callback"
echo "9. Go to 'Products' tab and request 'Sign In with LinkedIn using OpenID Connect'"
echo ""
read -p "Press Enter when you've completed LinkedIn OAuth setup..."
get_credentials "LINKEDIN"

# Twitter OAuth Setup
echo ""
echo "4️⃣ TWITTER DEVELOPER PORTAL"
echo "============================"
echo ""
echo "Steps to complete in the Twitter window:"
echo "1. Create a new Project if needed"
echo "2. Create a new App within the project"
echo "3. App name: recontactical by ae.ltd"
echo "4. App type: Web App, Automated App or Bot"
echo "5. Callback URLs: http://localhost/api/v1/auth/oauth/twitter/callback"
echo "6. Website URL: http://localhost"
echo "7. Click 'Save'"
echo "8. Go to 'Keys and tokens' tab"
echo "9. Generate OAuth 2.0 Client ID and Client Secret"
echo ""
read -p "Press Enter when you've completed Twitter OAuth setup..."
get_credentials "TWITTER"

# Update .env file
echo ""
echo "✅ Updating .env file with OAuth credentials..."
echo ""

# Backup existing .env
cp .env .env.backup.$(date +%Y%m%d_%H%M%S)

# Update OAuth settings in .env
sed -i "s/GOOGLE_CLIENT_ID=.*/GOOGLE_CLIENT_ID=$GOOGLE_CLIENT_ID/" .env
sed -i "s/GOOGLE_CLIENT_SECRET=.*/GOOGLE_CLIENT_SECRET=$GOOGLE_CLIENT_SECRET/" .env
sed -i "s/GITHUB_CLIENT_ID=.*/GITHUB_CLIENT_ID=$GITHUB_CLIENT_ID/" .env
sed -i "s/GITHUB_CLIENT_SECRET=.*/GITHUB_CLIENT_SECRET=$GITHUB_CLIENT_SECRET/" .env
sed -i "s/LINKEDIN_CLIENT_ID=.*/LINKEDIN_CLIENT_ID=$LINKEDIN_CLIENT_ID/" .env
sed -i "s/LINKEDIN_CLIENT_SECRET=.*/LINKEDIN_CLIENT_SECRET=$LINKEDIN_CLIENT_SECRET/" .env
sed -i "s/TWITTER_CLIENT_ID=.*/TWITTER_CLIENT_ID=$TWITTER_CLIENT_ID/" .env
sed -i "s/TWITTER_CLIENT_SECRET=.*/TWITTER_CLIENT_SECRET=$TWITTER_CLIENT_SECRET/" .env

echo "✅ OAuth credentials updated successfully!"
echo ""
echo "🎉 OAuth Setup Complete!"
echo ""
echo "Next steps:"
echo "1. Restart the backend: docker compose restart backend"
echo "2. Test OAuth providers: python3 test-oauth-setup.py"
echo "3. Check provider status: curl http://localhost/api/v1/auth/oauth/providers | jq"
echo ""
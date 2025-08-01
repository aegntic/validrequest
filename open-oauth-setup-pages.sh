#!/bin/bash

# OAuth Setup Page Opener for recontactical-supabase
# This script opens all OAuth provider setup pages in your default browser

echo "🚀 Opening OAuth provider setup pages for recontactical-supabase..."
echo ""

# Project details to copy-paste
echo "📋 Project Configuration (copy this information):"
echo "=================================="
echo "Project Name: recontactical-supabase"
echo "Homepage URL: http://localhost"
echo "Description: Advanced OSINT Contact Discovery Platform"
echo "Callback URL: https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback"
echo "Supabase URL: https://ydzspkchmpfmyofrgwqz.supabase.co"
echo "=================================="
echo ""

# Function to open URL
open_url() {
    local url="$1"
    local name="$2"
    
    echo "🌐 Opening $name..."
    
    # Try different browsers/commands
    if command -v xdg-open >/dev/null 2>&1; then
        xdg-open "$url" >/dev/null 2>&1
    elif command -v open >/dev/null 2>&1; then
        open "$url" >/dev/null 2>&1
    elif command -v start >/dev/null 2>&1; then
        start "$url" >/dev/null 2>&1
    else
        echo "❌ Could not open browser. Please manually navigate to: $url"
    fi
    
    sleep 2  # Brief pause between opening tabs
}

echo "Opening OAuth provider setup pages..."
echo ""

# 1. Google Cloud Console
echo "1️⃣  Google Cloud Console - OAuth Credentials"
open_url "https://console.cloud.google.com/apis/credentials" "Google Cloud Console"

# Wait a moment
sleep 3

# 2. GitHub Developer Settings
echo "2️⃣  GitHub Developer Settings - OAuth Apps"
open_url "https://github.com/settings/developers" "GitHub Developer Settings"

# Wait a moment
sleep 3

# 3. LinkedIn Developer Portal
echo "3️⃣  LinkedIn Developer Portal - Create App"
open_url "https://www.linkedin.com/developers/apps" "LinkedIn Developer Portal"

echo ""
echo "✅ All OAuth provider setup pages should now be open in your browser"
echo ""
echo "📝 Instructions:"
echo "1. Follow the setup guide in OAUTH_SETUP_COMPLETE_GUIDE.md"
echo "2. Use the project configuration shown above for each provider"
echo "3. Save all Client IDs and Client Secrets"
echo "4. Copy oauth-credentials-template.env to .env and fill in the credentials"
echo "5. Run ./verify-oauth-setup.js to test your setup"
echo ""
echo "🔗 Setup Guide: OAUTH_SETUP_COMPLETE_GUIDE.md"
echo "🧪 Verification Script: ./verify-oauth-setup.js"
echo "📄 Credentials Template: oauth-credentials-template.env"
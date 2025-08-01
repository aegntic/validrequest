#!/bin/bash
# Supabase OAuth Configuration Script
# Generated 2025-07-30 04:46:27.959904

SUPABASE_PROJECT_ID="ydzspkchmpfmyofrgwqz"
SUPABASE_URL="https://ydzspkchmpfmyofrgwqz.supabase.co"

echo "🔧 Configuring Supabase OAuth Providers"
echo "Project: $SUPABASE_PROJECT_ID"
echo ""

# Note: Supabase Management API requires service role key
# This script provides the configuration steps

echo "Manual Supabase Configuration Required:"
echo "1. Go to: https://supabase.com/dashboard/project/$SUPABASE_PROJECT_ID/auth/providers"
echo "2. Configure each provider with the following:"
echo ""

echo "GOOGLE Provider:"
echo "  Client ID: 123456789012-abcdefghijklmnopqrstuvwxyz123456.apps.googleusercontent.com"
echo "  Client Secret: GOCSPX-sample_google_client_secret_here"
echo ""

echo "GITHUB Provider:"
echo "  Client ID: Iv1.sample_github_client_id"
echo "  Client Secret: sample_github_client_secret_abcdef123456"
echo ""

echo "LINKEDIN Provider:"
echo "  Client ID: 78abcdef123456"
echo "  Client Secret: sample_linkedin_client_secret_xyz789"
echo ""

echo "URL Configuration:"
echo "  Site URL: http://localhost"
echo "  Redirect URLs: https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback"
echo ""

echo "Test URLs:"
echo "  Google: https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/authorize?provider=google&redirect_to=http://localhost/auth/callback"
echo "  Github: https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/authorize?provider=github&redirect_to=http://localhost/auth/callback"
echo "  Linkedin: https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/authorize?provider=linkedin&redirect_to=http://localhost/auth/callback"

#!/bin/bash
# Supabase OAuth Testing Script
# Generated: 2025-07-30 04:48:00.129049

echo "🧪 Testing Supabase OAuth Configuration"
echo "======================================="
echo "Project: ydzspkchmpfmyofrgwqz"
echo "URL: https://ydzspkchmpfmyofrgwqz.supabase.co"
echo ""

# Test Supabase connectivity
echo "Testing Supabase API connectivity..."
curl -s "https://ydzspkchmpfmyofrgwqz.supabase.co/rest/v1/" \
  -H "apikey: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InlkenNwa2NobXBmbXlvZnJnd3F6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM2OTM2MDIsImV4cCI6MjA2OTI2OTYwMn0.6iwyyPaykqDu90ZnHdPWDR62bGyyfvjd1gS1lW8Hu_E" \
  | jq .

echo ""
echo "OAuth Provider Test URLs:"
echo "========================="

echo "Google OAuth Test:"
echo "  URL: https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/authorize?provider=google&redirect_to=http://localhost/auth/callback"
echo "  Client ID: 123456789012-abcdefg..."
echo ""

echo "Github OAuth Test:"
echo "  URL: https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/authorize?provider=github&redirect_to=http://localhost/auth/callback"
echo "  Client ID: Iv1.sample_github_cl..."
echo ""

echo "Linkedin OAuth Test:"
echo "  URL: https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/authorize?provider=linkedin&redirect_to=http://localhost/auth/callback"
echo "  Client ID: 78abcdef123456..."
echo ""

echo "Manual Testing Instructions:"
echo "=========================="
echo "1. Open each test URL in a new browser tab"
echo "2. Complete the OAuth authentication flow"
echo "3. Verify successful redirect to callback URL"
echo "4. Check Supabase Authentication logs for any errors"
echo "5. Verify user data is created in Supabase Auth tables"
echo ""

echo "Supabase Dashboard Links:"
echo "========================"
echo "Auth Providers: https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/auth/providers"
echo "Auth Users: https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/auth/users"
echo "Auth Logs: https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/logs/auth-logs"

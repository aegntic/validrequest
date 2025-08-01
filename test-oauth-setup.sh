#!/bin/bash
# OAuth Testing Script - Generated 2025-07-30 04:46:27.960023

echo "🧪 Testing OAuth Configuration"
echo "============================="

# Test Supabase connectivity
echo "Testing Supabase connection..."
curl -s "https://ydzspkchmpfmyofrgwqz.supabase.co/rest/v1/" \
  -H "apikey: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InlkenNwa2NobXBmbXlvZnJnd3F6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM2OTM2MDIsImV4cCI6MjA2OTI2OTYwMn0.6iwyyPaykqDu90ZnHdPWDR62bGyyfvjd1gS1lW8Hu_E" \
  | jq .

echo ""
echo "OAuth Provider Test URLs:"
echo "Google: https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/authorize?provider=google&redirect_to=http://localhost/auth/callback"
echo "Github: https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/authorize?provider=github&redirect_to=http://localhost/auth/callback"
echo "Linkedin: https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/authorize?provider=linkedin&redirect_to=http://localhost/auth/callback"

echo ""
echo "Manual Testing Steps:"
echo "1. Configure providers in Supabase dashboard"
echo "2. Test each OAuth URL in browser"
echo "3. Verify successful authentication and redirect"
echo "4. Check Supabase Auth logs for any errors"

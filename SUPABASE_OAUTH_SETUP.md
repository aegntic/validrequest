# Supabase OAuth Setup Guide for reCONTACT

## Project Details
- **Project ID**: ydzspkchmpfmyofrgwqz
- **Project URL**: https://ydzspkchmpfmyofrgwqz.supabase.co
- **Dashboard**: https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz

## OAuth Provider Setup

### 1. Google OAuth

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable Google+ API
4. Create OAuth 2.0 credentials:
   - Application type: Web application
   - Authorized JavaScript origins:
     - `http://localhost:3000` (development)
     - `https://your-domain.com` (production)
   - Authorized redirect URIs:
     - `https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback`
5. Copy Client ID and Client Secret

### 2. GitHub OAuth

1. Go to GitHub Settings > Developer settings > OAuth Apps
2. Create a new OAuth App:
   - Application name: reCONTACT
   - Homepage URL: `https://your-domain.com`
   - Authorization callback URL: `https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback`
3. Copy Client ID and Client Secret

### 3. LinkedIn OAuth

1. Go to [LinkedIn Developers](https://www.linkedin.com/developers/)
2. Create a new app
3. Add OAuth 2.0 redirect URLs:
   - `https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback`
4. Request access to Sign In with LinkedIn
5. Copy Client ID and Client Secret

## Configure in Supabase Dashboard

1. Go to [Authentication Settings](https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/auth/providers)
2. Enable Email provider:
   - Confirm email: ON
   - Secure email change: ON
   - Secure password update: ON

3. Configure OAuth providers:

### Google
- Enable Google provider
- Add Client ID and Client Secret
- Save

### GitHub
- Enable GitHub provider
- Add Client ID and Client Secret
- Save

### LinkedIn
- Enable LinkedIn provider
- Add Client ID and Client Secret
- Save

## Email Templates

1. Go to [Email Templates](https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/auth/templates)
2. Customize templates for:
   - Confirm signup
   - Reset password
   - Magic link
   - Change email address

## URL Configuration

1. Go to [URL Configuration](https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/auth/url-configuration)
2. Set Site URL: `http://localhost:3000` (for development)
3. Add Redirect URLs:
   - `http://localhost:3000/auth/callback`
   - `https://your-domain.com/auth/callback` (for production)

## Security Settings

1. Enable RLS on all tables
2. Configure JWT expiry (default: 3600 seconds)
3. Enable MFA if needed

## Testing Authentication

### Test Email/Password:
```bash
curl -X POST https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/signup \
  -H "apikey: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InlkenNwa2NobXBmbXlvZnJnd3F6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM2OTM2MDIsImV4cCI6MjA2OTI2OTYwMn0.6iwyyPaykqDu90ZnHdPWDR62bGyyfvjd1gS1lW8Hu_E" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "testpassword123"
  }'
```

### Test OAuth:
Visit in browser:
```
https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/authorize?provider=google&redirect_to=http://localhost:3000/auth/callback
```

## Environment Variables

Add to your `.env` files:

```env
# Backend (.env)
SUPABASE_URL=https://ydzspkchmpfmyofrgwqz.supabase.co
SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InlkenNwa2NobXBmbXlvZnJnd3F6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM2OTM2MDIsImV4cCI6MjA2OTI2OTYwMn0.6iwyyPaykqDu90ZnHdPWDR62bGyyfvjd1gS1lW8Hu_E
SUPABASE_SERVICE_ROLE_KEY=<get-from-dashboard>

# Frontend (.env.local)
REACT_APP_SUPABASE_URL=https://ydzspkchmpfmyofrgwqz.supabase.co
REACT_APP_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InlkenNwa2NobXBmbXlvZnJnd3F6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM2OTM2MDIsImV4cCI6MjA2OTI2OTYwMn0.6iwyyPaykqDu90ZnHdPWDR62bGyyfvjd1gS1lW8Hu_E
```

## Service Role Key

To get the service role key:
1. Go to [API Settings](https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/settings/api)
2. Find "service_role" under "Project API keys"
3. Copy the key (keep it secret!)
4. Add to backend `.env` file only

## Important Notes

- Never expose the service role key in frontend code
- Always use anon key for frontend
- Enable RLS policies on all tables
- Test authentication flow thoroughly before production
- Monitor auth logs in Supabase dashboard
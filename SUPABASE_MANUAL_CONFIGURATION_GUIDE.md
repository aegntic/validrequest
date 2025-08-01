# Supabase Manual Configuration Guide for reCONTACT

This guide outlines the remaining manual configuration steps needed to complete the Supabase setup for reCONTACT.

## ✅ Completed Tasks

1. **Database Tables**: All required tables have been created:
   - `profiles` - User profiles
   - `search_history` - User search history
   - `searches` - Public search records  
   - `contacts` - Contact information storage

2. **RLS Policies**: Row Level Security is enabled and configured properly

3. **Environment Configuration**: Supabase URLs and anon key added to backend `.env`

## 🔧 Manual Configuration Required

### 1. Get Service Role Key (Required for Admin Operations)

1. Go to: https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/settings/api
2. Look for the **"Project API keys"** section
3. Find the **"service_role"** key (it starts with `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...`)
4. Copy the entire key
5. Update `/home/tabs/Documents/reCONTACT/backend/.env`:
   ```
   SUPABASE_SERVICE_ROLE_KEY=<paste-the-service-role-key-here>
   ```

### 2. Configure Authentication URLs

1. Go to: https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/auth/url-configuration
2. Update the following settings:

   **Site URL**:
   - Development: `http://localhost:3000`
   - Production: `https://your-production-domain.com`

   **Redirect URLs** (add all of these):
   - `http://localhost:3000/auth/callback`
   - `http://localhost:3000/auth/callback/google`
   - `http://localhost:3000/auth/callback/github`
   - `http://localhost:3000/auth/callback/linkedin`
   - `https://your-production-domain.com/auth/callback`
   - `https://your-production-domain.com/auth/callback/google`
   - `https://your-production-domain.com/auth/callback/github`
   - `https://your-production-domain.com/auth/callback/linkedin`

### 3. Configure OAuth Providers

#### Google OAuth
1. Go to: https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/auth/providers
2. Click on **Google**
3. You'll need:
   - **Client ID** from Google Cloud Console
   - **Client Secret** from Google Cloud Console
   
   To get these:
   - Go to: https://console.cloud.google.com/apis/credentials
   - Create a new OAuth 2.0 Client ID
   - Add authorized redirect URIs:
     - `https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback`
   - Copy the Client ID and Secret to Supabase

#### GitHub OAuth
1. In Supabase dashboard, click on **GitHub**
2. You'll need:
   - **Client ID** from GitHub
   - **Client Secret** from GitHub
   
   To get these:
   - Go to: https://github.com/settings/developers
   - Create a new OAuth App
   - Set Homepage URL: `https://your-domain.com`
   - Set Authorization callback URL: `https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback`
   - Copy the Client ID and Secret to Supabase

#### LinkedIn OAuth
1. In Supabase dashboard, click on **LinkedIn**
2. You'll need:
   - **Client ID** from LinkedIn
   - **Client Secret** from LinkedIn
   
   To get these:
   - Go to: https://www.linkedin.com/developers/apps
   - Create a new app
   - Add redirect URL: `https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback`
   - Request the following scopes:
     - `openid`
     - `profile`
     - `email`
   - Copy the Client ID and Secret to Supabase

### 4. Email Settings (Optional but Recommended)

1. Go to: https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/auth/email-templates
2. Configure email templates for:
   - Confirmation emails
   - Password reset emails
   - Magic link emails

3. For production, configure SMTP:
   - Go to: https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/settings/smtp
   - Add your SMTP credentials

## 🧪 Testing the Configuration

After completing the manual steps:

1. Run the test script again:
   ```bash
   cd /home/tabs/Documents/reCONTACT
   python test-supabase-integration.py
   ```

2. Test OAuth login:
   - Start the frontend: `cd frontend && npm start`
   - Try logging in with each OAuth provider
   - Verify the callback works correctly

## 📝 Production Checklist

Before going to production:

- [ ] Service role key is in `.env` and NOT committed to git
- [ ] Production URLs are added to redirect URLs
- [ ] All OAuth providers are configured and tested
- [ ] Email templates are customized
- [ ] SMTP is configured for production emails
- [ ] RLS policies are reviewed for security
- [ ] Database backups are configured

## 🔗 Important URLs

- **Supabase Dashboard**: https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz
- **API Settings**: https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/settings/api
- **Auth Providers**: https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/auth/providers
- **URL Configuration**: https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/auth/url-configuration
- **Database Tables**: https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/database/tables
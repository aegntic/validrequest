# OAuth Setup Manual Guide for reCONTACT

## Project Information
- **Project Name**: recontactical-supabase
- **Supabase Project ID**: ydzspkchmpfmyofrgwqz
- **Homepage URL**: http://localhost
- **Description**: Advanced OSINT Contact Discovery Platform
- **Callback URL**: https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback

## 1. Google Cloud Console Setup

### Access URL: https://console.cloud.google.com/apis/credentials

**Steps:**
1. **Create/Select Project**
   - Click "Select a project" dropdown
   - Create new project or select existing one
   - Project name: `recontactical-oauth`

2. **Enable APIs**
   - Go to "APIs & Services" > "Library"
   - Search for "Google+ API" 
   - Click "Enable" if not already enabled

3. **Create OAuth Credentials**
   - Go to "APIs & Services" > "Credentials"
   - Click "+ CREATE CREDENTIALS"
   - Select "OAuth client ID"
   - Choose "Web application"
   - Name: `recontactical-supabase`
   - Authorized JavaScript origins: `http://localhost`
   - Authorized redirect URIs: `https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback`
   - Click "CREATE"

4. **Copy Credentials**
   - Client ID: `[Copy from popup]`
   - Client Secret: `[Copy from popup]`

---

## 2. GitHub Developer Settings

### Access URL: https://github.com/settings/developers

**Steps:**
1. **Create New OAuth App**
   - Click "New OAuth App" button
   - Or go to "OAuth Apps" tab and click "Register a new application"

2. **Fill Application Details**
   - Application name: `recontactical-supabase`
   - Homepage URL: `http://localhost`
   - Application description: `Advanced OSINT Contact Discovery Platform`
   - Authorization callback URL: `https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback`

3. **Register Application**
   - Click "Register application"
   - You'll be taken to the app settings page

4. **Generate Client Secret**
   - Click "Generate a new client secret"
   - Confirm action if prompted

5. **Copy Credentials**
   - Client ID: `[Visible on page]`
   - Client Secret: `[Copy immediately after generation]`

---

## 3. LinkedIn Developer Portal

### Access URL: https://www.linkedin.com/developers/apps

**Steps:**
1. **Create New App**
   - Click "Create app" button
   - Sign in with LinkedIn account if needed

2. **Fill App Information**
   - App name: `recontactical-supabase`
   - LinkedIn Page: `[Select your company page - REQUIRED]`
   - Privacy policy URL: `http://localhost/privacy`
   - App logo: `[Upload logo if available]`

3. **Create App**
   - Click "Create app"
   - Wait for app creation confirmation

4. **Configure Authentication**
   - Go to "Auth" tab
   - Under "OAuth 2.0 settings"
   - Add redirect URL: `https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback`

5. **Request Product Access**
   - Go to "Products" tab
   - Find "Sign In with LinkedIn using OpenID Connect"
   - Click "Request access"
   - Fill required information and submit

6. **Copy Credentials**
   - Go back to "Auth" tab
   - Client ID: `[Visible under OAuth 2.0 settings]`
   - Client Secret: `[Visible under OAuth 2.0 settings]`

---

## 4. Supabase Dashboard Configuration

### Access URL: https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/auth/providers

**Steps:**
1. **Navigate to Authentication**
   - Go to Authentication > Providers
   - This should open automatically from the URL above

2. **Configure Email Provider** (if not already done)
   - Ensure "Email" provider is enabled
   - Settings:
     - Confirm email: ON
     - Secure email change: ON
     - Secure password update: ON

3. **Configure Google Provider**
   - Find "Google" in the provider list
   - Toggle "Enable" to ON
   - Enter Client ID from Google setup
   - Enter Client Secret from Google setup
   - Click "Save"

4. **Configure GitHub Provider**
   - Find "GitHub" in the provider list
   - Toggle "Enable" to ON
   - Enter Client ID from GitHub setup
   - Enter Client Secret from GitHub setup
   - Click "Save"

5. **Configure LinkedIn Provider**
   - Find "LinkedIn" in the provider list
   - Toggle "Enable" to ON
   - Enter Client ID from LinkedIn setup
   - Enter Client Secret from LinkedIn setup
   - Click "Save"

6. **Configure URL Settings**
   - Go to Authentication > URL Configuration
   - Site URL: `http://localhost`
   - Redirect URLs: Add `https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback`

---

## 5. Testing OAuth Setup

### Test URLs:
- **Google**: https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/authorize?provider=google&redirect_to=http://localhost/auth/callback
- **GitHub**: https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/authorize?provider=github&redirect_to=http://localhost/auth/callback
- **LinkedIn**: https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/authorize?provider=linkedin&redirect_to=http://localhost/auth/callback

### Testing Steps:
1. Open each test URL in a new browser tab
2. Complete the authentication flow
3. Verify redirect to callback URL
4. Check Supabase Auth logs for any errors
5. Test with your application's OAuth integration

---

## 6. Credential Storage

After collecting all credentials, save them in your `.env` file:

```env
# Google OAuth
GOOGLE_CLIENT_ID=your_google_client_id_here
GOOGLE_CLIENT_SECRET=your_google_client_secret_here

# GitHub OAuth
GITHUB_CLIENT_ID=your_github_client_id_here
GITHUB_CLIENT_SECRET=your_github_client_secret_here

# LinkedIn OAuth
LINKEDIN_CLIENT_ID=your_linkedin_client_id_here
LINKEDIN_CLIENT_SECRET=your_linkedin_client_secret_here

# Supabase Configuration
SUPABASE_URL=https://ydzspkchmpfmyofrgwqz.supabase.co
SUPABASE_PROJECT_ID=ydzspkchmpfmyofrgwqz
OAUTH_CALLBACK_URL=https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback
```

---

## Troubleshooting

### Common Issues:
1. **Google**: Make sure Google+ API is enabled
2. **GitHub**: Client secret is only shown once - copy immediately
3. **LinkedIn**: Company page is required - create one if needed
4. **Supabase**: Check URL configuration matches exactly

### Error Checking:
- Verify all callback URLs match exactly
- Check Supabase Auth logs for detailed error messages
- Ensure all providers are properly enabled in Supabase
- Test with simple authentication flows first
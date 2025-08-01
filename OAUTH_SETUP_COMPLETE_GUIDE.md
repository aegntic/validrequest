# OAuth Setup Guide for recontactical-supabase

## Project Configuration
- **Project Name**: recontactical-supabase
- **Supabase URL**: https://ydzspkchmpfmyofrgwqz.supabase.co
- **Callback URL**: https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback
- **Homepage URL**: http://localhost
- **Description**: Advanced OSINT Contact Discovery Platform

## 1. Google Cloud Console OAuth Setup

### Step 1: Navigate to Google Cloud Console
1. Go to: https://console.cloud.google.com/apis/credentials
2. Sign in with your Google account

### Step 2: Create or Select Project
1. Click the project dropdown at the top
2. Either select an existing project or create a new one named "recontactical-supabase"

### Step 3: Configure OAuth Consent Screen
1. In the left sidebar, click "OAuth consent screen"
2. Choose "External" user type
3. Fill in the required fields:
   - **App name**: recontactical-supabase
   - **User support email**: Your email
   - **App logo**: (Optional)
   - **App domain**: http://localhost
   - **Developer contact information**: Your email
4. Add scopes (minimum required):
   - `.../auth/userinfo.email`
   - `.../auth/userinfo.profile`
5. Add test users if needed
6. Submit for verification or keep in testing mode

### Step 4: Create OAuth 2.0 Client ID
1. Go back to "Credentials"
2. Click "+ CREATE CREDENTIALS" → "OAuth client ID"
3. Application type: "Web application"
4. Name: "recontactical-supabase"
5. **Authorized JavaScript origins**:
   - http://localhost
   - https://ydzspkchmpfmyofrgwqz.supabase.co
6. **Authorized redirect URIs**:
   - https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback
7. Click "CREATE"
8. **SAVE THE CLIENT ID AND CLIENT SECRET**

## 2. GitHub OAuth Setup

### Step 1: Navigate to GitHub Developer Settings
1. Go to: https://github.com/settings/developers
2. Sign in to your GitHub account

### Step 2: Create New OAuth App
1. Click "New OAuth App"
2. Fill in the form:
   - **Application name**: recontactical-supabase
   - **Homepage URL**: http://localhost
   - **Application description**: Advanced OSINT Contact Discovery Platform
   - **Authorization callback URL**: https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback
3. Click "Register application"
4. **SAVE THE CLIENT ID**
5. Click "Generate a new client secret"
6. **SAVE THE CLIENT SECRET**

## 3. LinkedIn OAuth Setup

### Step 1: Navigate to LinkedIn Developer Portal
1. Go to: https://www.linkedin.com/developers/apps
2. Sign in to your LinkedIn account

### Step 2: Create New App
1. Click "Create app"
2. Fill in the required information:
   - **App name**: recontactical-supabase
   - **LinkedIn Page**: Create or select a LinkedIn page (required)
   - **App logo**: (Optional but recommended)
   - **Legal agreement**: Check the box
3. Click "Create app"

### Step 3: Configure OAuth Settings
1. Go to the "Auth" tab
2. **OAuth 2.0 settings**:
   - **Authorized redirect URLs**: https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback
3. **Products**: Request access to "Sign In with LinkedIn using OpenID Connect"
4. **SAVE THE CLIENT ID AND CLIENT SECRET**

## 4. Supabase Configuration

Once you have all the OAuth credentials, configure them in Supabase:

### Step 1: Access Supabase Dashboard
1. Go to: https://supabase.com/dashboard
2. Select your project: https://ydzspkchmpfmyofrgwqz.supabase.co

### Step 2: Configure Authentication Providers
1. Go to Authentication → Providers
2. For each provider (Google, GitHub, LinkedIn):
   - Enable the provider
   - Enter the Client ID
   - Enter the Client Secret
   - Set redirect URL: https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback

## 5. Environment Variables Template

Create a `.env` file with your credentials:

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

# Supabase
SUPABASE_URL=https://ydzspkchmpfmyofrgwqz.supabase.co
SUPABASE_ANON_KEY=your_supabase_anon_key_here
```

## 6. Testing OAuth Integration

After setup, test each provider:

1. **Google**: Try signing in with Google account
2. **GitHub**: Try signing in with GitHub account  
3. **LinkedIn**: Try signing in with LinkedIn account

Verify that the callback URL is working and users are successfully authenticated.

## Troubleshooting

### Common Issues:
1. **Redirect URI mismatch**: Ensure all callback URLs exactly match
2. **OAuth consent screen**: May need verification for production use
3. **Scopes**: Ensure you have requested the minimum required scopes
4. **CORS issues**: Check that your domain is whitelisted

### Testing URLs:
- Google OAuth: `https://accounts.google.com/oauth/authorize?client_id=YOUR_CLIENT_ID&redirect_uri=https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback&scope=openid%20email%20profile&response_type=code`
- GitHub OAuth: `https://github.com/login/oauth/authorize?client_id=YOUR_CLIENT_ID&redirect_uri=https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback&scope=user:email`
- LinkedIn OAuth: `https://www.linkedin.com/oauth/v2/authorization?client_id=YOUR_CLIENT_ID&redirect_uri=https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback&scope=openid%20profile%20email&response_type=code`

## Security Notes

- Keep all client secrets secure and never commit them to version control
- Use environment variables for all sensitive configuration
- Regularly rotate client secrets
- Monitor OAuth usage in each provider's dashboard
- Set up proper error handling for authentication failures

---

**Next Steps**: Follow this guide step by step for each provider, and save all credentials securely. Once complete, configure Supabase with the obtained credentials.
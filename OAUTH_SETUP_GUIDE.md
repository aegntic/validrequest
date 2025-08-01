# OAuth Setup Guide for reCONTACTICAL

This guide provides step-by-step instructions for setting up OAuth with GitHub, Google, LinkedIn, and Twitter/X.

## Prerequisites
- Active developer accounts for each platform
- Access to browser windows already logged into each service
- The `.env` file in your project root

## 1. GitHub OAuth Setup

### Registration Steps:
1. Navigate to: https://github.com/settings/developers
2. Click "New OAuth App" (or use existing registration page)
3. Fill in the following details:

   ```
   Application name: reCONTACTICAL by ae.ltd
   Homepage URL: http://localhost:3000
   Application description: Advanced OSINT contact discovery platform by ae.ltd
   Authorization callback URL: http://localhost:8000/api/v1/auth/oauth/github/callback
   ```

4. Click "Register application"
5. Copy the generated:
   - Client ID
   - Client Secret (click "Generate a new client secret" if needed)

### Update .env:
```bash
GITHUB_CLIENT_ID=your_actual_github_client_id_here
GITHUB_CLIENT_SECRET=your_actual_github_client_secret_here
```

## 2. Google OAuth Setup

### Registration Steps:
1. Navigate to: https://console.cloud.google.com/apis/credentials
2. Create a new project or select existing one
3. Click "Create Credentials" → "OAuth client ID"
4. If prompted, configure OAuth consent screen first:
   - App name: reCONTACTICAL
   - User support email: your-email@domain.com
   - Developer contact: your-email@domain.com
5. For OAuth client ID:
   - Application type: Web application
   - Name: reCONTACTICAL Web Client
   - Authorized JavaScript origins:
     - http://localhost:3000
     - http://localhost:8000
   - Authorized redirect URIs:
     - http://localhost:8000/api/v1/auth/oauth/google/callback
6. Click "Create"
7. Copy the Client ID and Client Secret

### Update .env:
```bash
GOOGLE_CLIENT_ID=your_actual_google_client_id_here
GOOGLE_CLIENT_SECRET=your_actual_google_client_secret_here
```

## 3. LinkedIn OAuth Setup

### Registration Steps:
1. Navigate to: https://www.linkedin.com/developers/apps
2. Click "Create app"
3. Fill in:
   ```
   App name: reCONTACTICAL
   Company: ae.ltd (or your company)
   Privacy policy URL: http://localhost:3000/privacy
   App logo: (upload a logo if available)
   ```
4. After creation, go to "Auth" tab
5. Add Authorized redirect URLs:
   - http://localhost:8000/api/v1/auth/oauth/linkedin/callback
6. In "Products" tab, request access to:
   - Sign In with LinkedIn
   - Share on LinkedIn (optional)
7. Copy from "Auth" tab:
   - Client ID
   - Client Secret

### Update .env:
```bash
LINKEDIN_CLIENT_ID=your_actual_linkedin_client_id_here
LINKEDIN_CLIENT_SECRET=your_actual_linkedin_client_secret_here
```

## 4. Twitter/X OAuth Setup

### Registration Steps:
1. Navigate to: https://developer.twitter.com/en/portal/dashboard
2. Create a new App or use existing project
3. In App settings, configure:
   ```
   App name: reCONTACTICAL by ae.ltd
   Description: Advanced OSINT contact discovery platform by ae.ltd
   Website URL: http://localhost:3000
   Callback URLs: http://localhost:8000/api/v1/auth/oauth/twitter/callback
   ```
4. Set up OAuth 2.0:
   - Type of App: Web App
   - Callback URL: http://localhost:8000/api/v1/auth/oauth/twitter/callback
   - Website URL: http://localhost:3000
5. Copy:
   - Client ID (OAuth 2.0)
   - Client Secret (OAuth 2.0)

### Update .env:
```bash
TWITTER_CLIENT_ID=your_actual_twitter_client_id_here
TWITTER_CLIENT_SECRET=your_actual_twitter_client_secret_here
```

## 5. Quick Update Script

After obtaining all credentials, run this command to update your .env file:

```bash
cd /home/tabs/Documents/reCONTACT
python3 oauth_automation_aegnt27.py
```

Select option 5 and enter credentials for each provider.

## 6. Verify Setup

Test OAuth endpoints:
```bash
# GitHub
curl http://localhost:8000/api/v1/auth/oauth/github

# Google  
curl http://localhost:8000/api/v1/auth/oauth/google

# LinkedIn
curl http://localhost:8000/api/v1/auth/oauth/linkedin

# Twitter
curl http://localhost:8000/api/v1/auth/oauth/twitter
```

## Security Notes
- Never commit .env file with real credentials
- Use environment-specific .env files (.env.local, .env.production)
- Rotate secrets regularly
- For production, update callback URLs to use HTTPS and your domain

## Troubleshooting
- Ensure all callback URLs match exactly (including trailing slashes)
- Check that OAuth apps are not in sandbox/development mode
- Verify required scopes are enabled for each provider
- For Google, ensure OAuth consent screen is configured
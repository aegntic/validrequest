# OAuth Setup Guide for Recontactical Platform

This guide provides step-by-step instructions to set up OAuth applications for all four providers (Google, GitHub, LinkedIn, Twitter) for the recontactical platform.

## Project Information
- **Platform Name**: recontactical by ae.ltd
- **Description**: Advanced OSINT Contact Discovery Platform
- **Development URL**: http://localhost
- **Production URL**: (to be configured later)
- **Application Type**: Web Application

## Required Callback URLs

For each provider, you'll need these callback URLs:

### Development URLs:
- Google: `http://localhost/api/v1/auth/oauth/google/callback`
- GitHub: `http://localhost/api/v1/auth/oauth/github/callback`
- LinkedIn: `http://localhost/api/v1/auth/oauth/linkedin/callback`
- Twitter: `http://localhost/api/v1/auth/oauth/twitter/callback`

### Production URLs (add these later):
- Google: `https://yourdomain.com/api/v1/auth/oauth/google/callback`
- GitHub: `https://yourdomain.com/api/v1/auth/oauth/github/callback`
- LinkedIn: `https://yourdomain.com/api/v1/auth/oauth/linkedin/callback`
- Twitter: `https://yourdomain.com/api/v1/auth/oauth/twitter/callback`

---

## 1. Google OAuth Setup

### Step 1: Go to Google Cloud Console
1. Navigate to: https://console.cloud.google.com/
2. Sign in with your Google account

### Step 2: Create or Select Project
1. Click on the project dropdown (top left)
2. Click "New Project" or select existing project
3. Project name: "recontactical-oauth" or similar
4. Click "Create"

### Step 3: Enable APIs
1. Go to "APIs & Services" > "Library"
2. Search for "Google+ API" and enable it
3. Search for "People API" and enable it

### Step 4: Configure OAuth Consent Screen
1. Go to "APIs & Services" > "OAuth consent screen"
2. Choose "External" user type
3. Fill in required information:
   - **App name**: recontactical by ae.ltd
   - **User support email**: Your email
   - **App logo**: (optional)
   - **App domain**: http://localhost (for development)
   - **Authorized domains**: localhost (for development)
   - **Developer contact email**: Your email

### Step 5: Create OAuth Client ID
1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "OAuth client ID"
3. Application type: "Web application"
4. Name: "recontactical-web-client"
5. **Authorized JavaScript origins**:
   - http://localhost
   - http://localhost:3000
6. **Authorized redirect URIs**:
   - http://localhost/api/v1/auth/oauth/google/callback
7. Click "Create"

### Step 6: Save Credentials
- Copy the **Client ID** and **Client Secret**
- Save these for the .env file

---

## 2. GitHub OAuth Setup

### Step 1: Go to GitHub Settings
1. Navigate to: https://github.com/settings/developers
2. Sign in to your GitHub account

### Step 2: Create New OAuth App
1. Click "OAuth Apps" in the left sidebar
2. Click "New OAuth App"

### Step 3: Fill Application Details
- **Application name**: recontactical by ae.ltd
- **Homepage URL**: http://localhost
- **Application description**: Advanced OSINT Contact Discovery Platform for secure contact information aggregation
- **Authorization callback URL**: http://localhost/api/v1/auth/oauth/github/callback

### Step 4: Register Application
1. Click "Register application"
2. Copy the **Client ID**
3. Click "Generate a new client secret"
4. Copy the **Client Secret**

---

## 3. LinkedIn OAuth Setup

### Step 1: Go to LinkedIn Developers
1. Navigate to: https://www.linkedin.com/developers/apps
2. Sign in with your LinkedIn account

### Step 2: Create New App
1. Click "Create app"
2. Fill in required information:
   - **App name**: recontactical by ae.ltd
   - **LinkedIn Page**: (Create a company page if needed)
   - **App logo**: (optional)
   - **Legal agreement**: Check the box

### Step 3: Configure App Settings
1. In the "Products" tab, request access to:
   - "Sign In with LinkedIn using OpenID Connect"
   - "Share on LinkedIn" (if needed)
2. Wait for approval (usually instant for basic sign-in)

### Step 4: Set Redirect URLs
1. Go to "Auth" tab
2. Add redirect URLs:
   - http://localhost/api/v1/auth/oauth/linkedin/callback
3. Copy the **Client ID** and **Client Secret**

---

## 4. Twitter (X) OAuth Setup

### Step 1: Go to Twitter Developer Portal
1. Navigate to: https://developer.twitter.com/en/portal/dashboard
2. Sign in with your Twitter account
3. Apply for developer account if needed

### Step 2: Create New Project & App
1. Click "Create Project"
2. Project details:
   - **Project name**: recontactical-oauth
   - **Use case**: Building tools for other people to use
   - **Description**: OSINT contact discovery platform with social login

### Step 3: Create App
1. **App name**: recontactical-web-app
2. Click "Complete"

### Step 4: Configure App Settings
1. Click on your app name to access settings
2. Go to "Settings" tab
3. Click "Set up" for "User authentication settings"
4. **App permissions**: Read
5. **Type of App**: Web App
6. **Callback URI**: http://localhost/api/v1/auth/oauth/twitter/callback
7. **Website URL**: http://localhost

### Step 5: Generate Keys
1. Go to "Keys and tokens" tab
2. Copy the **API Key** (Client ID)
3. Copy the **API Secret Key** (Client Secret)

---

## Updated .env Configuration

After completing all setups above, update your .env file with the following OAuth credentials:

```env
# OAuth Provider Settings
GOOGLE_CLIENT_ID=your_actual_google_client_id_here
GOOGLE_CLIENT_SECRET=your_actual_google_client_secret_here
GITHUB_CLIENT_ID=your_actual_github_client_id_here
GITHUB_CLIENT_SECRET=your_actual_github_client_secret_here
LINKEDIN_CLIENT_ID=your_actual_linkedin_client_id_here
LINKEDIN_CLIENT_SECRET=your_actual_linkedin_client_secret_here
TWITTER_CLIENT_ID=your_actual_twitter_api_key_here
TWITTER_CLIENT_SECRET=your_actual_twitter_api_secret_here
FRONTEND_URL=http://localhost
```

## Production Deployment Notes

When deploying to production:

1. **Update callback URLs** in all provider consoles to use your production domain
2. **Update FRONTEND_URL** in your .env to your production domain
3. **Add production domains** to authorized origins/domains in each provider
4. **Secure your credentials** using environment variables or secret management

## Testing OAuth Integration

After setup, test each provider:

1. Start your application: `docker-compose up -d`
2. Navigate to: http://localhost
3. Try logging in with each OAuth provider
4. Check browser network tab for any errors
5. Check application logs for OAuth flow details

## Troubleshooting

### Common Issues:
1. **Redirect URI mismatch**: Ensure URLs exactly match in provider console
2. **Scope errors**: Verify requested scopes are enabled in provider console
3. **CORS errors**: Check authorized origins in provider settings
4. **Invalid client**: Double-check client ID and secret are correctly copied

### Provider-Specific Notes:
- **Google**: May require domain verification for production
- **LinkedIn**: Requires company page for app creation
- **Twitter**: May require developer account approval
- **GitHub**: Works immediately after app creation

## Security Best Practices

1. **Never commit credentials** to version control
2. **Use environment variables** for all sensitive data
3. **Rotate secrets regularly** in production
4. **Monitor OAuth usage** in provider consoles
5. **Implement proper error handling** for OAuth failures

---

## Next Steps

1. Complete OAuth app creation for all providers
2. Update .env file with real credentials
3. Test OAuth login flow for each provider
4. Set up production deployment with proper domain configuration
5. Implement additional security measures (rate limiting, monitoring)
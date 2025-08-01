# Twitter/X OAuth Setup Guide for recontactical

## Overview
This guide provides step-by-step instructions for creating a Twitter/X OAuth application for the recontactical OSINT platform.

## Prerequisites
- Twitter/X account
- Access to Twitter Developer Portal
- SEPARATE browser session (different from LinkedIn OAuth setup)

## Step-by-Step Setup

### 1. Access Twitter Developer Portal
1. **Open NEW browser window/tab** (separate from any other OAuth setups)
2. Navigate to: `https://developer.twitter.com/`
3. Sign in with your Twitter/X account

### 2. Apply for Developer Account (if needed)
1. Click "Apply for a developer account"
2. Select "I am requesting access for my own personal use"
3. Fill out the application form:
   - **Primary reason**: "Building tools"
   - **Describe in your own words**: "Creating an OSINT contact discovery platform for legitimate research purposes"
   - **Will you make Twitter content available to government**: No
   - **Will you analyze Twitter content**: Yes, for contact research
   - **Will you be displaying Twitter content off Twitter**: No

### 3. Create New App
1. Go to Developer Portal Dashboard
2. Click "Create App" or "Add App"
3. Choose "Production" environment

### 4. App Configuration
Fill out the app details exactly as specified:

**App Name**: `recontactical by ae.ltd`

**App Description**: 
```
Advanced OSINT Contact Discovery Platform - Social authentication for secure contact research and relationship mapping.
```

**Website URL**: 
```
http://localhost
```

**Terms of Service URL** (optional):
```
http://localhost/terms
```

**Privacy Policy URL** (optional):
```
http://localhost/privacy
```

**Callback URLs**:
```
http://localhost/api/v1/auth/oauth/twitter/callback
```

**App Type**: 
- Select "Web app, automated app or bot"

**Use Case**:
- "Provide login with Twitter/X functionality"
- "Social authentication for OSINT research platform"

### 5. App Permissions
Configure the following permissions:
- **Read and write**: Enabled
- **Direct Messages**: Disabled (not needed)
- **Bookmarks**: Disabled (not needed)

### 6. Authentication Settings
1. Enable "3-legged OAuth" (OAuth 2.0)
2. **Type of App**: Web App
3. **App Permissions**: Read and write
4. Request email from users: Yes (if available)

### 7. Keys and Tokens
After app creation, you'll receive:

**OAuth 2.0 Client ID**: 
```
[Copy and save this - it will look like: a1b2c3d4e5f6g7h8i9j0]
```

**Client Secret**: 
```
[Copy and save this - it will look like: A1B2C3D4E5F6G7H8I9J0K1L2M3N4O5P6Q7R8S9T0]
```

## Environment Configuration

Add these variables to your `.env` file:

```env
# Twitter/X OAuth Configuration
TWITTER_CLIENT_ID=your_client_id_here
TWITTER_CLIENT_SECRET=your_client_secret_here
TWITTER_CALLBACK_URL=http://localhost/api/v1/auth/oauth/twitter/callback
```

## OAuth 2.0 Flow URLs

For implementation, use these endpoints:

**Authorization URL**:
```
https://twitter.com/i/oauth2/authorize
```

**Token URL**:
```
https://api.twitter.com/2/oauth2/token
```

**Scope**: 
```
tweet.read users.read offline.access
```

## Example OAuth URL
```
https://twitter.com/i/oauth2/authorize?response_type=code&client_id=YOUR_CLIENT_ID&redirect_uri=http://localhost/api/v1/auth/oauth/twitter/callback&scope=tweet.read+users.read+offline.access&state=random_state_string&code_challenge=challenge&code_challenge_method=S256
```

## Implementation Notes

### Backend Integration (FastAPI)
```python
# Add to recontact-backend.py
from authlib.integrations.fastapi_oauth2 import OAuth2AuthorizationCodeBearer

twitter_oauth = OAuth2AuthorizationCodeBearer(
    authorizationUrl="https://twitter.com/i/oauth2/authorize",
    tokenUrl="https://api.twitter.com/2/oauth2/token",
)

@app.get("/auth/twitter")
async def twitter_login():
    redirect_uri = "http://localhost/api/v1/auth/oauth/twitter/callback"
    return await twitter_oauth.authorize_redirect(request, redirect_uri)

@app.get("/api/v1/auth/oauth/twitter/callback")
async def twitter_callback(request: Request):
    token = await twitter_oauth.authorize_access_token(request)
    # Process user data and create session
    return {"access_token": token["access_token"]}
```

### Frontend Integration (React)
```typescript
// Add to recontact-frontend.tsx
const handleTwitterLogin = () => {
  window.location.href = "http://localhost:8000/auth/twitter";
};

// Add Twitter login button
<button 
  onClick={handleTwitterLogin}
  className="flex items-center justify-center w-full px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600"
>
  <Twitter className="w-5 h-5 mr-2" />
  Login with Twitter
</button>
```

## Security Considerations

1. **PKCE (Proof Key for Code Exchange)**: Implement for security
2. **State Parameter**: Always include random state for CSRF protection
3. **Secure Storage**: Store tokens securely, never in localStorage for production
4. **Rate Limiting**: Respect Twitter API rate limits
5. **HTTPS Required**: For production, use HTTPS URLs

## Troubleshooting

### Common Issues:
1. **"App is suspended"**: Ensure compliance with Twitter Terms of Service
2. **"Invalid callback URL"**: Must match exactly what's configured
3. **"Invalid client"**: Check Client ID and Secret
4. **"Scope not supported"**: Use only supported scopes

### Testing:
1. Use localhost for development
2. Test the full OAuth flow
3. Verify token exchange works
4. Test user data retrieval

## API Plan Considerations

### Free Tier Limits:
- 1,500 Tweet lookups per month
- 50,000 Tweets per month (read-only)
- 300 requests per 15 minutes

### Basic Plan ($100/month):
- 10,000 Tweet lookups per month
- 2 million Tweets per month
- Higher rate limits

## Production Deployment

When moving to production:
1. Update callback URLs to use your domain
2. Switch to HTTPS
3. Update environment variables
4. Consider upgrading API plan if needed

## Approval Process

- **Immediate**: Basic app creation
- **Review Required**: If requesting elevated access
- **Timeline**: Usually within 24-48 hours for basic apps

## Next Steps

1. Complete the manual setup using a separate browser session
2. Copy the Client ID and Client Secret
3. Test the OAuth flow with the provided code examples
4. Integrate into the recontactical platform
5. Test thoroughly before production deployment

## Support

If you encounter issues:
- Check Twitter Developer Documentation
- Review API status page
- Contact Twitter Developer Support
- Ensure compliance with Terms of Service
# LinkedIn OAuth App Setup Guide for Recontactical

## Browser Status
✅ **Firefox private window launched**: Navigate to https://www.linkedin.com/developers/

## Step-by-Step OAuth App Creation

### 1. Initial Navigation
- The browser should already be navigating to: https://www.linkedin.com/developers/
- If not loaded, manually navigate to this URL
- Log in to your LinkedIn account if prompted

### 2. Create New App
1. Click **"Create app"** button on the LinkedIn Developer portal
2. You'll be taken to the app creation form

### 3. App Configuration
Fill out the form with these exact details:

**App Name**: `recontactical by ae.ltd`

**LinkedIn Page**: 
- Associate with your company page if available
- If no company page exists, you can create one or proceed without

**Privacy Policy URL**: `http://localhost/privacy`
- This is a placeholder for development
- Will need to be updated to actual URL for production

**App Logo**: 
- Optional for now
- Can be added later

**Legal Agreement**: 
- Check the box to accept LinkedIn's Developer Agreement

### 4. App Description
```
Advanced OSINT Contact Discovery Platform - Secure social login integration for enhanced user authentication and profile data access.
```

### 5. Products Selection
1. After creating the app, you'll see the "Products" tab
2. **Request access** to: **"Sign In with LinkedIn using OpenID Connect"**
3. This is the OAuth product we need for authentication

### 6. Auth Configuration
Navigate to the **"Auth"** tab and configure:

**Authorized redirect URLs for your app**:
```
http://localhost/api/v1/auth/oauth/linkedin/callback
```

**For development, also add**:
```
http://localhost:3000/auth/linkedin/callback
http://localhost:8000/auth/linkedin/callback
```

### 7. OAuth 2.0 Scopes
Request these scopes (they may need approval):
- `openid` (for basic authentication)
- `profile` (for profile information)
- `email` (for email address)

### 8. Credentials Extraction
Once the app is created, go to the **"Auth"** tab to find:

**Client ID**: `[COPY THIS VALUE]`
**Client Secret**: `[COPY THIS VALUE]`

### 9. Environment Configuration
Add these to your `.env` file:
```bash
LINKEDIN_CLIENT_ID=[YOUR_CLIENT_ID]
LINKEDIN_CLIENT_SECRET=[YOUR_CLIENT_SECRET]
LINKEDIN_CALLBACK_URL=http://localhost/api/v1/auth/oauth/linkedin/callback
```

### 10. App Status and Verification
- **Development Mode**: App starts in development mode
- **Production**: Requires verification for production use
- **Rate Limits**: Check the "Settings" tab for current limits

## Important Notes

### Development vs Production
- **Development**: Limited to app admins and test users
- **Production**: Requires LinkedIn review process
- **Verification**: May take 7-14 days for production approval

### Security Considerations
1. **Client Secret**: Keep secure, never expose in frontend code
2. **Redirect URLs**: Must match exactly what's configured
3. **HTTPS**: Required for production (localhost OK for dev)

### Common Issues
1. **Redirect URI mismatch**: Ensure URLs match exactly
2. **Scope permissions**: Some scopes require additional approval
3. **App verification**: Production apps need LinkedIn review

### Testing OAuth Flow
Test URL format:
```
https://www.linkedin.com/oauth/v2/authorization?response_type=code&client_id=YOUR_CLIENT_ID&redirect_uri=YOUR_CALLBACK_URL&scope=openid%20profile%20email
```

## Next Steps for Integration

### Backend Integration (FastAPI)
```python
# Add to your OAuth configuration
LINKEDIN_CLIENT_ID = os.getenv("LINKEDIN_CLIENT_ID")
LINKEDIN_CLIENT_SECRET = os.getenv("LINKEDIN_CLIENT_SECRET")
LINKEDIN_CALLBACK_URL = os.getenv("LINKEDIN_CALLBACK_URL")

# OAuth endpoints
LINKEDIN_AUTH_URL = "https://www.linkedin.com/oauth/v2/authorization"
LINKEDIN_TOKEN_URL = "https://www.linkedin.com/oauth/v2/accessToken"
LINKEDIN_USER_URL = "https://api.linkedin.com/v2/userinfo"
```

### Frontend Integration (React)
```javascript
const linkedinAuthUrl = `https://www.linkedin.com/oauth/v2/authorization?response_type=code&client_id=${clientId}&redirect_uri=${encodeURIComponent(redirectUri)}&scope=openid%20profile%20email`;
```

## Documentation Screenshots
Take screenshots of:
1. ✅ App creation form
2. ✅ Successful app creation confirmation  
3. ✅ Auth tab with Client ID/Secret
4. ✅ Products tab showing approved permissions
5. ✅ App settings overview

## Troubleshooting

### If App Creation Fails
- Verify LinkedIn account is complete
- Check if company page is required
- Ensure privacy policy URL is accessible

### If OAuth Flow Fails
- Verify redirect URLs match exactly
- Check Client ID/Secret are correct
- Ensure scopes are approved

---

**Status**: Browser launched with LinkedIn Developer portal
**Next Action**: Follow this guide in the open browser window to create the OAuth app
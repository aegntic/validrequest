# GitHub OAuth Setup Instructions for recontactical

## ⚠️ CRITICAL: Use Third Separate Browser Session

**IMPORTANT**: This setup must be done in a **THIRD** browser instance, completely separate from your LinkedIn and Twitter OAuth configurations.

## Browser Session Setup

### Option 1: Different Browser
```bash
# Use Firefox if you used Chrome for others
firefox --new-instance --profile /tmp/github_oauth_profile
```

### Option 2: Chrome with Unique Profile
```bash
google-chrome --user-data-dir=/tmp/github_oauth_profile --new-window
```

### Option 3: Incognito/Private Mode
- Use a completely different browser in private/incognito mode

## Step-by-Step OAuth App Creation

### 1. Navigate to GitHub Developer Settings
- URL: `https://github.com/settings/developers`
- Click **"OAuth Apps"** in left sidebar
- Click **"New OAuth App"** button

### 2. Application Configuration

**Application name:**
```
recontactical by ae.ltd
```

**Homepage URL:**
```
http://localhost
```

**Application description:**
```
Advanced OSINT Contact Discovery Platform - Social Login Integration for secure contact research
```

**Authorization callback URL:**
```
http://localhost/api/v1/auth/oauth/github/callback
```

### 3. Security Settings
- **Application type:** Web application
- **Enable Device Flow:** No (leave unchecked)
- **Request user authorization (OAuth) in callbacks:** Yes (default)

### 4. Create and Extract Credentials

1. Click **"Register application"**
2. Handle 2FA authentication if prompted
3. Copy **Client ID** (format: `Iv1.abc123...`)
4. Click **"Generate a new client secret"**
5. **IMMEDIATELY COPY** the client secret (shown only once)

## Testing Configuration

After obtaining credentials, test the setup:

```bash
cd /home/tabs/Documents/reCONTACT
python3 github-oauth-test.py
```

## Expected OAuth Flow

1. **Authorization Request:**
   ```
   https://github.com/login/oauth/authorize?
     client_id=YOUR_CLIENT_ID&
     redirect_uri=http://localhost/api/v1/auth/oauth/github/callback&
     scope=user:email&
     state=random_state_value
   ```

2. **User Authorization:** User logs in and grants permissions

3. **Callback with Code:**
   ```
   http://localhost/api/v1/auth/oauth/github/callback?
     code=authorization_code&
     state=random_state_value
   ```

4. **Token Exchange:**
   ```bash
   curl -X POST https://github.com/login/oauth/access_token \
     -H "Accept: application/json" \
     -d "client_id=YOUR_CLIENT_ID" \
     -d "client_secret=YOUR_CLIENT_SECRET" \
     -d "code=AUTHORIZATION_CODE"
   ```

## GitHub API Scopes for recontactical

Recommended scopes for OSINT contact discovery:
- `user:email` - Access user email addresses
- `read:user` - Read user profile information
- `user:follow` - Access following/followers (for social mapping)

## Security Considerations

1. **Client Secret Storage:**
   - Store in environment variables
   - Never commit to version control
   - Use secure secret management in production

2. **State Parameter:**
   - Always include state parameter for CSRF protection
   - Use cryptographically secure random values

3. **Callback URL Validation:**
   - GitHub validates exact match of registered callback URL
   - Include full path: `/api/v1/auth/oauth/github/callback`

## Integration with reCONTACT

The OAuth credentials will be used in:
- Backend API authentication endpoints
- User profile data enrichment
- Social network mapping for OSINT research
- Contact discovery through GitHub connections

## Troubleshooting

**Common Issues:**
1. **"Application not found"** - Check Client ID format
2. **"Redirect URI mismatch"** - Verify exact callback URL match
3. **"Invalid client"** - Regenerate client secret
4. **2FA blocking** - Complete authentication in same browser session

**Debug Steps:**
1. Test with the provided Python script
2. Verify GitHub API rate limits
3. Check browser network tab for OAuth errors
4. Validate callback URL accessibility

## Next Steps

After successful OAuth app creation:
1. Store credentials securely in environment variables
2. Test OAuth flow with recontactical backend
3. Implement user profile data integration
4. Configure social network mapping features

---

**Created:** 2025-01-27  
**For:** reCONTACT OSINT Platform  
**Session:** Third Separate Browser Instance Required
# OAuth Provider Update Guide for VALID REQUEST
## Domain: validre.quest

This guide provides step-by-step instructions for updating OAuth provider configurations for the production deployment of VALID REQUEST at validre.quest.

## Prerequisites

Before updating OAuth providers, ensure you have:
- Administrative access to each OAuth provider's developer console
- The production domain (validre.quest) registered and accessible
- SSL certificates installed and working
- Access to update DNS records if needed

## 1. Google Cloud Console Configuration

### Step 1: Access Google Cloud Console
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Select your project or create a new one for VALID REQUEST
3. Navigate to "APIs & Services" > "Credentials"

### Step 2: Update OAuth 2.0 Client IDs
1. Find your existing OAuth 2.0 client ID or create a new one
2. Click on the client ID to edit
3. Update the following fields:

**Authorized JavaScript origins:**
```
https://validre.quest
https://www.validre.quest
```

**Authorized redirect URIs:**
```
https://validre.quest/auth/google/callback
https://www.validre.quest/auth/google/callback
https://validre.quest/api/v1/auth/google/callback
```

### Step 3: Update OAuth Consent Screen
1. Go to "OAuth consent screen"
2. Update the following:
   - **Application name:** VALID REQUEST
   - **Application logo:** Upload your logo (120x120px)
   - **Application home page:** https://validre.quest
   - **Application privacy policy:** https://validre.quest/privacy
   - **Application terms of service:** https://validre.quest/terms
   - **Authorized domains:** Add `validre.quest`

### Step 4: Save Credentials
1. Copy the Client ID and Client Secret
2. Update your `.env.production` file:
```bash
GOOGLE_CLIENT_ID=your_google_client_id_here
GOOGLE_CLIENT_SECRET=your_google_client_secret_here
```

## 2. GitHub OAuth App Configuration

### Step 1: Access GitHub Developer Settings
1. Go to [GitHub Developer Settings](https://github.com/settings/developers)
2. Click on "OAuth Apps"
3. Find your existing app or click "New OAuth App"

### Step 2: Update Application Settings
Fill in the following details:

**Application name:** VALID REQUEST
**Homepage URL:** https://validre.quest
**Application description:** 
```
Advanced OSINT Contact Discovery Platform - Aggregate contact information from minimal inputs with structured output and dark mode interface.
```

**Authorization callback URL:**
```
https://validre.quest/auth/github/callback
```

### Step 3: Generate Client Secret
1. Click "Generate a new client secret"
2. Copy both Client ID and Client Secret
3. Update your `.env.production` file:
```bash
GITHUB_CLIENT_ID=your_github_client_id_here
GITHUB_CLIENT_SECRET=your_github_client_secret_here
```

## 3. Supabase Configuration Updates

### Step 1: Access Supabase Dashboard
1. Go to [Supabase Dashboard](https://app.supabase.com/)
2. Select your project or create a new one
3. Navigate to "Authentication" > "Settings"

### Step 2: Update Site URL
1. In the "General" tab, update:
   - **Site URL:** https://validre.quest
   - **Additional Redirect URLs:** 
     ```
     https://validre.quest/auth/callback
     https://www.validre.quest/auth/callback
     ```

### Step 3: Configure Auth Providers
Navigate to "Authentication" > "Providers" and configure:

#### Google Provider
1. Enable Google provider
2. Enter the Google Client ID and Secret from Step 1
3. Save configuration

#### GitHub Provider  
1. Enable GitHub provider
2. Enter the GitHub Client ID and Secret from Step 2
3. Save configuration

### Step 4: Update Environment Variables
Update your `.env.production` file with Supabase credentials:
```bash
SUPABASE_URL=your_supabase_project_url
SUPABASE_ANON_KEY=your_supabase_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key
```

## 4. Additional OAuth Providers (Optional)

### LinkedIn OAuth Configuration

If you plan to integrate LinkedIn:

1. Go to [LinkedIn Developer Portal](https://www.linkedin.com/developers/)
2. Create a new app or update existing one
3. Update settings:
   - **App name:** VALID REQUEST
   - **Website URL:** https://validre.quest
   - **Redirect URLs:** https://validre.quest/auth/linkedin/callback

### Microsoft Azure AD (Optional)

For Microsoft/Azure AD integration:

1. Go to [Azure Portal](https://portal.azure.com/)
2. Navigate to "Azure Active Directory" > "App registrations"
3. Update redirect URIs:
   ```
   https://validre.quest/auth/microsoft/callback
   ```

## 5. DNS Configuration

Ensure your DNS is properly configured for validre.quest:

### A Records
```
validre.quest → Your_Server_IP
www.validre.quest → Your_Server_IP
```

### AAAA Records (if using IPv6)
```
validre.quest → Your_IPv6_Address
www.validre.quest → Your_IPv6_Address
```

### CNAME Records (Alternative to www A record)
```
www.validre.quest → validre.quest
```

## 6. SSL Certificate Verification

Before updating OAuth providers, verify SSL is working:

```bash
# Test SSL certificate
curl -I https://validre.quest

# Check certificate details
openssl s_client -connect validre.quest:443 -servername validre.quest
```

## 7. Configuration Testing Script

Create a test script to verify OAuth configurations:

```bash
#!/bin/bash
# oauth-test.sh

echo "Testing OAuth Provider Configurations..."

# Test Google OAuth
echo "Testing Google OAuth endpoint..."
curl -s "https://accounts.google.com/o/oauth2/v2/auth?client_id=$GOOGLE_CLIENT_ID&redirect_uri=https://validre.quest/auth/google/callback&response_type=code&scope=email%20profile" | grep -q "accounts.google.com" && echo "✓ Google OAuth config OK" || echo "✗ Google OAuth config failed"

# Test GitHub OAuth
echo "Testing GitHub OAuth endpoint..."
curl -s "https://github.com/login/oauth/authorize?client_id=$GITHUB_CLIENT_ID&redirect_uri=https://validre.quest/auth/github/callback" | grep -q "github.com" && echo "✓ GitHub OAuth config OK" || echo "✗ GitHub OAuth config failed"

# Test domain accessibility
echo "Testing domain accessibility..."
curl -s -o /dev/null -w "%{http_code}" https://validre.quest | grep -q "200\|301\|302" && echo "✓ Domain accessible" || echo "✗ Domain not accessible"

echo "OAuth configuration test completed"
```

## 8. Environment Variables Summary

After updating all OAuth providers, your `.env.production` should include:

```bash
# OAuth Provider Configuration
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
GITHUB_CLIENT_ID=your_github_client_id
GITHUB_CLIENT_SECRET=your_github_client_secret
LINKEDIN_CLIENT_ID=your_linkedin_client_id  # Optional
LINKEDIN_CLIENT_SECRET=your_linkedin_client_secret  # Optional

# Supabase Configuration
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your_supabase_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key

# Domain Configuration
DOMAIN=validre.quest
CORS_ORIGINS=https://validre.quest,https://www.validre.quest
```

## 9. Post-Update Verification

After updating all OAuth configurations:

1. **Test OAuth Flows:**
   ```bash
   # Navigate to your application
   curl https://validre.quest/auth/google
   curl https://validre.quest/auth/github
   ```

2. **Check Browser Console:**
   - Open browser developer tools
   - Navigate to authentication pages
   - Verify no CORS or redirect errors

3. **Test Complete Authentication Flow:**
   - Click Google/GitHub login buttons
   - Complete authentication process
   - Verify successful login and redirect

## 10. Troubleshooting Common Issues

### CORS Errors
- Verify authorized origins include both `https://validre.quest` and `https://www.validre.quest`
- Check that no trailing slashes are present in URLs

### Redirect URI Mismatch
- Ensure exact match between configured URIs and application callbacks
- Check for HTTP vs HTTPS mismatches

### SSL Certificate Issues
- Verify SSL certificate is valid and trusted
- Test with `curl -k` to isolate SSL issues

### Domain Not Accessible
- Check DNS propagation: `dig validre.quest`
- Verify server is running and accessible on ports 80/443
- Check firewall settings

## 11. Security Considerations

- **Use HTTPS everywhere** - Never use HTTP for OAuth redirects in production
- **Validate redirect URIs** - Ensure all configured URIs are legitimate
- **Rotate secrets regularly** - Update OAuth secrets periodically
- **Monitor authentication logs** - Set up logging for OAuth failures
- **Implement rate limiting** - Protect OAuth endpoints from abuse

## 12. Deployment Integration

Add OAuth configuration to your deployment process:

```bash
# In deploy-production.sh, add OAuth validation
validate_oauth_config() {
    print_status "Validating OAuth configuration..."
    
    # Check required OAuth variables
    local oauth_vars=("GOOGLE_CLIENT_ID" "GITHUB_CLIENT_ID" "SUPABASE_URL")
    for var in "${oauth_vars[@]}"; do
        if ! grep -q "^$var=" ".env.production"; then
            print_error "OAuth variable not found: $var"
            exit 1
        fi
    done
    
    print_status "OAuth configuration validated"
}
```

This completes the OAuth provider update guide for VALID REQUEST at validre.quest. Make sure to test all authentication flows thoroughly before going live with the production deployment.
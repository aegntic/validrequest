# 🔐 OAuth Setup Master Guide for Recontactical Platform

## 📋 Overview

This comprehensive guide will help you set up OAuth authentication for the recontactical platform across all major providers: **Google**, **GitHub**, **LinkedIn**, and **Twitter/X**.

## 🎯 Current Status

```bash
# Quick status check
./check-oauth-status.sh
```

**Current Configuration**: 0 out of 4 providers configured (using placeholder values)

## 🚀 Complete Setup Process

### Phase 1: Provider Setup (Manual)
Follow the detailed instructions in `oauth-setup-guide.md` to create OAuth applications for each provider.

### Phase 2: Credential Configuration (Semi-Automated)
Use the interactive script to securely update your credentials:

```bash
./update-oauth-credentials.sh
```

### Phase 3: Testing & Validation (Automated)
Test your complete OAuth setup:

```bash
python3 test-oauth-setup.py
```

## 📁 File Structure

```
reCONTACT/
├── oauth-setup-guide.md          # Detailed manual setup instructions
├── update-oauth-credentials.sh   # Interactive credential updater
├── test-oauth-setup.py           # Comprehensive OAuth testing
├── check-oauth-status.sh         # Quick status checker
├── OAUTH-SETUP-README.md         # This master guide
└── .env                          # Environment configuration
```

## 🔧 Scripts Overview

### 1. `check-oauth-status.sh`
**Purpose**: Quick OAuth configuration status check
**Usage**: `./check-oauth-status.sh`
**Output**: Current provider configuration status and next steps

### 2. `oauth-setup-guide.md`
**Purpose**: Step-by-step manual setup instructions for each provider
**Content**: 
- Google Cloud Console setup
- GitHub OAuth app creation
- LinkedIn developer app configuration
- Twitter developer portal setup
- Callback URLs and security settings

### 3. `update-oauth-credentials.sh`
**Purpose**: Interactive script to securely update OAuth credentials
**Features**:
- Backup creation before changes
- Secure credential input
- Validation of entered values
- Summary of configured providers

### 4. `test-oauth-setup.py`
**Purpose**: Comprehensive OAuth testing and validation
**Tests**:
- Environment configuration validation
- API health checks
- OAuth provider endpoint testing
- OAuth redirect URL validation
- Detailed test reporting

## 🎯 Step-by-Step Execution

### Step 1: Check Current Status
```bash
./check-oauth-status.sh
```

### Step 2: Follow Setup Guide
Open and follow: `oauth-setup-guide.md`

For each provider, you'll need to:
1. Create OAuth application
2. Configure callback URLs
3. Copy Client ID and Client Secret

### Step 3: Update Credentials
```bash
./update-oauth-credentials.sh
```

This will prompt you for each provider's credentials and securely update your `.env` file.

### Step 4: Test Configuration
```bash
python3 test-oauth-setup.py
```

This will run comprehensive tests and provide a detailed report.

### Step 5: Start Application
```bash
docker-compose up -d
```

### Step 6: Test in Browser
Visit: `http://localhost` and test OAuth login buttons

## 🔒 Security Best Practices

### ✅ Do's
- ✅ Use strong, unique client secrets
- ✅ Keep credentials in environment variables only
- ✅ Never commit credentials to version control
- ✅ Regularly rotate OAuth secrets
- ✅ Use HTTPS in production
- ✅ Monitor OAuth usage in provider consoles

### ❌ Don'ts
- ❌ Never hardcode credentials in source code
- ❌ Don't share OAuth secrets in chat/email
- ❌ Don't use development credentials in production
- ❌ Don't ignore OAuth error logs
- ❌ Don't skip callback URL validation

## 🌐 Callback URLs Reference

| Provider | Development Callback URL |
|----------|-------------------------|
| Google   | `http://localhost/api/v1/auth/oauth/google/callback` |
| GitHub   | `http://localhost/api/v1/auth/oauth/github/callback` |
| LinkedIn | `http://localhost/api/v1/auth/oauth/linkedin/callback` |
| Twitter  | `http://localhost/api/v1/auth/oauth/twitter/callback` |

## 📊 Expected Test Results

After successful setup, `test-oauth-setup.py` should show:

```
✅ Google: Configured ✓
✅ GitHub: Configured ✓  
✅ LinkedIn: Configured ✓
✅ Twitter: Configured ✓

🎉 All 4 OAuth providers are fully configured!
```

## 🐛 Troubleshooting

### Common Issues:

1. **"Redirect URI mismatch"**
   - Ensure callback URLs in provider console exactly match your configuration
   - Check for extra slashes or different protocols (http vs https)

2. **"Invalid client credentials"**
   - Verify Client ID and Client Secret are correctly copied
   - Check for extra spaces or missing characters

3. **"CORS errors"**
   - Verify authorized origins in provider console
   - Check that frontend URL matches provider configuration

4. **"API not responding"**
   - Ensure Docker containers are running: `docker-compose ps`
   - Check API health: `curl http://localhost/api/health`

### Debug Commands:
```bash
# Check container status
docker-compose ps

# View API logs
docker-compose logs -f backend

# Test API health
curl http://localhost/api/health

# Test OAuth providers endpoint
curl http://localhost/api/v1/auth/oauth/providers
```

## 🚀 Production Deployment

When moving to production:

1. **Update callback URLs** in all provider consoles to use production domain
2. **Update environment variables**:
   ```env
   FRONTEND_URL=https://yourdomain.com
   REACT_APP_API_URL=https://yourdomain.com/api
   ```
3. **Enable HTTPS** and update security settings
4. **Test all OAuth flows** in production environment

## 📞 Support

If you encounter issues:

1. Check the troubleshooting section above
2. Run the test script for detailed diagnostics
3. Review application logs for specific error messages
4. Verify provider console settings match exactly

## 🎉 Success Criteria

Your OAuth setup is complete when:

- ✅ All 4 providers show "Configured ✓" in status check
- ✅ Test script passes all validations
- ✅ Application starts without OAuth errors
- ✅ Users can successfully log in with any provider
- ✅ OAuth tokens are properly stored and validated

---

**Created for recontactical by ae.ltd** - Advanced OSINT Contact Discovery Platform

*Keep this documentation updated as you add more OAuth providers or modify the authentication flow.*
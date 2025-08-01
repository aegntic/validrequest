# 🔐 Supabase OAuth "deleted_client" Error Fix

## 🚨 Problem
You're getting "Error 401: deleted_client" when trying to authenticate via OAuth providers in your reCONTACT application using Supabase.

## 🔍 Root Cause
The error indicates that OAuth applications configured in Supabase are pointing to deleted or invalid client configurations on the provider side (Google, GitHub, LinkedIn).

## ✅ Your Current Supabase Setup
- **Supabase URL**: `https://ydzspkchmpfmyofrgwqz.supabase.co`
- **OAuth Endpoints Working**: ✅ All providers (Google, GitHub, LinkedIn) return authorization URLs
- **Backend Integration**: ✅ Complete with proper token handling

## 🛠️ Solution Steps

### Step 1: Access Your Supabase Dashboard
1. Go to: https://supabase.com/dashboard
2. Navigate to your project: `ydzspkchmpfmyofrgwqz`
3. Click on **Authentication** → **Providers**

### Step 2: Check Provider Status
For each provider (Google, GitHub, LinkedIn), verify:
- ✅ **Enabled**: Toggle should be ON
- ❌ **Client ID/Secret**: Likely pointing to deleted OAuth apps
- ❌ **Redirect URLs**: Must match exactly

### Step 3: Fix Each Provider

#### 🔴 Google OAuth Fix
1. **In Google Cloud Console** (https://console.cloud.google.com/):
   - Go to **APIs & Services** → **Credentials**
   - Create new **OAuth 2.0 Client ID**
   - **Application type**: Web application
   - **Name**: recontactical-supabase
   - **Authorized redirect URIs**: 
     ```
     https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback
     ```

2. **In Supabase Dashboard**:
   - Paste new **Client ID** and **Client Secret**
   - Save configuration

#### 🔴 GitHub OAuth Fix
1. **In GitHub** (https://github.com/settings/developers):
   - Click **New OAuth App**
   - **Application name**: recontactical-supabase
   - **Homepage URL**: http://localhost
   - **Authorization callback URL**: 
     ```
     https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback
     ```

2. **In Supabase Dashboard**:
   - Update **Client ID** and **Client Secret**
   - Save configuration

#### 🔴 LinkedIn OAuth Fix
1. **In LinkedIn Developer Portal** (https://www.linkedin.com/developers/apps):
   - Create new app or update existing
   - **Redirect URLs**: Add
     ```
     https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback
     ```

2. **In Supabase Dashboard**:
   - Update **Client ID** and **Client Secret**
   - Save configuration

### Step 4: Test the Fix

#### Method 1: Direct URL Test
Visit: https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/authorize?provider=google&redirect_to=http://localhost

#### Method 2: API Test
```bash
curl -s -X POST "http://localhost/api/v1/supabase/oauth/google"
```
Then visit the returned URL.

### Step 5: Update Frontend Integration

Ensure your frontend auth flow uses these endpoints:
```javascript
// Get OAuth URL
const response = await fetch('/api/v1/supabase/oauth/google', {
  method: 'POST'
});
const { url } = await response.json();

// Redirect user to OAuth
window.location.href = url;
```

## 🎯 Quick Fix Commands

After updating Supabase providers, restart your backend:
```bash
cd /home/tabs/Documents/reCONTACT
docker compose restart backend
```

## 🔧 Troubleshooting

### Error Persists?
1. **Check callback URLs match exactly**
2. **Verify OAuth apps aren't in "development" mode**
3. **Ensure domains are authorized in provider settings**

### Need Service Role Key?
If you need admin access, add to `.env`:
```bash
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key_here
```

## 📋 Verification Checklist
- [ ] Supabase providers all show "Enabled"
- [ ] OAuth apps exist in each provider console
- [ ] Callback URLs match exactly
- [ ] No "deleted_client" error when clicking auth
- [ ] Users can successfully authenticate

## 🚀 Next Steps
Once OAuth is working:
1. Test full authentication flow
2. Verify user profiles are created
3. Ensure protected routes work with JWT tokens

---
**Status**: Ready to fix OAuth provider configurations in Supabase dashboard
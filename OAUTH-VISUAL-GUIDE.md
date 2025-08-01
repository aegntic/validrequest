# 🎯 OAuth Visual Setup Guide - Quick Reference

## Current Status
You have 4 Chrome incognito windows open, each logged into a different OAuth provider.

## 🔵 Window 1: Google Cloud Console

### Current Screen: Welcome to Google Cloud
**What to do:**
1. Click the **blue "Create a Google Cloud Project"** button
2. If prompted, accept terms and continue
3. Project name: `recontactical-oauth`
4. Once project is created, navigate to **APIs & Services** → **Credentials**
5. Click **+ CREATE CREDENTIALS** → **OAuth client ID**
6. Configure:
   - Application type: **Web application**
   - Name: `recontactical-web-client`
   - Authorized JavaScript origins: `http://localhost`
   - Authorized redirect URIs: `http://localhost/api/v1/auth/oauth/google/callback`
7. Click **CREATE** and copy the credentials

---

## 🐙 Window 2: GitHub Developer Settings

### What to do:
1. Navigate to **Settings** → **Developer settings** → **OAuth Apps**
2. Click **New OAuth App** button
3. Fill out:
   - Application name: `recontactical by ae.ltd`
   - Homepage URL: `http://localhost`
   - Application description: `Advanced OSINT Contact Discovery Platform - Social Login Integration`
   - Authorization callback URL: `http://localhost/api/v1/auth/oauth/github/callback`
4. Click **Register application**
5. Click **Generate a new client secret**
6. Copy both Client ID and Client Secret

---

## 🔷 Window 3: LinkedIn Developers

### What to do:
1. Click **Create app** button
2. Fill out:
   - App name: `recontactical by ae.ltd`
   - LinkedIn Page: Select existing or create new
   - Privacy policy URL: `http://localhost/privacy`
   - App logo: Skip (optional)
3. Click **Create app**
4. Go to **Auth** tab
5. Add OAuth 2.0 redirect URL: `http://localhost/api/v1/auth/oauth/linkedin/callback`
6. Go to **Products** tab
7. Request access to **Sign In with LinkedIn using OpenID Connect**
8. Copy Client ID and Client Secret from **Auth** tab

---

## 🐦 Window 4: Twitter Developer Portal

### What to do:
1. Create a **New Project** (if needed)
2. Create a **New App** in the project
3. Configure:
   - App name: `recontactical by ae.ltd`
   - App type: **Web App, Automated App or Bot**
   - Callback URLs: `http://localhost/api/v1/auth/oauth/twitter/callback`
   - Website URL: `http://localhost`
4. Click **Save**
5. Go to **Keys and tokens** tab
6. Under **OAuth 2.0 Client ID and Client Secret**, click **Generate**
7. Copy the credentials

---

## 🚀 Quick Automation

Once you're ready, run the interactive setup script:

```bash
cd /home/tabs/Documents/reCONTACT
./oauth-interactive-setup.sh
```

This will guide you through each provider and automatically update your `.env` file!
# Manual Worker Deployment Guide

Since Cloudflare's CSP blocks automation scripts, here's the manual process:

## Step 1: Create the Worker

1. You're already at https://dash.cloudflare.com
2. Click on "Workers & Pages" in the left sidebar
3. Click "Create application"
4. Select "Create Worker"
5. Name it: `recontact-api`
6. Click "Deploy"

## Step 2: Edit the Worker Code

1. After creation, click "Edit code" or "Quick edit"
2. Delete all the default code
3. Copy ALL the code from: `workers/api/src/index.js`
4. Paste it into the editor
5. Click "Save and deploy"

## Step 3: Copy Your Worker URL

Your worker URL will be shown, it looks like:
```
https://recontact-api.{your-subdomain}.workers.dev
```

Copy this URL - you'll need it!

## Step 4: Add Environment Variables

1. Go to your Worker's Settings tab
2. Click on "Variables"
3. Add these as Encrypted environment variables:

```
SUPABASE_URL = https://giuyocjmgwzfbkammehu.supabase.co
SUPABASE_ANON_KEY = [Get from Supabase - see below]
SUPABASE_SERVICE_KEY = [Get from Supabase - see below]
```

To get Supabase keys:
1. Go to: https://supabase.com/dashboard/project/giuyocjmgwzfbkammehu/settings/api
2. Copy the `anon` public key
3. Copy the `service_role` secret key

## Step 5: Update Frontend Connection

Edit `frontend/.env`:
```
REACT_APP_API_URL=https://recontact-api.{your-subdomain}.workers.dev
```

## Step 6: Rebuild and Redeploy Frontend

```bash
cd frontend
DISABLE_ESLINT_PLUGIN=true CI=false npm run build

cd ..
CLOUDFLARE_ACCOUNT_ID=548a933e3812ca9cd840b787ca7e1eb1 \
npx wrangler pages deploy frontend/build --project-name=recontact --commit-dirty=true
```

## Step 7: Set Up Database

1. Go to: https://supabase.com/dashboard/project/giuyocjmgwzfbkammehu/sql/new
2. Copy ALL content from `supabase/schema.sql`
3. Paste and click "RUN"

## Testing

Once everything is connected:

```bash
# Test API health
curl https://recontact-api.{your-subdomain}.workers.dev/health

# Test search functionality
curl -X POST https://recontact-api.{your-subdomain}.workers.dev/api/search \
  -H "Content-Type: application/json" \
  -d '{"query": "test@example.com", "deep_search": false}'
```

## Current Status
- ✅ Frontend: Live at https://recontact.pages.dev
- ⏳ Backend: Ready to deploy manually
- ⏳ Connection: Needs API URL configuration

Follow these steps and your OSINT platform will be fully operational!
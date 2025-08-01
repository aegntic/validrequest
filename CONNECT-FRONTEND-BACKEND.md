# How to Connect Frontend and Backend

## Current Status
- ✅ Frontend: Live at https://recontact.pages.dev
- ❌ Backend: Not deployed (needs Cloudflare API token)
- ❌ Connection: Not established

## Steps to Connect Them

### 1. Deploy the API Worker

#### Option A: Via Cloudflare Dashboard (Easier)
1. Go to https://dash.cloudflare.com
2. Navigate to "Workers & Pages" → "Create application" → "Create Worker"
3. Name it: `recontact-api`
4. Delete the default code and paste the content from `workers/api/src/index.js`
5. Click "Save and Deploy"
6. Note the URL (will be like: `https://recontact-api.{your-subdomain}.workers.dev`)

#### Option B: Via CLI (Needs API Token)
1. Get API token: https://dash.cloudflare.com/profile/api-tokens
2. Create token with "Edit Workers" permissions
3. Run:
   ```bash
   cd workers/api
   export CLOUDFLARE_API_TOKEN=your-token-here
   export CLOUDFLARE_ACCOUNT_ID=548a933e3812ca9cd840b787ca7e1eb1
   npx wrangler deploy
   ```

### 2. Add Environment Variables to Worker

In Cloudflare Dashboard:
1. Go to your Worker → Settings → Variables
2. Add these secrets:
   - `SUPABASE_URL`: https://giuyocjmgwzfbkammehu.supabase.co
   - `SUPABASE_ANON_KEY`: (get from Supabase dashboard)
   - `SUPABASE_SERVICE_KEY`: (get from Supabase dashboard)

### 3. Update Frontend Configuration

1. Edit `frontend/.env`:
   ```
   REACT_APP_API_URL=https://recontact-api.{your-subdomain}.workers.dev
   ```

2. Rebuild frontend:
   ```bash
   cd frontend
   DISABLE_ESLINT_PLUGIN=true CI=false npm run build
   ```

3. Redeploy to Cloudflare Pages:
   ```bash
   cd ..
   CLOUDFLARE_ACCOUNT_ID=548a933e3812ca9cd840b787ca7e1eb1 \
   npx wrangler pages deploy frontend/build --project-name=recontact --commit-dirty=true
   ```

### 4. Set Up Supabase Database

1. Go to https://supabase.com/dashboard/project/giuyocjmgwzfbkammehu/sql/new
2. Copy and run the SQL from `supabase/schema.sql`
3. Get your keys from Settings → API

## Testing the Connection

Once both are deployed and connected:

```bash
# Test API directly
curl https://recontact-api.{your-subdomain}.workers.dev/health

# Test search
curl -X POST https://recontact-api.{your-subdomain}.workers.dev/api/search \
  -H "Content-Type: application/json" \
  -d '{"query": "john.doe@example.com", "deep_search": false}'
```

## Summary

Right now:
- Frontend is live but can't search (no backend)
- Backend code is ready but not deployed
- They need to be connected via REACT_APP_API_URL

The frontend will show the UI but searches will fail until the backend is deployed and connected.
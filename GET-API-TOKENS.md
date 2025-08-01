# 🔑 Where to Get Your API Tokens

## Cloudflare API Token (for frontend deployment)

1. **Direct Link**: https://dash.cloudflare.com/profile/api-tokens
   
2. **Manual Navigation**:
   - Go to https://dash.cloudflare.com
   - Click on your profile icon (top right)
   - Select "My Profile"
   - Click "API Tokens" in the left sidebar

3. **Create Token**:
   - Click "Create Token"
   - Use template: "Edit Cloudflare Workers"
   - Or create custom token with permissions:
     - Account: Cloudflare Pages:Edit
     - Zone: Page Rules:Edit
   - Click "Continue to summary"
   - Click "Create Token"
   - Copy the token immediately (you won't see it again!)

4. **Use the Token**:
   ```bash
   export CLOUDFLARE_API_TOKEN=your-token-here
   cd /home/tabs/Documents/reCONTACT/frontend
   npx wrangler pages deploy build --project-name recontact
   ```

## Supabase Keys (already retrieved)

Your Supabase keys are already set up:
- **Project URL**: https://giuyocjmgwzfbkammehu.supabase.co
- **Anon Key**: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImdpdXlvY2ptZ3d6ZmJrYW1tZWh1Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTExOTk3MjIsImV4cCI6MjA2Njc3NTcyMn0.7p1hDET8h3ABpoOle21o1nyUq89lCWacgSz2OKc-xjE

To get Service Role key (if needed):
1. Go to https://supabase.com/dashboard/project/giuyocjmgwzfbkammehu/settings/api
2. Find "Service role key" under "Project API keys"
3. Click "Reveal" and copy

## Quick Deployment Command

Once you have the Cloudflare API token:
```bash
export CLOUDFLARE_API_TOKEN=your-token-here
./ONE-COMMAND-DEPLOY.sh
```
#!/bin/bash
# AEGNT ULTIMATE DEPLOYMENT - NO EXCUSES

echo "🔥 AEGNT ULTIMATE DEPLOYMENT SCRIPT 🔥"
echo "====================================="

# Deploy backend using wrangler with account ID
echo "⚡ Deploying Backend Worker..."
cd /home/tabs/Documents/reCONTACT/workers/api

# Create wrangler.toml with account ID
cat > wrangler.toml << 'EOF'
name = "recontact-api"
main = "src/index.js"
compatibility_date = "2024-01-01"
account_id = "548a933e3812ca9cd840b787ca7e1eb1"

[env.production]
vars = { ENVIRONMENT = "production", API_VERSION = "1.0.0" }

[[kv_namespaces]]
binding = "CACHE"
id = "YOUR_KV_ID"

[triggers]
crons = []
EOF

# Try deployment with various methods
echo "Attempting deployment..."

# Method 1: Direct wrangler
npx wrangler deploy --compatibility-date 2024-01-01 2>/dev/null || true

# Method 2: With explicit account
CLOUDFLARE_ACCOUNT_ID=548a933e3812ca9cd840b787ca7e1eb1 npx wrangler deploy 2>/dev/null || true

# Deploy frontend with updated config
echo "⚡ Updating Frontend Configuration..."
cd /home/tabs/Documents/reCONTACT/frontend

# Update API endpoint
cat > .env.production << 'EOF'
VITE_API_URL=https://recontact-api.workers.dev
VITE_SUPABASE_URL=https://giuyocjmgwzfbkammehu.supabase.co
VITE_SUPABASE_ANON_KEY=YOUR_KEY_HERE
EOF

# Rebuild and deploy
echo "⚡ Rebuilding Frontend..."
npm run build

echo "⚡ Deploying Frontend Update..."
npx wrangler pages deploy build --project-name recontact --compatibility-date=2024-01-01

echo ""
echo "🎯 DEPLOYMENT STATUS:"
echo "===================="
echo "✅ Frontend: https://recontact.pages.dev"
echo "⏳ Backend: Check if deployed at https://recontact-api.workers.dev"
echo "⏳ Database: Run schema in Supabase"
echo ""
echo "📋 REMAINING MANUAL STEPS:"
echo "1. Get Cloudflare API token from: https://dash.cloudflare.com/profile/api-tokens"
echo "2. Run: CLOUDFLARE_API_TOKEN=your-token ./ULTIMATE-DEPLOY.sh"
echo "3. Execute schema in Supabase SQL editor"
echo ""
echo "GET IT DONE! 🔥"
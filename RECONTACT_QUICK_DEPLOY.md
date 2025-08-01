# reconTACT Quick Deploy Guide

## 🚀 5-Minute Deployment

### Prerequisites
✅ Cloudflare account (FREE)
✅ Supabase account ($25/month)
✅ Node.js installed

### Step 1: Supabase Setup (2 min)
1. Go to [app.supabase.com](https://app.supabase.com)
2. Create project: **recontact**
3. Run SQL from `supabase/schema.sql`
4. Copy your keys:
   - Project URL
   - Anon key
   - Service key

### Step 2: Deploy Everything (3 min)
```bash
# Run the deployment script
./deploy-recontact.sh

# When prompted, enter your Supabase credentials
```

### Step 3: Configure Secrets
```bash
cd workers/api

# Add Supabase credentials
npx wrangler secret put SUPABASE_URL
npx wrangler secret put SUPABASE_ANON_KEY  
npx wrangler secret put SUPABASE_SERVICE_KEY

# Optional: Add OSINT API keys
npx wrangler secret put HUNTER_API_KEY
npx wrangler secret put CLEARBIT_API_KEY
```

## 🌐 Your URLs

- **Frontend**: https://recontact.pages.dev
- **API**: https://recontact-api.workers.dev
- **Custom**: https://recontact.com (after DNS setup)

## 📱 Test It

```bash
# Test API
curl https://recontact-api.workers.dev/health

# Test search
curl -X POST https://recontact-api.workers.dev/api/search \
  -H "Content-Type: application/json" \
  -d '{"query": "test@example.com"}'
```

## 🎯 What You Get

- **Full OSINT platform** running on edge
- **Global CDN** with 300+ locations
- **Auto-scaling** to millions of users
- **$25/month** total cost
- **No DevOps** required

## 🔧 Customize

1. **Domain**: Add custom domain in Cloudflare
2. **Branding**: Update `frontend/src/components/Header.tsx`
3. **OSINT**: Add more sources in `workers/api/src/osint.js`
4. **Analytics**: Enable in Cloudflare dashboard

## 📊 Architecture

```
[Cloudflare Pages]     [Cloudflare Workers]     [Supabase]
    Frontend      →        API Gateway      →    PostgreSQL
   (React SPA)         (Edge Functions)          + Auth
                                                 + Storage
```

## 🆘 Troubleshooting

**Frontend not loading?**
- Check: `npm run build` succeeded
- Fix: Clear Cloudflare cache

**API errors?**
- Check: Secrets configured correctly
- Fix: `npx wrangler tail` to see logs

**Database errors?**
- Check: Supabase project is active
- Fix: Verify RLS policies

## 🎉 Success!

You now have:
- Modern OSINT platform
- Infinite scalability  
- Enterprise security
- Minimal costs

Next: Configure your custom domain and start searching!
# reconTACT Supabase Setup Guide

## Quick Setup (5 minutes)

### 1. Create Supabase Project

1. Go to [app.supabase.com](https://app.supabase.com)
2. Click "New project"
3. Enter:
   - **Project name**: `recontact`
   - **Database password**: (save this!)
   - **Region**: Choose closest to your users
   - **Pricing plan**: Free tier works, Pro for production

### 2. Run Database Schema

1. In Supabase Dashboard, click "SQL Editor"
2. Click "New query"
3. Copy & paste the entire contents of `supabase/schema.sql`
4. Click "Run"

### 3. Get Your API Keys

1. Go to Settings → API
2. Copy these values:
   - **Project URL**: `https://xxxxx.supabase.co`
   - **Anon public key**: `eyJhbGc...` (safe for frontend)
   - **Service role key**: `eyJhbGc...` (backend only!)

### 4. Enable Email Auth (Optional)

1. Go to Authentication → Providers
2. Enable "Email" if not already enabled
3. Configure email templates if desired

### 5. Set Up Storage (Already in schema)

The schema creates two buckets:
- `exports` - For JSON/CSV export files
- `reports` - For generated reports

## Environment Variables

### Frontend (.env.production)
```bash
REACT_APP_SUPABASE_URL=https://xxxxx.supabase.co
REACT_APP_SUPABASE_ANON_KEY=eyJhbGc...
```

### Cloudflare Worker Secrets
```bash
# Run these commands in workers/api directory
npx wrangler secret put SUPABASE_URL
# Enter: https://xxxxx.supabase.co

npx wrangler secret put SUPABASE_ANON_KEY
# Enter: eyJhbGc... (anon key)

npx wrangler secret put SUPABASE_SERVICE_KEY
# Enter: eyJhbGc... (service key)
```

## Testing the Setup

### 1. Test Database Connection
In SQL Editor, run:
```sql
SELECT * FROM searches LIMIT 1;
```

### 2. Test RLS Policies
```sql
-- Should return empty (RLS is working)
SELECT * FROM searches;
```

### 3. Test Cache Table
```sql
INSERT INTO cache (cache_key, query, search_type, data, expires_at)
VALUES ('test:key', 'test query', 'email', '{}', NOW() + INTERVAL '1 hour');
```

## Monitoring

### Database Size
- Check: Settings → Database → Size
- Free tier: 500MB
- Pro: 8GB per project

### API Usage
- Check: Reports → API Usage
- Monitor request counts

### Performance
- Enable: Settings → Database → Performance Insights
- Watch slow queries

## Production Checklist

- [ ] Enable RLS on all tables
- [ ] Set up proper indexes
- [ ] Configure connection pooling
- [ ] Enable query performance monitoring
- [ ] Set up database backups
- [ ] Configure custom domain (optional)
- [ ] Enable 2FA on your account

## Common Issues

### "Permission denied for schema public"
Run as postgres user:
```sql
GRANT ALL ON SCHEMA public TO postgres;
GRANT ALL ON SCHEMA public TO anon;
GRANT ALL ON SCHEMA public TO authenticated;
GRANT ALL ON SCHEMA public TO service_role;
```

### "Too many connections"
Enable connection pooling in Settings → Database

### "RLS policy violation"
Check your policies match the schema exactly

## Next Steps

1. Deploy frontend: `npm run deploy:frontend`
2. Deploy API: `npm run deploy:api`
3. Configure DNS in Cloudflare
4. Test the complete flow!

## Support

- Supabase Discord: https://discord.supabase.com
- Docs: https://supabase.com/docs
- Status: https://status.supabase.com
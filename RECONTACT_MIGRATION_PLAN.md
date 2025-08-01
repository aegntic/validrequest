# reconTACT Migration Plan
## Supabase + Cloudflare Deployment

### Phase 1: Supabase Setup (Database & Auth)

1. **Create Supabase Project**
   ```bash
   # Project name: recontact
   # Region: Choose closest to you
   ```

2. **Database Schema**
   ```sql
   -- Users table (handled by Supabase Auth)
   
   -- Search history
   CREATE TABLE searches (
     id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
     user_id UUID REFERENCES auth.users(id),
     query TEXT NOT NULL,
     search_type TEXT NOT NULL,
     results JSONB,
     confidence_score DECIMAL(3,2),
     created_at TIMESTAMPTZ DEFAULT NOW()
   );
   
   -- Cached results
   CREATE TABLE cache (
     id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
     cache_key TEXT UNIQUE NOT NULL,
     data JSONB NOT NULL,
     expires_at TIMESTAMPTZ NOT NULL,
     created_at TIMESTAMPTZ DEFAULT NOW()
   );
   
   -- Enable Row Level Security
   ALTER TABLE searches ENABLE ROW LEVEL SECURITY;
   ALTER TABLE cache ENABLE ROW LEVEL SECURITY;
   
   -- Policies
   CREATE POLICY "Users can view own searches" ON searches
     FOR SELECT USING (auth.uid() = user_id);
   
   CREATE POLICY "Users can insert own searches" ON searches
     FOR INSERT WITH CHECK (auth.uid() = user_id);
   ```

3. **Storage Buckets**
   ```sql
   -- For export files
   INSERT INTO storage.buckets (id, name, public)
   VALUES ('exports', 'exports', false);
   ```

### Phase 2: Frontend to Cloudflare Pages

1. **Update Environment Variables**
   ```javascript
   // frontend/.env.production
   REACT_APP_SUPABASE_URL=your-project.supabase.co
   REACT_APP_SUPABASE_ANON_KEY=your-anon-key
   REACT_APP_API_URL=https://api.recontact.com
   ```

2. **Build and Deploy**
   ```bash
   cd frontend
   npm run build
   npx wrangler pages deploy build/ --project-name=recontact
   ```

### Phase 3: Backend to Cloudflare Workers

**Main API Worker** (`workers/api/index.js`):
```javascript
import { createClient } from '@supabase/supabase-js';
import { Router } from 'itty-router';

const router = Router();

// Initialize Supabase
const supabase = createClient(
  SUPABASE_URL,
  SUPABASE_ANON_KEY
);

// CORS headers
const corsHeaders = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type, Authorization',
};

// Search endpoint
router.post('/api/search', async (request, env) => {
  const { query, deep_search } = await request.json();
  
  // Check cache first
  const cacheKey = `osint:${query}:${deep_search}`;
  const cached = await env.CACHE.get(cacheKey);
  
  if (cached) {
    return new Response(cached, {
      headers: { ...corsHeaders, 'Content-Type': 'application/json' }
    });
  }
  
  // Run OSINT search
  const results = await performOSINT(query, deep_search, env);
  
  // Cache results
  await env.CACHE.put(cacheKey, JSON.stringify(results), {
    expirationTtl: 3600 // 1 hour
  });
  
  // Store in Supabase
  const { data: search } = await supabase
    .from('searches')
    .insert({
      user_id: request.headers.get('user-id'),
      query,
      search_type: detectQueryType(query),
      results,
      confidence_score: results.confidence_score
    });
  
  return new Response(JSON.stringify(results), {
    headers: { ...corsHeaders, 'Content-Type': 'application/json' }
  });
});

// OSINT logic
async function performOSINT(query, deepSearch, env) {
  const results = {
    query,
    timestamp: new Date().toISOString(),
    confidence_score: 0,
    data: {}
  };
  
  // Email pattern search
  if (query.includes('@')) {
    results.data.emails = [query];
    results.confidence_score += 0.3;
  }
  
  // Use external OSINT APIs
  const [haveibeenpwned, hunter] = await Promise.all([
    fetch(`https://haveibeenpwned.com/api/v3/breachedaccount/${query}`),
    fetch(`https://api.hunter.io/v2/email-finder?domain=${extractDomain(query)}`)
  ]);
  
  // Process results...
  
  return results;
}

export default {
  fetch: router.handle,
};
```

### Phase 4: OSINT Tools Migration

**Option 1: External APIs** (Recommended)
- Hunter.io for email discovery
- Clearbit for company data
- FullContact for social profiles
- NumVerify for phone validation

**Option 2: Edge Functions**
```javascript
// Supabase Edge Function for heavy processing
import { serve } from 'https://deno.land/std@0.168.0/http/server.ts'

serve(async (req) => {
  const { query } = await req.json()
  
  // Run OSINT tools here
  const results = await runOSINTTools(query)
  
  return new Response(JSON.stringify(results))
})
```

### Phase 5: Deployment Commands

```bash
# 1. Deploy Frontend
cd frontend
npm run build
npx wrangler pages deploy build/ --project-name=recontact

# 2. Deploy API Worker
cd workers/api
npx wrangler deploy

# 3. Deploy OSINT Worker
cd workers/osint
npx wrangler deploy

# 4. Configure Custom Domain
# In Cloudflare Dashboard:
# - Add recontact.com
# - Point to Pages project
# - Add Worker routes
```

### Phase 6: Environment Setup

**Cloudflare KV Namespaces**:
```bash
wrangler kv:namespace create "CACHE"
wrangler kv:namespace create "RATE_LIMITS"
```

**Worker Environment Variables**:
```toml
# wrangler.toml
name = "recontact-api"
main = "src/index.js"
compatibility_date = "2023-12-01"

[env.production]
vars = { ENVIRONMENT = "production" }

[[kv_namespaces]]
binding = "CACHE"
id = "your-kv-namespace-id"
```

### Phase 7: Update Branding

1. **Update all references**:
   - reCONTACTICAL → reconTACT
   - Update logos/graphics
   - Update domain references

2. **New Domain Structure**:
   - recontact.com (main app)
   - api.recontact.com (API)
   - docs.recontact.com (documentation)

### Immediate Actions:

1. **Create Supabase Project** (2 min)
   - Go to app.supabase.com
   - Create new project "recontact"
   - Save credentials

2. **Deploy Frontend** (5 min)
   - Update package.json name
   - Build and deploy to Cloudflare

3. **Create Workers** (10 min)
   - Set up API structure
   - Deploy basic endpoints

Want me to start with any specific part?
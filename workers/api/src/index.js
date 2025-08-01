import { createClient } from '@supabase/supabase-js';
import { Router } from 'itty-router';
import { performOSINTSearch } from './osint';
import { rateLimit } from './middleware';

const router = Router();

// CORS headers
const corsHeaders = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type, Authorization, X-Client-IP',
};

// Handle CORS preflight
router.options('*', () => {
  return new Response(null, { headers: corsHeaders });
});

// Health check
router.get('/health', () => {
  return new Response(JSON.stringify({ 
    status: 'healthy', 
    service: 'reconTACT API',
    timestamp: new Date().toISOString() 
  }), {
    headers: { ...corsHeaders, 'Content-Type': 'application/json' }
  });
});

// Main search endpoint
router.post('/api/search', rateLimit, async (request, env, ctx) => {
  try {
    const { query, deep_search = false } = await request.json();
    
    if (!query || query.trim().length < 3) {
      return new Response(JSON.stringify({ 
        error: 'Query must be at least 3 characters' 
      }), {
        status: 400,
        headers: { ...corsHeaders, 'Content-Type': 'application/json' }
      });
    }
    
    // Initialize Supabase client
    const supabase = createClient(env.SUPABASE_URL, env.SUPABASE_ANON_KEY);
    
    // Generate cache key
    const cacheKey = `osint:${query.toLowerCase()}:${deep_search}`;
    
    // Check cache first
    const cached = await env.CACHE.get(cacheKey, 'json');
    if (cached && new Date(cached.expires_at) > new Date()) {
      // Update hit count in background
      ctx.waitUntil(
        supabase.from('cache')
          .update({ hit_count: cached.hit_count + 1 })
          .eq('cache_key', cacheKey)
      );
      
      return new Response(JSON.stringify(cached.data), {
        headers: { 
          ...corsHeaders, 
          'Content-Type': 'application/json',
          'X-Cache-Hit': 'true'
        }
      });
    }
    
    // Perform OSINT search
    const results = await performOSINTSearch(query, deep_search, env);
    
    // Store in cache (1 hour TTL)
    const cacheData = {
      cache_key: cacheKey,
      query,
      search_type: results.search_type,
      data: results,
      expires_at: new Date(Date.now() + 3600000).toISOString()
    };
    
    ctx.waitUntil(
      Promise.all([
        // Store in KV
        env.CACHE.put(cacheKey, JSON.stringify(cacheData), {
          expirationTtl: 3600
        }),
        // Store in Supabase
        supabase.from('cache')
          .upsert(cacheData, { onConflict: 'cache_key' }),
        // Log search
        supabase.from('searches').insert({
          user_id: request.headers.get('X-User-ID') || null,
          query,
          search_type: results.search_type,
          deep_search,
          results,
          confidence_score: results.confidence_score,
          ip_address: request.headers.get('CF-Connecting-IP'),
          user_agent: request.headers.get('User-Agent')
        })
      ])
    );
    
    return new Response(JSON.stringify(results), {
      headers: { 
        ...corsHeaders, 
        'Content-Type': 'application/json',
        'X-Cache-Hit': 'false'
      }
    });
    
  } catch (error) {
    console.error('Search error:', error);
    return new Response(JSON.stringify({ 
      error: 'Internal server error',
      message: error.message 
    }), {
      status: 500,
      headers: { ...corsHeaders, 'Content-Type': 'application/json' }
    });
  }
});

// Bulk search endpoint
router.post('/api/bulk-search', rateLimit, async (request, env, ctx) => {
  try {
    const { queries, deep_search = false } = await request.json();
    
    if (!Array.isArray(queries) || queries.length === 0) {
      return new Response(JSON.stringify({ 
        error: 'Queries must be a non-empty array' 
      }), {
        status: 400,
        headers: { ...corsHeaders, 'Content-Type': 'application/json' }
      });
    }
    
    if (queries.length > 50) {
      return new Response(JSON.stringify({ 
        error: 'Maximum 50 queries allowed per request' 
      }), {
        status: 400,
        headers: { ...corsHeaders, 'Content-Type': 'application/json' }
      });
    }
    
    // Process queries in parallel
    const results = await Promise.all(
      queries.map(query => performOSINTSearch(query, deep_search, env))
    );
    
    return new Response(JSON.stringify({ results }), {
      headers: { ...corsHeaders, 'Content-Type': 'application/json' }
    });
    
  } catch (error) {
    console.error('Bulk search error:', error);
    return new Response(JSON.stringify({ 
      error: 'Internal server error' 
    }), {
      status: 500,
      headers: { ...corsHeaders, 'Content-Type': 'application/json' }
    });
  }
});

// Export endpoint
router.get('/api/export/:format', async (request, env) => {
  const { format } = request.params;
  const url = new URL(request.url);
  const searchId = url.searchParams.get('id');
  
  if (!searchId) {
    return new Response(JSON.stringify({ 
      error: 'Search ID required' 
    }), {
      status: 400,
      headers: { ...corsHeaders, 'Content-Type': 'application/json' }
    });
  }
  
  // Implement export logic here
  return new Response(JSON.stringify({ 
    message: 'Export endpoint - coming soon' 
  }), {
    headers: { ...corsHeaders, 'Content-Type': 'application/json' }
  });
});

// 404 handler
router.all('*', () => {
  return new Response(JSON.stringify({ 
    error: 'Not found' 
  }), {
    status: 404,
    headers: { ...corsHeaders, 'Content-Type': 'application/json' }
  });
});

export default {
  fetch: (request, env, ctx) => router.handle(request, env, ctx)
};
// Middleware for reconTACT API

export async function rateLimit(request, env, ctx) {
  const ip = request.headers.get('CF-Connecting-IP') || 'unknown';
  const key = `rate_limit:${ip}`;
  
  // Get current count
  const current = await env.RATE_LIMITS.get(key);
  const count = current ? parseInt(current) : 0;
  
  // Check limit (100 requests per hour)
  if (count >= 100) {
    return new Response(JSON.stringify({ 
      error: 'Rate limit exceeded. Please try again later.' 
    }), {
      status: 429,
      headers: {
        'Content-Type': 'application/json',
        'X-RateLimit-Limit': '100',
        'X-RateLimit-Remaining': '0',
        'X-RateLimit-Reset': new Date(Date.now() + 3600000).toISOString()
      }
    });
  }
  
  // Increment counter
  ctx.waitUntil(
    env.RATE_LIMITS.put(key, (count + 1).toString(), {
      expirationTtl: 3600 // 1 hour
    })
  );
  
  // Add rate limit headers to request for next middleware
  request.headers.set('X-RateLimit-Current', count.toString());
}

export async function authenticate(request, env, ctx) {
  const authHeader = request.headers.get('Authorization');
  
  if (!authHeader || !authHeader.startsWith('Bearer ')) {
    // Allow anonymous requests but mark them
    request.headers.set('X-User-ID', null);
    return;
  }
  
  const token = authHeader.substring(7);
  
  try {
    // Verify with Supabase
    const { createClient } = await import('@supabase/supabase-js');
    const supabase = createClient(env.SUPABASE_URL, env.SUPABASE_ANON_KEY);
    
    const { data: { user }, error } = await supabase.auth.getUser(token);
    
    if (error || !user) {
      return new Response(JSON.stringify({ 
        error: 'Invalid authentication token' 
      }), {
        status: 401,
        headers: { 'Content-Type': 'application/json' }
      });
    }
    
    // Add user ID to request headers
    request.headers.set('X-User-ID', user.id);
    request.headers.set('X-User-Email', user.email);
    
  } catch (error) {
    console.error('Auth error:', error);
    return new Response(JSON.stringify({ 
      error: 'Authentication failed' 
    }), {
      status: 401,
      headers: { 'Content-Type': 'application/json' }
    });
  }
}

export async function validateInput(request, env, ctx) {
  const url = new URL(request.url);
  
  // Validate content type for POST/PUT requests
  if (['POST', 'PUT', 'PATCH'].includes(request.method)) {
    const contentType = request.headers.get('Content-Type');
    if (!contentType || !contentType.includes('application/json')) {
      return new Response(JSON.stringify({ 
        error: 'Content-Type must be application/json' 
      }), {
        status: 400,
        headers: { 'Content-Type': 'application/json' }
      });
    }
  }
  
  // Add request ID for tracking
  request.headers.set('X-Request-ID', crypto.randomUUID());
}

export async function logRequest(request, env, ctx, response) {
  const startTime = request.headers.get('X-Request-Start') || Date.now();
  const endTime = Date.now();
  const duration = endTime - parseInt(startTime);
  
  // Log to analytics or monitoring service
  ctx.waitUntil(
    logToAnalytics({
      timestamp: new Date().toISOString(),
      method: request.method,
      path: new URL(request.url).pathname,
      status: response.status,
      duration,
      user_id: request.headers.get('X-User-ID'),
      request_id: request.headers.get('X-Request-ID'),
      ip: request.headers.get('CF-Connecting-IP'),
      country: request.headers.get('CF-IPCountry'),
      user_agent: request.headers.get('User-Agent')
    }, env)
  );
}

async function logToAnalytics(data, env) {
  // Log to Cloudflare Analytics Engine or external service
  if (env.ANALYTICS_DATASET) {
    // Cloudflare Analytics Engine
    await env.ANALYTICS_DATASET.write(data);
  }
  
  // Also log to Supabase for persistence
  try {
    const { createClient } = await import('@supabase/supabase-js');
    const supabase = createClient(env.SUPABASE_URL, env.SUPABASE_SERVICE_KEY);
    
    await supabase.from('api_usage').insert({
      user_id: data.user_id,
      endpoint: data.path,
      method: data.method,
      status_code: data.status,
      response_time_ms: data.duration
    });
  } catch (error) {
    console.error('Analytics logging error:', error);
  }
}
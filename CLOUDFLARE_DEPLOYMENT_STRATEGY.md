# reCONTACTICAL Cloudflare Deployment Strategy

## Hybrid Architecture

### 1. Cloudflare Components
- **Frontend**: Cloudflare Pages (React app)
- **API Gateway**: Cloudflare Workers
- **CDN**: Global edge caching
- **Security**: DDoS protection, WAF

### 2. Backend Infrastructure (Required elsewhere)
- **Option A**: Railway.app
  - Docker support
  - PostgreSQL, Redis included
  - $20/month starting
  
- **Option B**: Render.com
  - Docker deployments
  - Managed PostgreSQL/Redis
  - Free tier available
  
- **Option C**: Fly.io
  - Global Docker hosting
  - Built-in Redis
  - PostgreSQL clusters

### 3. Recommended Architecture

```
[Cloudflare Pages] → [Cloudflare Workers API] → [Railway Backend]
     (React)           (Edge Functions)         (Docker Stack)
        ↓                     ↓                       ↓
   Static Assets         API Routes            OSINT Processing
                                              PostgreSQL/Redis
```

## Quick Deployment Plan

### Phase 1: Deploy Frontend to Cloudflare Pages
```bash
# Build React frontend
cd frontend
npm run build

# Deploy to Cloudflare Pages
npx wrangler pages deploy build/ --project-name=recontactical
```

### Phase 2: Create Cloudflare Worker for API Gateway
```javascript
// workers/api-gateway.js
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    
    // Proxy to backend
    if (url.pathname.startsWith('/api')) {
      const backendUrl = `${env.BACKEND_URL}${url.pathname}`;
      return fetch(backendUrl, {
        method: request.method,
        headers: request.headers,
        body: request.body
      });
    }
    
    return new Response('Not found', { status: 404 });
  }
};
```

### Phase 3: Deploy Backend to Railway
```yaml
# railway.toml
[build]
builder = "DOCKERFILE"
dockerfilePath = "./backend/Dockerfile"

[deploy]
startCommand = "docker-compose up"
healthcheckPath = "/health"
healthcheckTimeout = 300

[env]
PORT = 8000
```

## Cost Breakdown

- **Cloudflare**: 
  - Pages: Free (unlimited requests)
  - Workers: Free (100k requests/day)
  - Custom domain: Free
  
- **Railway/Render**:
  - Starting ~$20-50/month
  - Includes all services
  - Auto-scaling available

## Benefits

1. **Global Performance**: Cloudflare edge network
2. **Security**: Built-in DDoS protection
3. **Cost Effective**: Free frontend hosting
4. **Scalable**: Easy to add regions
5. **Modern Stack**: Serverless + containers

## Next Steps

1. Set up Cloudflare account
2. Deploy frontend to Pages
3. Choose backend provider
4. Configure DNS in Cloudflare
5. Set up monitoring
# CORS Configuration Guide for reCONTACT Backend

## Overview

The reCONTACT backend has been configured with a comprehensive CORS (Cross-Origin Resource Sharing) setup that ensures proper browser compatibility while maintaining security. This configuration supports both HTTP requests and WebSocket connections.

## Features

### 1. **Environment-based Configuration**
- Development mode: Includes common localhost ports and optional wildcard support
- Production mode: Restricts to explicitly configured origins
- Easy configuration through environment variables

### 2. **Credential Support**
- Allows cookies and authorization headers (`Access-Control-Allow-Credentials: true`)
- Essential for authenticated API requests and session management

### 3. **Comprehensive Headers**
- Supports all common HTTP methods (GET, POST, PUT, DELETE, PATCH, OPTIONS, HEAD)
- Allows necessary request headers including Authorization, Content-Type, and custom headers
- Exposes response headers for client access (rate limit info, process time, etc.)

### 4. **WebSocket Compatibility**
- Special handling for WebSocket upgrade headers
- Origin validation for WebSocket connections
- Proper error codes for rejected connections

### 5. **Preflight Optimization**
- 24-hour cache for preflight requests (`Access-Control-Max-Age: 86400`)
- Reduces unnecessary OPTIONS requests

## Configuration

### Environment Variables

Add these to your `.env` file:

```env
# CORS Configuration
# Option 1: Comma-separated values
BACKEND_CORS_ORIGINS=http://localhost:3000,http://localhost:8000,https://yourdomain.com

# Option 2: JSON array format
BACKEND_CORS_ORIGINS=["http://localhost:3000","http://localhost:8000","https://yourdomain.com"]

# Option 3: Leave empty for default development origins
BACKEND_CORS_ORIGINS=

# Additional CORS settings
CORS_ALLOW_CREDENTIALS=True
CORS_MAX_AGE=86400
```

### Default Development Origins

When `BACKEND_CORS_ORIGINS` is not set, these origins are allowed by default:

- `http://localhost` (all ports)
- `http://localhost:3000` (React dev server)
- `http://localhost:3001` (Alternative React port)
- `http://localhost:8000` (Backend API)
- `http://localhost:8080` (Alternative frontend port)
- `http://127.0.0.1` (all equivalent ports)
- `https://localhost` (all equivalent ports for HTTPS development)

In DEBUG mode, wildcard (`*`) is additionally allowed.

## Implementation Details

### Core Components

1. **`app/core/cors.py`** - CORS utility functions
   - `get_allowed_origins()` - Returns configured or default origins
   - `is_origin_allowed()` - Validates if an origin is permitted
   - `create_cors_headers()` - Generates appropriate CORS headers
   - `handle_preflight()` - Handles OPTIONS preflight requests
   - `validate_websocket_origin()` - WebSocket-specific validation

2. **`app/main.py`** - FastAPI middleware configuration
   - CORS middleware with all necessary settings
   - WebSocket origin validation middleware
   - OPTIONS route handler for preflight requests

3. **`app/api/v1/endpoints/websocket.py`** - WebSocket endpoint
   - Origin validation before accepting connections
   - Proper error codes for rejected connections

### Allowed Headers

**Request Headers:**
- Accept, Accept-Language, Content-Language, Content-Type
- Authorization, X-Requested-With, X-CSRF-Token
- X-Correlation-ID, X-Request-ID, X-API-Key
- User-Agent, Origin, Referer
- Cache-Control, Pragma, Expires
- Sec-WebSocket-* (for WebSocket upgrades)

**Response Headers (Exposed):**
- Content-Type, Content-Length
- X-Process-Time, X-Request-ID, X-Correlation-ID
- X-RateLimit-Limit, X-RateLimit-Remaining, X-RateLimit-Reset
- Location, ETag, Cache-Control, Last-Modified

## Usage Examples

### Frontend Configuration

#### React/Axios Example:
```javascript
import axios from 'axios';

const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000',
  withCredentials: true, // Important for CORS with credentials
  headers: {
    'Content-Type': 'application/json',
  },
});
```

#### WebSocket Connection:
```javascript
const token = localStorage.getItem('authToken');
const ws = new WebSocket(`ws://localhost:8000/api/v1/ws?token=${token}`);

ws.onopen = () => {
  console.log('WebSocket connected');
};

ws.onerror = (error) => {
  console.error('WebSocket error:', error);
};
```

### Testing CORS

#### Test Preflight Request:
```bash
curl -X OPTIONS http://localhost:8000/api/v1/search \
  -H "Origin: http://localhost:3000" \
  -H "Access-Control-Request-Method: POST" \
  -H "Access-Control-Request-Headers: Content-Type, Authorization" \
  -v
```

#### Test Actual Request:
```bash
curl -X POST http://localhost:8000/api/v1/search \
  -H "Origin: http://localhost:3000" \
  -H "Content-Type: application/json" \
  -d '{"query": "test@example.com"}' \
  -v
```

## Troubleshooting

### Common Issues

1. **"CORS policy: No 'Access-Control-Allow-Origin' header"**
   - Check if your origin is in the allowed list
   - Verify the backend is running and accessible
   - Check for typos in the origin URL

2. **"CORS policy: The request client is not a secure context"**
   - HTTPS origins can't access HTTP backends in production
   - Use matching protocols or configure proper SSL

3. **WebSocket connection fails with "Origin not allowed"**
   - Ensure WebSocket origin matches HTTP origin
   - Check that origin is in allowed list
   - Verify token is being sent correctly

4. **Preflight requests failing**
   - Check that OPTIONS method is handled
   - Verify all requested headers are in allow_headers
   - Check for authentication on OPTIONS routes (should be open)

### Debug Mode

To enable CORS debugging:

1. Set `DEBUG=True` in your `.env`
2. Check backend logs for CORS-related messages
3. Use browser developer tools Network tab to inspect headers

## Security Considerations

1. **Production Configuration**
   - Never use wildcard (`*`) origins in production
   - Explicitly list allowed origins
   - Use HTTPS for all production origins

2. **Credentials**
   - Only allow credentials when necessary
   - Ensure proper authentication on all endpoints
   - Use secure, httpOnly cookies for sessions

3. **WebSocket Security**
   - Always validate WebSocket origins
   - Require authentication tokens for connections
   - Implement rate limiting for WebSocket messages

## Migration from Previous Configuration

If migrating from a wildcard (`*`) configuration:

1. List all current client origins
2. Add them to `BACKEND_CORS_ORIGINS` in `.env`
3. Test each client thoroughly
4. Monitor logs for rejected origins
5. Add legitimate origins as needed

Remember: A properly configured CORS policy is essential for both security and functionality in modern web applications.
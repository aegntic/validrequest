# RECONTACTICAL by ae.ltd REMIX API Documentation

RECONTACTICAL by ae.ltd REMIX provides a comprehensive REST API for performing OSINT (Open Source Intelligence) searches across multiple platforms and data sources. This documentation covers all available endpoints, authentication methods, and usage examples.

## Base URL

```
Production: https://api.recontactical by ae.ltd.com
Development: http://localhost:8000
```

## API Version

Current API version: `v1`

All endpoints are prefixed with `/api/v1/`

## Authentication

RECONTACTICAL by ae.ltd REMIX supports two authentication methods:

### 1. JWT Bearer Token Authentication

```bash
Authorization: Bearer <jwt_token>
```

### 2. API Key Authentication

```bash
X-API-Key: <api_key>
```

## Rate Limiting

API requests are rate-limited based on your subscription tier:

- **Free Tier**: 10 requests per minute
- **Basic Tier**: 100 requests per minute  
- **Pro Tier**: 1000 requests per minute
- **Enterprise**: Custom limits

Rate limit headers are included in all responses:

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1640995200
```

## Response Format

All API responses follow a consistent JSON format:

### Success Response
```json
{
  "status": "success",
  "data": {
    // Response data
  },
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### Error Response
```json
{
  "status": "error",
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid query provided",
    "details": {}
  },
  "timestamp": "2024-01-01T00:00:00Z"
}
```

## Endpoints Overview

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/auth/login` | POST | Authenticate user and get JWT token |
| `/auth/me` | GET | Get current user information |
| `/search/search` | POST | Perform OSINT search |
| `/search/bulk-search` | POST | Perform multiple searches |
| `/search/search/{search_id}` | GET | Get search results by ID |
| `/search/export/{format}` | GET | Export search results |
| `/health` | GET | Health check endpoint |

## Quick Start Examples

### 1. Basic Email Search

```bash
curl -X POST "https://api.recontactical by ae.ltd.com/api/v1/search/search" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "john.doe@example.com",
    "sources": ["theharvester", "sherlock"]
  }'
```

### 2. Name Search with Deep Search

```bash
curl -X POST "https://api.recontactical by ae.ltd.com/api/v1/search/search" \
  -H "X-API-Key: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "John Doe",
    "sources": ["theharvester", "sherlock", "email_permutations"],
    "deep_search": true
  }'
```

### 3. Get Search Results

```bash
curl -X GET "https://api.recontactical by ae.ltd.com/api/v1/search/search/abc123def456" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### 4. Export Results as JSON

```bash
curl -X GET "https://api.recontactical by ae.ltd.com/api/v1/search/export/json?search_ids=abc123def456" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## Error Codes

| Code | Description |
|------|-------------|
| `VALIDATION_ERROR` | Request validation failed |
| `AUTHENTICATION_ERROR` | Invalid or missing authentication |
| `AUTHORIZATION_ERROR` | Insufficient permissions |
| `RATE_LIMIT_ERROR` | Rate limit exceeded |
| `NOT_FOUND_ERROR` | Requested resource not found |
| `INTERNAL_ERROR` | Server internal error |
| `OSINT_ERROR` | OSINT service error |

## WebSocket API

For real-time search updates, connect to the WebSocket endpoint:

```
wss://api.recontactical by ae.ltd.com/ws/{search_id}
```

### WebSocket Messages

#### Search Update
```json
{
  "type": "search_update",
  "search_id": "abc123def456",
  "status": "processing",
  "progress": 45,
  "message": "Processing sherlock results..."
}
```

#### Search Complete
```json
{
  "type": "search_complete",
  "search_id": "abc123def456",
  "status": "completed",
  "data": {
    // Complete search results
  }
}
```

## SDKs and Libraries

Official SDKs are available for:

- [Python](https://github.com/recontactical by ae.ltd/recontactical by ae.ltd-python)
- [JavaScript/Node.js](https://github.com/recontactical by ae.ltd/recontactical by ae.ltd-js)
- [Go](https://github.com/recontactical by ae.ltd/recontactical by ae.ltd-go)

## Support

- **Documentation**: [docs.recontactical by ae.ltd.com](https://docs.recontactical by ae.ltd.com)
- **Support Email**: support@recontactical by ae.ltd.com
- **GitHub Issues**: [github.com/recontactical by ae.ltd/recontactical by ae.ltd-remix/issues](https://github.com/recontactical by ae.ltd/recontactical by ae.ltd-remix/issues)
- **Discord Community**: [discord.gg/recontactical by ae.ltd](https://discord.gg/recontactical by ae.ltd)

## Changelog

See [CHANGELOG.md](./CHANGELOG.md) for version history and updates.
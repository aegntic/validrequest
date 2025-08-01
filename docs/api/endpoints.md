# API Endpoints Reference

## Authentication Endpoints

### POST /auth/login

Authenticate a user and receive a JWT token.

**Request Body:**
```json
{
  "username": "string",
  "password": "string"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 3600,
  "user": {
    "id": "uuid",
    "username": "string",
    "email": "string",
    "full_name": "string",
    "is_active": true,
    "rate_limit_tier": "basic"
  }
}
```

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser&password=testpass123"
```

### GET /auth/me

Get current authenticated user information.

**Headers:**
- `Authorization: Bearer <token>` OR
- `X-API-Key: <api_key>`

**Response:**
```json
{
  "id": "uuid",
  "username": "string",
  "email": "string",
  "full_name": "string",
  "is_active": true,
  "rate_limit_tier": "basic",
  "created_at": "2024-01-01T00:00:00Z"
}
```

## Search Endpoints

### POST /search/search

Perform an OSINT search for contact information.

**Request Body:**
```json
{
  "query": "string",          // Required: Search query
  "sources": ["string"],      // Optional: Sources to use
  "force_refresh": false      // Optional: Bypass cache
}
```

**Supported Query Types:**
- Email addresses: `john.doe@example.com`
- Phone numbers: `+1234567890`, `555-123-4567`
- Names: `John Doe`
- LinkedIn URLs: `https://linkedin.com/in/johndoe`
- Usernames: `johndoe123`

**Available Sources:**
- `theharvester`: Email and domain enumeration
- `sherlock`: Username search across platforms
- `email_permutations`: Generate possible email addresses

**Response:**
```json
{
  "search_id": "abc123def456",
  "query": "john.doe@example.com",
  "status": "processing",
  "message": "Search initiated. Use WebSocket or poll for results.",
  "cached": false
}
```

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/search/search" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "john.doe@example.com",
    "sources": ["theharvester", "sherlock"]
  }'
```

### POST /search/bulk-search

Perform multiple OSINT searches (maximum 10 queries).

**Request Body:**
```json
{
  "queries": ["string"],      // Required: List of queries (max 10)
  "sources": ["string"],      // Optional: Sources to use
  "force_refresh": false      // Optional: Bypass cache
}
```

**Response:**
```json
[
  {
    "search_id": "abc123def456",
    "query": "first@example.com",
    "status": "processing"
  },
  {
    "search_id": "def456ghi789",
    "query": "second@example.com", 
    "status": "processing"
  }
]
```

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/search/bulk-search" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "queries": [
      "john.doe@example.com",
      "jane.smith@example.com",
      "testuser"
    ],
    "sources": ["theharvester", "sherlock"]
  }'
```

### GET /search/search/{search_id}

Get results for a specific search by ID.

**Path Parameters:**
- `search_id`: Unique search identifier

**Response:**
```json
{
  "search_id": "abc123def456",
  "query": "john.doe@example.com",
  "query_type": "email",
  "status": "completed",
  "confidence_score": 0.85,
  "timestamp": "2024-01-01T00:00:00Z",
  "results": [
    {
      "source": "theharvester",
      "emails": ["john.doe@example.com", "jdoe@example.com"],
      "hosts": ["example.com", "mail.example.com"],
      "ips": ["192.168.1.1"]
    },
    {
      "source": "sherlock",
      "profiles": [
        {
          "platform": "Twitter",
          "url": "https://twitter.com/johndoe",
          "status": "found"
        }
      ]
    }
  ],
  "summary": {
    "total_emails": 2,
    "total_profiles": 1,
    "total_hosts": 2,
    "sources_used": ["theharvester", "sherlock"]
  }
}
```

**Status Values:**
- `pending`: Search queued
- `processing`: Search in progress
- `completed`: Search finished successfully
- `failed`: Search encountered an error
- `cached`: Results returned from cache

**Example:**
```bash
curl -X GET "http://localhost:8000/api/v1/search/search/abc123def456" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### GET /search/export/{format}

Export search results in various formats.

**Path Parameters:**
- `format`: Export format (`json`, `csv`, `pdf`)

**Query Parameters:**
- `search_ids`: List of search IDs to export (optional)
- `start_date`: Filter results from date (ISO format)
- `end_date`: Filter results to date (ISO format)

**Response:**
```json
{
  "format": "json",
  "data": [
    {
      "search_id": "abc123def456",
      "query": "john.doe@example.com",
      "query_type": "email",
      "confidence_score": 0.85,
      "created_at": "2024-01-01T00:00:00Z",
      "results": [
        {
          "type": "email",
          "value": "john.doe@example.com",
          "source": "theharvester",
          "confidence": 80
        }
      ]
    }
  ],
  "filename": "recontactical_export_20240101_120000.json"
}
```

**Example:**
```bash
# Export specific searches as JSON
curl -X GET "http://localhost:8000/api/v1/search/export/json?search_ids=abc123&search_ids=def456" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Export all searches from last week as CSV
curl -X GET "http://localhost:8000/api/v1/search/export/csv?start_date=2024-01-01T00:00:00Z" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Health Check

### GET /health

Check API health status.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z",
  "version": "1.0.0",
  "dependencies": {
    "database": "healthy",
    "redis": "healthy",
    "osint_services": "healthy"
  }
}
```

**Example:**
```bash
curl -X GET "http://localhost:8000/api/v1/health"
```

## Error Responses

All error responses follow this format:

```json
{
  "detail": "Error message",
  "error_code": "ERROR_TYPE",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### Common HTTP Status Codes

- `200`: Success
- `201`: Created
- `400`: Bad Request - Invalid input
- `401`: Unauthorized - Missing or invalid authentication
- `403`: Forbidden - Insufficient permissions
- `404`: Not Found - Resource doesn't exist
- `422`: Unprocessable Entity - Validation error
- `429`: Too Many Requests - Rate limit exceeded
- `500`: Internal Server Error
- `503`: Service Unavailable

### Example Error Responses

**Validation Error (400):**
```json
{
  "detail": "Invalid query provided",
  "error_code": "VALIDATION_ERROR"
}
```

**Authentication Error (401):**
```json
{
  "detail": "Could not validate credentials",
  "error_code": "AUTHENTICATION_ERROR"
}
```

**Rate Limit Error (429):**
```json
{
  "detail": "Rate limit exceeded. Try again in 60 seconds.",
  "error_code": "RATE_LIMIT_ERROR",
  "retry_after": 60
}
```
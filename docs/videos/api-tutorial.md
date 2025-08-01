# API Walkthrough Video Guide

## Overview
Complete documentation of all recontactical API endpoints with real-world examples and best practices.

## Video Sections

### 1. API Overview (0:00-2:00)
- RESTful design principles
- Authentication (currently public)
- Rate limiting considerations
- Response format standards

### 2. Search Endpoints (2:00-8:00)

#### Basic Search
- Endpoint: `POST /api/v1/public/search`
- Query types: email, phone, name, LinkedIn
- Deep search option
- Response interpretation

#### Bulk Search
- Endpoint: `POST /api/v1/public/bulk-search`
- Batch processing up to 50 queries
- Parallel execution benefits
- Progress tracking

### 3. Export Functionality (8:00-10:00)
- JSON export format
- CSV export format
- Custom formatting options
- Streaming large datasets

### 4. WebSocket Integration (10:00-12:00)
- Real-time search updates
- Connection establishment
- Message format
- Error handling

## Code Examples

### Basic Search
```python
import requests

response = requests.post(
    "http://localhost/api/v1/public/search",
    json={
        "query": "john.doe@example.com",
        "deep_search": True
    }
)

result = response.json()
print(f"Confidence: {result['confidence_score']}%")
```

### WebSocket Connection
```javascript
const ws = new WebSocket('ws://localhost/ws');

ws.on('message', (data) => {
    const update = JSON.parse(data);
    console.log(`Progress: ${update.progress}%`);
});
```

## Best Practices

1. **Caching**: Results are cached for 1 hour
2. **Rate Limiting**: Keep requests under 100/minute
3. **Error Handling**: Always check response status
4. **Bulk Operations**: Use bulk endpoint for multiple queries

## Next Videos
- [Architecture Deep Dive](architecture.md) - Understand the backend
- [Adding OSINT Sources](adding-sources.md) - Extend functionality
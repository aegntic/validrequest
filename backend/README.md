# VALID REQUEST Backend
### reCONTACT // reCONNECT
**Advanced OSINT Contact Discovery Platform by ae.ltd**

FastAPI-based backend for the enterprise-grade OSINT intelligence platform.

## Features

- **OSINT Integration**: Aggregates data from TheHarvester, Sherlock, and custom algorithms
- **Real-time Updates**: WebSocket support for live search progress
- **Caching**: Redis-based caching for improved performance
- **Authentication**: JWT-based auth with API key support
- **Rate Limiting**: Tiered rate limits (free, basic, premium)
- **Export Options**: JSON, CSV, PDF export formats
- **Async Processing**: Full async/await support with PostgreSQL

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL with AsyncPG
- **Cache**: Redis
- **Search**: ElasticSearch (optional)
- **Auth**: JWT tokens with python-jose
- **OSINT Tools**: TheHarvester, Sherlock

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Install OSINT Tools**:
   ```bash
   # Install TheHarvester
   pip install theHarvester
   
   # Install Sherlock
   pip install sherlock-project
   ```

3. **Configure Environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

4. **Setup Database**:
   ```bash
   # Create PostgreSQL database
   createdb recontactical by ae.ltd_db
   
   # Run migrations
   alembic upgrade head
   ```

5. **Start Redis**:
   ```bash
   redis-server
   ```

6. **Run Application**:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login (returns JWT token)
- `GET /api/v1/auth/me` - Get current user
- `POST /api/v1/auth/api-keys` - Create API key
- `GET /api/v1/auth/api-keys` - List API keys
- `DELETE /api/v1/auth/api-keys/{id}` - Revoke API key

### Search
- `POST /api/v1/search/search` - Perform OSINT search
- `POST /api/v1/search/bulk-search` - Bulk search (up to 10)
- `GET /api/v1/search/search/{id}` - Get search results
- `GET /api/v1/search/export/{format}` - Export results

### Health
- `GET /api/v1/health` - Basic health check
- `GET /api/v1/health/detailed` - Detailed service status

### WebSocket
- `WS /api/v1/ws?token={jwt}` - Real-time search updates

## Authentication

Use Bearer token in Authorization header:
```
Authorization: Bearer <your-jwt-token>
```

Or use API key:
```
Authorization: Bearer rlv_<your-api-key>
```

## Rate Limits

- **Free**: 10/min, 100/hour, 500/day
- **Basic**: 30/min, 500/hour, 5000/day
- **Premium**: 60/min, 1000/hour, 10000/day

## WebSocket Usage

```javascript
const ws = new WebSocket('ws://localhost:8000/api/v1/ws?token=YOUR_JWT_TOKEN');

ws.onopen = () => {
  // Subscribe to search updates
  ws.send(JSON.stringify({
    type: 'subscribe',
    search_id: 'your-search-id'
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Search update:', data);
};
```

## Development

### Run Tests
```bash
pytest
```

### Create Migration
```bash
alembic revision --autogenerate -m "Description"
alembic upgrade head
```

### API Documentation
- Swagger UI: http://localhost:8000/api/v1/docs
- ReDoc: http://localhost:8000/api/v1/redoc

## Security Considerations

- All inputs are sanitized to prevent injection attacks
- Passwords must meet strength requirements
- Rate limiting prevents abuse
- API keys have configurable scopes
- CORS configured for production use

## License

[Your License Here]
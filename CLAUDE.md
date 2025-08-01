# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

VALID REQUEST (reCONTACT // reCONNECT) is an advanced enterprise-grade OSINT (Open Source Intelligence) contact discovery platform built as a full-stack application by ae.ltd. The system aggregates contact information from minimal inputs (name, email, phone, or LinkedIn URL) and provides structured output in both JSON and human-readable formats with a dark mode interface. Deploy at validre.quest.

## Architecture

### Core Components
- **Backend**: Python FastAPI server with async OSINT processing
- **Frontend**: React TypeScript application with dark theme UI
- **Database**: PostgreSQL for persistent data storage
- **Cache**: Redis for search result caching (1-hour TTL)
- **Search Engine**: ElasticSearch for advanced search capabilities
- **Monitoring**: Prometheus + Grafana for observability

### OSINT Engine
The `OSINTEngine` class integrates multiple OSINT tools:
- **TheHarvester**: Email discovery from domains
- **Sherlock**: Social media username searches
- **Custom algorithms**: Email permutation generation and validation
- **LinkedIn parsing**: Basic profile URL extraction

### API Endpoints
- `POST /search` - Primary contact search endpoint
- `POST /bulk-search` - Batch processing (max 50 queries)
- `GET /export/{format}` - Export results (JSON/CSV)
- `GET /health` - Service health check
- `WebSocket /ws/search` - Real-time search updates

## Common Development Commands

### Docker Operations
```bash
# Start all services
docker-compose up -d --build

# View service logs
docker-compose logs -f
docker-compose logs -f backend  # Specific service

# Stop services
docker-compose down

# Rebuild specific service
docker-compose build --no-cache backend
```

### Backend Development
```bash
# Local development setup
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run backend directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# API documentation
# Visit: http://localhost:8000/docs
```

### Frontend Development
```bash
# Local development setup
cd frontend
npm install

# Start development server
npm start

# Build for production
npm run build
```

### Database Operations
```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U recontactical -d recontactical

# Backup database
docker-compose exec postgres pg_dump -U recontactical recontactical > backup_$(date +%Y%m%d).sql

# Restore database
docker-compose exec -T postgres psql -U recontactical -d recontactical < backup_file.sql
```

### Redis Operations
```bash
# Connect to Redis CLI
docker-compose exec redis redis-cli

# Check cached searches
redis-cli KEYS "osint:*"

# Clear cache
redis-cli FLUSHALL
```

### Monitoring & Debugging
```bash
# Access monitoring interfaces
# Prometheus: http://localhost:9090
# Grafana: http://localhost:3001 (admin/admin)
# ElasticSearch: http://localhost:9200

# Check service health
curl http://localhost:8000/health

# View application logs
docker-compose logs -f backend | grep -E "(ERROR|WARNING)"
```

## Configuration

### Environment Variables
Key variables in `.env` file:
- `POSTGRES_PASSWORD` - Database password
- `GRAFANA_PASSWORD` - Grafana admin password  
- `OPENROUTER_API_KEY` - Optional AI enhancement API key

### Service Ports
- Frontend: `3000` (React dev server)
- Backend API: `8000` (FastAPI)
- Database: `5432` (PostgreSQL)
- Cache: `6379` (Redis)
- Search: `9200` (ElasticSearch)
- Monitoring: `9090` (Prometheus), `3001` (Grafana)
- Reverse Proxy: `80` (Nginx)

## Data Flow & Caching

### Search Process
1. Query type detection (email/phone/name/LinkedIn)
2. Cache lookup using MD5 hash of query + deep_search flag
3. If cache miss, execute OSINT tools asynchronously
4. Aggregate results and calculate confidence score
5. Cache results for 1 hour
6. Return structured `ContactInfo` response

### Confidence Scoring
- Full name found: +30%
- Email addresses: +30%
- Social profiles: +20%
- Phone numbers: +20%
- Maximum score: 100%

## Security Considerations

### OSINT Tool Safety
- All OSINT tools run in isolated Docker containers
- Subprocess calls have 30-second timeouts
- Input validation prevents command injection
- Results are sanitized before caching

### Data Privacy
- No persistent storage of personal data in main database
- Redis cache expires automatically (1 hour)
- All searches are anonymized in logs
- No API authentication currently implemented (development mode)

## Performance Optimization

### Async Processing
- Multiple OSINT sources queried concurrently using `asyncio.gather()`
- Background tasks for non-blocking operations
- WebSocket support for real-time updates

### Caching Strategy
- Redis caching prevents duplicate OSINT queries
- Cache keys use MD5 hashing for consistent lookup
- Separate cache invalidation for deep vs. standard searches

## Testing

### Manual Testing
```bash
# Test basic search
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{"query": "john.doe@example.com", "deep_search": false}'

# Test bulk search
curl -X POST http://localhost:8000/bulk-search \
  -H "Content-Type: application/json" \
  -d '{"queries": ["John Doe", "jane@example.com"], "deep_search": true}'

# Test health endpoint
curl http://localhost:8000/health
```

### Integration Testing
- Frontend communicates with backend via REST API
- WebSocket connection for real-time search updates
- Export functionality downloads JSON files
- Search history stored in browser localStorage

## Troubleshooting

### Common Issues
1. **Port conflicts**: Check if ports 3000, 8000, 5432, 6379, 9200 are available
2. **OSINT tools not working**: Rebuild osint-tools container with `--no-cache`
3. **Database connection issues**: Ensure PostgreSQL is healthy with `docker-compose ps`
4. **Cache not working**: Verify Redis connectivity with `redis-cli ping`
5. **Frontend API errors**: Check CORS settings and API_URL environment variable

### Debug Commands
```bash
# Check container status
docker-compose ps

# View container resource usage
docker stats

# Execute commands in containers
docker-compose exec backend python -c "import redis; print(redis.Redis().ping())"
docker-compose exec postgres pg_isready -U recontactical

# Network debugging
docker network ls
docker-compose exec backend nslookup redis
```

## Development Workflow

### Adding New OSINT Sources
1. Update `OSINTEngine` class with new tool integration
2. Add tool installation to `osint-tools/Dockerfile`
3. Update `aggregate_results()` method to include new source
4. Test integration with sample queries
5. Update confidence scoring algorithm if needed

### UI Modifications
1. Components are in single `recontactical-frontend.tsx` file
2. Uses Tailwind CSS for styling with dark theme
3. Lucide React icons throughout interface
4. State management with React hooks (no external store)

### API Extensions
1. Add new endpoints to `recontactical-backend.py`
2. Update Pydantic models for request/response validation
3. Include OpenAPI documentation with proper descriptions
4. Test with FastAPI automatic docs at `/docs`

The codebase follows a microservices architecture with Docker containerization, emphasizing scalability, caching, and real-time capabilities for OSINT data aggregation.
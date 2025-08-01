# Developer Setup Guide

This guide will help you set up a local development environment for RECONTACTICAL REMIX.

## Prerequisites

### Required Software
- **Docker & Docker Compose**: Container orchestration
- **Python 3.11+**: Backend runtime
- **Node.js 18+**: Frontend runtime  
- **Git**: Version control
- **Make**: Build automation (optional)

### Recommended Tools
- **VS Code**: IDE with Python and TypeScript extensions
- **Postman**: API testing
- **Redis Commander**: Redis database GUI
- **pgAdmin**: PostgreSQL database GUI

## Project Architecture

```
recontact/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # API routes and endpoints
│   │   ├── core/           # Core configuration and security
│   │   ├── models/         # Database models
│   │   ├── services/       # Business logic
│   │   └── main.py         # Application entry point
│   ├── tests/              # Backend tests
│   ├── requirements.txt    # Python dependencies
│   └── Dockerfile          # Backend container
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── services/       # API clients
│   │   └── types.ts        # TypeScript definitions
│   ├── package.json        # Node.js dependencies
│   └── Dockerfile          # Frontend container
├── docker-compose.yml      # Development orchestration
└── docs/                   # Documentation
```

## Quick Setup (Docker)

### 1. Clone Repository

```bash
git clone https://github.com/your-org/recontact.git
cd recontact
```

### 2. Environment Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit configuration
nano .env
```

Required environment variables:
```env
# Database
DATABASE_URL=postgresql://postgres:password@postgres:5432/recontactical
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password
POSTGRES_DB=recontactical

# Redis
REDIS_URL=redis://redis:6379/0

# Security
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# API Settings
ENVIRONMENT=development
DEBUG=true
CORS_ORIGINS=["http://localhost:3000"]

# OSINT Tools (optional for development)
THEHARVESTER_ENABLED=true
SHERLOCK_ENABLED=true

# Rate Limiting
RATE_LIMIT_BASIC=100
RATE_LIMIT_PRO=1000
CACHE_TTL=3600
```

### 3. Start Services

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### 4. Verify Installation

- **Backend API**: http://localhost:8000/docs
- **Frontend App**: http://localhost:3000
- **API Health**: http://localhost:8000/api/v1/health

## Manual Setup (Local Development)

### Backend Setup

1. **Create Virtual Environment**
```bash
cd backend
python -m venv venv

# Activate (Linux/Mac)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate
```

2. **Install Dependencies**
```bash
pip install -r requirements.txt
```

3. **Database Setup**
```bash
# Start PostgreSQL (if not using Docker)
# Create database
createdb recontactical

# Run migrations
alembic upgrade head
```

4. **Start Backend**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

1. **Install Dependencies**
```bash
cd frontend
npm install
```

2. **Start Development Server**
```bash
npm start
```

3. **Build for Production**
```bash
npm run build
```

## Database Setup

### Using Docker (Recommended)

PostgreSQL and Redis are included in docker-compose.yml:

```yaml
services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
      POSTGRES_DB: recontactical
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
```

### Manual Database Setup

1. **Install PostgreSQL**
```bash
# Ubuntu/Debian
sudo apt-get install postgresql postgresql-contrib

# macOS
brew install postgresql

# Windows - Download from postgresql.org
```

2. **Create Database**
```bash
sudo -u postgres psql
CREATE DATABASE recontactical;
CREATE USER recontactical_user WITH PASSWORD 'password';
GRANT ALL PRIVILEGES ON DATABASE recontactical TO recontactical_user;
\q
```

3. **Install Redis**
```bash
# Ubuntu/Debian
sudo apt-get install redis-server

# macOS  
brew install redis

# Windows - Download from redis.io
```

## Development Workflow

### Running Tests

**Backend Tests:**
```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/unit/test_osint_engine.py

# Run integration tests
pytest tests/integration/

# Run performance tests
pytest tests/performance/
```

**Frontend Tests:**
```bash
cd frontend

# Run all tests
npm test

# Run with coverage
npm test -- --coverage

# Run specific test
npm test SearchForm.test.tsx

# Run tests in watch mode
npm test -- --watch
```

### Code Quality

**Python (Backend):**
```bash
# Linting
flake8 app/
black app/
isort app/

# Type checking
mypy app/
```

**TypeScript (Frontend):**
```bash
# Linting
npm run lint

# Type checking
npm run type-check

# Formatting
npm run format
```

### Database Migrations

**Create Migration:**
```bash
cd backend
alembic revision --autogenerate -m "Description of changes"
```

**Apply Migrations:**
```bash
alembic upgrade head
```

**Rollback Migration:**
```bash
alembic downgrade -1
```

## OSINT Tools Setup

### TheHarvester

```bash
# Install via pip
pip install theHarvester

# Or via Docker
docker pull theharvester/theharvester

# Test installation
theHarvester -d example.com -b all
```

### Sherlock

```bash
# Clone repository
git clone https://github.com/sherlock-project/sherlock.git
cd sherlock

# Install dependencies
pip install -r requirements.txt

# Test installation
python sherlock.py --print-all username
```

### Configuration

Update `backend/app/core/config.py`:

```python
class Settings(BaseSettings):
    # OSINT Tools
    THEHARVESTER_PATH: str = "theHarvester"
    SHERLOCK_PATH: str = "sherlock"
    OSINT_TIMEOUT: int = 30
    
    # Enable/disable tools
    THEHARVESTER_ENABLED: bool = True
    SHERLOCK_ENABLED: bool = True
```

## Development Tools

### VS Code Extensions

Recommended extensions for optimal development experience:

```json
{
  "recommendations": [
    "ms-python.python",
    "ms-python.vscode-pylance", 
    "ms-python.flake8",
    "ms-toolsai.jupyter",
    "bradlc.vscode-tailwindcss",
    "esbenp.prettier-vscode",
    "ms-vscode.vscode-typescript-next",
    "ms-vscode.vscode-json",
    "redhat.vscode-yaml",
    "ms-vscode-remote.remote-containers"
  ]
}
```

### Debug Configuration

**.vscode/launch.json:**
```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Python: FastAPI",
      "type": "python",
      "request": "launch", 
      "program": "${workspaceFolder}/backend/app/main.py",
      "console": "integratedTerminal",
      "env": {
        "PYTHONPATH": "${workspaceFolder}/backend"
      }
    },
    {
      "name": "Debug Tests",
      "type": "python",
      "request": "launch",
      "module": "pytest",
      "args": ["${workspaceFolder}/backend/tests"],
      "console": "integratedTerminal"
    }
  ]
}
```

### API Testing with Postman

Import the provided Postman collection:

1. **Download**: `docs/api/reCONTACT.postman_collection.json`
2. **Import**: File → Import in Postman
3. **Environment**: Set base URL to `http://localhost:8000`
4. **Authentication**: Add JWT token to environment variables

### Monitoring and Logging

**Development Logging:**
```python
# backend/app/core/config.py
LOG_LEVEL = "DEBUG"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
```

**Production Monitoring:**
- **Sentry**: Error tracking and performance monitoring
- **Prometheus**: Metrics collection
- **Grafana**: Metrics visualization
- **ELK Stack**: Log aggregation and analysis

## Performance Optimization

### Backend Optimization

1. **Database Indexing**
```sql
-- Add indexes for common queries
CREATE INDEX idx_searches_user_id ON searches(user_id);
CREATE INDEX idx_searches_created_at ON searches(created_at);
CREATE INDEX idx_results_search_id ON search_results(search_id);
```

2. **Caching Strategy**
```python
# Redis caching for search results
CACHE_TTL = 3600  # 1 hour
CACHE_PREFIX = "recontactical:search:"
```

3. **Async Operations**
```python
# Use async/await for I/O operations
async def process_search(query: str):
    tasks = [
        theharvester_search(query),
        sherlock_search(query)
    ]
    results = await asyncio.gather(*tasks)
    return aggregate_results(results)
```

### Frontend Optimization

1. **Code Splitting**
```typescript
// Lazy load components
const ResultsDisplay = lazy(() => import('./components/ResultsDisplay'));
```

2. **Memoization**
```typescript
// Memoize expensive calculations
const memoizedResults = useMemo(() => 
  processSearchResults(rawResults), [rawResults]
);
```

3. **Bundle Analysis**
```bash
npm run build
npm install -g webpack-bundle-analyzer
npx webpack-bundle-analyzer build/static/js/*.js
```

## Troubleshooting

### Common Issues

**Port Conflicts:**
```bash
# Check what's using port 8000
lsof -i :8000

# Kill process
kill -9 <PID>
```

**Database Connection:**
```bash
# Test PostgreSQL connection
psql -h localhost -U postgres -d recontactical

# Check if database exists
\l
```

**Permission Errors:**
```bash
# Fix Docker permissions (Linux)
sudo usermod -aG docker $USER
newgrp docker

# Fix file permissions
sudo chown -R $USER:$USER .
```

**Memory Issues:**
```bash
# Increase Docker memory limit
# Docker Desktop → Settings → Resources → Memory
```

### Debug Commands

```bash
# Backend debugging
docker-compose logs backend

# Frontend debugging  
docker-compose logs frontend

# Database debugging
docker-compose exec postgres psql -U postgres -d recontactical

# Redis debugging
docker-compose exec redis redis-cli
```

### Getting Help

- **GitHub Issues**: Report bugs and request features
- **Discord**: Real-time community support
- **Documentation**: Comprehensive guides and references
- **Email**: Direct support for urgent issues

## Next Steps

1. **Explore the Codebase**: Start with `backend/app/main.py` and `frontend/src/App.tsx`
2. **Run Tests**: Ensure everything works correctly
3. **Make Changes**: Start with small improvements
4. **Submit PRs**: Contribute back to the project

Happy coding! 🚀
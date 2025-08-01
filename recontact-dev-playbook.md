# reCONTACT Development Playbook

## 1. Development Environment Setup

### 1.1 Prerequisites
```bash
# Required Software
- Docker Desktop 4.0+
- Node.js 18+ and npm 9+
- Python 3.11+
- Git 2.30+
- VS Code or JetBrains IDE

# Recommended Tools
- kubectl 1.28+
- Helm 3.0+
- Postman or Insomnia
- TablePlus or pgAdmin
- Redis Desktop Manager
```

### 1.2 Initial Setup Script
```bash
#!/bin/bash
# setup-dev-env.sh

echo "🚀 Setting up reCONTACT development environment..."

# Clone repository
git clone https://github.com/recontactical/recontact.git
cd recontact

# Create environment file
cp .env.example .env.local

# Install Python dependencies
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r backend/requirements-dev.txt

# Install Node dependencies
cd frontend
npm install
cd ..

# Start Docker services
docker-compose -f docker-compose.dev.yml up -d

# Run database migrations
python backend/manage.py migrate

# Seed development data
python backend/manage.py seed_dev_data

echo "✅ Development environment ready!"
echo "🌐 Frontend: http://localhost:3000"
echo "🔧 Backend API: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
```

### 1.3 IDE Configuration

#### VS Code Settings
```json
{
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.fixAll.eslint": true
  },
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": true,
  "python.formatting.provider": "black",
  "python.defaultInterpreterPath": "./venv/bin/python",
  "[python]": {
    "editor.defaultFormatter": "ms-python.black-formatter"
  },
  "[typescript]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode"
  },
  "[typescriptreact]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode"
  }
}
```

#### Recommended Extensions
```
# VS Code Extensions
- Python (ms-python.python)
- Pylance (ms-python.vscode-pylance)
- Black Formatter (ms-python.black-formatter)
- ESLint (dbaeumer.vscode-eslint)
- Prettier (esbenp.prettier-vscode)
- Docker (ms-azuretools.vscode-docker)
- GitLens (eamodio.gitlens)
- Thunder Client (rangav.vscode-thunder-client)
- Error Lens (usernamehw.errorlens)
```

## 2. Development Workflow

### 2.1 Git Workflow (GitFlow)

#### Branch Structure
```
main
  └── develop
        ├── feature/JIRA-123-add-email-validation
        ├── feature/JIRA-456-improve-search-api
        ├── bugfix/JIRA-789-fix-rate-limiting
        └── hotfix/JIRA-012-critical-security-patch
```

#### Branch Naming Convention
- **Feature**: `feature/JIRA-XXX-brief-description`
- **Bugfix**: `bugfix/JIRA-XXX-brief-description`
- **Hotfix**: `hotfix/JIRA-XXX-brief-description`
- **Release**: `release/v1.2.0`

#### Commit Message Format
```
<type>(<scope>): <subject>

<body>

<footer>

Examples:
feat(search): add deep search functionality
fix(api): resolve rate limiting issue
docs(readme): update installation instructions
refactor(auth): simplify token validation
test(search): add integration tests for bulk search
```

### 2.2 Code Review Process

#### PR Template
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No sensitive data exposed
- [ ] Performance impact considered

## Screenshots (if applicable)
```

#### Review Guidelines
1. **Functionality**: Does it work as intended?
2. **Code Quality**: Is it readable and maintainable?
3. **Performance**: Any potential bottlenecks?
4. **Security**: Any vulnerabilities introduced?
5. **Tests**: Adequate test coverage?
6. **Documentation**: Are changes documented?

### 2.3 Sprint Planning

#### Sprint Structure
```
Week 1-2: Development Sprint
├── Monday: Sprint Planning (2 hours)
├── Daily: Standup (15 mins)
├── Wednesday: Mid-sprint check-in
└── Friday: Sprint Review & Retro

Week 3-4: Stabilization & Release
├── Bug fixes
├── Performance optimization
├── Documentation
└── Release preparation
```

#### Sprint Planning Template
```markdown
# Sprint XX Planning

## Sprint Goal
[Clear, achievable goal for the sprint]

## Capacity
- Developer 1: 8 days (1 day PTO)
- Developer 2: 10 days
- Total: 18 developer days

## Committed Items
| Item | Story Points | Assignee | Priority |
|------|-------------|----------|----------|
| JIRA-123 | 5 | Dev1 | P0 |
| JIRA-456 | 3 | Dev2 | P1 |
| JIRA-789 | 8 | Both | P0 |

## Risks & Dependencies
- Waiting on API key from vendor
- Database migration requires downtime

## Success Criteria
- All P0 items completed
- Zero critical bugs
- Performance benchmarks met
```

## 3. Coding Standards

### 3.1 Python Standards

#### Style Guide (PEP 8 + Black)
```python
# Good Example
from typing import List, Dict, Optional
from datetime import datetime
import logging

from fastapi import HTTPException
from pydantic import BaseModel, EmailStr

from app.core.config import settings
from app.services.osint import OSINTEngine


logger = logging.getLogger(__name__)


class SearchRequest(BaseModel):
    """Search request model with validation."""
    
    query: str
    query_type: Optional[str] = None
    deep_search: bool = False
    
    class Config:
        json_example = {
            "query": "john.doe@example.com",
            "query_type": "email",
            "deep_search": True
        }


async def search_contact(
    request: SearchRequest,
    user_id: str,
    osint_engine: OSINTEngine
) -> Dict[str, Any]:
    """
    Search for contact information using OSINT sources.
    
    Args:
        request: Search parameters
        user_id: ID of requesting user
        osint_engine: OSINT service instance
    
    Returns:
        Dictionary containing search results
        
    Raises:
        HTTPException: If search fails
    """
    try:
        # Validate rate limits
        if not await check_rate_limit(user_id):
            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded"
            )
        
        # Execute search
        results = await osint_engine.search(
            query=request.query,
            query_type=request.query_type,
            deep=request.deep_search
        )
        
        # Log successful search
        logger.info(
            "Search completed",
            extra={
                "user_id": user_id,
                "query_type": request.query_type,
                "results_count": len(results)
            }
        )
        
        return results
        
    except Exception as e:
        logger.error(f"Search failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )
```

#### Testing Standards
```python
# test_search_service.py
import pytest
from unittest.mock import AsyncMock, patch
from fastapi import HTTPException

from app.services.search import search_contact
from app.models.search import SearchRequest


class TestSearchService:
    """Test cases for search service."""
    
    @pytest.fixture
    def mock_osint_engine(self):
        """Create mock OSINT engine."""
        engine = AsyncMock()
        engine.search.return_value = {
            "email": ["john.doe@example.com"],
            "confidence": 0.95
        }
        return engine
    
    @pytest.mark.asyncio
    async def test_search_contact_success(self, mock_osint_engine):
        """Test successful contact search."""
        # Arrange
        request = SearchRequest(
            query="John Doe",
            query_type="name"
        )
        
        # Act
        with patch("app.services.search.check_rate_limit", return_value=True):
            result = await search_contact(
                request=request,
                user_id="test-user",
                osint_engine=mock_osint_engine
            )
        
        # Assert
        assert result["email"] == ["john.doe@example.com"]
        assert result["confidence"] == 0.95
        mock_osint_engine.search.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_search_contact_rate_limit(self, mock_osint_engine):
        """Test rate limit handling."""
        # Arrange
        request = SearchRequest(query="test")
        
        # Act & Assert
        with patch("app.services.search.check_rate_limit", return_value=False):
            with pytest.raises(HTTPException) as exc:
                await search_contact(
                    request=request,
                    user_id="test-user",
                    osint_engine=mock_osint_engine
                )
            
            assert exc.value.status_code == 429
```

### 3.2 TypeScript/React Standards

#### Component Structure
```typescript
// SearchForm.tsx
import React, { useState, useCallback } from 'react';
import { Search, Loader2 } from 'lucide-react';
import { useSearch } from '../hooks/useSearch';
import { SearchInput } from '../types';

interface SearchFormProps {
  onSearchComplete: (results: SearchResults) => void;
  className?: string;
}

/**
 * Search form component for OSINT queries
 */
export const SearchForm: React.FC<SearchFormProps> = ({
  onSearchComplete,
  className = ''
}) => {
  const [query, setQuery] = useState('');
  const [deepSearch, setDeepSearch] = useState(false);
  const { search, loading, error } = useSearch();
  
  const handleSubmit = useCallback(async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!query.trim()) {
      return;
    }
    
    try {
      const results = await search({
        query,
        deep_search: deepSearch
      });
      
      onSearchComplete(results);
    } catch (error) {
      console.error('Search failed:', error);
    }
  }, [query, deepSearch, search, onSearchComplete]);
  
  return (
    <form 
      onSubmit={handleSubmit}
      className={`search-form ${className}`}
    >
      <div className="flex gap-3">
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Enter name, email, or phone..."
          className="flex-1 px-4 py-2 border rounded-lg"
          disabled={loading}
        />
        
        <button
          type="submit"
          disabled={loading || !query.trim()}
          className="px-6 py-2 bg-purple-600 text-white rounded-lg"
        >
          {loading ? (
            <Loader2 className="w-5 h-5 animate-spin" />
          ) : (
            <Search className="w-5 h-5" />
          )}
        </button>
      </div>
      
      <label className="flex items-center gap-2 mt-3">
        <input
          type="checkbox"
          checked={deepSearch}
          onChange={(e) => setDeepSearch(e.target.checked)}
          disabled={loading}
        />
        <span className="text-sm">Enable deep search</span>
      </label>
      
      {error && (
        <p className="mt-2 text-sm text-red-600">
          {error.message}
        </p>
      )}
    </form>
  );
};
```

#### Custom Hook Example
```typescript
// hooks/useSearch.ts
import { useState, useCallback } from 'react';
import { searchAPI } from '../api/search';
import { SearchInput, SearchResults } from '../types';

interface UseSearchReturn {
  search: (input: SearchInput) => Promise<SearchResults>;
  loading: boolean;
  error: Error | null;
  data: SearchResults | null;
}

export const useSearch = (): UseSearchReturn => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);
  const [data, setData] = useState<SearchResults | null>(null);
  
  const search = useCallback(async (input: SearchInput) => {
    setLoading(true);
    setError(null);
    
    try {
      const results = await searchAPI.search(input);
      setData(results);
      return results;
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Search failed');
      setError(error);
      throw error;
    } finally {
      setLoading(false);
    }
  }, []);
  
  return { search, loading, error, data };
};
```

### 3.3 Database Standards

#### Migration Template
```sql
-- migrations/001_create_search_tables.sql

-- Up Migration
BEGIN;

CREATE TABLE IF NOT EXISTS searches (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    query TEXT NOT NULL,
    query_type VARCHAR(50),
    query_hash VARCHAR(64) GENERATED ALWAYS AS (
        encode(sha256(query::bytea), 'hex')
    ) STORED,
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE,
    metadata JSONB DEFAULT '{}'::jsonb,
    CONSTRAINT searches_user_id_fkey FOREIGN KEY (user_id) 
        REFERENCES users(id) ON DELETE CASCADE
);

-- Indexes for performance
CREATE INDEX idx_searches_user_created 
    ON searches(user_id, created_at DESC);
    
CREATE INDEX idx_searches_query_hash 
    ON searches(query_hash);
    
CREATE INDEX idx_searches_status 
    ON searches(status) 
    WHERE status != 'completed';

-- Add table comment
COMMENT ON TABLE searches IS 'Stores user search queries and their status';
COMMENT ON COLUMN searches.query_hash IS 'SHA256 hash of query for deduplication';

COMMIT;

-- Down Migration
BEGIN;
DROP TABLE IF EXISTS searches CASCADE;
COMMIT;
```

## 4. Testing Strategy

### 4.1 Test Pyramid
```
         ╱╲
        ╱ E2E ╲       10%  - Critical user journeys
       ╱  Tests ╲
      ╱──────────╲
     ╱ Integration ╲  30%  - API & service integration
    ╱     Tests     ╲
   ╱─────────────────╲
  ╱    Unit Tests     ╲ 60%  - Business logic & utilities
 ╱_____________________╲
```

### 4.2 Test Execution

#### Local Testing
```bash
# Backend Tests
cd backend
pytest -v                      # Run all tests
pytest tests/unit/             # Unit tests only
pytest tests/integration/      # Integration tests
pytest --cov=app              # With coverage
pytest -k "test_search"       # Run specific tests

# Frontend Tests
cd frontend
npm test                      # Run Jest tests
npm run test:watch           # Watch mode
npm run test:coverage        # Coverage report
npm run test:e2e             # Cypress E2E tests
```

#### CI Testing Pipeline
```yaml
# .github/workflows/test.yml
name: Test Suite

on: [push, pull_request]

jobs:
  backend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          pip install -r backend/requirements-dev.txt
      
      - name: Run tests
        run: |
          cd backend
          pytest --cov=app --cov-report=xml
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
        
  frontend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Node
        uses: actions/setup-node@v3
        with:
          node-version: '18'
      
      - name: Install dependencies
        run: |
          cd frontend
          npm ci
      
      - name: Run tests
        run: |
          cd frontend
          npm run test:ci
```

### 4.3 E2E Test Example
```typescript
// cypress/e2e/search.cy.ts
describe('Search Functionality', () => {
  beforeEach(() => {
    cy.visit('/');
    cy.login('test@example.com', 'password');
  });
  
  it('should perform a successful search', () => {
    // Enter search query
    cy.get('[data-testid="search-input"]')
      .type('john.doe@example.com');
    
    // Enable deep search
    cy.get('[data-testid="deep-search-toggle"]')
      .click();
    
    // Submit search
    cy.get('[data-testid="search-button"]')
      .click();
    
    // Wait for results
    cy.get('[data-testid="search-results"]', { timeout: 10000 })
      .should('be.visible');
    
    // Verify results
    cy.get('[data-testid="result-email"]')
      .should('contain', 'john.doe@example.com');
    
    cy.get('[data-testid="confidence-score"]')
      .should('contain', '95%');
  });
  
  it('should handle search errors gracefully', () => {
    // Mock API error
    cy.intercept('POST', '/api/v1/search', {
      statusCode: 500,
      body: { error: 'Internal server error' }
    });
    
    // Perform search
    cy.get('[data-testid="search-input"]')
      .type('test');
    cy.get('[data-testid="search-button"]')
      .click();
    
    // Verify error message
    cy.get('[data-testid="error-message"]')
      .should('be.visible')
      .and('contain', 'Search failed');
  });
});
```

## 5. Debugging Techniques

### 5.1 Backend Debugging

#### FastAPI Debug Mode
```python
# main.py
import logging
from fastapi import FastAPI
from app.core.config import settings

# Configure logging
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

app = FastAPI(debug=settings.DEBUG)

# Debug middleware
if settings.DEBUG:
    @app.middleware("http")
    async def debug_middleware(request, call_next):
        import time
        start = time.time()
        
        # Log request
        logging.debug(f"Request: {request.method} {request.url}")
        
        response = await call_next(request)
        
        # Log response time
        duration = time.time() - start
        logging.debug(f"Response: {response.status_code} in {duration:.3f}s")
        
        return response
```

#### VS Code Debug Configuration
```json
// .vscode/launch.json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Python: FastAPI",
      "type": "python",
      "request": "launch",
      "module": "uvicorn",
      "args": [
        "backend.main:app",
        "--reload",
        "--port",
        "8000"
      ],
      "jinja": true,
      "justMyCode": false,
      "env": {
        "PYTHONPATH": "${workspaceFolder}/backend",
        "DEBUG": "true"
      }
    }
  ]
}
```

### 5.2 Frontend Debugging

#### React DevTools Setup
```typescript
// src/index.tsx
import React from 'react';
import ReactDOM from 'react-dom/client';
import { App } from './App';

// Enable React DevTools in development
if (process.env.NODE_ENV === 'development') {
  // @ts-ignore
  window.__REACT_DEVTOOLS_GLOBAL_HOOK__.supportsFiber = true;
}

// Debug logging
if (process.env.NODE_ENV === 'development') {
  console.log('App Version:', process.env.REACT_APP_VERSION);
  console.log('API URL:', process.env.REACT_APP_API_URL);
}

const root = ReactDOM.createRoot(
  document.getElementById('root') as HTMLElement
);

root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
```

#### Chrome DevTools Network Debugging
```typescript
// api/client.ts
class APIClient {
  private async request<T>(
    endpoint: string,
    options: RequestInit
  ): Promise<T> {
    const url = `${this.baseURL}${endpoint}`;
    
    // Debug logging
    if (process.env.NODE_ENV === 'development') {
      console.group(`API Request: ${options.method} ${endpoint}`);
      console.log('Headers:', options.headers);
      console.log('Body:', options.body);
      console.groupEnd();
    }
    
    const response = await fetch(url, options);
    const data = await response.json();
    
    if (process.env.NODE_ENV === 'development') {
      console.group(`API Response: ${endpoint}`);
      console.log('Status:', response.status);
      console.log('Data:', data);
      console.groupEnd();
    }
    
    if (!response.ok) {
      throw new APIError(response.status, data.message);
    }
    
    return data;
  }
}
```

### 5.3 Database Debugging

#### Query Logging
```python
# app/core/database.py
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
import logging

logger = logging.getLogger("sqlalchemy.engine")

if settings.DEBUG:
    # Enable SQL echo
    engine = create_engine(
        settings.DATABASE_URL,
        echo=True,
        echo_pool=True
    )
    
    # Log slow queries
    @event.listens_for(engine, "before_cursor_execute")
    def receive_before_cursor_execute(conn, cursor, statement, params, context, executemany):
        conn.info.setdefault('query_start_time', []).append(time.time())
    
    @event.listens_for(engine, "after_cursor_execute")
    def receive_after_cursor_execute(conn, cursor, statement, params, context, executemany):
        total_time = time.time() - conn.info['query_start_time'].pop()
        if total_time > 0.5:  # Log queries taking more than 500ms
            logger.warning(f"Slow query ({total_time:.2f}s): {statement[:100]}...")
```

## 6. Performance Optimization

### 6.1 Backend Optimization

#### Async Best Practices
```python
# Good: Concurrent execution
async def search_multiple_sources(query: str) -> Dict:
    tasks = [
        search_emails(query),
        search_social_media(query),
        search_phone_numbers(query)
    ]
    
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    return {
        "emails": results[0] if not isinstance(results[0], Exception) else [],
        "social": results[1] if not isinstance(results[1], Exception) else [],
        "phones": results[2] if not isinstance(results[2], Exception) else []
    }

# Bad: Sequential execution
async def search_multiple_sources_bad(query: str) -> Dict:
    emails = await search_emails(query)
    social = await search_social_media(query)
    phones = await search_phone_numbers(query)
    
    return {"emails": emails, "social": social, "phones": phones}
```

#### Database Query Optimization
```python
# Good: Eager loading
results = db.query(Search)\
    .options(joinedload(Search.results))\
    .filter(Search.user_id == user_id)\
    .limit(10)\
    .all()

# Bad: N+1 queries
searches = db.query(Search).filter(Search.user_id == user_id).all()
for search in searches:
    # This triggers a new query for each search
    print(search.results)
```

### 6.2 Frontend Optimization

#### React Performance
```typescript
// Good: Memoized component
export const SearchResultItem = React.memo(({ result }: Props) => {
  return (
    <div className="result-item">
      <h3>{result.name}</h3>
      <p>{result.email}</p>
    </div>
  );
}, (prevProps, nextProps) => {
  // Custom comparison
  return prevProps.result.id === nextProps.result.id;
});

// Good: Virtualized list for large datasets
import { VariableSizeList } from 'react-window';

export const SearchResultsList = ({ results }: Props) => {
  return (
    <VariableSizeList
      height={600}
      itemCount={results.length}
      itemSize={() => 80}
      width="100%"
    >
      {({ index, style }) => (
        <div style={style}>
          <SearchResultItem result={results[index]} />
        </div>
      )}
    </VariableSizeList>
  );
};
```

#### Bundle Optimization
```javascript
// webpack.config.js
module.exports = {
  optimization: {
    splitChunks: {
      chunks: 'all',
      cacheGroups: {
        vendor: {
          test: /[\\/]node_modules[\\/]/,
          name: 'vendors',
          priority: 10
        },
        common: {
          minChunks: 2,
          priority: 5,
          reuseExistingChunk: true
        }
      }
    },
    // Tree shaking
    usedExports: true,
    // Minimize
    minimize: true,
    // Module concatenation
    concatenateModules: true
  }
};
```

## 7. Documentation Standards

### 7.1 Code Documentation

#### Python Docstrings
```python
def calculate_confidence_score(
    results: List[SearchResult],
    weights: Optional[Dict[str, float]] = None
) -> float:
    """
    Calculate confidence score for search results.
    
    Uses a weighted average of individual result confidence scores,
    with configurable weights for different result types.
    
    Args:
        results: List of search results with confidence scores
        weights: Optional dictionary of weights by result type
                Defaults to equal weights if not provided
    
    Returns:
        Float between 0 and 1 representing overall confidence
        
    Raises:
        ValueError: If results list is empty
        
    Example:
        >>> results = [
        ...     SearchResult(type="email", confidence=0.9),
        ...     SearchResult(type="phone", confidence=0.7)
        ... ]
        >>> score = calculate_confidence_score(results)
        >>> print(f"Confidence: {score:.2%}")
        Confidence: 80.00%
    """
    if not results:
        raise ValueError("Cannot calculate confidence for empty results")
    
    # Implementation...
```

#### TypeScript JSDoc
```typescript
/**
 * Validates and formats a phone number
 * 
 * @param phoneNumber - Raw phone number input
 * @param countryCode - ISO country code (default: 'US')
 * @returns Formatted phone number or null if invalid
 * 
 * @example
 * ```typescript
 * const formatted = formatPhoneNumber('5551234567', 'US');
 * console.log(formatted); // '+1 (555) 123-4567'
 * ```
 */
export function formatPhoneNumber(
  phoneNumber: string,
  countryCode: string = 'US'
): string | null {
  // Implementation...
}
```

### 7.2 API Documentation

#### OpenAPI Annotations
```python
from fastapi import APIRouter, Query, Path
from typing import List, Optional

router = APIRouter(tags=["search"])

@router.get(
    "/search/{search_id}",
    response_model=SearchResponse,
    summary="Get search results",
    description="""
    Retrieve the results of a previously executed search.
    
    The search must belong to the authenticated user and 
    results are only available for 30 days after creation.
    """,
    responses={
        200: {
            "description": "Search results retrieved successfully",
            "content": {
                "application/json": {
                    "example": {
                        "id": "550e8400-e29b-41d4-a716-446655440000",
                        "query": "john.doe@example.com",
                        "status": "completed",
                        "results": {...}
                    }
                }
            }
        },
        404: {"description": "Search not found"},
        410: {"description": "Search results expired"}
    }
)
async def get_search_results(
    search_id: str = Path(
        ...,
        description="UUID of the search",
        example="550e8400-e29b-41d4-a716-446655440000"
    ),
    include_metadata: bool = Query(
        False,
        description="Include additional metadata in response"
    )
) -> SearchResponse:
    """Retrieve search results by ID."""
    # Implementation...
```

### 7.3 README Template
```markdown
# Service Name

Brief description of what this service does.

## Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+

## Quick Start

```bash
# Clone repository
git clone <repo-url>

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Start service
python main.py
```

## Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| DATABASE_URL | PostgreSQL connection string | postgresql://localhost/app |
| REDIS_URL | Redis connection string | redis://localhost:6379 |
| LOG_LEVEL | Logging level | INFO |

## API Documentation

API documentation is available at `/docs` when running in development mode.

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_search.py
```

## Deployment

See [DEPLOYMENT.md](./DEPLOYMENT.md) for deployment instructions.

## Contributing

See [CONTRIBUTING.md](./CONTRIBUTING.md) for development guidelines.
```

## 8. Monitoring & Debugging Production

### 8.1 Logging Standards
```python
# Structured logging
import structlog

logger = structlog.get_logger()

# Good: Structured logs with context
logger.info(
    "search_completed",
    user_id=user_id,
    query_type=query_type,
    duration_ms=duration,
    result_count=len(results),
    cache_hit=cache_hit
)

# Bad: Unstructured logs
logger.info(f"Search by user {user_id} took {duration}ms")
```

### 8.2 APM Integration
```python
# Datadog APM
from ddtrace import tracer

@tracer.wrap(service="search-service", resource="search")
async def search_handler(request: SearchRequest):
    span = tracer.current_span()
    span.set_tag("query.type", request.query_type)
    span.set_tag("query.deep_search", request.deep_search)
    
    try:
        result = await perform_search(request)
        span.set_tag("result.count", len(result))
        return result
    except Exception as e:
        span.set_tag("error", True)
        span.set_tag("error.message", str(e))
        raise
```

### 8.3 Debug Endpoints
```python
# Health check endpoint
@app.get("/debug/health")
async def health_check():
    checks = {
        "api": "healthy",
        "database": await check_database(),
        "redis": await check_redis(),
        "osint_tools": await check_osint_tools()
    }
    
    status = "healthy" if all(
        v == "healthy" for v in checks.values()
    ) else "unhealthy"
    
    return {
        "status": status,
        "checks": checks,
        "timestamp": datetime.utcnow(),
        "version": settings.VERSION
    }

# Feature flags endpoint
@app.get("/debug/features")
async def feature_flags():
    return {
        "deep_search_v2": settings.FEATURE_DEEP_SEARCH_V2,
        "ai_enhancement": settings.FEATURE_AI_ENHANCEMENT,
        "bulk_export": settings.FEATURE_BULK_EXPORT
    }
```

## 9. Release Management

### 9.1 Release Checklist
```markdown
## Release Checklist v1.2.0

### Pre-release
- [ ] All tests passing on develop branch
- [ ] No critical or high priority bugs
- [ ] Documentation updated
- [ ] CHANGELOG.md updated
- [ ] Version bumped in package.json/setup.py
- [ ] Migration scripts tested

### Release Process
- [ ] Create release branch from develop
- [ ] Run full test suite
- [ ] Deploy to staging
- [ ] Smoke tests on staging
- [ ] Performance benchmarks
- [ ] Security scan

### Production Deployment
- [ ] Backup production database
- [ ] Deploy to production (blue-green)
- [ ] Run smoke tests
- [ ] Monitor error rates
- [ ] Check performance metrics

### Post-release
- [ ] Tag release in Git
- [ ] Merge to main branch
- [ ] Update release notes
- [ ] Notify customers
- [ ] Monitor for 24 hours
```

### 9.2 Rollback Procedure
```bash
#!/bin/bash
# rollback.sh

PREVIOUS_VERSION=$1

echo "🔄 Rolling back to version $PREVIOUS_VERSION"

# Stop current deployment
kubectl scale deployment api --replicas=0

# Restore database if needed
if [ "$2" == "--restore-db" ]; then
    echo "📀 Restoring database..."
    pg_restore -d $DATABASE_URL backup-$PREVIOUS_VERSION.sql
fi

# Deploy previous version
kubectl set image deployment/api api=recontactical/api:$PREVIOUS_VERSION

# Scale back up
kubectl scale deployment api --replicas=5

# Verify
kubectl rollout status deployment/api

echo "✅ Rollback complete"
```

## 10. Team Practices

### 10.1 Code Review Checklist
- [ ] **Functionality**: Does the code do what it's supposed to?
- [ ] **Tests**: Are there adequate tests? Do they pass?
- [ ] **Security**: Any security vulnerabilities?
- [ ] **Performance**: Any obvious performance issues?
- [ ] **Style**: Does it follow our coding standards?
- [ ] **Documentation**: Is it properly documented?
- [ ] **Dependencies**: Are new dependencies justified?
- [ ] **Database**: Are migrations backward compatible?

### 10.2 Definition of Done
- Code complete and follows standards
- Unit tests written and passing
- Integration tests updated
- Code reviewed by at least one peer
- Documentation updated
- No decrease in code coverage
- No new security vulnerabilities
- Performance benchmarks met
- Deployed to staging environment
- Product owner approval

### 10.3 On-Call Procedures
```yaml
On-Call Rotation:
  - Weekly rotation
  - Primary and secondary on-call
  - Handoff on Mondays at 10 AM

Incident Response:
  1. Acknowledge alert within 15 minutes
  2. Assess severity (P0-P3)
  3. Start incident channel in Slack
  4. Begin investigation
  5. Implement fix or mitigation
  6. Monitor for stability
  7. Write post-mortem (P0/P1 only)

Escalation Path:
  P0 (Critical): 
    - On-call → Team Lead → CTO
    - Response time: Immediate
  
  P1 (High):
    - On-call → Team Lead
    - Response time: 30 minutes
  
  P2 (Medium):
    - On-call
    - Response time: 4 hours
  
  P3 (Low):
    - Next business day
```
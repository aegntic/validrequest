# reCONTACT System Architecture Document

## 1. Overview

### 1.1 Document Purpose
This document provides a comprehensive overview of the reCONTACT system architecture, including high-level design, component interactions, data flows, and technical decisions.

### 1.2 System Overview
reCONTACT is a distributed, microservices-based OSINT platform built for scalability, reliability, and performance. The architecture emphasizes:
- **Microservices**: Loosely coupled, independently deployable services
- **Event-driven**: Asynchronous processing for long-running tasks
- **Cloud-native**: Kubernetes-based deployment
- **API-first**: RESTful and WebSocket interfaces

## 2. High-Level Architecture (C4 Model)

### 2.1 System Context Diagram
```
┌─────────────────┐         ┌─────────────────┐
│                 │         │                 │
│   End Users     │────────▶│  RECONTACTICAL     │
│  (Sales, Dev,   │         │    Platform     │
│   Recruiters)   │         │                 │
└─────────────────┘         └────────┬────────┘
                                     │
                    ┌────────────────┼────────────────┐
                    │                │                │
            ┌───────▼──────┐ ┌───────▼──────┐ ┌──────▼───────┐
            │              │ │              │ │              │
            │ OSINT Tools  │ │  AI/ML APIs  │ │   Payment    │
            │(TheHarvester,│ │ (OpenRouter, │ │  Processor   │
            │  Sherlock)   │ │  Claude API) │ │   (Stripe)   │
            └──────────────┘ └──────────────┘ └──────────────┘
```

### 2.2 Container Diagram
```
┌──────────────────────────────────────────────────────────────┐
│                      RECONTACTICAL Platform                      │
├──────────────┬──────────────┬──────────────┬────────────────┤
│   Frontend   │  API Gateway │ Auth Service │  Load Balancer │
│   (React)    │   (Kong)     │  (Auth0)     │    (Nginx)     │
├──────────────┼──────────────┼──────────────┼────────────────┤
│Search Service│Data Processor│ AI Service   │ Export Service │
│  (FastAPI)   │  (Celery)    │ (FastAPI)    │   (FastAPI)    │
├──────────────┼──────────────┼──────────────┼────────────────┤
│  PostgreSQL  │    Redis     │ElasticSearch │  File Storage  │
│   Database   │    Cache     │   Search     │     (S3)       │
└──────────────┴──────────────┴──────────────┴────────────────┘
```

### 2.3 Component Diagram - Search Service
```
┌─────────────────────────────────────────────────────────────┐
│                       Search Service                         │
├─────────────────┬─────────────────┬────────────────────────┤
│   API Layer     │  Business Logic  │    Data Access Layer   │
├─────────────────┼─────────────────┼────────────────────────┤
│ • REST Endpoints│ • Search Engine  │ • PostgreSQL Client    │
│ • WebSocket     │ • OSINT Manager  │ • Redis Client         │
│ • Rate Limiter  │ • Result Merger  │ • ElasticSearch Client │
│ • Validators    │ • Score Calculator│ • S3 Client           │
└─────────────────┴─────────────────┴────────────────────────┘
```

## 3. Microservices Architecture

### 3.1 Service Inventory

| Service | Technology | Purpose | Scaling Strategy |
|---------|------------|---------|------------------|
| Frontend | React 18 | User interface | CDN + horizontal |
| API Gateway | Kong | Request routing | Horizontal |
| Auth Service | Auth0 + Custom | Authentication/Authorization | Managed service |
| Search Service | FastAPI | Core search logic | Horizontal pods |
| Data Processor | Celery | Async processing | Worker scaling |
| AI Service | FastAPI | ML predictions | GPU nodes |
| Export Service | FastAPI | Report generation | Job-based |
| Notification | FastAPI | Webhooks/Email | Queue-based |
| Analytics | Node.js | Usage tracking | Time-series DB |

### 3.2 Service Communication

#### Synchronous Communication
- **Protocol**: HTTP/2 with gRPC for internal services
- **Format**: JSON for REST, Protocol Buffers for gRPC
- **Timeout**: 30s default, configurable per endpoint
- **Retry**: Exponential backoff with jitter

#### Asynchronous Communication
- **Message Broker**: RabbitMQ for reliability
- **Pattern**: Publish/Subscribe and Request/Reply
- **Dead Letter Queue**: For failed messages
- **Message Format**: JSON with schema validation

### 3.3 Service Mesh
```yaml
Service Mesh: Istio
Features:
  - Traffic management
  - Security (mTLS)
  - Observability
  - Policy enforcement
  
Sidecar Pattern:
  - Envoy proxy per service
  - Automatic retry/timeout
  - Circuit breaking
  - Load balancing
```

## 4. Data Architecture

### 4.1 Data Flow Diagram
```
   User Query
       │
       ▼
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   API GW    │────▶│Cache Check  │────▶│  Response   │
└─────────────┘     └──────┬──────┘     └─────────────┘
                          │ Miss
                          ▼
                  ┌───────────────┐
                  │ Search Service │
                  └───────┬───────┘
                          │
         ┌────────────────┼────────────────┐
         ▼                ▼                ▼
┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│OSINT Sources│  │ AI Service  │  │  Database   │
└─────────────┘  └─────────────┘  └─────────────┘
         │                │                │
         └────────────────┼────────────────┘
                          ▼
                  ┌───────────────┐
                  │ Result Merger │
                  └───────┬───────┘
                          │
                          ▼
               ┌─────────────────────┐
               │ Store in Cache & DB │
               └─────────────────────┘
```

### 4.2 Database Schema Design

#### Primary Database (PostgreSQL)
```sql
-- Users and Organizations
CREATE TABLE organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    plan VARCHAR(50) NOT NULL,
    settings JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    organization_id UUID REFERENCES organizations(id),
    role VARCHAR(50) NOT NULL,
    settings JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Search and Results
CREATE TABLE searches (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    query TEXT NOT NULL,
    query_type VARCHAR(50),
    query_hash VARCHAR(64), -- For deduplication
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    INDEX idx_user_created (user_id, created_at),
    INDEX idx_query_hash (query_hash)
);

CREATE TABLE search_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    search_id UUID REFERENCES searches(id),
    result_type VARCHAR(50), -- email, phone, social
    value TEXT NOT NULL,
    confidence_score FLOAT,
    source VARCHAR(100),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_search_id (search_id)
);

-- API Keys and Usage
CREATE TABLE api_keys (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    key_hash VARCHAR(64) UNIQUE NOT NULL,
    name VARCHAR(255),
    permissions JSONB DEFAULT '["search:read", "search:write"]',
    rate_limit INTEGER DEFAULT 1000,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_used TIMESTAMP,
    expires_at TIMESTAMP
);

CREATE TABLE usage_logs (
    id BIGSERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    api_key_id UUID REFERENCES api_keys(id),
    endpoint VARCHAR(255),
    method VARCHAR(10),
    status_code INTEGER,
    response_time_ms INTEGER,
    credits_used INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_created (user_id, created_at),
    INDEX idx_created_at (created_at)
) PARTITION BY RANGE (created_at);
```

#### Cache Layer (Redis)
```
Key Structure:
- search:{query_hash} → Search results (TTL: 1 hour)
- user:{user_id}:rate → Rate limit counter (TTL: 1 minute)
- session:{session_id} → User session (TTL: 24 hours)
- pattern:{domain} → Email patterns (TTL: 7 days)

Data Types:
- Strings: Simple key-value
- Hashes: Structured data
- Sorted Sets: Leaderboards, rankings
- Pub/Sub: Real-time notifications
```

#### Search Index (ElasticSearch)
```json
{
  "mappings": {
    "properties": {
      "query": {
        "type": "text",
        "analyzer": "standard"
      },
      "results": {
        "type": "nested",
        "properties": {
          "type": {"type": "keyword"},
          "value": {"type": "text"},
          "confidence": {"type": "float"},
          "source": {"type": "keyword"}
        }
      },
      "user_id": {"type": "keyword"},
      "organization_id": {"type": "keyword"},
      "created_at": {"type": "date"},
      "tags": {"type": "keyword"}
    }
  }
}
```

### 4.3 Data Retention & Archival

#### Retention Policies
| Data Type | Hot Storage | Warm Storage | Cold Storage | Deletion |
|-----------|-------------|--------------|--------------|----------|
| Search Results | 30 days | 90 days | 1 year | 2 years |
| Usage Logs | 7 days | 30 days | 1 year | 2 years |
| User Data | Active | - | - | On request |
| API Logs | 24 hours | 7 days | 30 days | 90 days |

#### Archival Strategy
```yaml
Hot Storage: PostgreSQL + Redis
- Real-time access
- Full indexing
- Automatic backup

Warm Storage: PostgreSQL Archive
- Compressed tables
- Limited indexing
- Daily backup

Cold Storage: S3 Glacier
- Parquet format
- Yearly partitions
- Compliance retention
```

## 5. Security Architecture

### 5.1 Security Layers
```
┌─────────────────────────────────────────────────────┐
│                   WAF (Cloudflare)                  │
├─────────────────────────────────────────────────────┤
│                  Load Balancer                      │
│                    (SSL/TLS)                        │
├─────────────────────────────────────────────────────┤
│                   API Gateway                       │
│            (Rate Limiting, API Keys)               │
├─────────────────────────────────────────────────────┤
│                 Service Mesh                        │
│              (mTLS, Authorization)                  │
├─────────────────────────────────────────────────────┤
│                   Services                          │
│            (Input Validation, RBAC)                 │
├─────────────────────────────────────────────────────┤
│                  Data Layer                         │
│        (Encryption at Rest, Row-Level)             │
└─────────────────────────────────────────────────────┘
```

### 5.2 Authentication & Authorization

#### Authentication Flow
```
1. User Login → Auth0 → JWT Token
2. API Request → Gateway → Token Validation
3. Service Call → Extract Claims → Authorize
4. Database → Row-Level Security → Filter
```

#### Authorization Model (RBAC)
```yaml
Roles:
  admin:
    - All permissions
    - Organization management
    - Billing access
  
  user:
    - search:create
    - search:read:own
    - export:create:own
    - api_key:manage:own
  
  viewer:
    - search:read:team
    - export:read:team
    - analytics:read

Permissions:
  Format: resource:action:scope
  Examples:
    - search:create
    - search:read:own
    - search:read:team
    - search:read:all
```

### 5.3 Data Security

#### Encryption
- **At Rest**: AES-256-GCM
- **In Transit**: TLS 1.3
- **Key Management**: AWS KMS
- **Rotation**: 90 days

#### PII Handling
```python
# Automatic PII detection and masking
class PIIHandler:
    patterns = {
        'email': r'[\w\.-]+@[\w\.-]+',
        'phone': r'\+?\d{1,4}?[-.\s]?\(?\d{1,3}?\)?[-.\s]?\d{1,4}[-.\s]?\d{1,9}',
        'ssn': r'\d{3}-\d{2}-\d{4}'
    }
    
    def mask(self, data):
        # Mask sensitive data in logs
        # Store encrypted in database
        # Audit access
```

## 6. Infrastructure Architecture

### 6.1 Kubernetes Deployment
```yaml
# Namespace Structure
Namespaces:
  - production
  - staging
  - monitoring
  - istio-system

# Resource Allocation
Resources:
  Frontend:
    replicas: 3
    cpu: 500m
    memory: 1Gi
  
  API Services:
    replicas: 5-20 (HPA)
    cpu: 1000m
    memory: 2Gi
  
  Workers:
    replicas: 10-50 (KEDA)
    cpu: 2000m
    memory: 4Gi
  
  Databases:
    PostgreSQL: 3 nodes (1 primary, 2 replicas)
    Redis: 3 nodes (sentinel)
    ElasticSearch: 3 nodes
```

### 6.2 Network Architecture
```
Internet
    │
    ▼
Cloudflare (CDN/WAF)
    │
    ▼
AWS ALB (Load Balancer)
    │
    ▼
Kubernetes Ingress (Nginx)
    │
    ├──► Frontend Service
    ├──► API Gateway
    └──► WebSocket Service
         │
         ▼
    Service Mesh (Istio)
         │
         ▼
    Microservices
```

### 6.3 Disaster Recovery

#### Backup Strategy
```yaml
Databases:
  PostgreSQL:
    - Continuous archiving (WAL)
    - Daily snapshots
    - Point-in-time recovery
    
  Redis:
    - AOF persistence
    - Hourly snapshots
    
  ElasticSearch:
    - Snapshot repository (S3)
    - Daily snapshots

Application:
  - Container images in ECR
  - Configuration in Git
  - Secrets in AWS Secrets Manager
```

#### Recovery Targets
- **RTO (Recovery Time Objective)**: 4 hours
- **RPO (Recovery Point Objective)**: 1 hour
- **Failover**: Automatic for stateless services
- **Runbook**: Documented procedures

## 7. Performance Architecture

### 7.1 Caching Strategy
```
L1 Cache: Application Memory
  - Size: 100MB per instance
  - TTL: 5 minutes
  - Data: Hot queries

L2 Cache: Redis
  - Size: 16GB cluster
  - TTL: 1 hour
  - Data: Search results

L3 Cache: CDN
  - Global distribution
  - TTL: 24 hours
  - Data: Static assets
```

### 7.2 Query Optimization
```sql
-- Materialized Views for Common Queries
CREATE MATERIALIZED VIEW daily_usage AS
SELECT 
    user_id,
    DATE(created_at) as date,
    COUNT(*) as searches,
    SUM(credits_used) as credits
FROM usage_logs
GROUP BY user_id, DATE(created_at);

-- Indexes for Performance
CREATE INDEX CONCURRENTLY idx_searches_user_date 
ON searches(user_id, created_at DESC);

CREATE INDEX idx_gin_results_metadata 
ON search_results USING GIN(metadata);
```

### 7.3 Load Testing Results
| Scenario | Users | RPS | p50 | p95 | p99 |
|----------|-------|-----|-----|-----|-----|
| Search API | 1000 | 500 | 45ms | 120ms | 250ms |
| Bulk Search | 100 | 50 | 200ms | 800ms | 1500ms |
| Export | 500 | 100 | 150ms | 500ms | 1000ms |

## 8. Monitoring & Observability

### 8.1 Metrics Stack
```
Application Metrics → Prometheus → Grafana
                         │
                         ▼
                    Alert Manager
                         │
                         ▼
                 PagerDuty / Slack
```

### 8.2 Key Metrics
```yaml
Business Metrics:
  - searches_per_minute
  - unique_users_per_day
  - api_revenue_per_hour
  - churn_rate

Technical Metrics:
  - response_time_percentiles
  - error_rate_by_endpoint
  - database_connection_pool
  - cache_hit_ratio
  - queue_depth

Infrastructure Metrics:
  - cpu_utilization
  - memory_usage
  - disk_io
  - network_throughput
```

### 8.3 Distributed Tracing
```
Request Flow Tracing:
  
  Frontend ──┬──► API Gateway ──┬──► Search Service
             │                  │
          Trace ID           Span ID
             │                  │
             ▼                  ▼
         Jaeger UI        Correlation
```

## 9. Development & Deployment

### 9.1 CI/CD Pipeline
```yaml
Pipeline Stages:
  1. Code Commit → GitHub
  2. Build → GitHub Actions
  3. Test → Unit, Integration, E2E
  4. Security Scan → Snyk, SAST
  5. Build Image → Docker
  6. Push → ECR
  7. Deploy Staging → ArgoCD
  8. Smoke Tests → Automated
  9. Deploy Production → Manual approval
  10. Monitor → Datadog
```

### 9.2 Environment Strategy
| Environment | Purpose | Data | Access |
|-------------|---------|------|--------|
| Development | Local dev | Synthetic | Developers |
| Staging | Integration | Anonymized | Team |
| QA | Testing | Test data | QA + Dev |
| Production | Live | Real | Restricted |

### 9.3 Feature Flags
```python
# LaunchDarkly Integration
if feature_flag("deep-search-v2", user):
    result = enhanced_deep_search(query)
else:
    result = standard_deep_search(query)

Flags:
  - Progressive rollout
  - User targeting
  - A/B testing
  - Kill switches
```

## 10. Technology Decisions

### 10.1 Technology Choices Rationale

| Component | Technology | Rationale |
|-----------|------------|-----------|
| Backend | Python/FastAPI | Async support, OSINT libraries |
| Frontend | React/TypeScript | Component reuse, type safety |
| Database | PostgreSQL | ACID, JSON support, maturity |
| Cache | Redis | Performance, pub/sub, Lua scripts |
| Search | ElasticSearch | Full-text, aggregations, scale |
| Queue | RabbitMQ | Reliability, routing, DLQ |
| Container | Docker | Portability, ecosystem |
| Orchestration | Kubernetes | Scale, self-healing, ecosystem |
| Monitoring | Prometheus/Grafana | Open source, PromQL, alerts |

### 10.2 Trade-offs

#### Microservices vs Monolith
- **Chose**: Microservices
- **Pros**: Independent scaling, technology diversity
- **Cons**: Complexity, network latency
- **Mitigation**: Service mesh, good tooling

#### SQL vs NoSQL
- **Chose**: SQL (PostgreSQL)
- **Pros**: ACID, relationships, maturity
- **Cons**: Vertical scaling limits
- **Mitigation**: Read replicas, partitioning

#### Self-hosted vs Managed
- **Chose**: Mix (managed for critical)
- **Pros**: Control where needed, reliability
- **Cons**: Higher complexity
- **Mitigation**: Good documentation, automation
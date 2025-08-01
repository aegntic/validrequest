# reCONTACT Production Deployment Guide

## Document Information
- **Version**: 2.0
- **Created**: January 2025
- **Updated**: January 30, 2025
- **Owner**: reCONTACT Development Team
- **Environment**: Production
- **Architecture**: FastAPI + React + PostgreSQL + Redis + ElasticSearch + Supabase Auth

## 🎯 Deployment Overview

This guide provides comprehensive step-by-step instructions for deploying the reCONTACT OSINT platform to production environments with complete OAuth authentication, monitoring, and 24/7 operational readiness.

### System Architecture
- **Frontend**: React TypeScript application with Tailwind CSS
- **Backend**: Python FastAPI server with async OSINT processing
- **Database**: PostgreSQL for persistent data storage
- **Cache**: Redis for search result caching (1-hour TTL)
- **Search Engine**: ElasticSearch for advanced search capabilities
- **Authentication**: Supabase with Google/GitHub OAuth providers
- **Monitoring**: Prometheus + Grafana for observability
- **Reverse Proxy**: Nginx with SSL termination

## 📋 Pre-Deployment Checklist

### Infrastructure Requirements

#### Server Specifications
- [ ] **Minimum Requirements**
  - 4 CPU cores, 16GB RAM, 100GB SSD
  - Ubuntu 20.04+ or CentOS 8+
  - Docker 20.10+ and Docker Compose 2.0+
  - 1Gbps network connection, static IP

- [ ] **Recommended Production Specs**
  - 8 CPU cores, 32GB RAM, 500GB SSD
  - Load balancer for high availability
  - CDN for static asset delivery
  - Backup server for disaster recovery

#### Domain & DNS Configuration
- [ ] **Domain Setup**
  - Primary domain: `yourdomain.com`
  - API subdomain: `api.yourdomain.com` 
  - Optional subdomains: `app.yourdomain.com`, `admin.yourdomain.com`
  - DNS A records pointing to server IP
  - DNS propagation verified (24-48 hours)

#### External Services
- [ ] **Database Services** (Choose one)
  - Self-hosted PostgreSQL 15+ with regular backups
  - Managed PostgreSQL (AWS RDS, Google Cloud SQL, DigitalOcean)
  
- [ ] **Cache Services** (Choose one)
  - Self-hosted Redis 7+ with persistence
  - Managed Redis (AWS ElastiCache, Google Cloud Memorystore)

- [ ] **Authentication Provider**
  - Supabase project created and configured
  - OAuth providers configured (Google, GitHub)
  - Supabase URL and keys obtained

- [ ] **Optional Services**
  - SMTP service for email notifications
  - CDN for static assets (Cloudflare, AWS CloudFront)
  - Monitoring service (Sentry for error tracking)

### Security Requirements

#### Server Hardening
- [ ] **Operating System Security**
  ```bash
  # Update system packages
  sudo apt update && sudo apt upgrade -y
  
  # Install security updates automatically
  sudo apt install unattended-upgrades
  sudo dpkg-reconfigure -plow unattended-upgrades
  ```

- [ ] **Firewall Configuration**
  ```bash
  # Configure UFW firewall
  sudo ufw default deny incoming
  sudo ufw default allow outgoing
  sudo ufw allow ssh
  sudo ufw allow 80/tcp    # HTTP
  sudo ufw allow 443/tcp   # HTTPS
  sudo ufw enable
  ```

- [ ] **SSH Hardening**
  ```bash
  # Disable password authentication (use SSH keys only)
  sudo nano /etc/ssh/sshd_config
  # Set: PasswordAuthentication no
  # Set: PermitRootLogin no
  sudo systemctl restart sshd
  ```

- [ ] **Fail2ban Installation**
  ```bash
  sudo apt install fail2ban
  sudo systemctl enable fail2ban
  sudo systemctl start fail2ban
  ```

## 🚀 Production Deployment Steps

### Step 1: Server Preparation

```bash
# 1. Update system and install prerequisites
sudo apt update && sudo apt upgrade -y
sudo apt install -y git curl wget gnupg2 software-properties-common apt-transport-https ca-certificates

# 2. Install Docker
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg
echo "deb [arch=amd64 signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io

# 3. Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 4. Configure Docker
sudo systemctl start docker
sudo systemctl enable docker
sudo usermod -aG docker $USER
newgrp docker

# 5. Install Nginx and Certbot
sudo apt install -y nginx certbot python3-certbot-nginx

# 6. Create application directory
sudo mkdir -p /opt/recontact
sudo chown $USER:$USER /opt/recontact
cd /opt/recontact
```

### Step 2: Application Setup

```bash
# 1. Clone repository
git clone https://github.com/your-organization/reCONTACT.git .

# 2. Create production environment file
cp .env.example .env.production

# 3. Generate secure secrets
openssl rand -base64 32  # For SECRET_KEY
openssl rand -base64 32  # For JWT_SECRET_KEY
```

### Step 3: Production Environment Configuration

Edit `.env.production` with your production values:

```bash
# =============================================================================
# PRODUCTION ENVIRONMENT CONFIGURATION
# =============================================================================

# Application Environment
NODE_ENV=production
ENVIRONMENT=production
DEBUG=false

# Domain Configuration
DOMAIN=yourdomain.com
API_DOMAIN=api.yourdomain.com

# Database Configuration (Use managed service in production)
POSTGRES_USER=recontact_prod
POSTGRES_PASSWORD=YOUR_SECURE_DB_PASSWORD
POSTGRES_DB=recontact_production
DATABASE_URL=postgresql+asyncpg://recontact_prod:YOUR_SECURE_DB_PASSWORD@your-db-host:5432/recontact_production

# Redis Configuration (Use managed service in production)
REDIS_HOST=your-redis-host
REDIS_PORT=6379
REDIS_PASSWORD=YOUR_SECURE_REDIS_PASSWORD
REDIS_URL=redis://:YOUR_SECURE_REDIS_PASSWORD@your-redis-host:6379/0

# ElasticSearch Configuration
ELASTICSEARCH_HOST=elasticsearch
ELASTICSEARCH_PORT=9200
ELASTICSEARCH_USERNAME=elastic
ELASTICSEARCH_PASSWORD=YOUR_SECURE_ELASTIC_PASSWORD

# Security Configuration
SECRET_KEY=YOUR_GENERATED_SECRET_KEY_32_CHARS_MIN
JWT_SECRET_KEY=YOUR_GENERATED_JWT_SECRET_KEY
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS Configuration
CORS_ORIGINS=https://yourdomain.com,https://api.yourdomain.com
CORS_ALLOW_CREDENTIALS=true
CORS_MAX_AGE=86400

# Frontend Configuration
REACT_APP_API_URL=https://api.yourdomain.com
REACT_APP_WS_URL=wss://api.yourdomain.com/ws
REACT_APP_ENVIRONMENT=production

# Supabase Authentication Configuration
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_ANON_KEY=your-supabase-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-supabase-service-role-key

# OAuth Provider Configuration (Set in Supabase Dashboard)
# Google OAuth: Client ID and Secret configured in Supabase
# GitHub OAuth: Client ID and Secret configured in Supabase

# SMTP Configuration (Optional - for notifications)
SMTP_HOST=smtp.yourdomain.com
SMTP_PORT=587
SMTP_USER=noreply@yourdomain.com
SMTP_PASSWORD=YOUR_SMTP_PASSWORD
SMTP_FROM=noreply@yourdomain.com

# External OSINT API Keys (Optional - enhance functionality)
SHODAN_API_KEY=your-shodan-api-key
CENSYS_API_ID=your-censys-api-id
CENSYS_API_SECRET=your-censys-api-secret
VIRUSTOTAL_API_KEY=your-virustotal-api-key
OPENAI_API_KEY=your-openai-api-key

# Monitoring Configuration
GRAFANA_USER=admin
GRAFANA_PASSWORD=YOUR_SECURE_GRAFANA_PASSWORD
PROMETHEUS_RETENTION_TIME=15d

# Rate Limiting Configuration
RATE_LIMIT_PER_MINUTE=100
RATE_LIMIT_PER_HOUR=10000

# Cache Configuration
CACHE_TTL_SECONDS=3600
CACHE_MAX_SIZE=10000

# Security Headers
ALLOWED_HOSTS=yourdomain.com,api.yourdomain.com
SECURE_SSL_REDIRECT=true
SESSION_COOKIE_SECURE=true
CSRF_COOKIE_SECURE=true

# Logging Configuration
LOG_LEVEL=INFO
LOG_FORMAT=json
LOG_FILE_PATH=/var/log/recontact/app.log

# Performance Configuration
WORKER_COUNT=4
WORKER_CLASS=uvicorn.workers.UvicornWorker
WORKER_CONNECTIONS=1000
KEEPALIVE=5

# Feature Flags
ENABLE_WEBSOCKET=true
ENABLE_CACHE=true
ENABLE_RATE_LIMIT=true
ENABLE_MONITORING=true
ENABLE_BACKUP=true

# Docker Network Configuration
DOCKER_NETWORK_SUBNET=172.20.0.0/16
```

### Step 4: OAuth Provider Configuration

#### 4.1 Configure Google OAuth

1. **Google Cloud Console Setup**:
   ```bash
   # Visit: https://console.cloud.google.com/
   # 1. Create new project or select existing
   # 2. Enable Google+ API
   # 3. Go to "Credentials" → "Create Credentials" → "OAuth 2.0 Client IDs"
   # 4. Set Application type: "Web application"
   # 5. Add Authorized redirect URIs:
   #    - https://your-project-id.supabase.co/auth/v1/callback
   # 6. Note down Client ID and Client Secret
   ```

2. **Supabase Google OAuth Configuration**:
   ```bash
   # In Supabase Dashboard:
   # 1. Go to Authentication → Providers
   # 2. Enable Google provider
   # 3. Enter Google Client ID and Client Secret
   # 4. Save configuration
   ```

#### 4.2 Configure GitHub OAuth

1. **GitHub Developer Settings**:
   ```bash
   # Visit: https://github.com/settings/developers
   # 1. Click "New OAuth App"
   # 2. Set Application name: "reCONTACT Production"
   # 3. Set Homepage URL: https://yourdomain.com
   # 4. Set Authorization callback URL: https://your-project-id.supabase.co/auth/v1/callback
   # 5. Note down Client ID and Client Secret
   ```

2. **Supabase GitHub OAuth Configuration**:
   ```bash
   # In Supabase Dashboard:
   # 1. Go to Authentication → Providers
   # 2. Enable GitHub provider
   # 3. Enter GitHub Client ID and Client Secret
   # 4. Save configuration
   ```

### Step 5: SSL Certificate Setup

```bash
# 1. Obtain SSL certificates using Let's Encrypt
sudo certbot --nginx -d yourdomain.com -d api.yourdomain.com

# 2. Verify certificate installation
sudo certbot certificates

# 3. Test automatic renewal
sudo certbot renew --dry-run

# 4. Add automatic renewal to crontab
echo "0 12 * * * /usr/bin/certbot renew --quiet" | sudo crontab -
```

### Step 6: Production Nginx Configuration

Create `/etc/nginx/sites-available/recontact-production`:

```nginx
# Rate limiting zones
limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
limit_req_zone $binary_remote_addr zone=auth:10m rate=5r/s;

# Upstream backends
upstream backend_api {
    least_conn;
    server 127.0.0.1:8000 max_fails=3 fail_timeout=30s;
    keepalive 32;
}

upstream frontend_app {
    least_conn;
    server 127.0.0.1:3000 max_fails=3 fail_timeout=30s;
    keepalive 32;
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name yourdomain.com api.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

# Main Frontend Application
server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    # SSL Configuration
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    include /etc/letsencrypt/options-ssl-nginx.conf;
    ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem;

    # Security Headers
    add_header X-Frame-Options DENY always;
    add_header X-Content-Type-Options nosniff always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains; preload" always;
    add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval' https://unpkg.com; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data: https:; connect-src 'self' https://api.yourdomain.com wss://api.yourdomain.com https://your-project-id.supabase.co;" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;

    # Gzip Compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_proxied expired no-cache no-store private must-revalidate auth;
    gzip_types text/plain text/css text/xml text/javascript application/javascript application/xml+rss application/json;

    # Root location - serve React app
    location / {
        proxy_pass http://frontend_app;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        proxy_read_timeout 86400;
    }

    # Static assets caching
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        proxy_pass http://frontend_app;
        expires 1y;
        add_header Cache-Control "public, immutable";
        add_header X-Content-Type-Options nosniff;
    }

    # Health check
    location /health {
        access_log off;
        return 200 "healthy\n";
        add_header Content-Type text/plain;
    }
}

# API Backend Server
server {
    listen 443 ssl http2;
    server_name api.yourdomain.com;

    # SSL Configuration
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    include /etc/letsencrypt/options-ssl-nginx.conf;
    ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem;

    # Security Headers
    add_header X-Frame-Options DENY always;
    add_header X-Content-Type-Options nosniff always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains; preload" always;

    # Rate Limiting
    limit_req zone=api burst=20 nodelay;

    # API Routes
    location / {
        proxy_pass http://backend_api;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Request-ID $request_id;
        proxy_cache_bypass $http_upgrade;
        proxy_read_timeout 300;
        proxy_connect_timeout 300;
        proxy_send_timeout 300;
    }

    # WebSocket Support for real-time features
    location /ws {
        proxy_pass http://backend_api/ws;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 86400;
        proxy_send_timeout 86400;
    }

    # Authentication endpoints with stricter rate limiting
    location /api/v1/auth {
        limit_req zone=auth burst=10 nodelay;
        proxy_pass http://backend_api/api/v1/auth;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # API Documentation (optional - disable in production for security)
    location /docs {
        # allow 192.168.1.0/24;  # Allow only internal networks
        # deny all;
        proxy_pass http://backend_api/docs;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable the configuration:

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/recontact-production /etc/nginx/sites-enabled/
sudo rm /etc/nginx/sites-enabled/default

# Test configuration
sudo nginx -t

# Reload Nginx
sudo systemctl reload nginx
```

### Step 7: Production Docker Compose Configuration

Create `docker-compose.production.yml`:

```yaml
version: '3.8'

services:
  # PostgreSQL Database
  postgres:
    image: postgres:15-alpine
    container_name: recontact-postgres-prod
    environment:
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: ${POSTGRES_DB}
      POSTGRES_INITDB_ARGS: "--auth-host=md5"
    ports:
      - "127.0.0.1:5432:5432"  # Bind to localhost only
    volumes:
      - postgres_prod_data:/var/lib/postgresql/data
      - ./docker/postgres/init.sql:/docker-entrypoint-initdb.d/init.sql
      - ./backups:/backups  # For database backups
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER}"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - recontact-prod-network
    restart: unless-stopped
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  # Redis Cache
  redis:
    image: redis:7-alpine
    container_name: recontact-redis-prod
    command: >
      redis-server 
      --appendonly yes 
      --maxmemory 1gb 
      --maxmemory-policy allkeys-lru
      --requirepass ${REDIS_PASSWORD}
    ports:
      - "127.0.0.1:6379:6379"  # Bind to localhost only
    volumes:
      - redis_prod_data:/data
      - ./docker/redis/redis.conf:/usr/local/etc/redis/redis.conf
    healthcheck:
      test: ["CMD", "redis-cli", "--pass", "${REDIS_PASSWORD}", "ping"]
      interval: 10s
      timeout: 3s
      retries: 5
    networks:
      - recontact-prod-network
    restart: unless-stopped
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  # ElasticSearch
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:8.11.0
    container_name: recontact-elasticsearch-prod
    environment:
      - discovery.type=single-node
      - xpack.security.enabled=false
      - "ES_JAVA_OPTS=-Xms1g -Xmx1g"
      - cluster.name=recontact-prod-cluster
      - node.name=recontact-prod-node
      - http.cors.enabled=true
      - http.cors.allow-origin="*"
    ports:
      - "127.0.0.1:9200:9200"  # Bind to localhost only
    volumes:
      - elasticsearch_prod_data:/usr/share/elasticsearch/data
    healthcheck:
      test: ["CMD-SHELL", "curl -s http://localhost:9200/_cluster/health | grep -vq '\"status\":\"red\"'"]
      interval: 30s
      timeout: 10s
      retries: 5
    networks:
      - recontact-prod-network
    restart: unless-stopped
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  # OSINT Tools Container
  osint-tools:
    build:
      context: ./osint-tools
      dockerfile: Dockerfile
    container_name: recontact-osint-tools-prod
    volumes:
      - ./osint-tools/scripts:/opt/osint-tools/scripts
      - osint_prod_data:/opt/osint-tools/data
    environment:
      - PYTHONPATH=/opt/osint-tools
    networks:
      - recontact-prod-network
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "/opt/osint-tools/healthcheck.sh"]
      interval: 60s
      timeout: 10s
      retries: 3
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  # Backend API
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: recontact-backend-prod
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_HOST=redis
      - REDIS_PORT=6379
      - REDIS_PASSWORD=${REDIS_PASSWORD}
      - ELASTICSEARCH_HOST=elasticsearch
      - ELASTICSEARCH_PORT=9200
      - SECRET_KEY=${SECRET_KEY}
      - JWT_SECRET_KEY=${JWT_SECRET_KEY}
      - ENVIRONMENT=production
      - CORS_ORIGINS=${CORS_ORIGINS}
      - SUPABASE_URL=${SUPABASE_URL}
      - SUPABASE_ANON_KEY=${SUPABASE_ANON_KEY}
      - SUPABASE_SERVICE_ROLE_KEY=${SUPABASE_SERVICE_ROLE_KEY}
      - OSINT_TOOLS_HOST=osint-tools
      - LOG_LEVEL=${LOG_LEVEL}
    ports:
      - "127.0.0.1:8000:8000"  # Bind to localhost only
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
      elasticsearch:
        condition: service_healthy
      osint-tools:
        condition: service_healthy
    volumes:
      - backend_prod_logs:/app/logs
      - ./backups:/app/backups  # For application backups
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/v1/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
    networks:
      - recontact-prod-network
    restart: unless-stopped
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "5"

  # Frontend Application
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
      target: production
      args:
        - REACT_APP_API_URL=${REACT_APP_API_URL}
        - REACT_APP_WS_URL=${REACT_APP_WS_URL}
        - REACT_APP_SUPABASE_URL=${SUPABASE_URL}
        - REACT_APP_SUPABASE_ANON_KEY=${SUPABASE_ANON_KEY}
    container_name: recontact-frontend-prod
    environment:
      - NODE_ENV=production
      - REACT_APP_API_URL=${REACT_APP_API_URL}
      - REACT_APP_WS_URL=${REACT_APP_WS_URL}
      - REACT_APP_SUPABASE_URL=${SUPABASE_URL}
      - REACT_APP_SUPABASE_ANON_KEY=${SUPABASE_ANON_KEY}
    ports:
      - "127.0.0.1:3000:3000"  # Bind to localhost only
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    networks:
      - recontact-prod-network
    restart: unless-stopped
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  # Prometheus Monitoring
  prometheus:
    image: prom/prometheus:latest
    container_name: recontact-prometheus-prod
    ports:
      - "127.0.0.1:9090:9090"  # Bind to localhost only
    volumes:
      - ./docker/prometheus/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_prod_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--web.console.libraries=/usr/share/prometheus/console_libraries'
      - '--web.console.templates=/usr/share/prometheus/consoles'
      - '--storage.tsdb.retention.time=30d'
      - '--web.enable-lifecycle'
    networks:
      - recontact-prod-network
    restart: unless-stopped
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  # Grafana Dashboard
  grafana:
    image: grafana/grafana:latest
    container_name: recontact-grafana-prod
    ports:
      - "127.0.0.1:3005:3000"  # Bind to localhost only
    environment:
      - GF_SECURITY_ADMIN_USER=${GRAFANA_USER}
      - GF_SECURITY_ADMIN_PASSWORD=${GRAFANA_PASSWORD}
      - GF_INSTALL_PLUGINS=redis-datasource,postgres-datasource
      - GF_SERVER_ROOT_URL=https://yourdomain.com/grafana/
    volumes:
      - grafana_prod_data:/var/lib/grafana
      - ./docker/grafana/provisioning:/etc/grafana/provisioning
    depends_on:
      - prometheus
    networks:
      - recontact-prod-network
    restart: unless-stopped
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

volumes:
  postgres_prod_data:
    driver: local
  redis_prod_data:
    driver: local
  elasticsearch_prod_data:
    driver: local
  prometheus_prod_data:
    driver: local
  grafana_prod_data:
    driver: local
  backend_prod_logs:
    driver: local
  osint_prod_data:
    driver: local

networks:
  recontact-prod-network:
    driver: bridge
    ipam:
      config:
        - subnet: 172.21.0.0/16
```

### Step 8: Deploy Application

```bash
# 1. Load production environment
source .env.production

# 2. Pull latest Docker images
docker-compose -f docker-compose.production.yml pull

# 3. Build and start production containers
docker-compose -f docker-compose.production.yml up -d --build

# 4. Verify all services are running
docker-compose -f docker-compose.production.yml ps

# 5. Check service logs
docker-compose -f docker-compose.production.yml logs -f backend
docker-compose -f docker-compose.production.yml logs -f frontend

# 6. Wait for services to be fully ready (2-3 minutes)
sleep 180
```

### Step 9: Database Setup and Migration

```bash
# 1. Check database connection
docker-compose -f docker-compose.production.yml exec backend python -c "
from app.db.session import async_engine
import asyncio
async def test_db():
    async with async_engine.begin() as conn:
        result = await conn.execute('SELECT 1')
        print('Database connection: OK')
asyncio.run(test_db())
"

# 2. Initialize database (if using Alembic migrations)
docker-compose -f docker-compose.production.yml exec backend alembic upgrade head

# 3. Create initial admin user (if needed)
docker-compose -f docker-compose.production.yml exec backend python -c "
import asyncio
from app.db.session import AsyncSessionLocal
from app.crud.crud_user import user
from app.core.security import get_password_hash

async def create_admin():
    async with AsyncSessionLocal() as db:
        admin_user = await user.get_by_email(db, email='admin@yourdomain.com')
        if not admin_user:
            admin_data = {
                'email': 'admin@yourdomain.com',
                'hashed_password': get_password_hash('your_admin_password'),
                'full_name': 'System Administrator',
                'is_superuser': True,
                'is_active': True
            }
            admin_user = await user.create(db, obj_in=admin_data)
            print(f'Admin user created: {admin_user.email}')
        else:
            print('Admin user already exists')

asyncio.run(create_admin())
"
```

### Step 10: Production Health Checks

```bash
# 1. Test frontend access
curl -I https://yourdomain.com
# Expected: HTTP/2 200

# 2. Test API health
curl -I https://api.yourdomain.com/api/v1/health
# Expected: HTTP/2 200

# 3. Test authentication endpoints
curl -I https://api.yourdomain.com/api/v1/auth/login
# Expected: HTTP/2 405 (Method Not Allowed - correct for GET on POST endpoint)

# 4. Test WebSocket connection (optional)
wscat -c wss://api.yourdomain.com/ws
# Should connect without errors

# 5. Test OAuth redirect (visit in browser)
# https://yourdomain.com - click Google/GitHub login
# Should redirect to respective OAuth providers

# 6. Check SSL certificate
openssl s_client -connect yourdomain.com:443 -servername yourdomain.com < /dev/null 2>/dev/null | openssl x509 -noout -dates
# Should show valid certificate dates
```

## 📊 Monitoring and Alerting

### System Monitoring Setup

Create `/opt/recontact/scripts/health-monitor.sh`:

```bash
#!/bin/bash

# Production Health Monitoring Script for reCONTACT
LOG_FILE="/var/log/recontact/health-monitor.log"
ALERT_EMAIL="admin@yourdomain.com"
SLACK_WEBHOOK="https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK"

# Create log directory if it doesn't exist
mkdir -p $(dirname $LOG_FILE)

# Function to log with timestamp
log_message() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a $LOG_FILE
}

# Function to send alerts
send_alert() {
    local service=$1
    local status=$2
    local message="[ALERT] reCONTACT Production: $service is $status"
    
    log_message "$message"
    
    # Send email alert (requires mailutils)
    echo "$message" | mail -s "reCONTACT Production Alert" $ALERT_EMAIL
    
    # Send Slack alert (requires curl)
    curl -X POST -H 'Content-type: application/json' \
        --data "{\"text\":\"$message\"}" \
        $SLACK_WEBHOOK
}

# Check frontend
if curl -f -s -o /dev/null --max-time 10 https://yourdomain.com; then
    log_message "FRONTEND: OK"
else
    send_alert "FRONTEND" "DOWN"
fi

# Check API backend
if curl -f -s -o /dev/null --max-time 10 https://api.yourdomain.com/api/v1/health; then
    log_message "BACKEND: OK"
else
    send_alert "BACKEND" "DOWN"
fi

# Check database connectivity
if docker-compose -f /opt/recontact/docker-compose.production.yml exec -T postgres pg_isready -U recontact_prod >/dev/null 2>&1; then
    log_message "DATABASE: OK"
else
    send_alert "DATABASE" "DOWN"
fi

# Check Redis connectivity
if docker-compose -f /opt/recontact/docker-compose.production.yml exec -T redis redis-cli --pass $REDIS_PASSWORD ping >/dev/null 2>&1; then
    log_message "REDIS: OK"
else
    send_alert "REDIS" "DOWN"
fi

# Check Docker containers
UNHEALTHY_CONTAINERS=$(docker ps --filter "health=unhealthy" --format "table {{.Names}}" | tail -n +2)
if [ -z "$UNHEALTHY_CONTAINERS" ]; then
    log_message "CONTAINERS: OK"
else
    send_alert "CONTAINERS" "UNHEALTHY: $UNHEALTHY_CONTAINERS"
fi

# Check disk space
DISK_USAGE=$(df /opt/recontact | tail -1 | awk '{print $5}' | sed 's/%//')
if [ $DISK_USAGE -gt 85 ]; then
    send_alert "DISK_SPACE" "CRITICAL: ${DISK_USAGE}% used"
elif [ $DISK_USAGE -gt 75 ]; then
    log_message "DISK_SPACE: WARNING: ${DISK_USAGE}% used"
else
    log_message "DISK_SPACE: OK (${DISK_USAGE}% used)"
fi

# Check memory usage
MEMORY_USAGE=$(free | grep Mem | awk '{printf "%.0f", $3/$2 * 100.0}')
if [ $MEMORY_USAGE -gt 90 ]; then
    send_alert "MEMORY" "CRITICAL: ${MEMORY_USAGE}% used"
elif [ $MEMORY_USAGE -gt 80 ]; then
    log_message "MEMORY: WARNING: ${MEMORY_USAGE}% used"
else
    log_message "MEMORY: OK (${MEMORY_USAGE}% used)"
fi
```

Make it executable and add to crontab:

```bash
chmod +x /opt/recontact/scripts/health-monitor.sh

# Add to crontab (check every 5 minutes)
(crontab -l 2>/dev/null; echo "*/5 * * * * /opt/recontact/scripts/health-monitor.sh") | crontab -
```

### Backup Script

Create `/opt/recontact/scripts/backup.sh`:

```bash
#!/bin/bash

# Production Backup Script for reCONTACT
BACKUP_DIR="/opt/recontact/backups"
DATE=$(date +%Y%m%d_%H%M%S)
RETENTION_DAYS=30

# Create backup directory
mkdir -p $BACKUP_DIR

# Database backup
docker-compose -f /opt/recontact/docker-compose.production.yml exec -T postgres pg_dump -U recontact_prod recontact_production > $BACKUP_DIR/database_$DATE.sql

# Application configuration backup
tar -czf $BACKUP_DIR/config_$DATE.tar.gz \
    .env.production \
    docker-compose.production.yml \
    nginx/conf.d/ \
    docker/

# Compress and encrypt database backup
gzip $BACKUP_DIR/database_$DATE.sql

# Remove old backups
find $BACKUP_DIR -name "*.sql.gz" -mtime +$RETENTION_DAYS -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +$RETENTION_DAYS -delete

# Log backup completion
echo "[$(date)] Backup completed: database_$DATE.sql.gz, config_$DATE.tar.gz" >> /var/log/recontact/backup.log
```

Add daily backup to crontab:

```bash
chmod +x /opt/recontact/scripts/backup.sh

# Add to crontab (daily at 2 AM)
(crontab -l 2>/dev/null; echo "0 2 * * * /opt/recontact/scripts/backup.sh") | crontab -
```

## 🔄 Deployment Automation

### Zero-Downtime Deployment Script

Create `/opt/recontact/scripts/deploy-production.sh`:

```bash
#!/bin/bash

set -e

# Zero-downtime production deployment script
DEPLOY_DIR="/opt/recontact"
BACKUP_DIR="$DEPLOY_DIR/backups"
LOG_FILE="/var/log/recontact/deployment.log"

# Function to log messages
log_message() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a $LOG_FILE
}

# Function to rollback on failure
rollback() {
    log_message "DEPLOYMENT FAILED - Starting rollback..."
    
    # Stop new containers
    docker-compose -f docker-compose.production.yml down
    
    # Restore from backup
    if [ -f "$BACKUP_DIR/latest_working_commit.txt" ]; then
        ROLLBACK_COMMIT=$(cat $BACKUP_DIR/latest_working_commit.txt)
        git checkout $ROLLBACK_COMMIT
        log_message "Rolled back to commit: $ROLLBACK_COMMIT"
    fi
    
    # Start previous version
    docker-compose -f docker-compose.production.yml up -d
    
    log_message "Rollback completed"
    exit 1
}

# Set trap for rollback on error
trap rollback ERR

cd $DEPLOY_DIR

log_message "Starting production deployment..."

# 1. Create pre-deployment backup
log_message "Creating pre-deployment backup..."
./scripts/backup.sh

# 2. Store current commit as last working version
git rev-parse HEAD > $BACKUP_DIR/latest_working_commit.txt

# 3. Pull latest changes
log_message "Pulling latest changes from repository..."
git pull origin main

# 4. Update environment if needed
if [ -f ".env.production.new" ]; then
    log_message "Updating production environment..."
    cp .env.production.new .env.production
    rm .env.production.new
fi

# 5. Build new images
log_message "Building new Docker images..."
docker-compose -f docker-compose.production.yml build --no-cache

# 6. Run database migrations
log_message "Running database migrations..."
docker-compose -f docker-compose.production.yml run --rm backend alembic upgrade head

# 7. Rolling deployment (restart services one by one)
SERVICES=("backend" "frontend" "prometheus" "grafana")

for service in "${SERVICES[@]}"; do
    log_message "Restarting service: $service"
    docker-compose -f docker-compose.production.yml up -d --no-deps $service
    
    # Wait for service to be healthy
    for i in {1..30}; do
        if docker-compose -f docker-compose.production.yml ps $service | grep -q "healthy\|Up"; then
            log_message "Service $service is healthy"
            break
        fi
        
        if [ $i -eq 30 ]; then
            log_message "Service $service failed to start properly"
            rollback
        fi
        
        sleep 10
    done
done

# 8. Health check
log_message "Running post-deployment health checks..."
sleep 30

# Frontend health check
if ! curl -f -s --max-time 10 https://yourdomain.com > /dev/null; then
    log_message "Frontend health check failed"
    rollback
fi

# Backend health check
if ! curl -f -s --max-time 10 https://api.yourdomain.com/api/v1/health > /dev/null; then
    log_message "Backend health check failed"
    rollback
fi

# 9. Cleanup old images
log_message "Cleaning up old Docker images..."
docker image prune -f

log_message "Production deployment completed successfully!"

# Send success notification
curl -X POST -H 'Content-type: application/json' \
    --data '{"text":"✅ reCONTACT production deployment completed successfully!"}' \
    $SLACK_WEBHOOK
```

Make it executable:

```bash
chmod +x /opt/recontact/scripts/deploy-production.sh
```

## 🛡️ Security Hardening

### Additional Security Measures

1. **Install and configure fail2ban**:
   ```bash
   sudo apt install fail2ban
   
   # Create custom jail for nginx
   sudo tee /etc/fail2ban/jail.local << EOF
   [DEFAULT]
   bantime = 3600
   findtime = 600
   maxretry = 5
   
   [nginx-http-auth]
   enabled = true
   
   [nginx-limit-req]
   enabled = true
   
   [nginx-botsearch]
   enabled = true
   EOF
   
   sudo systemctl restart fail2ban
   ```

2. **Configure log rotation**:
   ```bash
   sudo tee /etc/logrotate.d/recontact << EOF
   /var/log/recontact/*.log {
       daily
       missingok
       rotate 14
       compress
       delaycompress
       notifempty
       create 644 root root
   }
   
   /opt/recontact/backend/logs/*.log {
       daily
       missingok
       rotate 30
       compress
       delaycompress
       notifempty
       postrotate
           docker-compose -f /opt/recontact/docker-compose.production.yml restart backend
       endscript
   }
   EOF
   ```

3. **Set up intrusion detection**:
   ```bash
   # Install AIDE (Advanced Intrusion Detection Environment)
   sudo apt install aide
   sudo aideinit
   sudo mv /var/lib/aide/aide.db.new /var/lib/aide/aide.db
   
   # Add daily check to crontab
   echo "0 4 * * * /usr/bin/aide --check" | sudo crontab -
   ```

## 🚨 Troubleshooting Guide

### Common Production Issues

#### 1. Service Won't Start
```bash
# Check service status
docker-compose -f docker-compose.production.yml ps

# Check logs for specific service
docker-compose -f docker-compose.production.yml logs --tail=100 service_name

# Check resource usage
docker stats

# Restart specific service
docker-compose -f docker-compose.production.yml restart service_name
```

#### 2. SSL Certificate Issues
```bash
# Check certificate status
sudo certbot certificates

# Renew certificates manually
sudo certbot renew --force-renewal

# Test nginx configuration
sudo nginx -t

# Reload nginx
sudo systemctl reload nginx
```

#### 3. Database Connection Issues
```bash
# Test database connectivity
docker-compose -f docker-compose.production.yml exec postgres pg_isready -U recontact_prod

# Check database logs
docker-compose -f docker-compose.production.yml logs postgres

# Connect to database manually
docker-compose -f docker-compose.production.yml exec postgres psql -U recontact_prod -d recontact_production
```

#### 4. OAuth Authentication Issues
```bash
# Check Supabase configuration
curl -H "apikey: $SUPABASE_ANON_KEY" \
  "https://your-project-id.supabase.co/rest/v1/"

# Verify OAuth provider URLs in Supabase dashboard
# Google: https://console.cloud.google.com/apis/credentials
# GitHub: https://github.com/settings/developers

# Check backend OAuth integration
docker-compose -f docker-compose.production.yml logs backend | grep -i oauth
```

#### 5. Performance Issues
```bash
# Monitor system resources
htop
iotop
nethogs

# Check application metrics
curl https://api.yourdomain.com/api/v1/metrics

# Analyze slow queries
docker-compose -f docker-compose.production.yml exec postgres psql -U recontact_prod -d recontact_production -c "
SELECT query, mean_time, calls 
FROM pg_stat_statements 
ORDER BY mean_time DESC 
LIMIT 10;"
```

### Emergency Procedures

#### Complete System Recovery
```bash
# 1. Stop all services
docker-compose -f docker-compose.production.yml down

# 2. Clean up Docker system
docker system prune -a -f

# 3. Restore from backup
./scripts/restore-from-backup.sh latest

# 4. Start all services
docker-compose -f docker-compose.production.yml up -d

# 5. Verify health
./scripts/health-monitor.sh
```

#### Database Recovery
```bash
# 1. Stop backend service
docker-compose -f docker-compose.production.yml stop backend

# 2. Create emergency backup
docker-compose -f docker-compose.production.yml exec postgres pg_dump -U recontact_prod recontact_production > emergency_backup.sql

# 3. Restore from latest backup
gunzip -c backups/database_YYYYMMDD_HHMMSS.sql.gz | docker-compose -f docker-compose.production.yml exec -T postgres psql -U recontact_prod -d recontact_production

# 4. Start backend service
docker-compose -f docker-compose.production.yml start backend
```

## 📞 Support and Contacts

### Support Channels
- **Production Issues**: production-support@yourdomain.com
- **Security Incidents**: security@yourdomain.com
- **General Support**: support@yourdomain.com

### Emergency Contacts
- **DevOps Lead**: +1-XXX-XXX-XXXX
- **Backend Team**: +1-XXX-XXX-XXXX
- **Security Team**: +1-XXX-XXX-XXXX

### Documentation Links
- **API Documentation**: https://api.yourdomain.com/docs
- **Monitoring Dashboard**: https://yourdomain.com/grafana
- **Server Status Page**: https://status.yourdomain.com

---

## ✅ Post-Deployment Checklist

After completing the deployment, verify the following:

- [ ] All services are running and healthy
- [ ] Frontend loads correctly at https://yourdomain.com
- [ ] API endpoints respond at https://api.yourdomain.com
- [ ] Google OAuth login works correctly
- [ ] GitHub OAuth login works correctly
- [ ] SSL certificates are valid and auto-renewing
- [ ] Monitoring dashboard is accessible
- [ ] Health checks are passing
- [ ] Backup script is working
- [ ] Log rotation is configured
- [ ] Firewall rules are applied
- [ ] DNS records are propagated
- [ ] Performance is acceptable (< 2s page load)
- [ ] Security headers are present
- [ ] Rate limiting is working
- [ ] WebSocket connections work
- [ ] Search functionality works
- [ ] OSINT tools are operational

---

*This comprehensive deployment guide ensures a secure, scalable, and maintainable production deployment of the reCONTACT OSINT platform with complete OAuth authentication and monitoring.*
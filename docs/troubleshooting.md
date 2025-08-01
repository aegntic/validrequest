# Troubleshooting Guide

This guide helps you diagnose and resolve common issues with RECONTACTICAL REMIX.

## Quick Diagnosis

### System Health Check

```bash
# Check all services status
docker-compose ps

# Check service logs
docker-compose logs --tail=50 backend
docker-compose logs --tail=50 frontend
docker-compose logs --tail=50 postgres
docker-compose logs --tail=50 redis

# Test API health
curl http://localhost:8000/api/v1/health

# Test frontend
curl http://localhost:3000
```

### Common Symptoms & Solutions

| Symptom | Likely Cause | Quick Fix |
|---------|--------------|-----------|
| 502 Bad Gateway | Backend not running | `docker-compose up backend` |
| Connection refused | Port blocked/service down | Check port availability |
| Slow API responses | Database/Redis issues | Check DB connections |
| Authentication errors | Invalid tokens/keys | Regenerate credentials |
| Search timeouts | OSINT tools hanging | Restart backend service |

## Backend Issues

### API Errors

**Problem**: 500 Internal Server Error
```bash
# Check backend logs
docker-compose logs backend

# Common causes:
# - Database connection issues
# - Missing environment variables
# - Python package conflicts
```

**Solution**:
```bash
# Restart backend
docker-compose restart backend

# Check environment variables
docker-compose exec backend env | grep -E "DATABASE_URL|REDIS_URL|SECRET_KEY"

# Rebuild if needed
docker-compose build backend
```

**Problem**: 401 Unauthorized
```bash
# Check authentication headers
curl -H "Authorization: Bearer INVALID_TOKEN" http://localhost:8000/api/v1/auth/me

# Verify token is valid
python3 -c "
import jwt
token = 'YOUR_TOKEN_HERE'
print(jwt.decode(token, options={'verify_signature': False}))
"
```

**Solution**:
```bash
# Get new token
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=your_user&password=your_pass"

# Check API key format
# Should be: sk_live_... or sk_test_...
```

### Database Issues

**Problem**: Database connection errors
```
sqlalchemy.exc.OperationalError: could not connect to server
```

**Diagnosis**:
```bash
# Check PostgreSQL status
docker-compose ps postgres

# Test direct connection
docker-compose exec postgres psql -U postgres -d recontactical -c "SELECT 1;"

# Check network connectivity
docker-compose exec backend ping postgres
```

**Solution**:
```bash
# Restart PostgreSQL
docker-compose restart postgres

# Reset database if corrupted
docker-compose down
docker volume rm recontact_postgres_data
docker-compose up -d postgres

# Run migrations
docker-compose exec backend alembic upgrade head
```

**Problem**: Migration errors
```
alembic.util.exc.CommandError: Can't locate revision identified by
```

**Solution**:
```bash
# Check migration status
docker-compose exec backend alembic current

# Show migration history
docker-compose exec backend alembic history

# Reset to specific revision
docker-compose exec backend alembic downgrade base
docker-compose exec backend alembic upgrade head
```

### Redis Issues

**Problem**: Redis connection timeouts
```
redis.exceptions.ConnectionError: Error connecting to Redis
```

**Diagnosis**:
```bash
# Check Redis status
docker-compose ps redis

# Test Redis connection
docker-compose exec redis redis-cli ping

# Check memory usage
docker-compose exec redis redis-cli info memory
```

**Solution**:
```bash
# Restart Redis
docker-compose restart redis

# Clear Redis data if corrupted
docker-compose exec redis redis-cli flushall

# Check Redis configuration
docker-compose exec redis cat /etc/redis/redis.conf
```

### OSINT Tool Issues

**Problem**: TheHarvester timeouts
```
asyncio.TimeoutError: Command timeout after 30 seconds
```

**Diagnosis**:
```bash
# Test TheHarvester manually
docker-compose exec backend theHarvester -d example.com -b all

# Check process list
docker-compose exec backend ps aux | grep harvest
```

**Solution**:
```bash
# Increase timeout in config
# backend/app/core/config.py
OSINT_TIMEOUT = 60  # Increase from 30

# Restart backend
docker-compose restart backend

# Or disable problematic sources
THEHARVESTER_ENABLED = False
```

**Problem**: Sherlock not finding profiles
```
No profiles found for username
```

**Diagnosis**:
```bash
# Test Sherlock manually
docker-compose exec backend sherlock --print-all testuser

# Check Sherlock data files
docker-compose exec backend ls -la /sherlock/sherlock/resources/
```

**Solution**:
```bash
# Update Sherlock database
docker-compose exec backend git -C /sherlock pull origin master

# Or use specific sites only
SHERLOCK_SITES = ["GitHub", "Twitter", "Instagram"]
```

## Frontend Issues

### Build Errors

**Problem**: npm install failures
```
npm ERR! peer dep missing: react@">=16.8.0"
```

**Solution**:
```bash
# Clear npm cache
cd frontend
npm cache clean --force

# Delete node_modules and reinstall
rm -rf node_modules package-lock.json
npm install

# Or use Docker build
docker-compose build frontend
```

**Problem**: TypeScript compilation errors
```
TS2304: Cannot find name 'SearchResult'
```

**Solution**:
```bash
# Check TypeScript configuration
cd frontend
npx tsc --noEmit

# Update type definitions
npm install --save-dev @types/node @types/react

# Restart development server
npm start
```

### Runtime Issues

**Problem**: API calls failing (CORS errors)
```
Access to fetch blocked by CORS policy
```

**Solution**:
```bash
# Check backend CORS configuration
# backend/app/core/config.py
CORS_ORIGINS = ["http://localhost:3000"]

# Restart backend
docker-compose restart backend

# Or disable CORS temporarily
CORS_ORIGINS = ["*"]  # Development only!
```

**Problem**: WebSocket connection failed
```
WebSocket connection to 'ws://localhost:8000/ws' failed
```

**Diagnosis**:
```bash
# Test WebSocket manually
wscat -c ws://localhost:8000/ws/test_search_id

# Check proxy configuration
cat nginx/conf.d/default.conf | grep -A5 -B5 websocket
```

**Solution**:
```bash
# Update nginx configuration for WebSocket
location /ws {
    proxy_pass http://backend:8000;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
}

# Restart nginx
docker-compose restart nginx
```

## Performance Issues

### Slow API Responses

**Problem**: Searches taking too long (>30 seconds)

**Diagnosis**:
```bash
# Check database query performance
docker-compose exec postgres psql -U postgres -d recontactical -c "
SELECT query, mean_exec_time, calls 
FROM pg_stat_statements 
ORDER BY mean_exec_time DESC 
LIMIT 10;
"

# Check Redis performance
docker-compose exec redis redis-cli --latency-history -i 1

# Monitor resource usage
docker stats
```

**Solution**:
```bash
# Add database indexes
docker-compose exec postgres psql -U postgres -d recontactical -c "
CREATE INDEX CONCURRENTLY idx_searches_user_created 
ON searches(user_id, created_at);
"

# Optimize Redis memory
docker-compose exec redis redis-cli config set maxmemory-policy allkeys-lru

# Scale horizontally
docker-compose up --scale backend=3
```

### High Memory Usage

**Problem**: Containers using excessive memory

**Diagnosis**:
```bash
# Check memory usage per container
docker stats --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}"

# Check Python memory usage
docker-compose exec backend python3 -c "
import psutil
process = psutil.Process()
print(f'Memory: {process.memory_info().rss / 1024 / 1024:.2f} MB')
"
```

**Solution**:
```bash
# Limit container memory
# docker-compose.yml
services:
  backend:
    deploy:
      resources:
        limits:
          memory: 512M

# Optimize Python memory
# backend/app/core/config.py
SQLALCHEMY_POOL_SIZE = 5
SQLALCHEMY_POOL_RECYCLE = 3600
```

## Network Issues

### Port Conflicts

**Problem**: Port already in use
```
Error starting userland proxy: listen tcp 0.0.0.0:8000: bind: address already in use
```

**Diagnosis**:
```bash
# Find what's using the port
lsof -i :8000
netstat -tulpn | grep :8000

# Check Docker port mappings
docker ps --format "table {{.Names}}\t{{.Ports}}"
```

**Solution**:
```bash
# Kill conflicting process
kill -9 <PID>

# Or change port in docker-compose.yml
services:
  backend:
    ports:
      - "8001:8000"  # Change external port

# Update frontend proxy
# frontend/package.json
"proxy": "http://localhost:8001"
```

### DNS Resolution

**Problem**: Services can't find each other
```
requests.exceptions.ConnectionError: HTTPConnectionPool(host='postgres', port=5432)
```

**Solution**:
```bash
# Check Docker network
docker network ls
docker network inspect recontact_default

# Test service resolution
docker-compose exec backend nslookup postgres
docker-compose exec backend ping postgres

# Recreate network if needed
docker-compose down
docker-compose up
```

## Monitoring & Debugging

### Enable Debug Logging

**Backend Debug Mode**:
```python
# backend/app/core/config.py
LOG_LEVEL = "DEBUG"
DEBUG = True

# Or via environment
DEBUG=true LOG_LEVEL=DEBUG docker-compose up backend
```

**Frontend Debug Mode**:
```bash
# Enable React debug mode
REACT_APP_DEBUG=true npm start

# Enable detailed logging
REACT_APP_LOG_LEVEL=debug npm start
```

### Performance Profiling

**Backend Profiling**:
```python
# Add profiling middleware
# backend/app/main.py
import cProfile
import pstats
from io import StringIO

@app.middleware("http")
async def profile_requests(request: Request, call_next):
    if request.url.path.startswith("/api/v1/search"):
        profiler = cProfile.Profile()
        profiler.enable()
        
        response = await call_next(request)
        
        profiler.disable()
        s = StringIO()
        ps = pstats.Stats(profiler, stream=s).sort_stats('cumulative')
        ps.print_stats()
        print(s.getvalue())
        
        return response
    
    return await call_next(request)
```

**Database Query Analysis**:
```sql
-- Enable query logging
-- postgresql.conf
log_statement = 'all'
log_min_duration_statement = 1000  -- Log queries > 1 second

-- Analyze slow queries
SELECT query, mean_exec_time, calls, total_exec_time
FROM pg_stat_statements
WHERE mean_exec_time > 1000
ORDER BY mean_exec_time DESC;
```

## Emergency Procedures

### Service Recovery

**Complete System Reset**:
```bash
# Stop all services
docker-compose down

# Remove all containers and volumes
docker-compose down -v --remove-orphans

# Remove images (optional)
docker-compose down --rmi all

# Rebuild everything
docker-compose build --no-cache
docker-compose up -d
```

**Data Recovery**:
```bash
# Restore from backup
docker-compose down
docker volume create recontact_postgres_data
docker run --rm -v recontact_postgres_data:/data -v $(pwd)/backup:/backup alpine sh -c "cd /data && tar xzf /backup/postgres_backup.tar.gz"
docker-compose up -d postgres

# Verify data integrity
docker-compose exec postgres psql -U postgres -d recontactical -c "SELECT COUNT(*) FROM searches;"
```

### Security Incident Response

**Suspected Breach**:
```bash
# Immediately rotate secrets
docker-compose exec backend python3 -c "
import secrets
print(f'New SECRET_KEY: {secrets.token_urlsafe(32)}')
"

# Block suspicious IPs
iptables -A INPUT -s SUSPICIOUS_IP -j DROP

# Enable emergency mode
# backend/app/core/config.py
EMERGENCY_MODE = True
RATE_LIMIT_BASIC = 10  # Reduce limits
```

## Getting Additional Help

### Diagnostic Information

When requesting help, include:

```bash
# System information
uname -a
docker --version
docker-compose --version

# Service status
docker-compose ps
docker-compose logs --tail=100 backend | tail -20

# Configuration (sanitized)
cat .env | sed 's/=.*/=***REDACTED***/'

# Resource usage
df -h
free -h
docker system df
```

### Support Channels

1. **GitHub Issues**: https://github.com/your-org/recontact/issues
2. **Discord Community**: https://discord.gg/recontactical
3. **Email Support**: support@recontactical.com (Enterprise customers)
4. **Documentation**: https://docs.recontactical.com

### Log Collection

**Automated Log Collection**:
```bash
#!/bin/bash
# collect-logs.sh

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
LOG_DIR="logs_$TIMESTAMP"

mkdir -p $LOG_DIR

# Docker logs
docker-compose logs --no-color > $LOG_DIR/docker-compose.log
docker-compose logs --no-color backend > $LOG_DIR/backend.log
docker-compose logs --no-color frontend > $LOG_DIR/frontend.log
docker-compose logs --no-color postgres > $LOG_DIR/postgres.log
docker-compose logs --no-color redis > $LOG_DIR/redis.log

# System information
docker-compose ps > $LOG_DIR/services.txt
docker system df > $LOG_DIR/docker-usage.txt
df -h > $LOG_DIR/disk-usage.txt
free -h > $LOG_DIR/memory-usage.txt

# Configuration (sanitized)
cat .env | sed 's/=.*/=***REDACTED***/' > $LOG_DIR/config.txt

# Create archive
tar -czf $LOG_DIR.tar.gz $LOG_DIR/
echo "Logs collected in $LOG_DIR.tar.gz"
```

Remember: When in doubt, check the logs first! Most issues can be diagnosed from service logs and error messages.
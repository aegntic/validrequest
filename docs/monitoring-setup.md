# reCONTACT 24/7 Monitoring Setup

## Document Information
- **Version**: 1.0
- **Created**: January 2025
- **Owner**: ProjectNavigator
- **Environment**: Production
- **Review Cycle**: Monthly

## 🎯 Monitoring Overview

This document establishes comprehensive 24/7 monitoring for reCONTACT to ensure high availability, performance, and early issue detection.

## 📊 Monitoring Stack

### Core Components
1. **Prometheus** - Metrics collection and storage
2. **Grafana** - Visualization and dashboards
3. **AlertManager** - Alert routing and management
4. **Node Exporter** - System metrics
5. **Cadvisor** - Container metrics
6. **Uptime Kuma** - Uptime monitoring
7. **ELK Stack** - Log aggregation and analysis

### External Services
- **Sentry** - Error tracking and performance monitoring
- **PagerDuty** - Incident management and alerting
- **StatusPage** - Public status communications

## 🚀 Quick Setup

### 1. Create Monitoring Docker Compose

Create `docker-compose.monitoring.yml`:

```yaml
version: '3.8'

services:
  prometheus:
    image: prom/prometheus:latest
    container_name: prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus:/etc/prometheus
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--web.console.libraries=/usr/share/prometheus/console_libraries'
      - '--web.console.templates=/usr/share/prometheus/consoles'
      - '--web.enable-lifecycle'
      - '--web.enable-admin-api'
    restart: unless-stopped

  grafana:
    image: grafana/grafana:latest
    container_name: grafana
    ports:
      - "3001:3000"
    volumes:
      - grafana_data:/var/lib/grafana
      - ./monitoring/grafana/provisioning:/etc/grafana/provisioning
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=secure_password_here
      - GF_USERS_ALLOW_SIGN_UP=false
    restart: unless-stopped

  alertmanager:
    image: prom/alertmanager:latest
    container_name: alertmanager
    ports:
      - "9093:9093"
    volumes:
      - ./monitoring/alertmanager:/etc/alertmanager
    restart: unless-stopped

  node-exporter:
    image: prom/node-exporter:latest
    container_name: node-exporter
    ports:
      - "9100:9100"
    volumes:
      - /proc:/host/proc:ro
      - /sys:/host/sys:ro
      - /:/rootfs:ro
    command:
      - '--path.procfs=/host/proc'
      - '--path.sysfs=/host/sys'
      - '--collector.filesystem.ignored-mount-points=^/(sys|proc|dev|host|etc)($$|/)'
    restart: unless-stopped

  cadvisor:
    image: gcr.io/cadvisor/cadvisor:latest
    container_name: cadvisor
    ports:
      - "8080:8080"
    volumes:
      - /:/rootfs:ro
      - /var/run:/var/run:rw
      - /sys:/sys:ro
      - /var/lib/docker/:/var/lib/docker:ro
    restart: unless-stopped

  uptime-kuma:
    image: louislam/uptime-kuma:latest
    container_name: uptime-kuma
    ports:
      - "3002:3001"
    volumes:
      - uptime_data:/app/data
    restart: unless-stopped

volumes:
  prometheus_data:
  grafana_data:
  uptime_data:
```

### 2. Prometheus Configuration

Create `monitoring/prometheus/prometheus.yml`:

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  - "rules/*.yml"

alerting:
  alertmanagers:
    - static_configs:
        - targets:
          - alertmanager:9093

scrape_configs:
  # Prometheus itself
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']

  # Node Exporter
  - job_name: 'node-exporter'
    static_configs:
      - targets: ['node-exporter:9100']

  # cAdvisor
  - job_name: 'cadvisor'
    static_configs:
      - targets: ['cadvisor:8080']

  # Application Backend
  - job_name: 'recontactical-backend'
    static_configs:
      - targets: ['backend:8000']
    metrics_path: '/metrics'

  # Application Frontend
  - job_name: 'recontactical-frontend'
    static_configs:
      - targets: ['frontend:3000']
    metrics_path: '/metrics'

  # Redis
  - job_name: 'redis'
    static_configs:
      - targets: ['redis:6379']

  # PostgreSQL (if using postgres_exporter)
  - job_name: 'postgres'
    static_configs:
      - targets: ['postgres-exporter:9187']
```

### 3. AlertManager Configuration

Create `monitoring/alertmanager/alertmanager.yml`:

```yaml
global:
  smtp_smarthost: 'smtp.gmail.com:587'
  smtp_from: 'alerts@recontactical.com'
  smtp_auth_username: 'alerts@recontactical.com'
  smtp_auth_password: 'your-email-password'

route:
  group_by: ['alertname']
  group_wait: 10s
  group_interval: 10s
  repeat_interval: 1h
  receiver: 'default'
  routes:
    - match:
        severity: critical
      receiver: 'critical-alerts'
    - match:
        severity: warning
      receiver: 'warning-alerts'

receivers:
  - name: 'default'
    email_configs:
      - to: 'team@recontactical.com'
        subject: 'RECONTACTICAL Alert: {{ .GroupLabels.alertname }}'
        body: |
          {{ range .Alerts }}
          Alert: {{ .Annotations.summary }}
          Description: {{ .Annotations.description }}
          Labels: {{ .Labels }}
          {{ end }}

  - name: 'critical-alerts'
    email_configs:
      - to: 'oncall@recontactical.com'
        subject: 'CRITICAL: {{ .GroupLabels.alertname }}'
        body: |
          CRITICAL ALERT TRIGGERED
          
          {{ range .Alerts }}
          Alert: {{ .Annotations.summary }}
          Description: {{ .Annotations.description }}
          Severity: {{ .Labels.severity }}
          Instance: {{ .Labels.instance }}
          Time: {{ .StartsAt }}
          {{ end }}
    
    # PagerDuty integration
    pagerduty_configs:
      - service_key: 'your-pagerduty-integration-key'
        description: 'RECONTACTICAL Critical Alert: {{ .GroupLabels.alertname }}'

  - name: 'warning-alerts'
    email_configs:
      - to: 'devops@recontactical.com'
        subject: 'WARNING: {{ .GroupLabels.alertname }}'
        body: |
          Warning alert triggered. Please investigate.
          
          {{ range .Alerts }}
          Alert: {{ .Annotations.summary }}
          Description: {{ .Annotations.description }}
          {{ end }}
```

## 🚨 Alert Rules

Create `monitoring/prometheus/rules/recontactical-alerts.yml`:

```yaml
groups:
  - name: recontactical-alerts
    rules:
      # High CPU Usage
      - alert: HighCPUUsage
        expr: 100 - (avg by(instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100) > 80
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High CPU usage detected"
          description: "CPU usage is above 80% for more than 5 minutes on {{ $labels.instance }}"

      # High Memory Usage
      - alert: HighMemoryUsage
        expr: (node_memory_MemTotal_bytes - node_memory_MemAvailable_bytes) / node_memory_MemTotal_bytes * 100 > 85
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High memory usage detected"
          description: "Memory usage is above 85% on {{ $labels.instance }}"

      # Disk Space Low
      - alert: DiskSpaceLow
        expr: (node_filesystem_avail_bytes / node_filesystem_size_bytes) * 100 < 20
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: "Low disk space"
          description: "Disk space is below 20% on {{ $labels.instance }}"

      # Service Down
      - alert: ServiceDown
        expr: up == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Service {{ $labels.job }} is down"
          description: "Service {{ $labels.job }} on {{ $labels.instance }} has been down for more than 1 minute"

      # High HTTP Error Rate
      - alert: HighHTTPErrorRate
        expr: rate(http_requests_total{status=~"5.."}[5m]) / rate(http_requests_total[5m]) * 100 > 5
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High HTTP error rate"
          description: "HTTP error rate is above 5% for {{ $labels.instance }}"

      # API Response Time High
      - alert: HighAPIResponseTime
        expr: histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m])) > 2
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High API response time"
          description: "95th percentile response time is above 2 seconds"

      # Database Connection Issues
      - alert: DatabaseConnectionHigh
        expr: postgres_stat_activity_count > 80
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High database connections"
          description: "Database connection count is above 80"

      # Redis Memory Usage High
      - alert: RedisMemoryHigh
        expr: redis_memory_used_bytes / redis_memory_max_bytes * 100 > 80
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "Redis memory usage high"
          description: "Redis memory usage is above 80%"

      # Container Restart Loop
      - alert: ContainerRestartLoop
        expr: rate(container_last_seen[5m]) > 0.01
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "Container restart loop detected"
          description: "Container {{ $labels.name }} is restarting frequently"
```

## 📈 Grafana Dashboards

### 1. System Overview Dashboard

Create `monitoring/grafana/dashboards/system-overview.json`:

Key metrics to display:
- CPU usage across all nodes
- Memory utilization
- Disk I/O and space usage
- Network traffic
- Load averages
- System uptime

### 2. Application Performance Dashboard

Key metrics:
- API response times (p50, p95, p99)
- Request rate (requests per second)
- Error rates by endpoint
- Active users
- Search success rates
- Database query performance

### 3. Infrastructure Dashboard

Key metrics:
- Container status and resource usage
- Docker host performance
- Service discovery status
- Load balancer metrics
- SSL certificate expiry

### 4. Business Metrics Dashboard

Key metrics:
- Daily active users
- Search volume
- API usage by plan
- Revenue tracking
- User registration funnel
- Feature adoption rates

## 🔧 Application Metrics Integration

### Backend Metrics (FastAPI)

Add to `backend/app/monitoring.py`:

```python
from prometheus_client import Counter, Histogram, Gauge, generate_latest
from fastapi import FastAPI, Response
import time

# Metrics
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
REQUEST_DURATION = Histogram('http_request_duration_seconds', 'HTTP request duration')
ACTIVE_SEARCHES = Gauge('active_searches_total', 'Number of active searches')
SEARCH_SUCCESS_RATE = Gauge('search_success_rate', 'Search success rate percentage')

def setup_metrics(app: FastAPI):
    @app.middleware("http")
    async def metrics_middleware(request, call_next):
        start_time = time.time()
        
        response = await call_next(request)
        
        duration = time.time() - start_time
        REQUEST_DURATION.observe(duration)
        REQUEST_COUNT.labels(
            method=request.method,
            endpoint=request.url.path,
            status=response.status_code
        ).inc()
        
        return response
    
    @app.get("/metrics")
    async def get_metrics():
        return Response(generate_latest(), media_type="text/plain")
```

### Frontend Metrics (React)

Add to `frontend/src/monitoring.ts`:

```typescript
// Performance monitoring
export const trackPageLoad = (pageName: string) => {
  const loadTime = performance.now();
  // Send to analytics service
  fetch('/api/metrics/page-load', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      page: pageName,
      loadTime: loadTime,
      timestamp: Date.now()
    })
  });
};

// Error tracking
export const trackError = (error: Error, context: string) => {
  // Send to Sentry or custom error tracking
  console.error(`Error in ${context}:`, error);
  
  fetch('/api/metrics/error', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      message: error.message,
      stack: error.stack,
      context: context,
      timestamp: Date.now(),
      userAgent: navigator.userAgent
    })
  });
};

// User interaction tracking
export const trackUserAction = (action: string, details?: any) => {
  fetch('/api/metrics/user-action', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      action: action,
      details: details,
      timestamp: Date.now()
    })
  });
};
```

## 📱 Uptime Monitoring Setup

### Uptime Kuma Configuration

1. **Access Uptime Kuma**: http://localhost:3002
2. **Create Monitors**:
   - Main website (https://recontactical.com)
   - API endpoint (https://api.recontactical.com/health)
   - Database connectivity
   - External API dependencies

3. **Configure Notifications**:
   - Email alerts
   - Slack integration
   - Discord webhooks
   - SMS notifications (via Twilio)

### External Monitoring Services

**Pingdom Setup**:
```bash
# Monitor main endpoints
- https://recontactical.com (every 1 minute)
- https://api.recontactical.com/health (every 1 minute)
- https://api.recontactical.com/api/search (POST with test data, every 5 minutes)
```

**StatusCake Configuration**:
- Website uptime checks
- SSL certificate monitoring
- Performance testing from multiple locations

## 🚨 Incident Response Procedures

### Alert Escalation Matrix

**Level 1 - Warning (15 minutes)**:
- Email to devops@recontactical.com
- Slack notification in #alerts channel

**Level 2 - Critical (5 minutes)**:
- Email to oncall@recontactical.com
- PagerDuty alert
- SMS to on-call engineer
- Slack notification in #critical-alerts

**Level 3 - Emergency (1 minute)**:
- Call on-call engineer
- Email to all stakeholders
- Auto-create incident in PagerDuty
- Execute automated recovery procedures

### Automated Recovery Procedures

Create `scripts/auto-recovery.sh`:

```bash
#!/bin/bash

# Automated recovery procedures for common issues

LOG_FILE="/var/log/recontactical-recovery.log"
DATE=$(date '+%Y-%m-%d %H:%M:%S')

log_message() {
    echo "[$DATE] $1" | tee -a $LOG_FILE
}

# Check if service is responding
check_service() {
    local service_url=$1
    local service_name=$2
    
    if ! curl -f -s --max-time 10 $service_url > /dev/null; then
        log_message "RECOVERY: $service_name is down, attempting restart"
        return 1
    fi
    return 0
}

# Restart Docker containers
restart_containers() {
    log_message "RECOVERY: Restarting Docker containers"
    docker-compose restart
    sleep 30
}

# Clear Redis cache
clear_cache() {
    log_message "RECOVERY: Clearing Redis cache"
    docker-compose exec redis redis-cli FLUSHDB
}

# Check disk space and clean logs
cleanup_disk() {
    local disk_usage=$(df / | tail -1 | awk '{print $5}' | sed 's/%//')
    if [ $disk_usage -gt 85 ]; then
        log_message "RECOVERY: Disk usage high ($disk_usage%), cleaning logs"
        find /var/log -name "*.log" -type f -mtime +7 -delete
        docker system prune -f
    fi
}

# Main recovery routine
main() {
    log_message "RECOVERY: Starting automated recovery check"
    
    # Check services
    if ! check_service "https://api.recontactical.com/health" "Backend"; then
        restart_containers
        sleep 30
        if ! check_service "https://api.recontactical.com/health" "Backend"; then
            log_message "RECOVERY: Backend still down after restart, escalating"
            # Send critical alert
            curl -X POST "https://events.pagerduty.com/v2/enqueue" \
                -H "Content-Type: application/json" \
                -d '{"payload": {"summary": "Automated recovery failed for backend", "severity": "critical", "source": "auto-recovery"}}'
        fi
    fi
    
    if ! check_service "https://recontactical.com" "Frontend"; then
        restart_containers
    fi
    
    # Cleanup tasks
    cleanup_disk
    
    log_message "RECOVERY: Automated recovery check completed"
}

main "$@"
```

## 📊 Log Management

### Centralized Logging with ELK Stack

Create `docker-compose.logging.yml`:

```yaml
version: '3.8'

services:
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:8.11.0
    container_name: elasticsearch
    environment:
      - discovery.type=single-node
      - "ES_JAVA_OPTS=-Xms512m -Xmx512m"
      - xpack.security.enabled=false
    ports:
      - "9200:9200"
    volumes:
      - elasticsearch_data:/usr/share/elasticsearch/data

  logstash:
    image: docker.elastic.co/logstash/logstash:8.11.0
    container_name: logstash
    ports:
      - "5044:5044"
    volumes:
      - ./logging/logstash:/usr/share/logstash/pipeline
    depends_on:
      - elasticsearch

  kibana:
    image: docker.elastic.co/kibana/kibana:8.11.0
    container_name: kibana
    ports:
      - "5601:5601"
    environment:
      - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
    depends_on:
      - elasticsearch

  filebeat:
    image: docker.elastic.co/beats/filebeat:8.11.0
    container_name: filebeat
    user: root
    volumes:
      - ./logging/filebeat/filebeat.yml:/usr/share/filebeat/filebeat.yml:ro
      - /var/lib/docker/containers:/var/lib/docker/containers:ro
      - /var/run/docker.sock:/var/run/docker.sock:ro
    depends_on:
      - logstash

volumes:
  elasticsearch_data:
```

### Log Rotation Configuration

Create `/etc/logrotate.d/recontactical`:

```
/var/log/recontactical/*.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    notifempty
    create 644 root root
    postrotate
        docker kill -s USR1 $(docker ps -q --filter ancestor=recontactical/backend)
    endscript
}
```

## 🔍 Performance Monitoring

### Key Performance Indicators (KPIs)

**System Performance**:
- CPU utilization: <70% average
- Memory usage: <80% average  
- Disk I/O: <80% utilization
- Network latency: <50ms average

**Application Performance**:
- API response time: <2s (95th percentile)
- Search completion time: <5s average
- Error rate: <1% of requests
- Uptime: >99.9% monthly

**Business Performance**:
- Daily active users: Growth target +10% monthly
- Search success rate: >90%
- User retention: >85% monthly
- Feature adoption: >60% for new features

### Performance Optimization Triggers

**Automatic Scaling Triggers**:
- CPU usage >80% for 10 minutes → Scale up
- Memory usage >85% for 5 minutes → Scale up  
- Request queue >100 → Scale up
- Error rate >5% for 5 minutes → Investigate

**Alert Thresholds**:
- Response time >3s → Warning
- Response time >5s → Critical
- Error rate >2% → Warning
- Error rate >5% → Critical

## 📞 On-Call Procedures

### On-Call Rotation Schedule

**Primary On-Call**: 24/7 coverage, 1-week rotations
**Secondary On-Call**: Backup support, escalation after 15 minutes
**Escalation Path**: Primary → Secondary → Team Lead → Engineering Manager

### On-Call Responsibilities

1. **Response Times**:
   - Critical alerts: 5 minutes
   - Warning alerts: 15 minutes
   - After-hours: 10 minutes

2. **Initial Response**:
   - Acknowledge alert within response time
   - Begin investigation immediately
   - Update incident status
   - Escalate if needed

3. **Communication**:
   - Update #incidents Slack channel
   - Post status updates every 30 minutes
   - Create post-incident review
   - Document lessons learned

### On-Call Runbook

Create `docs/on-call-runbook.md` with:
- Common issues and solutions
- Service architecture overview
- Emergency contact information
- Escalation procedures
- Recovery commands and scripts

---

*This monitoring setup ensures 24/7 visibility into reCONTACT system health, performance, and business metrics with automated alerting and recovery procedures.*
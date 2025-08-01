#!/bin/bash

# VALID REQUEST Monitoring Setup Script
# Configures Prometheus, Grafana, and alerting for production deployment
# Domain: validre.quest

set -euo pipefail

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Script configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DOMAIN="validre.quest"

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Create Prometheus configuration
create_prometheus_config() {
    print_status "Creating Prometheus configuration..."
    
    mkdir -p docker/prometheus/rules
    
    cat > docker/prometheus/prometheus-prod.yml << 'EOF'
# VALID REQUEST Prometheus Configuration
global:
  scrape_interval: 15s
  evaluation_interval: 15s
  external_labels:
    monitor: 'validrequest-monitor'
    instance: 'validre.quest'

# Rule files
rule_files:
  - "/etc/prometheus/rules/*.yml"

# Scrape configurations
scrape_configs:
  # Prometheus itself
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']
    scrape_interval: 30s

  # Node Exporter (system metrics)
  - job_name: 'node-exporter'
    static_configs:
      - targets: ['node-exporter:9100']
    scrape_interval: 15s

  # Backend API metrics
  - job_name: 'validrequest-backend'
    static_configs:
      - targets: ['backend:8000']
    metrics_path: '/metrics'
    scrape_interval: 15s
    scrape_timeout: 10s

  # Nginx metrics (if nginx-prometheus-exporter is enabled)
  - job_name: 'nginx'
    static_configs:
      - targets: ['nginx:9113']
    scrape_interval: 15s

  # PostgreSQL metrics
  - job_name: 'postgres'
    static_configs:
      - targets: ['postgres-exporter:9187']
    scrape_interval: 30s

  # Redis metrics
  - job_name: 'redis'
    static_configs:
      - targets: ['redis-exporter:9121']
    scrape_interval: 30s

  # ElasticSearch metrics
  - job_name: 'elasticsearch'
    static_configs:
      - targets: ['elasticsearch:9200']
    metrics_path: '/_prometheus/metrics'
    scrape_interval: 30s

  # Docker container metrics
  - job_name: 'docker'
    static_configs:
      - targets: ['cadvisor:8080']
    scrape_interval: 30s

  # Blackbox exporter for external monitoring
  - job_name: 'blackbox-http'
    metrics_path: /probe
    params:
      module: [http_2xx]
    static_configs:
      - targets:
        - https://validre.quest
        - https://validre.quest/health
        - https://validre.quest/api/v1/health
    relabel_configs:
      - source_labels: [__address__]
        target_label: __param_target
      - source_labels: [__param_target]
        target_label: instance
      - target_label: __address__
        replacement: blackbox-exporter:9115

# Alertmanager configuration
alerting:
  alertmanagers:
    - static_configs:
        - targets:
          - alertmanager:9093

EOF

    print_status "Prometheus configuration created"
}

# Create alerting rules
create_alerting_rules() {
    print_status "Creating Prometheus alerting rules..."
    
    cat > docker/prometheus/rules/validrequest-alerts.yml << 'EOF'
groups:
  - name: validrequest.rules
    rules:
      # High-level service availability
      - alert: ServiceDown
        expr: up == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Service {{ $labels.job }} is down"
          description: "Service {{ $labels.job }} has been down for more than 1 minute."

      - alert: HighErrorRate
        expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.1
        for: 2m
        labels:
          severity: warning
        annotations:
          summary: "High error rate on {{ $labels.instance }}"
          description: "Error rate is {{ $value }} errors per second."

      # System resource alerts
      - alert: HighCPUUsage
        expr: 100 - (avg by(instance) (irate(node_cpu_seconds_total{mode="idle"}[5m])) * 100) > 80
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High CPU usage on {{ $labels.instance }}"
          description: "CPU usage is above 80% for more than 5 minutes."

      - alert: HighMemoryUsage
        expr: (node_memory_MemTotal_bytes - node_memory_MemAvailable_bytes) / node_memory_MemTotal_bytes * 100 > 85
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High memory usage on {{ $labels.instance }}"
          description: "Memory usage is above 85% for more than 5 minutes."

      - alert: DiskSpaceLow
        expr: (node_filesystem_avail_bytes{mountpoint="/"} / node_filesystem_size_bytes{mountpoint="/"}) * 100 < 10
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "Low disk space on {{ $labels.instance }}"
          description: "Disk space is below 10% on root filesystem."

      # Database alerts
      - alert: PostgreSQLDown
        expr: pg_up == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "PostgreSQL is down"
          description: "PostgreSQL database is not responding."

      - alert: PostgreSQLTooManyConnections
        expr: sum by (instance) (pg_stat_activity_count) > 180
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "PostgreSQL too many connections"
          description: "PostgreSQL has {{ $value }} connections (> 180)."

      - alert: RedisDown
        expr: redis_up == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Redis is down"
          description: "Redis cache server is not responding."

      - alert: RedisHighMemoryUsage
        expr: redis_memory_used_bytes / redis_memory_max_bytes * 100 > 90
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "Redis high memory usage"
          description: "Redis memory usage is above 90%."

      # Application specific alerts
      - alert: BackupFailed
        expr: increase(backup_job_failures_total[1h]) > 0
        for: 0m
        labels:
          severity: critical
        annotations:
          summary: "Backup job failed"
          description: "Backup job has failed. Check backup logs immediately."

      - alert: SSLCertificateExpiring
        expr: probe_ssl_earliest_cert_expiry - time() < 86400 * 30
        for: 1h
        labels:
          severity: warning
        annotations:
          summary: "SSL certificate expiring soon"
          description: "SSL certificate expires in {{ $value | humanizeDuration }}."

      - alert: WebsiteDown
        expr: probe_success{job="blackbox-http"} == 0
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: "Website is down"
          description: "Website {{ $labels.instance }} is not accessible."

      - alert: SlowResponseTime
        expr: probe_duration_seconds{job="blackbox-http"} > 5
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "Slow response time"
          description: "Response time for {{ $labels.instance }} is {{ $value }}s."

      # ElasticSearch alerts
      - alert: ElasticSearchClusterRed
        expr: elasticsearch_cluster_health_status{color="red"} == 1
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "ElasticSearch cluster status is RED"
          description: "ElasticSearch cluster health is RED. Data loss may occur."

      - alert: ElasticSearchClusterYellow
        expr: elasticsearch_cluster_health_status{color="yellow"} == 1
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "ElasticSearch cluster status is YELLOW"
          description: "ElasticSearch cluster health is YELLOW for more than 10 minutes."

EOF

    print_status "Alerting rules created"
}

# Create Grafana configuration
create_grafana_config() {
    print_status "Creating Grafana configuration..."
    
    mkdir -p docker/grafana/provisioning/{datasources,dashboards}
    mkdir -p docker/grafana/dashboards
    
    # Datasource configuration
    cat > docker/grafana/provisioning/datasources/prometheus.yml << 'EOF'
apiVersion: 1

datasources:
  - name: Prometheus
    type: prometheus
    access: proxy
    url: http://prometheus:9090
    isDefault: true
    editable: true
    jsonData:
      timeInterval: 15s
      httpMethod: POST

  - name: Loki
    type: loki
    access: proxy
    url: http://loki:3100
    isDefault: false
    editable: true

EOF

    # Dashboard provisioning
    cat > docker/grafana/provisioning/dashboards/dashboards.yml << 'EOF'
apiVersion: 1

providers:
  - name: 'VALID REQUEST Dashboards'
    orgId: 1
    folder: 'VALID REQUEST'
    type: file
    disableDeletion: false
    updateIntervalSeconds: 10
    allowUiUpdates: true
    options:
      path: /etc/grafana/dashboards

EOF

    print_status "Grafana configuration created"
}

# Create main dashboard
create_main_dashboard() {
    print_status "Creating main Grafana dashboard..."
    
    cat > docker/grafana/dashboards/validrequest-overview.json << 'EOF'
{
  "dashboard": {
    "id": null,
    "title": "VALID REQUEST - Overview",
    "tags": ["validrequest", "overview"],
    "timezone": "browser",
    "panels": [
      {
        "id": 1,
        "title": "Service Status",
        "type": "stat",
        "targets": [
          {
            "expr": "up{job=~\"validrequest-.*\"}",
            "legendFormat": "{{ job }}"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "color": {
              "mode": "thresholds"
            },
            "thresholds": {
              "steps": [
                {"color": "red", "value": 0},
                {"color": "green", "value": 1}
              ]
            },
            "mappings": [
              {"options": {"0": {"text": "DOWN"}}, "type": "value"},
              {"options": {"1": {"text": "UP"}}, "type": "value"}
            ]
          }
        },
        "gridPos": {"h": 8, "w": 12, "x": 0, "y": 0}
      },
      {
        "id": 2,
        "title": "Response Time",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(http_request_duration_seconds_sum[5m]) / rate(http_request_duration_seconds_count[5m])",
            "legendFormat": "Avg Response Time"
          }
        ],
        "yAxes": [
          {"label": "seconds", "min": 0}
        ],
        "gridPos": {"h": 8, "w": 12, "x": 12, "y": 0}
      },
      {
        "id": 3,
        "title": "HTTP Requests",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(http_requests_total[5m])",
            "legendFormat": "{{ method }} {{ status }}"
          }
        ],
        "yAxes": [
          {"label": "requests/sec", "min": 0}
        ],
        "gridPos": {"h": 8, "w": 24, "x": 0, "y": 8}
      },
      {
        "id": 4,
        "title": "System Resources",
        "type": "graph",
        "targets": [
          {
            "expr": "100 - (avg(irate(node_cpu_seconds_total{mode=\"idle\"}[5m])) * 100)",
            "legendFormat": "CPU Usage %"
          },
          {
            "expr": "(node_memory_MemTotal_bytes - node_memory_MemAvailable_bytes) / node_memory_MemTotal_bytes * 100",
            "legendFormat": "Memory Usage %"
          }
        ],
        "yAxes": [
          {"label": "percent", "min": 0, "max": 100}
        ],
        "gridPos": {"h": 8, "w": 24, "x": 0, "y": 16}
      }
    ],
    "time": {"from": "now-1h", "to": "now"},
    "refresh": "30s"
  }
}
EOF

    print_status "Main dashboard created"
}

# Create alerting configuration
create_alertmanager_config() {
    print_status "Creating Alertmanager configuration..."
    
    mkdir -p docker/alertmanager
    
    cat > docker/alertmanager/alertmanager.yml << 'EOF'
global:
  smtp_smarthost: 'localhost:587'
  smtp_from: 'alerts@validre.quest'
  slack_api_url: '${SLACK_WEBHOOK_URL}'

route:
  group_by: ['alertname']
  group_wait: 10s
  group_interval: 10s
  repeat_interval: 1h
  receiver: 'web.hook'
  routes:
    - match:
        severity: critical
      receiver: 'critical-alerts'
    - match:
        severity: warning
      receiver: 'warning-alerts'

receivers:
  - name: 'web.hook'
    webhook_configs:
      - url: 'http://webhook:5000/webhook'

  - name: 'critical-alerts'
    slack_configs:
      - channel: '#alerts'
        title: 'CRITICAL: {{ range .Alerts }}{{ .Annotations.summary }}{{ end }}'
        text: '{{ range .Alerts }}{{ .Annotations.description }}{{ end }}'
        color: 'danger'
    email_configs:
      - to: 'admin@validre.quest'
        subject: 'CRITICAL ALERT: {{ .GroupLabels.alertname }}'
        body: |
          Alert Details:
          {{ range .Alerts }}
          Alert: {{ .Annotations.summary }}
          Description: {{ .Annotations.description }}
          Instance: {{ .Labels.instance }}
          {{ end }}

  - name: 'warning-alerts'
    slack_configs:
      - channel: '#monitoring'
        title: 'WARNING: {{ range .Alerts }}{{ .Annotations.summary }}{{ end }}'
        text: '{{ range .Alerts }}{{ .Annotations.description }}{{ end }}'
        color: 'warning'

inhibit_rules:
  - source_match:
      severity: 'critical'
    target_match:
      severity: 'warning'
    equal: ['alertname', 'instance']

EOF

    print_status "Alertmanager configuration created"
}

# Create monitoring docker-compose extension
create_monitoring_compose() {
    print_status "Creating monitoring docker-compose extension..."
    
    cat > docker-compose.monitoring.yml << 'EOF'
version: '3.9'

# VALID REQUEST Monitoring Extension
# Extends the main production compose with monitoring services

services:
  # Alertmanager for alert management
  alertmanager:
    image: prom/alertmanager:latest
    container_name: validrequest-alertmanager
    ports:
      - "9093:9093"
    volumes:
      - ./docker/alertmanager:/etc/alertmanager:ro
      - alertmanager_data:/alertmanager
    command:
      - '--config.file=/etc/alertmanager/alertmanager.yml'
      - '--storage.path=/alertmanager'
      - '--web.external-url=https://validre.quest/alertmanager'
    networks:
      - validrequest-network
    restart: unless-stopped
    deploy:
      resources:
        limits:
          memory: 256M
        reservations:
          memory: 128M

  # PostgreSQL Exporter
  postgres-exporter:
    image: prometheuscommunity/postgres-exporter:latest
    container_name: validrequest-postgres-exporter
    environment:
      DATA_SOURCE_NAME: "postgresql://${POSTGRES_USER}:${POSTGRES_PASSWORD}@postgres:5432/${POSTGRES_DB}?sslmode=disable"
    depends_on:
      - postgres
    networks:
      - validrequest-network
    restart: unless-stopped
    deploy:
      resources:
        limits:
          memory: 128M
        reservations:
          memory: 64M

  # Redis Exporter
  redis-exporter:
    image: oliver006/redis_exporter:latest
    container_name: validrequest-redis-exporter
    environment:
      REDIS_ADDR: "redis://redis:6379"
      REDIS_PASSWORD: "${REDIS_PASSWORD}"
    depends_on:
      - redis
    networks:
      - validrequest-network
    restart: unless-stopped
    deploy:
      resources:
        limits:
          memory: 128M
        reservations:
          memory: 64M

  # Blackbox Exporter for external monitoring
  blackbox-exporter:
    image: prom/blackbox-exporter:latest
    container_name: validrequest-blackbox-exporter
    volumes:
      - ./docker/blackbox:/etc/blackbox_exporter:ro
    networks:
      - validrequest-network
    restart: unless-stopped
    deploy:
      resources:
        limits:
          memory: 128M
        reservations:
          memory: 64M

  # cAdvisor for container metrics
  cadvisor:
    image: gcr.io/cadvisor/cadvisor:latest
    container_name: validrequest-cadvisor
    volumes:
      - /:/rootfs:ro
      - /var/run:/var/run:ro
      - /sys:/sys:ro
      - /var/lib/docker/:/var/lib/docker:ro
      - /dev/disk/:/dev/disk:ro
    privileged: true
    devices:
      - /dev/kmsg
    networks:
      - validrequest-network
    restart: unless-stopped
    deploy:
      resources:
        limits:
          memory: 256M
        reservations:
          memory: 128M

  # Loki for log aggregation
  loki:
    image: grafana/loki:latest
    container_name: validrequest-loki
    ports:
      - "3100:3100"
    volumes:
      - ./docker/loki:/etc/loki:ro
      - loki_data:/loki
    command: -config.file=/etc/loki/local-config.yaml
    networks:
      - validrequest-network
    restart: unless-stopped
    deploy:
      resources:
        limits:
          memory: 512M
        reservations:
          memory: 256M

  # Promtail for log collection
  promtail:
    image: grafana/promtail:latest
    container_name: validrequest-promtail
    volumes:
      - ./docker/promtail:/etc/promtail:ro
      - /var/log:/var/log:ro
      - nginx_logs:/var/log/nginx:ro
      - backend_logs:/var/log/backend:ro
    command: -config.file=/etc/promtail/config.yml
    networks:
      - validrequest-network
    restart: unless-stopped
    deploy:
      resources:
        limits:
          memory: 256M
        reservations:
          memory: 128M

volumes:
  alertmanager_data:
    driver: local
  loki_data:
    driver: local

EOF

    print_status "Monitoring docker-compose extension created"
}

# Create health check script
create_health_check_script() {
    print_status "Creating health check script..."
    
    mkdir -p scripts
    
    cat > scripts/health-check.sh << 'EOF'
#!/bin/bash

# VALID REQUEST Health Check Script
# Monitors all services and sends alerts if issues detected

set -euo pipefail

DOMAIN="validre.quest"
LOG_FILE="/var/log/validrequest/health-check.log"
ALERT_WEBHOOK="${SLACK_WEBHOOK_URL}"

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Logging function
log() {
    echo -e "${GREEN}$(date '+%Y-%m-%d %H:%M:%S')${NC} - $1" | tee -a "$LOG_FILE"
}

log_error() {
    echo -e "${RED}$(date '+%Y-%m-%d %H:%M:%S') ERROR${NC} - $1" | tee -a "$LOG_FILE"
}

log_warning() {
    echo -e "${YELLOW}$(date '+%Y-%m-%d %H:%M:%S') WARN${NC} - $1" | tee -a "$LOG_FILE"
}

# Send alert function
send_alert() {
    local message="$1"
    local severity="${2:-warning}"
    
    if [[ -n "$ALERT_WEBHOOK" ]]; then
        local color="warning"
        [[ "$severity" == "critical" ]] && color="danger"
        
        curl -X POST -H 'Content-type: application/json' \
            --data "{
                \"text\": \"🚨 VALID REQUEST Health Alert\",
                \"attachments\": [{
                    \"color\": \"$color\",
                    \"text\": \"$message\"
                }]
            }" \
            "$ALERT_WEBHOOK" 2>/dev/null || log_error "Failed to send alert"
    fi
}

# Check website accessibility
check_website() {
    log "Checking website accessibility..."
    
    if curl -sf "https://$DOMAIN/health" > /dev/null; then
        log "✅ Website is accessible"
        return 0
    else
        log_error "❌ Website is not accessible"
        send_alert "Website https://$DOMAIN is not accessible" "critical"
        return 1
    fi
}

# Check API health
check_api() {
    log "Checking API health..."
    
    if curl -sf "https://$DOMAIN/api/v1/health" > /dev/null; then
        log "✅ API is healthy"
        return 0
    else
        log_error "❌ API health check failed"
        send_alert "API health check failed at https://$DOMAIN/api/v1/health" "critical"
        return 1
    fi
}

# Check Docker services
check_services() {
    log "Checking Docker services..."
    
    local failed_services=()
    local services=("postgres" "redis" "elasticsearch" "backend" "frontend" "nginx")
    
    for service in "${services[@]}"; do
        if docker-compose -f docker-compose.prod.yml ps "$service" | grep -q "Up"; then
            log "✅ Service $service is running"
        else
            log_error "❌ Service $service is not running"
            failed_services+=("$service")
        fi
    done
    
    if [[ ${#failed_services[@]} -gt 0 ]]; then
        local failed_list=$(IFS=', '; echo "${failed_services[*]}")
        send_alert "Services not running: $failed_list" "critical"
        return 1
    else
        log "✅ All services are running"
        return 0
    fi
}

# Check SSL certificate
check_ssl() {
    log "Checking SSL certificate..."
    
    local expiry_date=$(echo | openssl s_client -servername "$DOMAIN" -connect "$DOMAIN:443" 2>/dev/null | openssl x509 -noout -dates | grep "notAfter" | cut -d= -f2)
    local expiry_epoch=$(date -d "$expiry_date" +%s)
    local current_epoch=$(date +%s)
    local days_left=$(( (expiry_epoch - current_epoch) / 86400 ))
    
    if [[ $days_left -lt 30 ]]; then
        log_warning "⚠️ SSL certificate expires in $days_left days"
        send_alert "SSL certificate for $DOMAIN expires in $days_left days" "warning"
    else
        log "✅ SSL certificate is valid for $days_left more days"
    fi
}

# Check disk space
check_disk_space() {
    log "Checking disk space..."
    
    local usage=$(df / | awk 'NR==2 {print $5}' | sed 's/%//')
    
    if [[ $usage -gt 90 ]]; then
        log_error "❌ Disk usage is ${usage}% (critical)"
        send_alert "Disk usage is ${usage}% on validre.quest server" "critical"
    elif [[ $usage -gt 80 ]]; then
        log_warning "⚠️ Disk usage is ${usage}% (warning)"
        send_alert "Disk usage is ${usage}% on validre.quest server" "warning"
    else
        log "✅ Disk usage is ${usage}% (healthy)"
    fi
}

# Check memory usage
check_memory() {
    log "Checking memory usage..."
    
    local usage=$(free | awk 'NR==2{printf "%.0f", $3*100/$2}')
    
    if [[ $usage -gt 90 ]]; then
        log_error "❌ Memory usage is ${usage}% (critical)"
        send_alert "Memory usage is ${usage}% on validre.quest server" "critical"
    elif [[ $usage -gt 80 ]]; then
        log_warning "⚠️ Memory usage is ${usage}% (warning)"
        send_alert "Memory usage is ${usage}% on validre.quest server" "warning"
    else
        log "✅ Memory usage is ${usage}% (healthy)"
    fi
}

# Main health check
main() {
    log "Starting VALID REQUEST health check..."
    
    local checks_failed=0
    
    # Run all checks
    check_website || ((checks_failed++))
    check_api || ((checks_failed++))
    check_services || ((checks_failed++))
    check_ssl || ((checks_failed++))
    check_disk_space || ((checks_failed++))
    check_memory || ((checks_failed++))
    
    if [[ $checks_failed -eq 0 ]]; then
        log "✅ All health checks passed"
    else
        log_error "❌ $checks_failed health check(s) failed"
        exit 1
    fi
    
    log "Health check completed"
}

# Create log directory
mkdir -p "$(dirname "$LOG_FILE")"

# Run main function
main "$@"

EOF

    chmod +x scripts/health-check.sh
    print_status "Health check script created"
}

# Create installation script
create_install_script() {
    print_status "Creating monitoring installation script..."
    
    cat > install-monitoring.sh << 'EOF'
#!/bin/bash

# VALID REQUEST Monitoring Installation Script
# Installs and configures all monitoring components

set -euo pipefail

print_status() {
    echo -e "\033[0;32m[INFO]\033[0m $1"
}

print_status "Installing VALID REQUEST monitoring stack..."

# Create directories
mkdir -p /var/log/validrequest
mkdir -p /opt/validrequest/scripts

# Copy scripts
cp scripts/health-check.sh /opt/validrequest/scripts/
chmod +x /opt/validrequest/scripts/health-check.sh

# Setup cron jobs
print_status "Setting up monitoring cron jobs..."
(crontab -l 2>/dev/null; echo "*/5 * * * * /opt/validrequest/scripts/health-check.sh") | crontab -

# Start monitoring services
print_status "Starting monitoring services..."
docker-compose -f docker-compose.prod.yml -f docker-compose.monitoring.yml up -d

# Wait for services to start
sleep 30

# Import Grafana dashboards
print_status "Importing Grafana dashboards..."
# Dashboard import commands would go here

print_status "Monitoring installation completed!"
print_status "Access URLs:"
print_status "  - Grafana: https://validre.quest/grafana"
print_status "  - Prometheus: https://validre.quest/prometheus"
print_status "  - Alertmanager: https://validre.quest/alertmanager"

EOF

    chmod +x install-monitoring.sh
    print_status "Monitoring installation script created"
}

# Main function
main() {
    print_status "Setting up VALID REQUEST monitoring system..."
    
    create_prometheus_config
    create_alerting_rules
    create_grafana_config
    create_main_dashboard
    create_alertmanager_config
    create_monitoring_compose
    create_health_check_script
    create_install_script
    
    print_status "Monitoring setup completed!"
    print_status ""
    print_status "Next steps:"
    print_status "1. Update .env.production with monitoring credentials"
    print_status "2. Run: ./install-monitoring.sh"
    print_status "3. Configure alert channels (Slack, email, etc.)"
    print_status "4. Test alerting by triggering test alerts"
    print_status ""
    print_status "Monitoring will be available at:"
    print_status "  - Grafana: https://validre.quest/grafana"
    print_status "  - Prometheus: https://validre.quest/prometheus"
    print_status "  - Alertmanager: https://validre.quest/alertmanager"
}

# Run main function
main "$@"
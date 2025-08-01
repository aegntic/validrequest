# reCONTACT DevOps Runbook

## Table of Contents
1. [Infrastructure Overview](#infrastructure-overview)
2. [Deployment Procedures](#deployment-procedures)
3. [Monitoring & Alerting](#monitoring--alerting)
4. [Incident Response](#incident-response)
5. [Scaling Operations](#scaling-operations)
6. [Backup & Recovery](#backup--recovery)
7. [Security Operations](#security-operations)
8. [Performance Tuning](#performance-tuning)
9. [Disaster Recovery](#disaster-recovery)
10. [Maintenance Procedures](#maintenance-procedures)

## 1. Infrastructure Overview

### 1.1 Architecture Summary
```
Production Environment:
├── AWS Region: us-east-1 (Primary), us-west-2 (DR)
├── Kubernetes: EKS 1.28
├── Database: RDS PostgreSQL 15 (Multi-AZ)
├── Cache: ElastiCache Redis 7
├── CDN: CloudFront
├── Load Balancer: ALB with WAF
└── Monitoring: Datadog, Prometheus, Grafana
```

### 1.2 Service Map
```yaml
Core Services:
  API Gateway:
    - Deployment: api-gateway
    - Namespace: production
    - Replicas: 3-10 (HPA)
    - CPU: 1000m
    - Memory: 2Gi
    
  Search Service:
    - Deployment: search-service
    - Namespace: production
    - Replicas: 5-20 (HPA)
    - CPU: 2000m
    - Memory: 4Gi
    
  Worker Service:
    - Deployment: worker-service
    - Namespace: production
    - Replicas: 10-50 (KEDA)
    - CPU: 2000m
    - Memory: 4Gi

Data Services:
  PostgreSQL:
    - Type: RDS Aurora
    - Instance: db.r6g.2xlarge
    - Storage: 1TB SSD
    - Replicas: 2 read replicas
    
  Redis:
    - Type: ElastiCache
    - Instance: cache.r6g.xlarge
    - Nodes: 3 (Redis Sentinel)
    
  ElasticSearch:
    - Type: OpenSearch
    - Instance: m5.xlarge.search
    - Nodes: 3
```

### 1.3 Access Control
```bash
# AWS Access
aws configure --profile recontactical-prod
export AWS_PROFILE=recontactical-prod

# Kubernetes Access
aws eks update-kubeconfig --name recontactical-prod-cluster
kubectl config use-context recontactical-prod

# Database Access (via Bastion)
ssh -L 5432:postgres.cluster-xyz.us-east-1.rds.amazonaws.com:5432 \
    ec2-user@bastion.recontactical.com
```

## 2. Deployment Procedures

### 2.1 Standard Deployment Process

#### Pre-deployment Checklist
```bash
#!/bin/bash
# pre-deploy.sh

echo "🔍 Pre-deployment checks..."

# 1. Verify branch
BRANCH=$(git rev-parse --abbrev-ref HEAD)
if [ "$BRANCH" != "main" ]; then
    echo "❌ Error: Not on main branch"
    exit 1
fi

# 2. Run tests
echo "Running tests..."
make test-all

# 3. Check database migrations
echo "Checking migrations..."
python manage.py showmigrations --plan

# 4. Verify environment variables
echo "Checking environment..."
./scripts/verify-env.sh production

# 5. Build and scan images
echo "Building images..."
make build-prod

echo "Scanning for vulnerabilities..."
trivy image recontactical/api:latest

echo "✅ Pre-deployment checks passed!"
```

#### Blue-Green Deployment
```bash
#!/bin/bash
# deploy-blue-green.sh

VERSION=$1
ENVIRONMENT=${2:-production}

echo "🚀 Starting Blue-Green deployment of v${VERSION} to ${ENVIRONMENT}"

# 1. Deploy to Blue environment
kubectl set image deployment/api-blue \
    api=recontactical/api:${VERSION} \
    -n ${ENVIRONMENT}

# 2. Wait for rollout
kubectl rollout status deployment/api-blue -n ${ENVIRONMENT}

# 3. Run smoke tests
./scripts/smoke-tests.sh blue

# 4. Switch traffic to Blue
kubectl patch service api-service \
    -p '{"spec":{"selector":{"version":"blue"}}}' \
    -n ${ENVIRONMENT}

# 5. Monitor for 5 minutes
echo "Monitoring new deployment..."
sleep 300

# 6. If stable, update Green
kubectl set image deployment/api-green \
    api=recontactical/api:${VERSION} \
    -n ${ENVIRONMENT}

echo "✅ Deployment complete!"
```

#### Canary Deployment
```yaml
# canary-deployment.yaml
apiVersion: flagger.app/v1beta1
kind: Canary
metadata:
  name: api-service
  namespace: production
spec:
  targetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: api
  service:
    port: 8000
  analysis:
    interval: 1m
    threshold: 5
    maxWeight: 50
    stepWeight: 10
    metrics:
    - name: request-success-rate
      thresholdRange:
        min: 99
      interval: 30s
    - name: request-duration
      thresholdRange:
        max: 500
      interval: 30s
    webhooks:
    - name: load-test
      url: http://flagger-loadtester.flagger-system/
      timeout: 5s
      metadata:
        cmd: "hey -z 1m -q 10 -c 2 http://api.production:8000/"
```

### 2.2 Rollback Procedures

#### Automated Rollback
```bash
#!/bin/bash
# rollback-automated.sh

# Get previous version
CURRENT_VERSION=$(kubectl get deployment api -n production \
    -o jsonpath='{.spec.template.spec.containers[0].image}' | cut -d: -f2)
    
PREVIOUS_VERSION=$(kubectl rollout history deployment api -n production \
    | tail -2 | head -1 | awk '{print $1}')

echo "🔄 Rolling back from ${CURRENT_VERSION} to revision ${PREVIOUS_VERSION}"

# Rollback deployment
kubectl rollout undo deployment api -n production

# Wait for rollout
kubectl rollout status deployment api -n production

# Verify
./scripts/smoke-tests.sh production

echo "✅ Rollback complete!"
```

#### Database Rollback
```sql
-- rollback-database.sql
BEGIN;

-- Verify current migration
SELECT * FROM schema_migrations ORDER BY version DESC LIMIT 1;

-- Rollback specific migration
DELETE FROM schema_migrations WHERE version = '20250115123456';

-- Execute down migration
\i migrations/20250115123456_down.sql

-- Verify
SELECT * FROM schema_migrations ORDER BY version DESC LIMIT 1;

COMMIT;
```

### 2.3 Emergency Deployment
```bash
#!/bin/bash
# emergency-deploy.sh

COMMIT_SHA=$1
REASON=$2

echo "🚨 EMERGENCY DEPLOYMENT 🚨"
echo "Commit: ${COMMIT_SHA}"
echo "Reason: ${REASON}"

# Skip tests for emergency
export SKIP_TESTS=true

# Build and push
docker build -t recontactical/api:emergency-${COMMIT_SHA} .
docker push recontactical/api:emergency-${COMMIT_SHA}

# Deploy immediately
kubectl set image deployment/api \
    api=recontactical/api:emergency-${COMMIT_SHA} \
    -n production \
    --record

# Scale up for redundancy
kubectl scale deployment/api --replicas=10 -n production

# Alert team
./scripts/alert-team.sh "Emergency deployment: ${REASON}"
```

## 3. Monitoring & Alerting

### 3.1 Dashboard Configuration

#### Grafana Dashboard
```json
{
  "dashboard": {
    "title": "RECONTACTICAL Production Overview",
    "panels": [
      {
        "title": "API Request Rate",
        "targets": [{
          "expr": "sum(rate(http_requests_total[5m])) by (status)"
        }]
      },
      {
        "title": "Search Latency P95",
        "targets": [{
          "expr": "histogram_quantile(0.95, http_request_duration_seconds_bucket)"
        }]
      },
      {
        "title": "Error Rate",
        "targets": [{
          "expr": "sum(rate(http_requests_total{status=~\"5..\"}[5m]))"
        }]
      },
      {
        "title": "Active Users",
        "targets": [{
          "expr": "count(increase(user_activity_total[5m]) > 0)"
        }]
      }
    ]
  }
}
```

#### Prometheus Rules
```yaml
# prometheus-rules.yaml
groups:
  - name: api-alerts
    rules:
    - alert: HighErrorRate
      expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.05
      for: 5m
      labels:
        severity: critical
      annotations:
        summary: "High error rate detected"
        description: "Error rate is {{ $value | humanizePercentage }}"
    
    - alert: HighLatency
      expr: histogram_quantile(0.95, http_request_duration_seconds_bucket) > 1
      for: 10m
      labels:
        severity: warning
      annotations:
        summary: "High API latency"
        description: "P95 latency is {{ $value }}s"
    
    - alert: PodCrashLooping
      expr: rate(kube_pod_container_status_restarts_total[15m]) > 0
      for: 5m
      labels:
        severity: critical
      annotations:
        summary: "Pod {{ $labels.pod }} is crash looping"
```

### 3.2 Log Aggregation

#### Fluentd Configuration
```yaml
# fluentd-config.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: fluentd-config
data:
  fluent.conf: |
    <source>
      @type tail
      path /var/log/containers/*.log
      pos_file /var/log/fluentd-containers.log.pos
      tag kubernetes.*
      <parse>
        @type json
        time_format %Y-%m-%dT%H:%M:%S.%NZ
      </parse>
    </source>
    
    <filter kubernetes.**>
      @type kubernetes_metadata
    </filter>
    
    <match kubernetes.**>
      @type elasticsearch
      host elasticsearch.logging.svc.cluster.local
      port 9200
      logstash_format true
      logstash_prefix kubernetes
      <buffer>
        @type file
        path /var/log/fluentd-buffers/kubernetes.system.buffer
        flush_mode interval
        flush_interval 5s
      </buffer>
    </match>
```

### 3.3 APM Configuration

#### Datadog APM
```python
# datadog_config.py
from ddtrace import config, patch_all

# Configure Datadog APM
config.env = 'production'
config.service = 'recontactical-api'
config.version = os.getenv('APP_VERSION', 'unknown')

# Enable distributed tracing
config.distributed_tracing = True

# Set sampling rules
config.sampling_rules = [
    {
        "service": "recontactical-api",
        "name": "search",
        "sample_rate": 0.1  # Sample 10% of search requests
    },
    {
        "service": "recontactical-api",
        "name": "bulk_search",
        "sample_rate": 1.0  # Sample all bulk searches
    }
]

# Patch all supported libraries
patch_all()

# Custom span tags
from ddtrace import tracer

@tracer.wrap(service='recontactical-api', resource='search')
def search_handler(request):
    span = tracer.current_span()
    span.set_tag('query.type', request.query_type)
    span.set_tag('query.deep_search', request.deep_search)
    span.set_tag('user.id', request.user_id)
    # ... rest of handler
```

## 4. Incident Response

### 4.1 Incident Classification

| Severity | Description | Response Time | Examples |
|----------|-------------|---------------|-----------|
| P0 | Complete outage | Immediate | Site down, data loss |
| P1 | Major degradation | 15 minutes | API errors >10%, search failing |
| P2 | Minor degradation | 1 hour | Slow responses, partial features |
| P3 | Non-critical | 4 hours | UI bugs, reporting delays |

### 4.2 Incident Response Playbook

#### Initial Response
```bash
#!/bin/bash
# incident-response.sh

SEVERITY=$1
DESCRIPTION=$2

echo "🚨 Incident Response Initiated"
echo "Severity: ${SEVERITY}"
echo "Description: ${DESCRIPTION}"

# 1. Create incident channel
./scripts/create-incident-channel.sh "${SEVERITY}-$(date +%Y%m%d-%H%M)"

# 2. Page on-call
if [[ "$SEVERITY" == "P0" ]] || [[ "$SEVERITY" == "P1" ]]; then
    ./scripts/page-oncall.sh "${DESCRIPTION}"
fi

# 3. Start recording
./scripts/start-incident-recording.sh

# 4. Initial diagnostics
echo "Running diagnostics..."
kubectl get pods -n production | grep -v Running
kubectl top nodes
kubectl logs -n production -l app=api --tail=100

# 5. Check recent deployments
kubectl rollout history deployment -n production
```

#### Common Incident Resolutions

##### High Memory Usage
```bash
# Diagnose
kubectl top pods -n production | sort -k3 -r | head -10

# Immediate mitigation
kubectl scale deployment api --replicas=15 -n production

# Find memory leak
kubectl exec -it api-pod-xxx -- pprof -http=:6060 http://localhost:6060/debug/pprof/heap

# Long-term fix
# Update resource limits in deployment
kubectl edit deployment api -n production
```

##### Database Connection Exhaustion
```sql
-- Check connections
SELECT 
    datname,
    usename,
    application_name,
    client_addr,
    state,
    COUNT(*) as connection_count
FROM pg_stat_activity
GROUP BY datname, usename, application_name, client_addr, state
ORDER BY connection_count DESC;

-- Kill idle connections
SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE state = 'idle'
    AND state_change < current_timestamp - interval '5 minutes';

-- Increase connection limit (temporary)
ALTER DATABASE recontactical SET max_connections = 500;
```

##### Redis Memory Full
```bash
# Check memory usage
redis-cli INFO memory

# Clear expired keys
redis-cli --scan --pattern "*" | xargs -L 1000 redis-cli DEL

# Enable eviction policy
redis-cli CONFIG SET maxmemory-policy allkeys-lru

# Flush specific patterns
redis-cli --scan --pattern "cache:*" | xargs redis-cli DEL
```

### 4.3 Post-Incident Process

#### Post-Mortem Template
```markdown
# Incident Post-Mortem: [INCIDENT-ID]

## Summary
- **Date**: [Date]
- **Duration**: [Start time] - [End time] ([Total duration])
- **Severity**: P[0-3]
- **Impact**: [User impact description]
- **Root Cause**: [Brief description]

## Timeline
- **HH:MM** - [Event description]
- **HH:MM** - [Event description]

## Root Cause Analysis
[Detailed explanation of what caused the incident]

## Resolution
[How the incident was resolved]

## Lessons Learned
### What Went Well
- [Item 1]
- [Item 2]

### What Didn't Go Well
- [Item 1]
- [Item 2]

## Action Items
| Action | Owner | Due Date | Status |
|--------|-------|----------|---------|
| [Action 1] | [Name] | [Date] | [ ] |
| [Action 2] | [Name] | [Date] | [ ] |

## Supporting Data
- [Link to logs]
- [Link to metrics]
- [Link to recording]
```

## 5. Scaling Operations

### 5.1 Horizontal Pod Autoscaling
```yaml
# hpa-config.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: api-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: api
  minReplicas: 5
  maxReplicas: 50
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
  - type: Pods
    pods:
      metric:
        name: http_requests_per_second
      target:
        type: AverageValue
        averageValue: "1000"
  behavior:
    scaleUp:
      stabilizationWindowSeconds: 60
      policies:
      - type: Percent
        value: 100
        periodSeconds: 60
      - type: Pods
        value: 10
        periodSeconds: 60
    scaleDown:
      stabilizationWindowSeconds: 300
      policies:
      - type: Percent
        value: 10
        periodSeconds: 60
```

### 5.2 Cluster Autoscaling
```yaml
# cluster-autoscaler.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: cluster-autoscaler
  namespace: kube-system
spec:
  template:
    spec:
      containers:
      - image: k8s.gcr.io/autoscaling/cluster-autoscaler:v1.21.0
        name: cluster-autoscaler
        command:
        - ./cluster-autoscaler
        - --v=4
        - --stderrthreshold=info
        - --cloud-provider=aws
        - --skip-nodes-with-local-storage=false
        - --expander=least-waste
        - --node-group-auto-discovery=asg:tag=k8s.io/cluster-autoscaler/enabled,k8s.io/cluster-autoscaler/recontactical-prod
        - --scale-down-delay-after-add=10m
        - --scale-down-unneeded-time=10m
        - --scale-down-utilization-threshold=0.5
```

### 5.3 Database Scaling

#### Read Replica Addition
```bash
#!/bin/bash
# add-read-replica.sh

CLUSTER_ID="recontactical-prod-cluster"
REGION="us-east-1"

# Add read replica
aws rds create-db-instance-read-replica \
    --db-instance-identifier "recontactical-prod-read-$(date +%s)" \
    --source-db-instance-identifier "${CLUSTER_ID}" \
    --db-instance-class db.r6g.xlarge \
    --publicly-accessible false \
    --region ${REGION}

# Wait for availability
aws rds wait db-instance-available \
    --db-instance-identifier "recontactical-prod-read-$(date +%s)"

# Update connection pool
kubectl set env deployment/api \
    READ_REPLICA_ADDED="true" \
    -n production
```

## 6. Backup & Recovery

### 6.1 Automated Backup Schedule
```yaml
# backup-cronjob.yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: database-backup
spec:
  schedule: "0 2 * * *"  # Daily at 2 AM
  jobTemplate:
    spec:
      template:
        spec:
          containers:
          - name: backup
            image: recontactical/backup-tool:latest
            env:
            - name: DB_HOST
              valueFrom:
                secretKeyRef:
                  name: db-credentials
                  key: host
            - name: AWS_BUCKET
              value: recontactical-backups-prod
            command:
            - /bin/bash
            - -c
            - |
              DATE=$(date +%Y%m%d-%H%M%S)
              BACKUP_FILE="backup-${DATE}.sql.gz"
              
              # Create backup
              pg_dump -h ${DB_HOST} -U postgres -d recontactical | gzip > ${BACKUP_FILE}
              
              # Upload to S3
              aws s3 cp ${BACKUP_FILE} s3://${AWS_BUCKET}/postgres/${BACKUP_FILE}
              
              # Verify
              aws s3api head-object --bucket ${AWS_BUCKET} --key postgres/${BACKUP_FILE}
              
              # Clean old backups (keep 30 days)
              aws s3 ls s3://${AWS_BUCKET}/postgres/ | \
                awk '{print $4}' | \
                sort | \
                head -n -30 | \
                xargs -I {} aws s3 rm s3://${AWS_BUCKET}/postgres/{}
```

### 6.2 Recovery Procedures

#### Database Recovery
```bash
#!/bin/bash
# restore-database.sh

BACKUP_DATE=$1
RESTORE_POINT=$2

echo "🔄 Starting database recovery"
echo "Backup date: ${BACKUP_DATE}"
echo "Restore point: ${RESTORE_POINT}"

# 1. Download backup
aws s3 cp s3://recontactical-backups-prod/postgres/backup-${BACKUP_DATE}.sql.gz .

# 2. Create recovery database
createdb -h localhost -U postgres recontactical_recovery

# 3. Restore
gunzip -c backup-${BACKUP_DATE}.sql.gz | \
    psql -h localhost -U postgres -d recontactical_recovery

# 4. Verify
psql -h localhost -U postgres -d recontactical_recovery \
    -c "SELECT COUNT(*) FROM users;"

# 5. Switch application
kubectl set env deployment/api \
    DATABASE_URL="postgresql://postgres@localhost/recontactical_recovery" \
    -n production
```

#### Redis Recovery
```bash
#!/bin/bash
# restore-redis.sh

BACKUP_FILE=$1

# 1. Stop Redis writes
redis-cli CONFIG SET stop-writes-on-bgsave-error yes

# 2. Load backup
redis-cli --pipe < ${BACKUP_FILE}

# 3. Verify
redis-cli INFO keyspace

# 4. Resume writes
redis-cli CONFIG SET stop-writes-on-bgsave-error no
```

## 7. Security Operations

### 7.1 Security Scanning

#### Container Scanning
```bash
#!/bin/bash
# security-scan.sh

IMAGE=$1

echo "🔍 Scanning ${IMAGE} for vulnerabilities"

# Trivy scan
trivy image --severity HIGH,CRITICAL ${IMAGE}

# Snyk scan
snyk container test ${IMAGE}

# Clair scan
clair-scanner --ip localhost ${IMAGE}

# Generate report
trivy image --format template --template "@security-report.tpl" \
    -o security-report-$(date +%Y%m%d).html ${IMAGE}
```

#### Runtime Security
```yaml
# falco-rules.yaml
- rule: Unauthorized Process in Container
  desc: Detect unauthorized process execution
  condition: >
    spawned_process and container and
    not proc.name in (allowed_processes)
  output: >
    Unauthorized process in container 
    (user=%user.name command=%proc.cmdline container=%container.id)
  priority: WARNING
  
- rule: Suspicious Network Activity
  desc: Detect unusual network connections
  condition: >
    (inbound_outbound) and container and
    not (fd.sip in (allowed_ips))
  output: >
    Suspicious network activity detected
    (connection=%fd.name container=%container.id)
  priority: CRITICAL
```

### 7.2 Secret Rotation

#### Automated Secret Rotation
```python
# rotate-secrets.py
import boto3
import kubernetes
import base64
from datetime import datetime

def rotate_api_keys():
    """Rotate API keys monthly"""
    # Generate new key
    new_key = base64.b64encode(os.urandom(32)).decode()
    
    # Update in AWS Secrets Manager
    sm_client = boto3.client('secretsmanager')
    sm_client.update_secret(
        SecretId='recontactical/api-key',
        SecretString=new_key
    )
    
    # Update Kubernetes secret
    v1 = kubernetes.client.CoreV1Api()
    body = {
        'data': {
            'api-key': base64.b64encode(new_key.encode()).decode()
        }
    }
    
    v1.patch_namespaced_secret(
        name='api-credentials',
        namespace='production',
        body=body
    )
    
    # Restart pods to pick up new secret
    apps_v1 = kubernetes.client.AppsV1Api()
    apps_v1.patch_namespaced_deployment(
        name='api',
        namespace='production',
        body={
            'spec': {
                'template': {
                    'metadata': {
                        'annotations': {
                            'rotated': str(datetime.now())
                        }
                    }
                }
            }
        }
    )
    
    print(f"✅ API key rotated successfully")

if __name__ == "__main__":
    rotate_api_keys()
```

## 8. Performance Tuning

### 8.1 Database Optimization

#### Query Performance Analysis
```sql
-- Find slow queries
SELECT 
    query,
    calls,
    total_time,
    mean_time,
    max_time,
    stddev_time
FROM pg_stat_statements
WHERE mean_time > 100  -- queries averaging over 100ms
ORDER BY mean_time DESC
LIMIT 20;

-- Check index usage
SELECT 
    schemaname,
    tablename,
    indexname,
    idx_scan,
    idx_tup_read,
    idx_tup_fetch
FROM pg_stat_user_indexes
WHERE idx_scan = 0
    AND schemaname NOT IN ('pg_catalog', 'information_schema')
ORDER BY schemaname, tablename;

-- Vacuum and analyze
VACUUM ANALYZE;

-- Update statistics
ANALYZE users;
ANALYZE searches;
ANALYZE search_results;
```

### 8.2 Application Performance

#### JVM Tuning (for Elasticsearch)
```bash
# elasticsearch-jvm.options
-Xms16g
-Xmx16g
-XX:+UseG1GC
-XX:MaxGCPauseMillis=200
-XX:InitiatingHeapOccupancyPercent=70
-XX:+HeapDumpOnOutOfMemoryError
-XX:HeapDumpPath=/var/lib/elasticsearch/heapdump.hprof
-XX:ErrorFile=/var/log/elasticsearch/hs_err_pid%p.log
-Xlog:gc*,gc+age=trace,safepoint:file=/var/log/elasticsearch/gc.log:utctime,pid,tags:filecount=32,filesize=64m
```

#### Redis Optimization
```bash
# redis.conf optimizations
maxmemory 16gb
maxmemory-policy allkeys-lru
save ""  # Disable RDB snapshots
appendonly yes
appendfsync everysec
no-appendfsync-on-rewrite yes
auto-aof-rewrite-percentage 100
auto-aof-rewrite-min-size 64mb
tcp-keepalive 60
timeout 300
tcp-backlog 511
```

### 8.3 Network Optimization

#### CDN Configuration
```javascript
// cloudfront-config.js
const config = {
  origins: [{
    domainName: 'api.recontact.com',
    originPath: '/v1',
    customHeaders: {
      'X-Origin-Verify': process.env.ORIGIN_SECRET
    }
  }],
  
  behaviors: [{
    pathPattern: '/search*',
    targetOriginId: 'API',
    viewerProtocolPolicy: 'https-only',
    allowedMethods: ['GET', 'HEAD', 'OPTIONS', 'PUT', 'POST', 'PATCH', 'DELETE'],
    compress: true,
    cachePolicyId: 'Managed-CachingOptimized',
    originRequestPolicyId: 'Managed-AllViewer'
  }],
  
  customErrorResponses: [{
    errorCode: 504,
    responseCode: 504,
    responsePagePath: '/errors/timeout.html',
    errorCachingMinTTL: 0
  }]
};
```

## 9. Disaster Recovery

### 9.1 DR Strategy

#### RTO/RPO Targets
- **RTO**: 4 hours
- **RPO**: 1 hour
- **DR Region**: us-west-2
- **Backup Region**: eu-west-1

#### DR Activation
```bash
#!/bin/bash
# activate-dr.sh

echo "🚨 ACTIVATING DISASTER RECOVERY 🚨"

# 1. Verify primary region failure
if curl -f https://api.recontact.com/health; then
    echo "⚠️  Primary region still responding. Confirm activation? (yes/no)"
    read confirmation
    if [ "$confirmation" != "yes" ]; then
        exit 1
    fi
fi

# 2. Promote DR database
aws rds promote-read-replica \
    --db-instance-identifier recontactical-dr-primary \
    --region us-west-2

# 3. Update DNS
aws route53 change-resource-record-sets \
    --hosted-zone-id Z123456789 \
    --change-batch file://dr-dns-change.json

# 4. Scale DR environment
kubectl config use-context recontactical-dr
kubectl scale deployment --all --replicas=10 -n production

# 5. Verify DR activation
./scripts/verify-dr.sh

echo "✅ DR activation complete"
```

### 9.2 DR Testing

#### Monthly DR Drill
```bash
#!/bin/bash
# dr-drill.sh

echo "🔧 Starting DR drill"

# 1. Create test database
aws rds create-db-instance \
    --db-instance-identifier recontactical-dr-test \
    --source-db-instance-identifier recontactical-prod \
    --db-instance-class db.t3.large

# 2. Deploy test environment
kubectl create namespace dr-test
kubectl apply -f k8s/dr-test/ -n dr-test

# 3. Run test suite
./scripts/dr-test-suite.sh

# 4. Cleanup
kubectl delete namespace dr-test
aws rds delete-db-instance \
    --db-instance-identifier recontactical-dr-test \
    --skip-final-snapshot

echo "✅ DR drill complete"
```

## 10. Maintenance Procedures

### 10.1 Scheduled Maintenance

#### Maintenance Window Script
```bash
#!/bin/bash
# maintenance-window.sh

START_TIME=$1
DURATION=$2
DESCRIPTION=$3

echo "📅 Scheduling maintenance window"
echo "Start: ${START_TIME}"
echo "Duration: ${DURATION}"
echo "Description: ${DESCRIPTION}"

# 1. Create maintenance page
kubectl apply -f - <<EOF
apiVersion: v1
kind: ConfigMap
metadata:
  name: maintenance-page
data:
  index.html: |
    <!DOCTYPE html>
    <html>
    <head>
        <title>Scheduled Maintenance</title>
    </head>
    <body>
        <h1>Scheduled Maintenance</h1>
        <p>${DESCRIPTION}</p>
        <p>Expected duration: ${DURATION}</p>
    </body>
    </html>
EOF

# 2. Schedule maintenance mode
at ${START_TIME} <<EOF
kubectl patch ingress api-ingress \
    -p '{"spec":{"rules":[{"http":{"paths":[{"path":"/*","backend":{"serviceName":"maintenance","servicePort":80}}]}}]}}'
EOF

# 3. Schedule end of maintenance
END_TIME=$(date -d "${START_TIME} + ${DURATION}" +"%H:%M")
at ${END_TIME} <<EOF
kubectl patch ingress api-ingress \
    --type='json' \
    -p='[{"op": "replace", "path": "/spec/rules/0/http/paths/0/backend/serviceName", "value":"api-service"}]'
EOF

echo "✅ Maintenance window scheduled"
```

### 10.2 Certificate Renewal

#### SSL Certificate Renewal
```bash
#!/bin/bash
# renew-certificates.sh

echo "🔐 Renewing SSL certificates"

# 1. Request new certificate
certbot certonly \
    --dns-cloudflare \
    --dns-cloudflare-credentials /etc/letsencrypt/cloudflare.ini \
    -d *.recontact.com \
    --non-interactive \
    --agree-tos

# 2. Create Kubernetes secret
kubectl create secret tls recontactical-tls-new \
    --cert=/etc/letsencrypt/live/recontact.com/fullchain.pem \
    --key=/etc/letsencrypt/live/recontact.com/privkey.pem \
    -n production

# 3. Update ingress
kubectl patch ingress api-ingress \
    -p '{"spec":{"tls":[{"secretName":"recontactical-tls-new","hosts":["*.recontact.com"]}]}}' \
    -n production

# 4. Verify
./scripts/verify-ssl.sh

echo "✅ Certificates renewed"
```

### 10.3 Dependency Updates

#### Automated Dependency Updates
```yaml
# renovate.json
{
  "extends": [
    "config:base"
  ],
  "packageRules": [
    {
      "matchPackagePatterns": ["*"],
      "matchUpdateTypes": ["minor", "patch"],
      "automerge": true
    },
    {
      "matchPackagePatterns": ["*"],
      "matchUpdateTypes": ["major"],
      "automerge": false
    }
  ],
  "kubernetes": {
    "fileMatch": ["k8s/.+\\.yaml$"]
  },
  "docker": {
    "fileMatch": ["(^|/)Dockerfile$"]
  },
  "pip_requirements": {
    "fileMatch": ["requirements.*\\.txt$"]
  },
  "npm": {
    "fileMatch": ["package\\.json$"]
  }
}
```

## Quick Reference

### Common Commands
```bash
# Check cluster status
kubectl get nodes
kubectl top nodes
kubectl get pods -A | grep -v Running

# View logs
kubectl logs -f deployment/api -n production
kubectl logs -f deployment/api -n production --previous

# Database operations
kubectl exec -it postgres-0 -- psql -U postgres
kubectl port-forward svc/postgres 5432:5432

# Redis operations
kubectl exec -it redis-0 -- redis-cli
kubectl port-forward svc/redis 6379:6379

# Emergency scale
kubectl scale deployment api --replicas=20 -n production
kubectl autoscale deployment api --min=10 --max=50 --cpu-percent=80

# Quick rollback
kubectl rollout undo deployment api -n production
kubectl rollout history deployment api -n production
```

### Important Contacts
- **On-Call Phone**: +1-555-ONCALL1
- **Escalation Manager**: escalation@recontact.com
- **AWS Support**: [Support Case Link]
- **Datadog Support**: [Support Portal]

### Runbook Version
- **Version**: 1.2.0
- **Last Updated**: January 2025
- **Next Review**: April 2025
- **Owner**: DevOps Team
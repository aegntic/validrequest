# VALID REQUEST Production Deployment Guide
## Complete Deployment to validre.quest

This comprehensive guide covers the complete production deployment of VALID REQUEST, the advanced OSINT contact discovery platform, to the domain validre.quest.

## 📋 Overview

VALID REQUEST is a sophisticated OSINT platform that aggregates contact information from minimal inputs and provides structured output with a modern dark-mode interface. This deployment guide ensures a secure, scalable, and monitored production environment.

### System Architecture
- **Domain**: validre.quest
- **Frontend**: React TypeScript with Tailwind CSS
- **Backend**: Python FastAPI with async processing
- **Database**: PostgreSQL with Redis caching
- **Search**: ElasticSearch for advanced queries
- **Monitoring**: Prometheus + Grafana stack
- **SSL**: Let's Encrypt with automatic renewal
- **Reverse Proxy**: Nginx with security headers

## 🚀 Quick Start (30 Minutes)

For an immediate deployment, follow these steps:

```bash
# 1. Clone and prepare
git clone <repository-url>
cd reCONTACT

# 2. Configure production environment
cp .env.example .env.production
# Edit .env.production with your actual values

# 3. Run automated deployment
./deploy-production.sh --force

# 4. Verify deployment
curl https://validre.quest/health
```

## 📁 Repository Structure

```
reCONTACT/
├── backend/                    # FastAPI backend
├── frontend/                   # React frontend
├── nginx/                      # Nginx configuration
├── docker/                     # Docker configurations
├── scripts/                    # Deployment scripts
├── docker-compose.prod.yml     # Production compose file
├── .env.production            # Production environment
├── deploy-production.sh       # Main deployment script
└── monitoring-setup.sh        # Monitoring configuration
```

## 🔧 Prerequisites

### Server Requirements
- **Operating System**: Ubuntu 20.04+ or CentOS 8+
- **RAM**: Minimum 8GB, Recommended 16GB
- **Storage**: Minimum 100GB SSD
- **CPU**: Minimum 4 cores, Recommended 8 cores
- **Network**: Static IP address with reverse DNS

### Domain Requirements
- **Domain**: validre.quest registered and DNS configured
- **SSL**: Let's Encrypt certificates (automated)
- **Email**: SMTP configuration for notifications

### Software Requirements
```bash
# Install Docker and Docker Compose
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Additional tools
sudo apt update
sudo apt install -y curl wget git nginx certbot ufw fail2ban htop
```

## ⚙️ Configuration

### 1. Environment Configuration

Copy and customize the production environment file:

```bash
cp .env.example .env.production
```

**Critical Variables to Update:**
```bash
# Database passwords (generate strong passwords)
POSTGRES_PASSWORD=your_secure_postgres_password
REDIS_PASSWORD=your_secure_redis_password
ELASTICSEARCH_PASSWORD=your_secure_elastic_password

# Application secrets (generate with: openssl rand -base64 32)
SECRET_KEY=your_very_secure_secret_key_32_chars_minimum
JWT_SECRET_KEY=your_jwt_secret_key

# Domain configuration
DOMAIN=validre.quest
CORS_ORIGINS=https://validre.quest,https://www.validre.quest

# Email configuration
SMTP_HOST=smtp.gmail.com
SMTP_USER=noreply@validre.quest
SMTP_PASSWORD=your_app_specific_password

# API Keys (obtain from respective providers)
OPENAI_API_KEY=your_openai_api_key
SHODAN_API_KEY=your_shodan_api_key
VIRUSTOTAL_API_KEY=your_virustotal_api_key

# Cloud backup (optional but recommended)
S3_BACKUP_BUCKET=validrequest-backups
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
```

### 2. DNS Configuration

Configure DNS records for validre.quest:

```dns
# Main A records
validre.quest.        A     300    YOUR_SERVER_IP
www.validre.quest.    A     300    YOUR_SERVER_IP

# Email records (if using custom email)
validre.quest.        MX    300    10 mail.validre.quest.
validre.quest.        TXT   300    "v=spf1 a mx ~all"

# Security records
validre.quest.        CAA   300    0 issue "letsencrypt.org"
```

Verify DNS propagation:
```bash
dig A validre.quest
nslookup validre.quest 8.8.8.8
```

### 3. OAuth Provider Setup

#### Google OAuth
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create new project: "VALID REQUEST"
3. Enable Google+ API
4. Create OAuth 2.0 credentials:
   - **Authorized origins**: `https://validre.quest`
   - **Redirect URIs**: `https://validre.quest/auth/google/callback`

#### GitHub OAuth
1. Go to [GitHub Developer Settings](https://github.com/settings/developers)
2. Create new OAuth App:
   - **Application name**: VALID REQUEST
   - **Homepage URL**: `https://validre.quest`
   - **Callback URL**: `https://validre.quest/auth/github/callback`

#### Supabase Configuration
1. Update site URL: `https://validre.quest`
2. Add redirect URLs:
   - `https://validre.quest/auth/callback`
   - `https://www.validre.quest/auth/callback`

## 🚀 Deployment Process

### Method 1: Automated Deployment (Recommended)

```bash
# Run the complete automated deployment
./deploy-production.sh

# For advanced options:
./deploy-production.sh --help

# Force deployment without confirmation
./deploy-production.sh --force

# Skip specific steps
./deploy-production.sh --skip-backup --skip-ssl
```

The automated script will:
1. ✅ Check prerequisites and system requirements
2. ✅ Validate environment configuration
3. ✅ Create backup of existing deployment
4. ✅ Update system packages and configure firewall
5. ✅ Generate SSL certificates with Let's Encrypt
6. ✅ Build and deploy all Docker services
7. ✅ Run database migrations
8. ✅ Perform comprehensive health checks
9. ✅ Set up monitoring and alerting
10. ✅ Configure automated backups

### Method 2: Manual Step-by-Step Deployment

#### Step 1: Prepare the Server
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Configure firewall
sudo ufw allow ssh
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw --force enable

# Create application directories
sudo mkdir -p /opt/validrequest/{backups,logs,ssl}
sudo chown -R $USER:$USER /opt/validrequest
```

#### Step 2: SSL Certificate Generation
```bash
# Stop any running web server
sudo systemctl stop nginx 2>/dev/null || true

# Generate certificates
sudo certbot certonly --standalone \
    --email admin@validre.quest \
    --agree-tos --no-eff-email \
    -d validre.quest -d www.validre.quest

# Set up automatic renewal
echo "0 12 * * * /usr/bin/certbot renew --quiet" | sudo crontab -
```

#### Step 3: Deploy Services
```bash
# Build and start services
docker-compose -f docker-compose.prod.yml build --no-cache
docker-compose -f docker-compose.prod.yml up -d

# Wait for services to be ready
sleep 60

# Run database migrations
docker-compose -f docker-compose.prod.yml exec backend alembic upgrade head
```

#### Step 4: Verify Deployment
```bash
# Check service status
docker-compose -f docker-compose.prod.yml ps

# Test endpoints
curl -I https://validre.quest
curl -s https://validre.quest/api/v1/health | jq

# Check SSL certificate
echo | openssl s_client -servername validre.quest -connect validre.quest:443 2>/dev/null | openssl x509 -noout -dates
```

## 📊 Monitoring Setup

### Automated Monitoring Installation
```bash
# Run monitoring setup
./monitoring-setup.sh

# Install monitoring stack
./install-monitoring.sh
```

### Manual Monitoring Setup
```bash
# Start monitoring services
docker-compose -f docker-compose.prod.yml -f docker-compose.monitoring.yml up -d

# Access monitoring interfaces
echo "Grafana: https://validre.quest/grafana (admin/[password])"
echo "Prometheus: https://validre.quest/prometheus"
echo "Alertmanager: https://validre.quest/alertmanager"
```

### Monitoring Features
- **System Metrics**: CPU, memory, disk, network usage
- **Application Metrics**: API response times, error rates, throughput
- **Database Metrics**: Connection pools, query performance, locks
- **Security Monitoring**: Failed logins, unusual traffic patterns
- **SSL Monitoring**: Certificate expiry, SSL handshake metrics
- **Backup Monitoring**: Backup success/failure, restore testing

## 🔒 Security Configuration

### Basic Security Hardening
```bash
# Run security hardening
sudo bash -c 'cat > /etc/ssh/sshd_config.d/security.conf << EOF
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
MaxAuthTries 3
ClientAliveInterval 300
ClientAliveCountMax 2
EOF'

sudo systemctl restart sshd

# Configure fail2ban
sudo systemctl enable fail2ban
sudo systemctl start fail2ban
```

### Application Security
- **Environment Variables**: All secrets properly configured
- **Database Security**: Non-default ports, strong passwords, SSL connections
- **API Security**: Rate limiting, input validation, CORS configuration
- **Container Security**: Non-root users, resource limits, network isolation

### Security Headers (Already configured in Nginx)
```nginx
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains; preload" always;
add_header X-Frame-Options "SAMEORIGIN" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-XSS-Protection "1; mode=block" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
```

## 📦 Backup & Recovery

### Automated Backups
The deployment includes automated backup system:

- **Database Backups**: Daily PostgreSQL dumps
- **Cache Backups**: Redis RDB snapshots
- **Search Backups**: ElasticSearch snapshots
- **Application Data**: Static files and uploads
- **Configuration Backups**: Docker configs and environment files

### Backup Configuration
```bash
# Backup retention (default: 30 days)
BACKUP_RETENTION_DAYS=30

# S3 backup (recommended)
S3_BACKUP_BUCKET=validrequest-backups
AWS_REGION=us-east-1

# Local backup location
BACKUP_DIR=/opt/validrequest/backups
```

### Manual Backup
```bash
# Create immediate backup
docker-compose -f docker-compose.prod.yml exec backup /opt/backup/scripts/backup.sh

# Restore from backup
./scripts/restore-backup.sh /path/to/backup
```

## 🔧 Troubleshooting

### Common Issues

#### Services Not Starting
```bash
# Check service logs
docker-compose -f docker-compose.prod.yml logs backend
docker-compose -f docker-compose.prod.yml logs nginx

# Check resource usage
docker stats

# Restart specific service
docker-compose -f docker-compose.prod.yml restart backend
```

#### SSL Certificate Issues
```bash
# Check certificate status
certbot certificates

# Force certificate renewal
sudo certbot renew --force-renewal

# Check nginx SSL configuration
nginx -t
```

#### Database Connection Issues
```bash
# Check PostgreSQL logs
docker-compose -f docker-compose.prod.yml logs postgres

# Test database connectivity
docker-compose -f docker-compose.prod.yml exec backend python -c "
import asyncpg
import asyncio
async def test():
    conn = await asyncpg.connect('postgresql://user:pass@postgres:5432/db')
    print(await conn.fetchval('SELECT version()'))
    await conn.close()
asyncio.run(test())
"
```

#### Performance Issues
```bash
# Check system resources
htop
df -h
free -h

# Check Docker resources
docker system df
docker system prune -f

# Optimize database
docker-compose -f docker-compose.prod.yml exec postgres psql -U validrequest_prod -c "VACUUM ANALYZE;"
```

### Health Check Commands
```bash
# Comprehensive health check
./scripts/health-check.sh

# Individual service checks
curl -f https://validre.quest/health
curl -f https://validre.quest/api/v1/health
curl -f https://validre.quest/api/v1/search -d '{"query":"test"}'
```

## 📈 Performance Optimization

### Database Optimization
```sql
-- PostgreSQL performance tuning (already configured)
ALTER SYSTEM SET shared_buffers = '256MB';
ALTER SYSTEM SET effective_cache_size = '1GB';
ALTER SYSTEM SET maintenance_work_mem = '64MB';
ALTER SYSTEM SET checkpoint_completion_target = 0.9;
ALTER SYSTEM SET wal_buffers = '16MB';
SELECT pg_reload_conf();
```

### Redis Optimization
```bash
# Redis memory optimization (already configured)
redis-cli CONFIG SET maxmemory 1gb
redis-cli CONFIG SET maxmemory-policy allkeys-lru
redis-cli CONFIG REWRITE
```

### Nginx Optimization
```nginx
# Already configured in nginx-prod.conf
worker_processes auto;
worker_connections 4096;
keepalive_timeout 65;
gzip on;
```

## 🔄 Maintenance

### Daily Tasks
- [ ] Monitor system alerts and logs
- [ ] Check backup completion status
- [ ] Review security alerts
- [ ] Monitor resource usage

### Weekly Tasks
- [ ] Update system packages: `sudo apt update && sudo apt upgrade`
- [ ] Review access logs for anomalies
- [ ] Test backup and restore procedures
- [ ] Check SSL certificate status

### Monthly Tasks
- [ ] Review and rotate API keys
- [ ] Update application dependencies
- [ ] Perform security scan
- [ ] Review monitoring metrics and optimize

### Quarterly Tasks
- [ ] Full security audit and penetration testing
- [ ] Disaster recovery testing
- [ ] Performance optimization review
- [ ] Update documentation and procedures

## 📞 Support & Contacts

### Emergency Contacts
- **System Administrator**: admin@validre.quest
- **Security Team**: security@validre.quest
- **Monitoring Alerts**: Set up Slack/Discord webhooks

### Useful Commands
```bash
# View deployment logs
tail -f /opt/validrequest/logs/deploy-*.log

# Monitor real-time system metrics
watch -n 1 'docker stats --no-stream'

# Check service health
docker-compose -f docker-compose.prod.yml ps
curl -s https://validre.quest/api/v1/health | jq

# Emergency service restart
docker-compose -f docker-compose.prod.yml restart

# Emergency rollback
./deploy-production.sh --rollback v1.2.3
```

## 🎯 Post-Deployment Checklist

After successful deployment, verify:

- [ ] **Domain Access**: https://validre.quest loads correctly
- [ ] **API Health**: https://validre.quest/api/v1/health returns 200
- [ ] **SSL Security**: A+ rating on SSL Labs test
- [ ] **Search Functionality**: OSINT search works end-to-end
- [ ] **Authentication**: OAuth login works with Google/GitHub
- [ ] **Monitoring**: Grafana dashboards show metrics
- [ ] **Backups**: Automated backups running successfully
- [ ] **Alerts**: Test alerts working (Slack/email)
- [ ] **Performance**: Page load times < 2 seconds
- [ ] **Security**: All security headers present

## 🏁 Conclusion

This guide provides comprehensive instructions for deploying VALID REQUEST to production at validre.quest. The deployment includes:

- **Automated deployment** with rollback capabilities
- **Enterprise security** with hardening and monitoring
- **High availability** with health checks and auto-restart
- **Comprehensive monitoring** with alerts and dashboards
- **Automated backups** with cloud storage integration
- **Performance optimization** for all components
- **Detailed troubleshooting** guides and maintenance procedures

For support or questions, contact the development team or refer to the troubleshooting section above.

**🎉 Welcome to VALID REQUEST - Advanced OSINT Contact Discovery Platform!**
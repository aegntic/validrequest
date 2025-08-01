#!/bin/bash

# VALID REQUEST Production Deployment Script
# Domain: validre.quest
# Advanced OSINT Contact Discovery Platform
# Version: 1.0.0

set -euo pipefail

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Script configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_NAME="validrequest"
DOMAIN="validre.quest"
BACKUP_DIR="/opt/validrequest/backups"
LOG_DIR="/opt/validrequest/logs"
DEPLOY_LOG="$LOG_DIR/deploy-$(date +%Y%m%d_%H%M%S).log"

# Deployment options
FORCE_DEPLOY=false
SKIP_BACKUP=false
SKIP_MIGRATION=false
SKIP_SSL=false
DEBUG_MODE=false
ROLLBACK_VERSION=""

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1" | tee -a "$DEPLOY_LOG"
}

print_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1" | tee -a "$DEPLOY_LOG"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1" | tee -a "$DEPLOY_LOG"
}

print_debug() {
    if [[ "$DEBUG_MODE" == "true" ]]; then
        echo -e "${BLUE}[DEBUG]${NC} $1" | tee -a "$DEPLOY_LOG"
    fi
}

# Function to show usage
show_usage() {
    cat << EOF
VALID REQUEST Production Deployment Script

Usage: $0 [OPTIONS]

Options:
    -f, --force         Force deployment without confirmation
    -b, --skip-backup   Skip backup creation
    -m, --skip-migration Skip database migration
    -s, --skip-ssl      Skip SSL certificate generation
    -d, --debug         Enable debug mode
    -r, --rollback      Rollback to specific version
    -h, --help          Show this help message

Examples:
    $0                          # Interactive deployment
    $0 --force                  # Force deployment
    $0 --rollback v1.2.3        # Rollback to version v1.2.3
    $0 --skip-backup --debug    # Skip backup with debug output

EOF
}

# Parse command line arguments
parse_arguments() {
    while [[ $# -gt 0 ]]; do
        case $1 in
            -f|--force)
                FORCE_DEPLOY=true
                shift
                ;;
            -b|--skip-backup)
                SKIP_BACKUP=true
                shift
                ;;
            -m|--skip-migration)
                SKIP_MIGRATION=true
                shift
                ;;
            -s|--skip-ssl)
                SKIP_SSL=true
                shift
                ;;
            -d|--debug)
                DEBUG_MODE=true
                shift
                ;;
            -r|--rollback)
                ROLLBACK_VERSION="$2"
                shift 2
                ;;
            -h|--help)
                show_usage
                exit 0
                ;;
            *)
                print_error "Unknown option: $1"
                show_usage
                exit 1
                ;;
        esac
    done
}

# Function to check prerequisites
check_prerequisites() {
    print_status "Checking deployment prerequisites..."
    
    # Check if running as root or with sudo
    if [[ $EUID -ne 0 ]] && ! sudo -n true 2>/dev/null; then
        print_error "This script requires root privileges or sudo access"
        exit 1
    fi
    
    # Check required commands
    local required_commands=("docker" "docker-compose" "curl" "openssl" "certbot")
    for cmd in "${required_commands[@]}"; do
        if ! command -v "$cmd" &> /dev/null; then
            print_error "Required command not found: $cmd"
            exit 1
        fi
    done
    
    # Check Docker daemon
    if ! docker info &> /dev/null; then
        print_error "Docker daemon is not running"
        exit 1
    fi
    
    # Check disk space (minimum 10GB)
    local available_space=$(df / | awk 'NR==2 {print $4}')
    if [[ $available_space -lt 10485760 ]]; then  # 10GB in KB
        print_warning "Low disk space detected. Consider freeing up space before deployment"
    fi
    
    # Check memory (minimum 4GB)
    local available_memory=$(free -m | awk 'NR==2{print $7}')
    if [[ $available_memory -lt 4096 ]]; then
        print_warning "Low memory detected. Consider upgrading server resources"
    fi
    
    print_status "Prerequisites check completed"
}

# Function to create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    
    sudo mkdir -p "$BACKUP_DIR"
    sudo mkdir -p "$LOG_DIR"
    sudo mkdir -p "/opt/validrequest/ssl"
    sudo mkdir -p "/opt/validrequest/data"
    
    # Set proper permissions
    sudo chown -R "$USER:$USER" "/opt/validrequest"
    sudo chmod -R 755 "/opt/validrequest"
    
    print_status "Directories created successfully"
}

# Function to validate environment file
validate_environment() {
    print_status "Validating environment configuration..."
    
    if [[ ! -f ".env.production" ]]; then
        print_error "Production environment file not found: .env.production"
        exit 1
    fi
    
    # Check for placeholder values
    local placeholders=("CHANGE_THIS" "your-" "password")
    for placeholder in "${placeholders[@]}"; do
        if grep -q "$placeholder" ".env.production"; then
            print_error "Found placeholder values in .env.production. Please update all configuration values."
            grep -n "$placeholder" ".env.production" | head -5
            exit 1
        fi
    done
    
    # Validate required variables
    local required_vars=("POSTGRES_PASSWORD" "REDIS_PASSWORD" "SECRET_KEY" "DOMAIN")
    for var in "${required_vars[@]}"; do
        if ! grep -q "^$var=" ".env.production"; then
            print_error "Required environment variable not found: $var"
            exit 1
        fi
    done
    
    print_status "Environment validation completed"
}

# Function to backup current deployment
backup_current_deployment() {
    if [[ "$SKIP_BACKUP" == "true" ]]; then
        print_warning "Skipping backup as requested"
        return 0
    fi
    
    print_status "Creating backup of current deployment..."
    
    local backup_timestamp=$(date +%Y%m%d_%H%M%S)
    local backup_path="$BACKUP_DIR/backup_$backup_timestamp"
    
    mkdir -p "$backup_path"
    
    # Backup database if services are running
    if docker-compose -f docker-compose.prod.yml ps postgres | grep -q "Up"; then
        print_status "Backing up PostgreSQL database..."
        docker-compose -f docker-compose.prod.yml exec -T postgres pg_dump \
            -U "${POSTGRES_USER:-validrequest_prod}" \
            "${POSTGRES_DB:-validrequest_prod_db}" > "$backup_path/database.sql"
    fi
    
    # Backup volumes
    if docker volume ls | grep -q "${PROJECT_NAME}"; then
        print_status "Backing up Docker volumes..."
        docker run --rm -v "${PROJECT_NAME}_postgres_data:/data" -v "$backup_path:/backup" \
            alpine tar czf /backup/postgres_data.tar.gz -C /data .
        
        docker run --rm -v "${PROJECT_NAME}_redis_data:/data" -v "$backup_path:/backup" \
            alpine tar czf /backup/redis_data.tar.gz -C /data .
    fi
    
    # Backup configuration files
    print_status "Backing up configuration files..."
    cp -r nginx/ "$backup_path/"
    cp docker-compose.prod.yml "$backup_path/"
    cp .env.production "$backup_path/"
    
    # Create backup manifest
    cat > "$backup_path/manifest.json" << EOF
{
    "timestamp": "$backup_timestamp",
    "version": "$(git rev-parse HEAD 2>/dev/null || echo 'unknown')",
    "branch": "$(git branch --show-current 2>/dev/null || echo 'unknown')",
    "domain": "$DOMAIN",
    "services": [
        $(docker-compose -f docker-compose.prod.yml ps --services | jq -R . | paste -sd ',' -)
    ]
}
EOF
    
    print_status "Backup created at: $backup_path"
    
    # Keep only last 10 backups
    find "$BACKUP_DIR" -maxdepth 1 -type d -name "backup_*" | sort | head -n -10 | xargs rm -rf
}

# Function to generate SSL certificates
generate_ssl_certificates() {
    if [[ "$SKIP_SSL" == "true" ]]; then
        print_warning "Skipping SSL certificate generation as requested"
        return 0
    fi
    
    print_status "Generating SSL certificates for $DOMAIN..."
    
    # Check if certificates already exist
    if [[ -f "/etc/letsencrypt/live/$DOMAIN/fullchain.pem" ]]; then
        print_status "SSL certificates already exist for $DOMAIN"
        
        # Check if certificates expire within 30 days
        local expiry_date=$(openssl x509 -enddate -noout -in "/etc/letsencrypt/live/$DOMAIN/fullchain.pem" | cut -d= -f2)
        local expiry_epoch=$(date -d "$expiry_date" +%s)
        local current_epoch=$(date +%s)
        local days_until_expiry=$(( (expiry_epoch - current_epoch) / 86400 ))
        
        if [[ $days_until_expiry -lt 30 ]]; then
            print_warning "SSL certificate expires in $days_until_expiry days. Renewing..."
            sudo certbot renew --webroot -w /var/www/certbot
        else
            print_status "SSL certificate is valid for $days_until_expiry more days"
            return 0
        fi
    fi
    
    # Start nginx for certificate challenge
    print_status "Starting temporary nginx for SSL challenge..."
    
    # Create temporary nginx configuration
    sudo mkdir -p /var/www/certbot
    cat > /tmp/nginx_ssl_challenge.conf << EOF
server {
    listen 80;
    server_name $DOMAIN www.$DOMAIN;
    
    location /.well-known/acme-challenge/ {
        root /var/www/certbot;
    }
    
    location / {
        return 301 https://\$server_name\$request_uri;
    }
}
EOF
    
    # Start temporary nginx container
    docker run -d --name nginx_ssl_temp \
        -p 80:80 \
        -v /tmp/nginx_ssl_challenge.conf:/etc/nginx/conf.d/default.conf:ro \
        -v /var/www/certbot:/var/www/certbot:ro \
        nginx:alpine
    
    # Wait for nginx to start
    sleep 5
    
    # Generate certificates
    sudo certbot certonly \
        --webroot \
        --webroot-path=/var/www/certbot \
        --email "admin@$DOMAIN" \
        --agree-tos \
        --no-eff-email \
        --force-renewal \
        -d "$DOMAIN" \
        -d "www.$DOMAIN"
    
    # Stop temporary nginx
    docker stop nginx_ssl_temp && docker rm nginx_ssl_temp
    
    # Generate DH parameters if they don't exist
    if [[ ! -f "/etc/ssl/dhparam/dhparam.pem" ]]; then
        print_status "Generating DH parameters (this may take several minutes)..."
        sudo mkdir -p /etc/ssl/dhparam
        sudo openssl dhparam -out /etc/ssl/dhparam/dhparam.pem 2048
    fi
    
    print_status "SSL certificates generated successfully"
}

# Function to update system packages
update_system() {
    print_status "Updating system packages..."
    
    # Detect OS
    if command -v apt-get &> /dev/null; then
        sudo apt-get update
        sudo apt-get upgrade -y
        sudo apt-get autoremove -y
    elif command -v yum &> /dev/null; then
        sudo yum update -y
        sudo yum autoremove -y
    elif command -v dnf &> /dev/null; then
        sudo dnf update -y
        sudo dnf autoremove -y
    else
        print_warning "Unknown package manager. Skipping system update."
    fi
    
    print_status "System packages updated"
}

# Function to setup firewall
setup_firewall() {
    print_status "Configuring firewall..."
    
    if command -v ufw &> /dev/null; then
        # Ubuntu/Debian firewall
        sudo ufw --force reset
        sudo ufw default deny incoming
        sudo ufw default allow outgoing
        
        # Allow SSH
        sudo ufw allow ssh
        
        # Allow HTTP/HTTPS
        sudo ufw allow 80/tcp
        sudo ufw allow 443/tcp
        
        # Allow monitoring (restrict to specific IPs in production)
        sudo ufw allow from 127.0.0.1 to any port 9090
        sudo ufw allow from 127.0.0.1 to any port 3000
        
        sudo ufw --force enable
        
    elif command -v firewall-cmd &> /dev/null; then
        # CentOS/RHEL firewall
        sudo firewall-cmd --permanent --zone=public --add-service=ssh
        sudo firewall-cmd --permanent --zone=public --add-service=http
        sudo firewall-cmd --permanent --zone=public --add-service=https
        sudo firewall-cmd --reload
        
    else
        print_warning "No supported firewall found. Please configure firewall manually."
    fi
    
    print_status "Firewall configured"
}

# Function to deploy services
deploy_services() {
    print_status "Deploying VALID REQUEST services..."
    
    # Stop existing services
    if docker-compose -f docker-compose.prod.yml ps | grep -q "Up"; then
        print_status "Stopping existing services..."
        docker-compose -f docker-compose.prod.yml down --remove-orphans
    fi
    
    # Clean up unused resources
    print_status "Cleaning up Docker resources..."
    docker system prune -f
    docker volume prune -f
    
    # Build and start services
    print_status "Building and starting services..."
    
    # Copy production environment file
    cp .env.production .env
    
    # Build services
    docker-compose -f docker-compose.prod.yml build --no-cache --parallel
    
    # Start infrastructure services first
    print_status "Starting infrastructure services..."
    docker-compose -f docker-compose.prod.yml up -d postgres redis elasticsearch
    
    # Wait for infrastructure to be ready
    print_status "Waiting for infrastructure services to be ready..."
    local max_attempts=60
    local attempt=0
    
    while [[ $attempt -lt $max_attempts ]]; do
        if docker-compose -f docker-compose.prod.yml exec postgres pg_isready -U "${POSTGRES_USER:-validrequest_prod}" &>/dev/null && \
           docker-compose -f docker-compose.prod.yml exec redis redis-cli --pass "${REDIS_PASSWORD}" ping &>/dev/null && \
           curl -s "http://localhost:9200/_cluster/health" &>/dev/null; then
            break
        fi
        
        attempt=$((attempt + 1))
        print_debug "Infrastructure not ready, attempt $attempt/$max_attempts"
        sleep 5
    done
    
    if [[ $attempt -eq $max_attempts ]]; then
        print_error "Infrastructure services failed to start within expected time"
        exit 1
    fi
    
    # Run database migrations
    if [[ "$SKIP_MIGRATION" != "true" ]]; then
        print_status "Running database migrations..."
        docker-compose -f docker-compose.prod.yml run --rm backend alembic upgrade head
    fi
    
    # Start application services
    print_status "Starting application services..."
    docker-compose -f docker-compose.prod.yml up -d
    
    print_status "Services deployed successfully"
}

# Function to run health checks
run_health_checks() {
    print_status "Running deployment health checks..."
    
    local max_attempts=30
    local attempt=0
    local health_check_failed=false
    
    # Define health check endpoints
    local endpoints=(
        "http://localhost/health:Nginx"
        "http://localhost/api/v1/health:Backend API"
    )
    
    # Wait for services to be ready
    sleep 30
    
    for endpoint_info in "${endpoints[@]}"; do
        local endpoint=$(echo "$endpoint_info" | cut -d: -f1)
        local service=$(echo "$endpoint_info" | cut -d: -f2)
        
        attempt=0
        print_status "Checking $service health..."
        
        while [[ $attempt -lt $max_attempts ]]; do
            if curl -sf "$endpoint" &>/dev/null; then
                print_status "$service is healthy"
                break
            fi
            
            attempt=$((attempt + 1))
            print_debug "$service not ready, attempt $attempt/$max_attempts"
            sleep 5
        done
        
        if [[ $attempt -eq $max_attempts ]]; then
            print_error "$service health check failed"
            health_check_failed=true
        fi
    done
    
    # Check service statuses
    print_status "Checking service statuses..."
    docker-compose -f docker-compose.prod.yml ps
    
    # Check SSL certificate
    if [[ "$SKIP_SSL" != "true" ]]; then
        print_status "Checking SSL certificate..."
        if curl -sf "https://$DOMAIN/health" &>/dev/null; then
            print_status "SSL certificate is working correctly"
        else
            print_warning "SSL certificate check failed"
        fi
    fi
    
    if [[ "$health_check_failed" == "true" ]]; then
        print_error "Some health checks failed. Please review the deployment."
        exit 1
    fi
    
    print_status "All health checks passed"
}

# Function to setup monitoring
setup_monitoring() {
    print_status "Setting up monitoring and logging..."
    
    # Create log rotation configuration
    cat > /tmp/validrequest-logrotate << EOF
/opt/validrequest/logs/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    copytruncate
    create 644 root root
}
EOF
    
    sudo mv /tmp/validrequest-logrotate /etc/logrotate.d/validrequest
    
    # Setup monitoring alerts (basic)
    if command -v crontab &> /dev/null; then
        print_status "Setting up monitoring cron jobs..."
        
        # Add backup cron job
        (crontab -l 2>/dev/null; echo "0 2 * * * /opt/validrequest/scripts/backup.sh") | crontab -
        
        # Add health check cron job
        (crontab -l 2>/dev/null; echo "*/5 * * * * /opt/validrequest/scripts/health-check.sh") | crontab -
        
        # Add SSL renewal check
        (crontab -l 2>/dev/null; echo "0 12 * * * /usr/bin/certbot renew --quiet") | crontab -
    fi
    
    print_status "Monitoring setup completed"
}

# Function to rollback deployment
rollback_deployment() {
    if [[ -z "$ROLLBACK_VERSION" ]]; then
        print_error "No rollback version specified"
        exit 1
    fi
    
    print_status "Rolling back to version: $ROLLBACK_VERSION"
    
    # Find backup directory
    local backup_path=$(find "$BACKUP_DIR" -name "*$ROLLBACK_VERSION*" -type d | head -1)
    
    if [[ -z "$backup_path" ]]; then
        print_error "Backup not found for version: $ROLLBACK_VERSION"
        exit 1
    fi
    
    print_status "Found backup at: $backup_path"
    
    # Stop current services
    docker-compose -f docker-compose.prod.yml down
    
    # Restore configuration files
    cp "$backup_path/docker-compose.prod.yml" ./
    cp "$backup_path/.env.production" ./
    cp -r "$backup_path/nginx/" ./
    
    # Restore database
    if [[ -f "$backup_path/database.sql" ]]; then
        print_status "Restoring database..."
        docker-compose -f docker-compose.prod.yml up -d postgres
        sleep 30
        docker-compose -f docker-compose.prod.yml exec -T postgres psql \
            -U "${POSTGRES_USER:-validrequest_prod}" \
            -d "${POSTGRES_DB:-validrequest_prod_db}" < "$backup_path/database.sql"
    fi
    
    # Start services
    deploy_services
    run_health_checks
    
    print_status "Rollback completed successfully"
}

# Function to show deployment summary
show_deployment_summary() {
    print_status "Deployment Summary"
    echo "=================="
    echo "Domain: https://$DOMAIN"
    echo "Deployment Time: $(date)"
    echo "Services Status:"
    docker-compose -f docker-compose.prod.yml ps
    echo ""
    echo "Access URLs:"
    echo "  - Main Application: https://$DOMAIN"
    echo "  - API Documentation: https://$DOMAIN/api/docs"
    echo "  - Health Check: https://$DOMAIN/health"
    echo "  - Grafana Dashboard: https://$DOMAIN/grafana (admin/[password])"
    echo ""
    echo "Log Locations:"
    echo "  - Deployment Log: $DEPLOY_LOG"
    echo "  - Nginx Logs: $LOG_DIR/nginx/"
    echo "  - Application Logs: $LOG_DIR/backend/"
    echo ""
    echo "Backup Location: $BACKUP_DIR"
    echo ""
    print_status "VALID REQUEST deployment completed successfully!"
}

# Main deployment function
main() {
    print_status "Starting VALID REQUEST production deployment..."
    print_status "Deployment started at: $(date)"
    
    # Parse arguments
    parse_arguments "$@"
    
    # Handle rollback
    if [[ -n "$ROLLBACK_VERSION" ]]; then
        rollback_deployment
        exit 0
    fi
    
    # Confirmation prompt
    if [[ "$FORCE_DEPLOY" != "true" ]]; then
        echo "This will deploy VALID REQUEST to production at https://$DOMAIN"
        read -p "Are you sure you want to continue? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            print_status "Deployment cancelled by user"
            exit 0
        fi
    fi
    
    # Create log directories
    create_directories
    
    # Main deployment steps
    check_prerequisites
    validate_environment
    backup_current_deployment
    update_system
    setup_firewall
    generate_ssl_certificates
    deploy_services
    run_health_checks
    setup_monitoring
    show_deployment_summary
    
    print_status "Deployment completed successfully at: $(date)"
}

# Trap signals for cleanup
trap 'print_error "Deployment interrupted"; exit 1' INT TERM

# Run main function
main "$@"
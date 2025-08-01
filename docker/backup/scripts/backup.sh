#!/bin/bash

# VALID REQUEST Backup Script
# Automated backup for PostgreSQL, Redis, ElasticSearch, and application data
# Supports local and cloud storage (S3, Google Cloud, Azure)

set -euo pipefail

# Configuration
BACKUP_DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backup"
TEMP_DIR="/backup/temp"
LOG_FILE="/backup/logs/backup_${BACKUP_DATE}.log"
RETENTION_DAYS=${BACKUP_RETENTION_DAYS:-30}

# Database configuration
POSTGRES_HOST=${POSTGRES_HOST:-postgres}
POSTGRES_USER=${POSTGRES_USER:-validrequest_prod}
POSTGRES_PASSWORD=${POSTGRES_PASSWORD}
POSTGRES_DB=${POSTGRES_DB:-validrequest_prod_db}

# Redis configuration
REDIS_HOST=${REDIS_HOST:-redis}
REDIS_PORT=${REDIS_PORT:-6379}
REDIS_PASSWORD=${REDIS_PASSWORD}

# Cloud storage configuration
S3_BUCKET=${S3_BACKUP_BUCKET}
AWS_REGION=${AWS_REGION:-us-east-1}
BACKUP_ENCRYPTION=${BACKUP_ENCRYPTION:-true}
COMPRESSION_LEVEL=${COMPRESSION_LEVEL:-6}

# Notification configuration
SLACK_WEBHOOK_URL=${SLACK_WEBHOOK_URL}
DISCORD_WEBHOOK_URL=${DISCORD_WEBHOOK_URL}

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Logging function
log() {
    local level=$1
    shift
    local message="$*"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    
    case $level in
        INFO)
            echo -e "${GREEN}[INFO]${NC} ${timestamp} - $message" | tee -a "$LOG_FILE"
            ;;
        WARN)
            echo -e "${YELLOW}[WARN]${NC} ${timestamp} - $message" | tee -a "$LOG_FILE"
            ;;
        ERROR)
            echo -e "${RED}[ERROR]${NC} ${timestamp} - $message" | tee -a "$LOG_FILE"
            ;;
        DEBUG)
            echo -e "${BLUE}[DEBUG]${NC} ${timestamp} - $message" | tee -a "$LOG_FILE"
            ;;
    esac
}

# Error handling
handle_error() {
    local exit_code=$?
    local line_number=$1
    log ERROR "Backup failed at line $line_number with exit code $exit_code"
    send_notification "❌ VALID REQUEST Backup Failed" "Backup failed at line $line_number with exit code $exit_code"
    cleanup_temp_files
    exit $exit_code
}

trap 'handle_error $LINENO' ERR

# Cleanup function
cleanup_temp_files() {
    log INFO "Cleaning up temporary files..."
    rm -rf "$TEMP_DIR"/*
    log INFO "Temporary files cleaned up"
}

# Create directories
create_directories() {
    log INFO "Creating backup directories..."
    mkdir -p "$BACKUP_DIR"/{postgres,redis,elasticsearch,logs,temp}
    mkdir -p "$TEMP_DIR"
    log INFO "Backup directories created"
}

# PostgreSQL backup
backup_postgres() {
    log INFO "Starting PostgreSQL backup..."
    
    local backup_file="$TEMP_DIR/postgres_${BACKUP_DATE}.sql"
    local compressed_file="$BACKUP_DIR/postgres/postgres_${BACKUP_DATE}.sql.gz"
    
    # Test connection
    if ! PGPASSWORD="$POSTGRES_PASSWORD" pg_isready -h "$POSTGRES_HOST" -U "$POSTGRES_USER" -d "$POSTGRES_DB"; then
        log ERROR "Cannot connect to PostgreSQL server"
        return 1
    fi
    
    # Create backup
    log INFO "Creating PostgreSQL dump..."
    PGPASSWORD="$POSTGRES_PASSWORD" pg_dump \
        -h "$POSTGRES_HOST" \
        -U "$POSTGRES_USER" \
        -d "$POSTGRES_DB" \
        --verbose \
        --clean \
        --if-exists \
        --create \
        --format=plain \
        --no-owner \
        --no-privileges \
        > "$backup_file"
    
    # Compress backup
    log INFO "Compressing PostgreSQL backup..."
    pigz -"$COMPRESSION_LEVEL" -c "$backup_file" > "$compressed_file"
    
    # Verify backup
    if [[ -f "$compressed_file" ]] && [[ -s "$compressed_file" ]]; then
        local size=$(du -h "$compressed_file" | cut -f1)
        log INFO "PostgreSQL backup completed successfully: $compressed_file ($size)"
        rm -f "$backup_file"
        return 0
    else
        log ERROR "PostgreSQL backup failed or is empty"
        return 1
    fi
}

# Redis backup
backup_redis() {
    log INFO "Starting Redis backup..."
    
    local backup_file="$BACKUP_DIR/redis/redis_${BACKUP_DATE}.rdb"
    
    # Test connection
    if ! redis-cli -h "$REDIS_HOST" -p "$REDIS_PORT" -a "$REDIS_PASSWORD" ping > /dev/null; then
        log ERROR "Cannot connect to Redis server"
        return 1
    fi
    
    # Trigger BGSAVE
    log INFO "Triggering Redis BGSAVE..."
    redis-cli -h "$REDIS_HOST" -p "$REDIS_PORT" -a "$REDIS_PASSWORD" BGSAVE
    
    # Wait for BGSAVE to complete
    log INFO "Waiting for Redis BGSAVE to complete..."
    while [[ $(redis-cli -h "$REDIS_HOST" -p "$REDIS_PORT" -a "$REDIS_PASSWORD" LASTSAVE) -eq $(redis-cli -h "$REDIS_HOST" -p "$REDIS_PORT" -a "$REDIS_PASSWORD" LASTSAVE) ]]; do
        sleep 1
    done
    
    # Copy RDB file
    log INFO "Copying Redis RDB file..."
    if docker cp "$(docker-compose ps -q redis)":/data/dump.rdb "$backup_file"; then
        # Compress Redis backup
        log INFO "Compressing Redis backup..."
        pigz -"$COMPRESSION_LEVEL" "$backup_file"
        
        local size=$(du -h "${backup_file}.gz" | cut -f1)
        log INFO "Redis backup completed successfully: ${backup_file}.gz ($size)"
        return 0
    else
        log ERROR "Redis backup failed"
        return 1
    fi
}

# ElasticSearch backup
backup_elasticsearch() {
    log INFO "Starting ElasticSearch backup..."
    
    local backup_dir="$BACKUP_DIR/elasticsearch/elasticsearch_${BACKUP_DATE}"
    local snapshot_name="snapshot_${BACKUP_DATE}"
    
    # Test connection
    if ! curl -s "http://elasticsearch:9200/_cluster/health" > /dev/null; then
        log ERROR "Cannot connect to ElasticSearch server"
        return 1
    fi
    
    # Create snapshot repository if it doesn't exist
    log INFO "Creating ElasticSearch snapshot repository..."
    curl -X PUT "http://elasticsearch:9200/_snapshot/backup_repo" \
        -H 'Content-Type: application/json' \
        -d "{
            \"type\": \"fs\",
            \"settings\": {
                \"location\": \"/usr/share/elasticsearch/snapshots\"
            }
        }" || log WARN "Snapshot repository may already exist"
    
    # Create snapshot
    log INFO "Creating ElasticSearch snapshot..."
    curl -X PUT "http://elasticsearch:9200/_snapshot/backup_repo/$snapshot_name?wait_for_completion=true" \
        -H 'Content-Type: application/json' \
        -d '{
            "indices": "*",
            "ignore_unavailable": true,
            "include_global_state": false
        }'
    
    # Copy snapshot data
    if docker cp "$(docker-compose ps -q elasticsearch)":/usr/share/elasticsearch/snapshots "$backup_dir"; then
        # Compress ElasticSearch backup
        log INFO "Compressing ElasticSearch backup..."
        tar -czf "${backup_dir}.tar.gz" -C "$BACKUP_DIR/elasticsearch" "elasticsearch_${BACKUP_DATE}"
        rm -rf "$backup_dir"
        
        local size=$(du -h "${backup_dir}.tar.gz" | cut -f1)
        log INFO "ElasticSearch backup completed successfully: ${backup_dir}.tar.gz ($size)"
        return 0
    else
        log ERROR "ElasticSearch backup failed"
        return 1
    fi
}

# Application data backup
backup_application_data() {
    log INFO "Starting application data backup..."
    
    local backup_file="$BACKUP_DIR/app_data_${BACKUP_DATE}.tar.gz"
    
    # Backup volume data
    log INFO "Backing up application volumes..."
    if docker run --rm \
        -v validrequest_backend_static:/data/backend_static:ro \
        -v validrequest_frontend_build:/data/frontend_build:ro \
        -v validrequest_nginx_logs:/data/nginx_logs:ro \
        -v "$BACKUP_DIR:/backup" \
        alpine:3.18 \
        tar -czf "/backup/app_data_${BACKUP_DATE}.tar.gz" \
        -C /data . 2>/dev/null; then
        
        local size=$(du -h "$backup_file" | cut -f1)
        log INFO "Application data backup completed successfully: $backup_file ($size)"
        return 0
    else
        log ERROR "Application data backup failed"
        return 1
    fi
}

# Upload to cloud storage
upload_to_cloud() {
    if [[ -z "$S3_BUCKET" ]]; then
        log WARN "No S3 bucket configured, skipping cloud upload"
        return 0
    fi
    
    log INFO "Uploading backups to S3 bucket: $S3_BUCKET"
    
    # Upload each backup type
    for backup_type in postgres redis elasticsearch; do
        local backup_files=("$BACKUP_DIR/$backup_type"/*"$BACKUP_DATE"*)
        
        for backup_file in "${backup_files[@]}"; do
            if [[ -f "$backup_file" ]]; then
                local filename=$(basename "$backup_file")
                local s3_path="s3://$S3_BUCKET/validrequest/$backup_type/$filename"
                
                log INFO "Uploading $filename to S3..."
                
                if [[ "$BACKUP_ENCRYPTION" == "true" ]]; then
                    aws s3 cp "$backup_file" "$s3_path" \
                        --region "$AWS_REGION" \
                        --server-side-encryption AES256 \
                        --storage-class STANDARD_IA
                else
                    aws s3 cp "$backup_file" "$s3_path" \
                        --region "$AWS_REGION" \
                        --storage-class STANDARD_IA
                fi
                
                log INFO "Successfully uploaded $filename to S3"
            fi
        done
    done
    
    # Upload application data
    local app_backup="$BACKUP_DIR/app_data_${BACKUP_DATE}.tar.gz"
    if [[ -f "$app_backup" ]]; then
        log INFO "Uploading application data to S3..."
        aws s3 cp "$app_backup" "s3://$S3_BUCKET/validrequest/app_data/" \
            --region "$AWS_REGION" \
            --storage-class STANDARD_IA
    fi
    
    log INFO "Cloud upload completed"
}

# Clean old backups
cleanup_old_backups() {
    log INFO "Cleaning up backups older than $RETENTION_DAYS days..."
    
    # Local cleanup
    find "$BACKUP_DIR" -type f -mtime +$RETENTION_DAYS -delete
    find "$BACKUP_DIR" -type d -empty -delete
    
    # S3 cleanup (if configured)
    if [[ -n "$S3_BUCKET" ]]; then
        log INFO "Cleaning up old S3 backups..."
        local cutoff_date=$(date -d "$RETENTION_DAYS days ago" +%Y%m%d)
        
        # List and delete old backups
        aws s3 ls "s3://$S3_BUCKET/validrequest/" --recursive | \
        awk '{print $4}' | \
        grep -E '[0-9]{8}_[0-9]{6}' | \
        while read -r file; do
            local file_date=$(echo "$file" | grep -oE '[0-9]{8}' | head -1)
            if [[ "$file_date" < "$cutoff_date" ]]; then
                log INFO "Deleting old S3 backup: $file"
                aws s3 rm "s3://$S3_BUCKET/$file"
            fi
        done
    fi
    
    log INFO "Cleanup completed"
}

# Send notification
send_notification() {
    local title="$1"
    local message="$2"
    local status="${3:-info}"
    
    # Slack notification
    if [[ -n "$SLACK_WEBHOOK_URL" ]]; then
        local color
        case $status in
            success) color="good" ;;
            error) color="danger" ;;
            *) color="warning" ;;
        esac
        
        curl -X POST -H 'Content-type: application/json' \
            --data "{
                \"text\": \"$title\",
                \"attachments\": [{
                    \"color\": \"$color\",
                    \"text\": \"$message\"
                }]
            }" \
            "$SLACK_WEBHOOK_URL" 2>/dev/null || log WARN "Failed to send Slack notification"
    fi
    
    # Discord notification
    if [[ -n "$DISCORD_WEBHOOK_URL" ]]; then
        curl -X POST -H 'Content-Type: application/json' \
            --data "{
                \"content\": \"**$title**\\n$message\"
            }" \
            "$DISCORD_WEBHOOK_URL" 2>/dev/null || log WARN "Failed to send Discord notification"
    fi
}

# Generate backup report
generate_backup_report() {
    log INFO "Generating backup report..."
    
    local report_file="$BACKUP_DIR/logs/backup_report_${BACKUP_DATE}.json"
    local total_size=0
    local backup_count=0
    
    # Calculate total backup size
    for backup_type in postgres redis elasticsearch; do
        if [[ -d "$BACKUP_DIR/$backup_type" ]]; then
            local type_size=$(du -sb "$BACKUP_DIR/$backup_type" | cut -f1)
            total_size=$((total_size + type_size))
            local type_count=$(find "$BACKUP_DIR/$backup_type" -type f -name "*$BACKUP_DATE*" | wc -l)
            backup_count=$((backup_count + type_count))
        fi
    done
    
    # Add application data size
    local app_backup="$BACKUP_DIR/app_data_${BACKUP_DATE}.tar.gz"
    if [[ -f "$app_backup" ]]; then
        local app_size=$(du -sb "$app_backup" | cut -f1)
        total_size=$((total_size + app_size))
        backup_count=$((backup_count + 1))
    fi
    
    # Generate JSON report
    cat > "$report_file" << EOF
{
    "timestamp": "$BACKUP_DATE",
    "date": "$(date -Iseconds)",
    "status": "success",
    "total_size_bytes": $total_size,
    "total_size_human": "$(numfmt --to=iec $total_size)",
    "backup_count": $backup_count,
    "retention_days": $RETENTION_DAYS,
    "s3_bucket": "$S3_BUCKET",
    "services": {
        "postgres": {
            "status": "$([ -f "$BACKUP_DIR/postgres/postgres_${BACKUP_DATE}.sql.gz" ] && echo "success" || echo "failed")",
            "file": "postgres_${BACKUP_DATE}.sql.gz"
        },
        "redis": {
            "status": "$([ -f "$BACKUP_DIR/redis/redis_${BACKUP_DATE}.rdb.gz" ] && echo "success" || echo "failed")",
            "file": "redis_${BACKUP_DATE}.rdb.gz"
        },
        "elasticsearch": {
            "status": "$([ -f "$BACKUP_DIR/elasticsearch/elasticsearch_${BACKUP_DATE}.tar.gz" ] && echo "success" || echo "failed")",
            "file": "elasticsearch_${BACKUP_DATE}.tar.gz"
        },
        "application": {
            "status": "$([ -f "$BACKUP_DIR/app_data_${BACKUP_DATE}.tar.gz" ] && echo "success" || echo "failed")",
            "file": "app_data_${BACKUP_DATE}.tar.gz"
        }
    }
}
EOF
    
    log INFO "Backup report generated: $report_file"
    
    # Send success notification
    local report_message="✅ Backup completed successfully!
    
📊 **Backup Summary:**
• Total Size: $(numfmt --to=iec $total_size)
• Files Created: $backup_count
• Retention: $RETENTION_DAYS days
• Storage: Local + S3 ($S3_BUCKET)

🗃️ **Services Backed Up:**
• PostgreSQL Database
• Redis Cache
• ElasticSearch Indices  
• Application Data

⏰ **Next Backup:** $(date -d '+1 day' '+%Y-%m-%d %H:%M')"
    
    send_notification "🎯 VALID REQUEST Backup Success" "$report_message" "success"
}

# Main backup function
main() {
    log INFO "Starting VALID REQUEST backup process..."
    log INFO "Backup date: $BACKUP_DATE"
    
    # Create directories
    create_directories
    
    # Run backups
    backup_postgres
    backup_redis
    backup_elasticsearch
    backup_application_data
    
    # Upload to cloud
    upload_to_cloud
    
    # Clean old backups
    cleanup_old_backups
    
    # Generate report
    generate_backup_report
    
    # Cleanup
    cleanup_temp_files
    
    log INFO "VALID REQUEST backup process completed successfully!"
}

# Run main function
main "$@"
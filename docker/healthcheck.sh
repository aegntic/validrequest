#!/bin/bash

# reCONTACT Health Check Script
# Checks the health of all services in the Docker stack

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to check service health
check_service() {
    local service_name=$1
    local check_command=$2
    
    echo -n "Checking $service_name... "
    
    if eval "$check_command" > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Healthy${NC}"
        return 0
    else
        echo -e "${RED}✗ Unhealthy${NC}"
        return 1
    fi
}

# Function to get container status
get_container_status() {
    local container_name=$1
    docker ps --filter "name=$container_name" --format "table {{.Status}}" | tail -n 1
}

echo "======================================"
echo "reCONTACT Health Check"
echo "======================================"
echo ""

# Check if Docker is running
echo -n "Docker Engine... "
if docker info > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Running${NC}"
else
    echo -e "${RED}✗ Not running${NC}"
    exit 1
fi

echo ""
echo "Service Health Checks:"
echo "----------------------"

# PostgreSQL
check_service "PostgreSQL" "docker exec recontactical-postgres pg_isready -U recontactical"

# Redis
check_service "Redis" "docker exec recontactical-redis redis-cli --pass \${REDIS_PASSWORD:-redis_password} ping"

# ElasticSearch
check_service "ElasticSearch" "curl -s http://localhost:9200/_cluster/health | grep -q '\"status\":\"green\\|yellow\"'"

# Backend API
check_service "Backend API" "curl -s http://localhost:8000/health | grep -q 'healthy'"

# Frontend
check_service "Frontend" "curl -s http://localhost:3000 | grep -q '<div id=\"root\"'"

# Nginx
check_service "Nginx" "curl -s http://localhost/health | grep -q 'healthy'"

# Prometheus
check_service "Prometheus" "curl -s http://localhost:9090/-/healthy | grep -q 'Prometheus is Healthy'"

# Grafana
check_service "Grafana" "curl -s http://localhost:3001/api/health | grep -q 'ok'"

echo ""
echo "Container Status:"
echo "-----------------"

# List all containers with their status
docker ps --filter "label=com.docker.compose.project=recontact" \
    --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" | \
    while IFS= read -r line; do
        if [[ $line == *"Up"* ]]; then
            echo -e "${GREEN}$line${NC}"
        elif [[ $line == *"Exited"* ]] || [[ $line == *"Error"* ]]; then
            echo -e "${RED}$line${NC}"
        else
            echo "$line"
        fi
    done

echo ""
echo "Resource Usage:"
echo "---------------"

# Show resource usage
docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}" \
    $(docker ps --filter "label=com.docker.compose.project=recontact" -q)

echo ""
echo "Database Connection Pool:"
echo "------------------------"

# Check database connections
docker exec recontactical-postgres psql -U recontactical -d recontactical_db -c \
    "SELECT state, count(*) FROM pg_stat_activity GROUP BY state;" 2>/dev/null || \
    echo "Unable to check database connections"

echo ""
echo "Redis Memory Usage:"
echo "------------------"

# Check Redis memory
docker exec recontactical-redis redis-cli --pass ${REDIS_PASSWORD:-redis_password} INFO memory | \
    grep -E "used_memory_human|used_memory_peak_human|mem_fragmentation_ratio" || \
    echo "Unable to check Redis memory"

echo ""
echo "======================================"
echo "Health Check Complete"
echo "======================================"
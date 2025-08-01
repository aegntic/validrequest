#!/bin/bash

# reCONTACT Development Environment Quick Start
# This script sets up and starts the complete development stack

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# ASCII Banner
echo -e "${BLUE}"
echo "╦═╗╦  ╔═╗╦  ╦╔═╗╦ ╦╔╦╗╦╔═╗╔╗╔   ╦═╗╔═╗╔╦╗╦═╗ ╦"
echo "╠╦╝║  ║ ║╚╗╔╝║╣ ║ ║ ║ ║║ ║║║║───╠╦╝║╣ ║║║║╔╩╦╝"
echo "╩╚═╩═╝╚═╝ ╚╝ ╚═╝╚═╝ ╩ ╩╚═╝╝╚╝   ╩╚═╚═╝╩ ╩╩╩ ╚═"
echo -e "${NC}"
echo "Development Environment Setup"
echo "============================="
echo ""

# Function to check prerequisites
check_prerequisites() {
    echo "Checking prerequisites..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        echo -e "${RED}✗ Docker is not installed${NC}"
        echo "Please install Docker from https://www.docker.com/"
        exit 1
    else
        echo -e "${GREEN}✓ Docker found${NC}"
    fi
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        echo -e "${RED}✗ Docker Compose is not installed${NC}"
        echo "Please install Docker Compose"
        exit 1
    else
        echo -e "${GREEN}✓ Docker Compose found${NC}"
    fi
    
    # Check if Docker daemon is running
    if ! docker info > /dev/null 2>&1; then
        echo -e "${RED}✗ Docker daemon is not running${NC}"
        echo "Please start Docker"
        exit 1
    else
        echo -e "${GREEN}✓ Docker daemon is running${NC}"
    fi
}

# Function to setup environment
setup_environment() {
    echo ""
    echo "Setting up environment..."
    
    # Check if .env exists
    if [ ! -f .env ]; then
        if [ -f .env.example ]; then
            echo -e "${YELLOW}Creating .env from .env.example${NC}"
            cp .env.example .env
            echo -e "${GREEN}✓ .env file created${NC}"
            echo -e "${YELLOW}⚠ Please edit .env file with your configuration${NC}"
            read -p "Press Enter to continue after configuring .env..."
        else
            echo -e "${RED}✗ No .env.example file found${NC}"
            exit 1
        fi
    else
        echo -e "${GREEN}✓ .env file exists${NC}"
    fi
}

# Function to create required directories
create_directories() {
    echo ""
    echo "Creating required directories..."
    
    directories=(
        "docker/nginx/ssl"
        "docker/postgres/data"
        "docker/redis/data"
        "docker/elasticsearch/data"
        "logs"
    )
    
    for dir in "${directories[@]}"; do
        if [ ! -d "$dir" ]; then
            mkdir -p "$dir"
            echo -e "${GREEN}✓ Created $dir${NC}"
        fi
    done
}

# Function to build and start services
start_services() {
    echo ""
    echo "Starting services..."
    
    # Build images
    echo -e "${YELLOW}Building Docker images...${NC}"
    docker-compose build
    
    # Start services
    echo -e "${YELLOW}Starting Docker containers...${NC}"
    docker-compose up -d
    
    # Wait for services to be ready
    echo ""
    echo "Waiting for services to be ready..."
    sleep 10
    
    # Run health checks
    if [ -f docker/healthcheck.sh ]; then
        chmod +x docker/healthcheck.sh
        ./docker/healthcheck.sh
    fi
}

# Function to show access information
show_access_info() {
    echo ""
    echo -e "${BLUE}======================================"
    echo "Service Access Information"
    echo "======================================${NC}"
    echo ""
    echo -e "${GREEN}Frontend:${NC} http://localhost"
    echo -e "${GREEN}Backend API:${NC} http://localhost/api"
    echo -e "${GREEN}API Documentation:${NC} http://localhost/api/docs"
    echo -e "${GREEN}WebSocket:${NC} ws://localhost/ws"
    echo ""
    echo -e "${YELLOW}Development Tools:${NC}"
    echo -e "  Grafana: http://localhost:3001 (admin/admin)"
    echo -e "  Prometheus: http://localhost:9090"
    echo -e "  PgAdmin: http://localhost:5050 (admin@recontactical.com/admin)"
    echo -e "  Redis Commander: http://localhost:8081"
    echo ""
    echo -e "${BLUE}Database Connections:${NC}"
    echo -e "  PostgreSQL: localhost:5432"
    echo -e "  Redis: localhost:6379"
    echo -e "  ElasticSearch: localhost:9200"
    echo ""
}

# Function to show useful commands
show_commands() {
    echo -e "${BLUE}Useful Commands:${NC}"
    echo "  View logs: docker-compose logs -f [service]"
    echo "  Stop all: docker-compose down"
    echo "  Restart service: docker-compose restart [service]"
    echo "  Database shell: docker exec -it recontactical-postgres psql -U recontactical"
    echo "  Redis CLI: docker exec -it recontactical-redis redis-cli"
    echo "  Health check: ./docker/healthcheck.sh"
    echo ""
}

# Main execution
main() {
    check_prerequisites
    setup_environment
    create_directories
    start_services
    show_access_info
    show_commands
    
    echo -e "${GREEN}✓ Development environment is ready!${NC}"
    echo ""
    
    # Option to tail logs
    read -p "Would you like to tail the logs? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        docker-compose logs -f
    fi
}

# Run main function
main
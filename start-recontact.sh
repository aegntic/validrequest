#!/bin/bash

echo "Starting reCONTACT Platform"
echo "=========================="

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${YELLOW}Docker is not running. Starting Docker...${NC}"
    sudo systemctl start docker || echo "Please start Docker manually"
    sleep 5
fi

# Start services
echo -e "${BLUE}Starting services with Docker Compose...${NC}"
docker compose up -d

# Wait for services to be ready
echo -e "${YELLOW}Waiting for services to start...${NC}"
sleep 10

# Check service health
echo -e "${BLUE}Checking service status:${NC}"
docker compose ps

# Show access URLs
echo -e "\n${GREEN}reCONTACT is starting!${NC}"
echo -e "${GREEN}========================${NC}"
echo -e "Frontend: ${BLUE}http://localhost:3000${NC}"
echo -e "Backend API: ${BLUE}http://localhost:8000${NC}"
echo -e "API Docs: ${BLUE}http://localhost:8000/docs${NC}"
echo -e "\n${YELLOW}Note: The frontend will use mock authentication for development.${NC}"
echo -e "${YELLOW}To use real Supabase auth, run: cd frontend && npm install @supabase/supabase-js${NC}"
echo -e "\n${GREEN}Logs:${NC} docker compose logs -f"
echo -e "${GREEN}Stop:${NC} docker compose down"

# Open browser
if command -v xdg-open > /dev/null; then
    echo -e "\n${BLUE}Opening browser...${NC}"
    sleep 5
    xdg-open http://localhost:3000
fi
# Quick Start Video Guide

## Overview
This 5-minute video guide walks you through setting up recontactical and performing your first OSINT search.

## Video Contents

### 1. Prerequisites (0:00-0:30)
- Docker and Docker Compose installed
- Git installed
- 4GB RAM minimum

### 2. Installation (0:30-2:00)
- Cloning the repository
- Configuring environment variables
- Starting Docker services
- Verifying all containers are running

### 3. First Search (2:00-4:00)
- Accessing the web interface
- Understanding the search form
- Performing a basic email search
- Interpreting confidence scores

### 4. API Testing (4:00-5:00)
- Using the Swagger documentation
- Making your first API call
- Understanding the response format

## Key Commands Shown

```bash
# Clone and setup
git clone https://github.com/aegntic/recontactical.git
cd recontactical
cp .env.example .env

# Start services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f backend
```

## Troubleshooting Tips

- Port 80 already in use? Change NGINX_PORT in .env
- Services not starting? Check Docker daemon is running
- Frontend blank? Wait 30 seconds for build to complete

## Next Steps
- Watch the [API Walkthrough](api-tutorial.md) for detailed endpoint documentation
- See [Architecture Deep Dive](architecture.md) to understand the system design
#!/bin/bash

# reCONTACT Backend Startup Script

echo "Starting reCONTACT Backend..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "Error: .env file not found. Please copy .env.example to .env and configure it."
    exit 1
fi

# Load environment variables
export $(cat .env | grep -v '^#' | xargs)

# Check if PostgreSQL is running
echo "Checking PostgreSQL connection..."
pg_isready -h $POSTGRES_SERVER -p $POSTGRES_PORT -U $POSTGRES_USER
if [ $? -ne 0 ]; then
    echo "Error: PostgreSQL is not running or not accessible"
    exit 1
fi

# Check if Redis is running
echo "Checking Redis connection..."
redis-cli -h $REDIS_HOST -p $REDIS_PORT ping > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "Error: Redis is not running or not accessible"
    exit 1
fi

# Run database migrations
echo "Running database migrations..."
alembic upgrade head

# Check if TheHarvester is installed
which theHarvester > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "Warning: TheHarvester not found. Some features may not work."
    echo "Install with: pip install theHarvester"
fi

# Check if Sherlock is installed
which sherlock > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "Warning: Sherlock not found. Some features may not work."
    echo "Install with: pip install sherlock-project"
fi

# Start the FastAPI application
echo "Starting FastAPI application..."
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
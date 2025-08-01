#!/bin/bash

echo "Starting reCONTACT Backend in Demo Mode..."
echo "================================================"
echo ""
echo "This is a PUBLIC DEMO mode - no authentication required!"
echo ""
echo "Available endpoints:"
echo "  - POST http://localhost:8000/api/v1/public/search"
echo "  - POST http://localhost:8000/search"
echo "  - GET  http://localhost:8000/"
echo "  - GET  http://localhost:8000/health"
echo ""
echo "API Documentation: http://localhost:8000/docs"
echo ""
echo "Note: Redis is optional. If not available, in-memory cache will be used."
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is required but not installed."
    exit 1
fi

# Install dependencies if needed
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate 2>/dev/null || . venv/Scripts/activate 2>/dev/null

# Install basic requirements
echo "Installing dependencies..."
pip install fastapi uvicorn redis pydantic python-multipart

# Run the backend
echo ""
echo "Starting backend server on http://localhost:8000"
echo "Press Ctrl+C to stop"
echo ""

python recontact-backend.py
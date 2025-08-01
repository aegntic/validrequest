#!/bin/bash

# Twitter OAuth Setup Script for reCONTACT
# This script helps set up Twitter OAuth integration

set -e

echo "🐦 Twitter OAuth Setup for reCONTACT"
echo "=========================================="
echo

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if we're in the right directory
if [ ! -f "recontact-backend.py" ]; then
    echo -e "${RED}Error: Please run this script from the reCONTACT project directory${NC}"
    exit 1
fi

echo -e "${BLUE}Step 1: Environment Configuration${NC}"
echo "================================="

# Copy environment template if .env doesn't exist
if [ ! -f ".env" ]; then
    if [ -f "twitter-oauth.env.example" ]; then
        cp twitter-oauth.env.example .env
        echo -e "${GREEN}✓ Created .env file from template${NC}"
    else
        echo -e "${YELLOW}⚠ twitter-oauth.env.example not found, creating basic .env${NC}"
        cat > .env << 'EOF'
# Twitter OAuth Configuration
TWITTER_CLIENT_ID=your_twitter_client_id_here
TWITTER_CLIENT_SECRET=your_twitter_client_secret_here
TWITTER_CALLBACK_URL=http://localhost/api/v1/auth/oauth/twitter/callback
SESSION_SECRET=your_random_session_secret_here
EOF
    fi
else
    echo -e "${YELLOW}⚠ .env file already exists${NC}"
fi

echo
echo -e "${BLUE}Step 2: Install Required Dependencies${NC}"
echo "===================================="

# Backend dependencies
echo "Installing Python dependencies..."
if command -v pip &> /dev/null; then
    pip install authlib httpx python-multipart
    echo -e "${GREEN}✓ Python dependencies installed${NC}"
else
    echo -e "${YELLOW}⚠ pip not found, please install manually:${NC}"
    echo "  pip install authlib httpx python-multipart"
fi

# Frontend dependencies (if package.json exists)
if [ -f "frontend/package.json" ]; then
    echo "Installing frontend dependencies..."
    cd frontend
    npm install
    cd ..
    echo -e "${GREEN}✓ Frontend dependencies installed${NC}"
elif [ -f "package.json" ]; then
    echo "Installing frontend dependencies..."
    npm install
    echo -e "${GREEN}✓ Frontend dependencies installed${NC}"
fi

echo
echo -e "${BLUE}Step 3: Integration Instructions${NC}"
echo "==============================="

echo -e "${YELLOW}Manual Steps Required:${NC}"
echo
echo "1. 🌐 Open a NEW browser window (separate from any other OAuth setups)"
echo "2. 📋 Follow the guide in: twitter-oauth-setup-guide.md"
echo "3. 🔑 Get your Twitter OAuth credentials from https://developer.twitter.com/"
echo "4. ✏️  Edit the .env file and replace placeholder values:"
echo "   - TWITTER_CLIENT_ID"
echo "   - TWITTER_CLIENT_SECRET"
echo "   - SESSION_SECRET (generate a random string)"
echo

echo -e "${BLUE}Step 4: Backend Integration${NC}"
echo "========================="

# Check if integration code already exists
if grep -q "TwitterOAuth" recontact-backend.py 2>/dev/null; then
    echo -e "${GREEN}✓ Twitter OAuth integration already exists in backend${NC}"
else
    echo -e "${YELLOW}⚠ Integration needed: Add code from twitter-oauth-integration.py to recontact-backend.py${NC}"
fi

echo
echo -e "${BLUE}Step 5: Frontend Integration${NC}"
echo "=========================="

# Check if frontend integration exists
if [ -f "recontact-frontend.tsx" ]; then
    if grep -q "TwitterAuth" recontact-frontend.tsx 2>/dev/null; then
        echo -e "${GREEN}✓ Twitter OAuth integration already exists in frontend${NC}"
    else
        echo -e "${YELLOW}⚠ Integration needed: Add components from twitter-oauth-frontend.tsx${NC}"
    fi
else
    echo -e "${YELLOW}⚠ Frontend file not found: recontact-frontend.tsx${NC}"
fi

echo
echo -e "${BLUE}Step 6: Testing${NC}"
echo "=============="

echo "Test your OAuth setup:"
echo "1. 🚀 Start the backend: uvicorn main:app --reload --host 0.0.0.0 --port 8000"
echo "2. 🌐 Start the frontend: npm start (port 3000)"
echo "3. 🧪 Test OAuth flow: http://localhost:3000"
echo "4. 🔍 Check logs for any errors"

echo
echo -e "${GREEN}✅ Setup script completed!${NC}"
echo
echo -e "${YELLOW}Next Steps:${NC}"
echo "1. 📖 Read: twitter-oauth-setup-guide.md for detailed Twitter setup"
echo "2. 🔧 Configure: Edit .env with your Twitter OAuth credentials"
echo "3. 🔗 Integrate: Add provided code to your backend and frontend"
echo "4. 🧪 Test: Verify the complete OAuth flow works"
echo
echo -e "${BLUE}Files created/updated:${NC}"
echo "- .env (environment configuration)"
echo "- twitter-oauth-setup-guide.md (detailed setup guide)"
echo "- twitter-oauth-integration.py (backend code)"
echo "- twitter-oauth-frontend.tsx (frontend components)"
echo "- twitter-oauth.env.example (environment template)"
echo "- setup-twitter-oauth.sh (this script)"
echo
echo -e "${GREEN}🎉 Twitter OAuth setup ready! Follow the guide to complete configuration.${NC}"
#!/bin/bash

# reCONTACTICAL Deployment Script
# This script automates the deployment process to Vercel

set -e  # Exit on error

echo "🚀 reCONTACTICAL Deployment Script"
echo "================================="

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Vercel CLI is installed
if ! command -v vercel &> /dev/null; then
    echo -e "${RED}❌ Vercel CLI not found!${NC}"
    echo "Installing Vercel CLI..."
    npm install -g vercel@latest
fi

# Clean previous builds
echo -e "${YELLOW}🧹 Cleaning previous builds...${NC}"
rm -rf .next
rm -rf .vercel

# Install dependencies
echo -e "${YELLOW}📦 Installing dependencies...${NC}"
npm install

# Run build to verify everything works
echo -e "${YELLOW}🔨 Building project...${NC}"
npm run build

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Build successful!${NC}"
else
    echo -e "${RED}❌ Build failed! Please fix errors before deploying.${NC}"
    exit 1
fi

# Deploy to Vercel
echo -e "${YELLOW}🚀 Deploying to Vercel...${NC}"

# Check if this is a production deployment
if [ "$1" = "--prod" ]; then
    echo "Deploying to PRODUCTION..."
    vercel --prod
else
    echo "Deploying to PREVIEW..."
    echo "Use './deploy.sh --prod' for production deployment"
    vercel
fi

echo -e "${GREEN}✅ Deployment complete!${NC}"
echo ""
echo "Next steps:"
echo "1. Visit your deployment URL"
echo "2. Check Vercel dashboard for analytics"
echo "3. Configure custom domain if needed"
echo ""
echo "For production deployment, run: ./deploy.sh --prod"
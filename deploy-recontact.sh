#!/bin/bash

# reconTACT Deployment Script
# Deploys frontend to Cloudflare Pages and API to Workers

set -e

echo "🚀 Starting reconTACT deployment..."
echo "=================================="

# Check for required tools
command -v npm >/dev/null 2>&1 || { echo "❌ npm is required but not installed."; exit 1; }
command -v npx >/dev/null 2>&1 || { echo "❌ npx is required but not installed."; exit 1; }

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Step 1: Deploy Frontend to Cloudflare Pages
print_status "Building frontend..."
cd frontend

# Update package.json with new name if needed
if grep -q "recontactical" package.json; then
    print_warning "Updating package.json with new branding..."
    sed -i 's/recontactical/recontact/g' package.json
fi

# Install dependencies
print_status "Installing frontend dependencies..."
npm install

# Build frontend
print_status "Building frontend for production..."
npm run build

# Deploy to Cloudflare Pages
print_status "Deploying frontend to Cloudflare Pages..."
if npx wrangler pages deploy build/ --project-name=recontact; then
    print_success "Frontend deployed successfully!"
else
    print_error "Frontend deployment failed!"
    exit 1
fi

cd ..

# Step 2: Deploy API Worker
print_status "Deploying API Worker..."
cd workers/api

# Install dependencies
print_status "Installing API dependencies..."
npm install

# Create KV namespaces if they don't exist
print_status "Setting up KV namespaces..."
if ! npx wrangler kv:namespace list | grep -q "CACHE"; then
    print_status "Creating CACHE namespace..."
    npx wrangler kv:namespace create "CACHE"
fi

if ! npx wrangler kv:namespace list | grep -q "RATE_LIMITS"; then
    print_status "Creating RATE_LIMITS namespace..."
    npx wrangler kv:namespace create "RATE_LIMITS"
fi

# Deploy Worker
print_status "Deploying API Worker..."
if npx wrangler deploy; then
    print_success "API Worker deployed successfully!"
else
    print_error "API Worker deployment failed!"
    exit 1
fi

cd ../..

# Step 3: Setup instructions
echo ""
echo "======================================"
echo "🎉 Deployment Complete!"
echo "======================================"
echo ""
echo "Next steps:"
echo ""
echo "1. Set up Supabase:"
echo "   - Go to https://app.supabase.com"
echo "   - Create a new project named 'recontact'"
echo "   - Run the schema from: supabase/schema.sql"
echo ""
echo "2. Configure API secrets:"
echo "   cd workers/api"
echo "   npx wrangler secret put SUPABASE_URL"
echo "   npx wrangler secret put SUPABASE_ANON_KEY"
echo "   npx wrangler secret put SUPABASE_SERVICE_KEY"
echo ""
echo "3. Configure custom domain:"
echo "   - Add recontact.com to Cloudflare"
echo "   - Set up DNS records"
echo "   - Configure Pages custom domain"
echo ""
echo "4. Optional API keys for enhanced OSINT:"
echo "   npx wrangler secret put HUNTER_API_KEY"
echo "   npx wrangler secret put CLEARBIT_API_KEY"
echo "   npx wrangler secret put NUMVERIFY_API_KEY"
echo ""
echo "📍 Your app URLs:"
echo "   Frontend: https://recontact.pages.dev"
echo "   API: https://recontact-api.workers.dev"
echo ""
print_success "Deployment script completed!"
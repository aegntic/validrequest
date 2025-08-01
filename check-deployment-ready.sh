#!/bin/bash

# reconTACT Deployment Readiness Check

echo "🔍 Checking deployment readiness for reconTACT..."
echo "=============================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check functions
check_pass() {
    echo -e "${GREEN}✅ $1${NC}"
}

check_fail() {
    echo -e "${RED}❌ $1${NC}"
}

check_warn() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

# Tracking variables
READY=true

# Check Node.js
echo "Checking requirements..."
if command -v node >/dev/null 2>&1; then
    NODE_VERSION=$(node -v)
    check_pass "Node.js installed: $NODE_VERSION"
else
    check_fail "Node.js not installed"
    READY=false
fi

# Check npm
if command -v npm >/dev/null 2>&1; then
    NPM_VERSION=$(npm -v)
    check_pass "npm installed: $NPM_VERSION"
else
    check_fail "npm not installed"
    READY=false
fi

# Check for Cloudflare CLI
if command -v wrangler >/dev/null 2>&1; then
    WRANGLER_VERSION=$(wrangler --version 2>/dev/null | head -1)
    check_pass "Wrangler installed: $WRANGLER_VERSION"
else
    check_warn "Wrangler not installed globally (will use npx)"
fi

echo ""
echo "Checking project structure..."

# Check frontend
if [ -d "frontend" ] && [ -f "frontend/package.json" ]; then
    check_pass "Frontend directory exists"
else
    check_fail "Frontend directory missing"
    READY=false
fi

# Check workers
if [ -d "workers/api" ] && [ -f "workers/api/package.json" ]; then
    check_pass "API Worker directory exists"
else
    check_fail "API Worker directory missing"
    READY=false
fi

# Check Supabase schema
if [ -f "supabase/schema.sql" ]; then
    check_pass "Supabase schema file exists"
else
    check_fail "Supabase schema file missing"
    READY=false
fi

# Check deployment script
if [ -f "deploy-recontact.sh" ] && [ -x "deploy-recontact.sh" ]; then
    check_pass "Deployment script ready"
else
    check_fail "Deployment script not found or not executable"
    READY=false
fi

echo ""
echo "Checking accounts needed..."
echo ""
echo "You will need:"
echo "1. Cloudflare account (FREE)"
echo "   - For frontend hosting (Pages)"
echo "   - For API hosting (Workers)"
echo "   - For domain management"
echo ""
echo "2. Supabase account ($25/month for Pro)"
echo "   - For database (PostgreSQL)"
echo "   - For authentication"
echo "   - For file storage"
echo ""

# Summary
echo "=============================================="
if [ "$READY" = true ]; then
    echo -e "${GREEN}✅ Ready to deploy!${NC}"
    echo ""
    echo "Next steps:"
    echo "1. Set up Supabase project (see SUPABASE_SETUP_GUIDE.md)"
    echo "2. Run: ./deploy-recontact.sh"
    echo "3. Configure secrets in Cloudflare"
    echo "4. Update DNS settings"
else
    echo -e "${RED}❌ Not ready to deploy${NC}"
    echo ""
    echo "Please fix the issues above before deploying."
fi

echo ""
echo "Quick commands:"
echo "- View Supabase guide: cat SUPABASE_SETUP_GUIDE.md"
echo "- View migration plan: cat RECONTACT_MIGRATION_PLAN.md"
echo "- Start deployment: ./deploy-recontact.sh"
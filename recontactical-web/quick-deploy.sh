#!/bin/bash

# Quick deployment script for reCONTACTICAL
# Run this after authenticating with: vercel login

echo "🚀 reCONTACTICAL Quick Deploy Script"
echo "===================================="
echo ""

# Check if we're in the right directory
if [ -d "reCONTACTICAL" ]; then
    cd reCONTACTICAL
    echo "✅ Found reCONTACTICAL directory"
elif [ -f "vercel.json" ] && [ -f "package.json" ]; then
    echo "✅ Already in project directory"
else
    echo "❌ Error: Not in the correct directory"
    echo "Please run from /home/tabs/Documents/reCONTACT/recontactical-web"
    exit 1
fi

# Check if Vercel CLI is installed
if ! command -v vercel &> /dev/null; then
    echo "❌ Vercel CLI not found. Installing..."
    npm i -g vercel@latest
fi

# Check authentication
echo ""
echo "🔐 Checking Vercel authentication..."
if ! vercel whoami &> /dev/null; then
    echo "❌ Not authenticated with Vercel"
    echo "Please run: vercel login"
    echo "Then run this script again"
    exit 1
fi

echo "✅ Authenticated as: $(vercel whoami)"
echo ""

# Deploy to production
echo "🚀 Deploying to Vercel..."
echo "========================"
vercel --prod --yes

echo ""
echo "✅ Deployment complete!"
echo ""
echo "📋 Next steps:"
echo "1. Check your deployment at the URL above"
echo "2. Add a custom domain: vercel domains add your-domain.com"
echo "3. Enable analytics: vercel analytics enable"
echo ""
echo "🎉 reCONTACTICAL is now live!"
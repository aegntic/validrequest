#!/bin/bash

# Deploy reCONTACTICAL to Vercel

echo "🚀 Starting deployment of reCONTACTICAL..."

# Check if we're in the right directory or if we need to clone
if [ ! -d ".git" ]; then
    echo "📦 Cloning reCONTACTICAL repository..."
    git clone https://github.com/aegntic/reCONTACTICAL.git recontactical-temp
    cd recontactical-temp
else
    echo "📂 Using existing repository..."
fi

# Deploy using Vercel CLI
echo "🔄 Deploying to Vercel..."
vercel --yes --prod

echo "✅ Deployment process complete!"
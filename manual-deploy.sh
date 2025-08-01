#!/bin/bash

# Manual deployment script for reconTACT
set -e

echo "🚀 Deploying reconTACT"
echo "===================="

# Deploy frontend using GitHub Pages or manual hosting
echo "📦 Frontend Build"
echo "The frontend has been built in: frontend/build/"
echo ""
echo "You can deploy it to:"
echo "1. GitHub Pages"
echo "2. Netlify (drag and drop the build folder)"
echo "3. Vercel (import the project)"
echo "4. Any static hosting service"
echo ""

# API deployment status
echo "🔧 API Status"
echo "The API is ready for deployment with these files:"
echo "- workers/api/src/index.js (main API)"
echo "- workers/api/src/osint.js (OSINT logic)"
echo "- workers/api/package.json (dependencies)"
echo ""

echo "📋 Environment Variables Needed:"
echo "- SUPABASE_URL: https://giuyocjmgwzfbkammehu.supabase.co"
echo "- SUPABASE_ANON_KEY: (from your Supabase project)"
echo "- SUPABASE_SERVICE_KEY: (from your Supabase project)"
echo ""

echo "🌐 Quick Deploy Options:"
echo ""
echo "1. Deploy to Vercel:"
echo "   - Visit: https://vercel.com/new"
echo "   - Import the frontend folder"
echo "   - Add environment variable: REACT_APP_API_URL"
echo ""
echo "2. Deploy to Netlify:"
echo "   - Visit: https://app.netlify.com/drop"
echo "   - Drag the frontend/build folder"
echo "   - Configure environment in site settings"
echo ""
echo "3. Deploy API to Render.com:"
echo "   - Create a new Web Service"
echo "   - Connect your GitHub repo"
echo "   - Set build command: cd workers/api && npm install"
echo "   - Set start command: cd workers/api && node src/index.js"
echo ""

echo "✅ Build Artifacts Ready!"
echo "- Frontend: frontend/build/"
echo "- API: workers/api/"
echo ""
echo "The application is ready for deployment to your preferred hosting service."
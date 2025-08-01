#!/bin/bash

# Check Vercel deployment status
echo "🔍 Checking Vercel deployment status..."

export DISPLAY=:1

# Take current screenshot
import -window root /tmp/vercel_current_error.png
echo "📸 Screenshot saved to /tmp/vercel_current_error.png"

# Find Vercel window
VERCEL_WINDOW=$(xdotool search --name "Vercel" | head -1)

if [ -z "$VERCEL_WINDOW" ]; then
    echo "❌ Could not find Vercel window"
    exit 1
fi

echo "✅ Found Vercel window: $VERCEL_WINDOW"

# Focus window
xdotool windowactivate $VERCEL_WINDOW
sleep 1

# Try to go back to projects/deployments page
echo "🔄 Attempting to navigate to projects page..."

# Click on Vercel logo or Projects link (usually top left)
xdotool mousemove 100 100 click 1
sleep 2

# Take another screenshot
import -window root /tmp/vercel_after_navigation.png
echo "📸 Screenshot after navigation: /tmp/vercel_after_navigation.png"

echo ""
echo "📝 Manual steps to check deployment:"
echo "1. Click on the Vercel logo to go to dashboard"
echo "2. Look for 'aegntic-recontactical' project"
echo "3. Check deployment status"
echo ""
echo "If no project exists, we need to:"
echo "1. Click 'Add New' → 'Project'"
echo "2. Import from Git"
echo "3. Paste: https://github.com/aegntic/reCONTACTICAL"
echo "4. Deploy"
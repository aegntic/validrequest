#!/bin/bash

echo "🚀 Firefox Vercel Deployment Automation"
echo "======================================"

export DISPLAY=:1

# Find Firefox window
FIREFOX_WINDOW=$(xdotool search --name "Firefox" | head -1)

if [ -z "$FIREFOX_WINDOW" ]; then
    echo "❌ Could not find Firefox window"
    exit 1
fi

echo "✅ Found Firefox window: $FIREFOX_WINDOW"

# Activate Firefox
xdotool windowactivate $FIREFOX_WINDOW
sleep 1

# Open new tab and go to Vercel
echo "📍 Opening Vercel in new tab..."
xdotool key ctrl+t
sleep 1

# Navigate to Vercel new project page
xdotool type "https://vercel.com/new"
xdotool key Return
sleep 5

# Take screenshot
import -window root /tmp/vercel_firefox_new_project.png
echo "📸 Screenshot: /tmp/vercel_firefox_new_project.png"

echo ""
echo "✅ Vercel project page should now be open!"
echo ""
echo "📝 Next steps:"
echo "1. Click 'Import Git Repository'"
echo "2. Paste: https://github.com/aegntic/reCONTACTICAL"
echo "3. Click 'Import'"
echo "4. Click 'Deploy'"
echo ""
echo "🌐 Your site will be live at:"
echo "   https://recontactical.vercel.app"
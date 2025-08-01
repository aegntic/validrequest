#!/bin/bash

# Vercel Deployment Automation Script
# Uses xdotool for browser automation

echo "🚀 Vercel Deployment Automation"
echo "================================"
echo "This script will help deploy reCONTACTICAL to Vercel"
echo ""

# Set display
export DISPLAY=:1

# Take initial screenshot
echo "📸 Taking screenshot of current state..."
import -window root /tmp/vercel_current.png
echo "Screenshot saved to: /tmp/vercel_current.png"

# Function for human-like typing
human_type() {
    for (( i=0; i<${#1}; i++ )); do
        xdotool type "${1:$i:1}"
        sleep 0.$(( RANDOM % 3 + 1 ))
    done
}

# Function for human-like mouse movement
human_move() {
    xdotool mousemove --sync $1 $2
    sleep 0.5
}

echo ""
echo "🔍 Looking for Vercel window..."

# Find browser window with Vercel
VERCEL_WINDOW=$(xdotool search --name "Vercel" | head -1)

if [ -z "$VERCEL_WINDOW" ]; then
    echo "❌ Could not find Vercel window. Please ensure Vercel is open in your browser."
    echo ""
    echo "📝 Manual deployment instructions:"
    echo "1. Go to: https://vercel.com/new"
    echo "2. Click 'Import Git Repository'"
    echo "3. Enter: https://github.com/aegntic/reCONTACTICAL"
    echo "4. Click 'Deploy'"
    exit 1
fi

echo "✅ Found Vercel window: $VERCEL_WINDOW"

# Focus on Vercel window
xdotool windowactivate $VERCEL_WINDOW
sleep 2

echo ""
echo "🎯 Deployment Steps:"
echo "1. Click 'Add New' or 'New Project' button"
echo "2. Select 'Import Git Repository'"
echo "3. Enter repository URL: https://github.com/aegntic/reCONTACTICAL"
echo "4. Click 'Deploy'"
echo ""

# Option 1: Try clicking "Add New" button (top right area)
echo "👆 Attempting to click 'Add New' button..."
human_move 1700 150
xdotool click 1
sleep 2

# Take screenshot after click
import -window root /tmp/vercel_after_add_new.png
echo "📸 Screenshot saved: /tmp/vercel_after_add_new.png"

echo ""
echo "📋 Repository URL ready to paste:"
echo "https://github.com/aegntic/reCONTACTICAL"
echo ""

# Copy URL to clipboard
echo "https://github.com/aegntic/reCONTACTICAL" | xclip -selection clipboard 2>/dev/null || \
echo "https://github.com/aegntic/reCONTACTICAL" | pbcopy 2>/dev/null || \
echo "⚠️  Could not copy to clipboard. Please copy the URL manually."

echo ""
echo "🎉 Automation assistance complete!"
echo ""
echo "📝 Next steps:"
echo "1. If a dialog opened, select 'Import Git Repository'"
echo "2. Paste the repository URL (it's in your clipboard)"
echo "3. Click 'Deploy'"
echo ""
echo "🌐 Your site will be available at:"
echo "   https://recontactical.vercel.app"
echo "   or"
echo "   https://recontactical-[unique-id].vercel.app"
echo ""
echo "⏱️  Deployment typically takes 60-90 seconds"
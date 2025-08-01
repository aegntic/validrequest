#!/bin/bash

echo "🚀 Final Vercel Deployment Steps"
echo "================================"

export DISPLAY=:1

# Click on "Import Git Repository" card
echo "1️⃣ Clicking 'Import Git Repository'..."
xdotool mousemove 1056 245 click 1
sleep 3

# Take screenshot
import -window root /tmp/vercel_import_dialog.png
echo "📸 Screenshot: /tmp/vercel_import_dialog.png"

# Enter repository URL
echo "2️⃣ Entering repository URL..."
xdotool type "https://github.com/aegntic/reCONTACTICAL"
sleep 2

# Take screenshot
import -window root /tmp/vercel_repo_typed.png
echo "📸 Screenshot: /tmp/vercel_repo_typed.png"

# Look for Continue/Import button (usually below the input)
echo "3️⃣ Clicking Continue/Import..."
xdotool mousemove 1056 350 click 1
sleep 5

# Take screenshot
import -window root /tmp/vercel_importing.png
echo "📸 Screenshot: /tmp/vercel_importing.png"

echo ""
echo "✅ Import initiated!"
echo ""
echo "4️⃣ Next steps:"
echo "   - Wait for repository to be imported"
echo "   - Review configuration (should auto-detect Next.js)"
echo "   - Click 'Deploy' button"
echo ""
echo "🌐 Your site will be available at:"
echo "   https://recontactical.vercel.app"
echo "   or"
echo "   https://aegntic-recontactical.vercel.app"
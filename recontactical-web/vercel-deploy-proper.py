#!/usr/bin/env python3
"""
Proper Vercel deployment with verification
"""

import subprocess
import time
import os

def run_cmd(cmd):
    """Run command and return output"""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout.strip(), result.returncode

def main():
    os.environ['DISPLAY'] = ':1'
    
    print("🔍 Checking current browser state...")
    
    # Take screenshot
    run_cmd("import -window root /tmp/vercel_check.png")
    
    # Find Chrome window
    window_id, _ = run_cmd("xdotool search --name 'Chrome' | head -1")
    if not window_id:
        print("❌ No Chrome window found")
        return
        
    print(f"✅ Found Chrome window: {window_id}")
    
    # Activate window
    run_cmd(f"xdotool windowactivate {window_id}")
    time.sleep(1)
    
    # Navigate to Vercel
    print("🌐 Navigating to Vercel...")
    
    # Press Ctrl+L to focus address bar
    run_cmd("xdotool key ctrl+l")
    time.sleep(0.5)
    
    # Type Vercel URL
    run_cmd("xdotool type 'https://vercel.com/aegntic'")
    time.sleep(0.5)
    
    # Press Enter
    run_cmd("xdotool key Return")
    time.sleep(5)
    
    # Take screenshot
    run_cmd("import -window root /tmp/vercel_dashboard.png")
    print("📸 Screenshot saved: /tmp/vercel_dashboard.png")
    
    print("\n📝 Next steps:")
    print("1. Check if 'recontactical' project exists")
    print("2. If not, click 'Add New' → 'Project'")
    print("3. Import: https://github.com/aegntic/reCONTACTICAL")
    print("4. Deploy")
    
    # Now let's try to import the project
    print("\n🚀 Attempting to import project...")
    time.sleep(2)
    
    # Look for "Add New" button (usually top right)
    # Click approximate position
    run_cmd("xdotool mousemove 1700 150 click 1")
    time.sleep(2)
    
    # Take screenshot
    run_cmd("import -window root /tmp/vercel_add_new.png")
    
    # Click "Project" option if dropdown appears
    run_cmd("xdotool mousemove 1700 200 click 1")
    time.sleep(3)
    
    # Take screenshot
    run_cmd("import -window root /tmp/vercel_import_page.png")
    print("📸 Import page screenshot: /tmp/vercel_import_page.png")

if __name__ == "__main__":
    main()
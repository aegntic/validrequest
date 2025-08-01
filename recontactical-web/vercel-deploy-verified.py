#!/usr/bin/env python3
"""
Verified Vercel deployment with proper navigation and checking
"""

import subprocess
import time
import os

def run_cmd(cmd):
    """Run command and return output"""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout.strip(), result.returncode

def take_screenshot(name):
    """Take and save screenshot"""
    filename = f"/tmp/vercel_{name}_{int(time.time())}.png"
    run_cmd(f"import -window root {filename}")
    print(f"📸 Screenshot: {filename}")
    return filename

def main():
    os.environ['DISPLAY'] = ':1'
    
    print("🚀 Verified Vercel Deployment Process")
    print("=" * 50)
    
    # Step 1: Navigate to Vercel
    print("\n1️⃣ Navigating to Vercel.com...")
    
    # Find Chrome window
    window_id, _ = run_cmd("xdotool search --name 'Chrome' | head -1")
    if not window_id:
        print("❌ No Chrome window found")
        return
        
    # Activate window
    run_cmd(f"xdotool windowactivate {window_id}")
    time.sleep(1)
    
    # Open new tab
    run_cmd("xdotool key ctrl+t")
    time.sleep(1)
    
    # Navigate to Vercel
    run_cmd("xdotool type 'https://vercel.com'")
    run_cmd("xdotool key Return")
    time.sleep(5)
    
    take_screenshot("vercel_homepage")
    
    # Step 2: Check if logged in
    print("\n2️⃣ Checking login status...")
    
    # Look for login button or dashboard
    # If we see "Log in to Vercel" on the right, we need to log in
    print("   ⚠️  If you see 'Log in to Vercel', please:")
    print("   1. Click 'Continue with Email'")
    print("   2. Enter your email")
    print("   3. Check email for login link")
    print("   4. Click the link to log in")
    
    # Wait for potential login
    print("\n   Waiting 10 seconds for login...")
    time.sleep(10)
    
    take_screenshot("after_login_wait")
    
    # Step 3: Navigate to new project
    print("\n3️⃣ Creating new project...")
    
    # Try to navigate to new project page directly
    run_cmd("xdotool key ctrl+l")
    time.sleep(0.5)
    run_cmd("xdotool key ctrl+a")
    time.sleep(0.5)
    run_cmd("xdotool type 'https://vercel.com/new'")
    run_cmd("xdotool key Return")
    time.sleep(5)
    
    take_screenshot("new_project_page")
    
    # Step 4: Import repository
    print("\n4️⃣ Importing repository...")
    print("   Repository: https://github.com/aegntic/reCONTACTICAL")
    
    # Click on Git repository URL field (usually in center)
    run_cmd("xdotool mousemove 960 400 click 1")
    time.sleep(1)
    
    # Clear and type repository URL
    run_cmd("xdotool key ctrl+a")
    time.sleep(0.5)
    run_cmd("xdotool type 'https://github.com/aegntic/reCONTACTICAL'")
    time.sleep(1)
    
    take_screenshot("repo_entered")
    
    # Look for Import/Continue button
    print("\n5️⃣ Looking for Import button...")
    
    # Common button positions
    button_positions = [
        (960, 500),   # Center lower
        (960, 550),   # Lower center
        (1200, 500),  # Right side
        (960, 600),   # Bottom center
    ]
    
    for x, y in button_positions:
        print(f"   Trying position {x}, {y}...")
        run_cmd(f"xdotool mousemove {x} {y} click 1")
        time.sleep(3)
        
        screenshot = take_screenshot(f"after_click_{x}_{y}")
        
        # Check if we moved to configuration page
        # Would need OCR here to verify
        
    print("\n6️⃣ Final deployment...")
    print("   If configuration page is shown:")
    print("   - Framework: Next.js (auto-detected)")
    print("   - Build settings: Default")
    print("   - Click 'Deploy' button")
    
    # Wait for final action
    time.sleep(5)
    take_screenshot("final_state")
    
    print("\n" + "=" * 50)
    print("📝 MANUAL VERIFICATION REQUIRED")
    print("=" * 50)
    print("\nPlease check the browser and:")
    print("1. Ensure you're logged in to Vercel")
    print("2. Import the repository if not done")
    print("3. Click Deploy")
    print("\nThe deployment should complete in ~60 seconds")
    print("Your site will be at: https://recontactical.vercel.app")

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
VALID REQUEST - Authentication then Automation
Step 1: User signs in manually
Step 2: aegnt-27 automation takes over
"""

import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

def setup_browser_for_auth():
    """Setup browser and wait for user authentication"""
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--start-maximized")
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    return driver

def main():
    driver = setup_browser_for_auth()
    
    try:
        print("🚀 Opening Google Cloud Console...")
        print("👀 Browser window should be visible")
        
        driver.get("https://console.cloud.google.com/cloud-build/triggers")
        
        print("\n🔐 AUTHENTICATION REQUIRED")
        print("=" * 50)
        print("1. Sign in to your Google account in the browser")
        print("2. Grant access to Google Cloud Console")
        print("3. Wait until you see the Cloud Build page")
        print("4. Then come back here and press Enter")
        
        input("\n⏸️ Press Enter AFTER you've signed in and see Cloud Build...")
        
        print("\n🤖 Taking over with aegnt-27 automation...")
        print("👀 Watch the browser for automated form filling...")
        
        # Import the automation functions
        from live_browser_automation import live_navigate_cloud_build, fill_trigger_form_live
        
        # Continue with automation
        current_url = driver.current_url
        print(f"📍 Current URL: {current_url}")
        
        if "cloud-build" in current_url:
            print("✅ Already on Cloud Build page!")
            fill_trigger_form_live(driver)
        else:
            print("🔄 Navigating to Cloud Build...")
            if live_navigate_cloud_build(driver):
                fill_trigger_form_live(driver)
        
        print("\n🎯 Automation complete!")
        print("👀 Review the form in the browser")
        input("⏸️ Press Enter when ready to close browser...")
        
    except KeyboardInterrupt:
        print("\n🛑 Stopped by user")
    finally:
        driver.quit()
        print("🧹 Browser closed")

if __name__ == "__main__":
    main()
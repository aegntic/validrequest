#!/usr/bin/env python3
"""
VALID REQUEST - Persistent Browser Automation
Keeps browser open and monitors for Cloud Build page
"""

import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

def setup_persistent_browser():
    """Setup browser that stays open"""
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-web-security")
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    return driver

def monitor_and_automate():
    """Monitor for Cloud Build page and start automation"""
    driver = setup_persistent_browser()
    
    try:
        print("🚀 VALID REQUEST - Persistent Browser Automation")
        print("=" * 60)
        print("🌐 Opening Google Cloud Console...")
        
        driver.get("https://console.cloud.google.com/cloud-build/triggers")
        
        print("👀 Browser window is now open and visible")
        print("🔐 Please sign in to your Google account")
        print("⏳ I'll monitor the page and start automation when ready...")
        
        # Monitor for authentication completion
        max_wait = 300  # 5 minutes timeout
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            try:
                current_url = driver.current_url
                page_title = driver.title
                
                print(f"📍 Current URL: {current_url[:80]}...")
                print(f"📄 Page title: {page_title}")
                
                # Check if we're authenticated and on Cloud Build
                if "cloud-build" in current_url and "signin" not in current_url:
                    print("✅ Authentication successful!")
                    print("🎯 Cloud Build page detected!")
                    
                    # Start automation
                    print("🤖 Starting aegnt-27 automation...")
                    return start_cloud_build_automation(driver)
                
                # Check if still on sign-in
                elif "signin" in current_url or "accounts.google.com" in current_url:
                    print("🔐 Still on sign-in page, waiting...")
                
                # Check for other Google Cloud pages
                elif "console.cloud.google.com" in current_url:
                    print("🌐 On Google Cloud Console, navigating to Cloud Build...")
                    driver.get("https://console.cloud.google.com/cloud-build/triggers")
                
                time.sleep(5)  # Check every 5 seconds
                
            except Exception as e:
                print(f"⚠️ Monitoring error: {e}")
                time.sleep(5)
        
        print("⏰ Timeout reached - keeping browser open for manual use")
        return False
        
    except Exception as e:
        print(f"❌ Critical error: {e}")
        return False

def start_cloud_build_automation(driver):
    """Start the Cloud Build form automation"""
    print("🚀 Starting Cloud Build trigger creation...")
    
    try:
        # Look for CREATE TRIGGER button
        time.sleep(3)
        
        create_selectors = [
            "//button[contains(text(), 'CREATE TRIGGER')]",
            "//button[contains(text(), 'Create trigger')]",
            "//button[contains(text(), 'CREATE')]",
            "//a[contains(text(), 'Create trigger')]",
        ]
        
        create_button = None
        for selector in create_selectors:
            try:
                elements = driver.find_elements(By.XPATH, selector)
                if elements:
                    create_button = elements[0]
                    print(f"✅ Found CREATE button: {selector}")
                    break
            except:
                continue
        
        if create_button:
            print("🎯 Clicking CREATE TRIGGER...")
            driver.execute_script("arguments[0].scrollIntoView(true);", create_button)
            time.sleep(1)
            create_button.click()
            
            print("✅ CREATE TRIGGER clicked!")
            print("📝 Form should be loading...")
            
            time.sleep(5)
            
            # Fill the form
            return fill_cloud_build_form(driver)
        else:
            print("❌ CREATE TRIGGER button not found")
            print("📋 Available elements on page:")
            buttons = driver.find_elements(By.TAG_NAME, "button")
            for i, btn in enumerate(buttons[:5]):
                try:
                    text = btn.text.strip()
                    if text:
                        print(f"   Button {i+1}: '{text}'")
                except:
                    pass
            return False
            
    except Exception as e:
        print(f"❌ Automation error: {e}")
        return False

def fill_cloud_build_form(driver):
    """Fill the trigger form with aegnt-27 patterns"""
    print("📝 Filling Cloud Build trigger form...")
    
    try:
        # Form data
        form_data = {
            "name": "validrequest-deploy",
            "description": "Deploy VALID REQUEST OSINT platform to validre.quest",
            "branch": "^main$",
            "config_file": "/cloudbuild.yaml"
        }
        
        # Fill name field
        name_selectors = [
            "//input[@placeholder='Trigger name']",
            "//input[contains(@aria-label, 'name')]",
            "//input[contains(@id, 'name')]"
        ]
        
        for selector in name_selectors:
            try:
                name_field = driver.find_element(By.XPATH, selector)
                name_field.clear()
                name_field.send_keys(form_data["name"])
                print(f"✅ Name filled: {form_data['name']}")
                break
            except:
                continue
        
        # Fill description
        desc_selectors = [
            "//input[@placeholder='Description']",
            "//input[contains(@aria-label, 'description')]"
        ]
        
        for selector in desc_selectors:
            try:
                desc_field = driver.find_element(By.XPATH, selector)
                desc_field.clear()
                desc_field.send_keys(form_data["description"])
                print(f"✅ Description filled: {form_data['description']}")
                break
            except:
                continue
        
        print("🎉 Form filling complete!")
        print("👀 Please review the form in the browser")
        print("🚨 Manual steps still needed:")
        print("   1. Select your GitHub repository")
        print("   2. Verify branch pattern: ^main$")
        print("   3. Set config file: /cloudbuild.yaml")
        print("   4. Click CREATE when ready")
        
        return True
        
    except Exception as e:
        print(f"❌ Form filling error: {e}")
        return False

def main():
    """Main function"""
    try:
        success = monitor_and_automate()
        
        if success:
            print("\n✅ AUTOMATION SUCCESSFUL!")
        else:
            print("\n⚠️ Manual completion required")
        
        print("\n🔄 Browser will stay open for your use")
        print("⏸️ The automation is complete")
        
        # Keep the script running to maintain browser
        while True:
            time.sleep(60)
            
    except KeyboardInterrupt:
        print("\n🛑 Automation stopped")

if __name__ == "__main__":
    main()
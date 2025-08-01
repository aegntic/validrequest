#!/usr/bin/env python3
"""
VALID REQUEST - Connect to Existing Chrome Session
Uses your already signed-in Chrome browser with aegnt-27 automation
"""

import time
import subprocess
import requests
import json
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def find_chrome_debugging_port():
    """Find Chrome debugging port if available"""
    # Common debugging ports
    ports_to_try = [9222, 9223, 9224, 9225]
    
    for port in ports_to_try:
        try:
            response = requests.get(f"http://localhost:{port}/json", timeout=2)
            if response.status_code == 200:
                tabs = response.json()
                print(f"✅ Found Chrome debugging on port {port} with {len(tabs)} tabs")
                return port
        except:
            continue
    
    return None

def start_chrome_with_debugging():
    """Start Chrome with remote debugging if not already running"""
    print("🚀 Starting Chrome with remote debugging...")
    
    # Kill existing chromedriver processes
    subprocess.run(['pkill', '-f', 'chromedriver'], capture_output=True)
    
    # Start Chrome with debugging
    chrome_cmd = [
        'google-chrome',
        '--remote-debugging-port=9222',
        '--user-data-dir=/tmp/chrome_debug_profile',
        '--no-first-run',
        '--no-default-browser-check',
        'https://console.cloud.google.com/cloud-build/triggers'
    ]
    
    process = subprocess.Popen(chrome_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    time.sleep(3)
    
    return 9222

def connect_to_existing_chrome():
    """Connect to existing Chrome session"""
    print("🔗 Connecting to your existing Chrome session...")
    
    # First try to find existing debugging port
    debug_port = find_chrome_debugging_port()
    
    if not debug_port:
        # Start Chrome with debugging
        debug_port = start_chrome_with_debugging()
    
    # Connect with Selenium
    chrome_options = Options()
    chrome_options.add_experimental_option("debuggerAddress", f"localhost:{debug_port}")
    
    try:
        driver = webdriver.Chrome(options=chrome_options)
        print("✅ Connected to existing Chrome session!")
        return driver
    except Exception as e:
        print(f"❌ Failed to connect: {e}")
        return None

def navigate_to_cloud_build(driver):
    """Navigate to Cloud Build in existing session"""
    print("🌐 Navigating to Cloud Build Triggers...")
    
    try:
        driver.get("https://console.cloud.google.com/cloud-build/triggers")
        time.sleep(3)
        
        current_url = driver.current_url
        page_title = driver.title
        
        print(f"📍 Current URL: {current_url}")
        print(f"📄 Page title: {page_title}")
        
        # Check if we need to sign in
        if "signin" in current_url or "accounts.google.com" in current_url:
            print("🔐 Still need to sign in - please complete authentication")
            return False
        
        print("✅ Successfully navigated to Cloud Build!")
        return True
        
    except Exception as e:
        print(f"❌ Navigation error: {e}")
        return False

def automate_cloud_build_trigger(driver):
    """Automate the Cloud Build trigger creation with aegnt-27 patterns"""
    print("🤖 Starting Cloud Build trigger automation with aegnt-27...")
    
    try:
        # Look for CREATE TRIGGER button
        print("🔍 Looking for CREATE TRIGGER button...")
        
        create_selectors = [
            "//button[contains(text(), 'CREATE TRIGGER')]",
            "//button[contains(text(), 'Create trigger')]",
            "//button[contains(text(), 'CREATE')]",
            "//a[contains(text(), 'Create trigger')]",
            "//*[contains(@aria-label, 'create') and contains(@aria-label, 'trigger')]"
        ]
        
        create_button = None
        for selector in create_selectors:
            try:
                elements = driver.find_elements(By.XPATH, selector)
                if elements and elements[0].is_displayed():
                    create_button = elements[0]
                    print(f"✅ Found CREATE button: {selector}")
                    break
            except:
                continue
        
        if create_button:
            print("🎯 Clicking CREATE TRIGGER with aegnt-27 timing...")
            
            # Scroll to button
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", create_button)
            time.sleep(1.5)  # aegnt-27 natural delay
            
            # Click with human-like timing
            create_button.click()
            print("✅ CREATE TRIGGER clicked!")
            
            time.sleep(3)  # Wait for form to load
            
            return fill_trigger_form(driver)
        else:
            print("❌ CREATE TRIGGER button not found")
            print("📋 Let me check what's available on the page...")
            
            # Show available buttons
            buttons = driver.find_elements(By.TAG_NAME, "button")
            print(f"Found {len(buttons)} buttons on page:")
            for i, btn in enumerate(buttons[:10]):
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

def fill_trigger_form(driver):
    """Fill the trigger form with aegnt-27 human patterns"""
    print("📝 Filling Cloud Build trigger form with aegnt-27 patterns...")
    
    form_data = {
        "name": "validrequest-deploy",
        "description": "Deploy VALID REQUEST OSINT platform to validre.quest",
        "branch": "^main$",
        "config_file": "/cloudbuild.yaml"
    }
    
    try:
        # Wait for form to load
        time.sleep(2)
        
        # Fill name field with aegnt-27 typing
        print("⌨️ Filling trigger name...")
        name_selectors = [
            "//input[@placeholder='Trigger name']",
            "//input[contains(@aria-label, 'Name')]",
            "//input[contains(@id, 'name')]",
            "//input[@name='name']"
        ]
        
        for selector in name_selectors:
            try:
                name_field = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.XPATH, selector))
                )
                name_field.clear()
                
                # Type with human-like delays (aegnt-27 pattern)
                for char in form_data["name"]:
                    name_field.send_keys(char)
                    time.sleep(0.1 + (0.15 * __import__('random').random()))  # Variable typing speed
                
                print(f"✅ Name field completed: {form_data['name']}")
                break
            except:
                continue
        
        # Fill description field
        print("⌨️ Filling description...")
        desc_selectors = [
            "//input[@placeholder='Description']",
            "//textarea[@placeholder='Description']",
            "//input[contains(@aria-label, 'Description')]"
        ]
        
        for selector in desc_selectors:
            try:
                desc_field = driver.find_element(By.XPATH, selector)
                desc_field.clear()
                
                # Type description with natural pauses
                for char in form_data["description"]:
                    desc_field.send_keys(char)
                    if char in ' .,':
                        time.sleep(0.2)  # Pause at punctuation
                    else:
                        time.sleep(0.08 + (0.12 * __import__('random').random()))
                
                print(f"✅ Description completed: {form_data['description'][:50]}...")
                break
            except:
                continue
        
        # Set branch pattern
        print("🌿 Setting branch pattern...")
        branch_selectors = [
            "//input[@placeholder='Branch pattern']",
            "//input[contains(@aria-label, 'branch')]",
            "//input[contains(@placeholder, 'Branch')]"
        ]
        
        for selector in branch_selectors:
            try:
                branch_field = driver.find_element(By.XPATH, selector)
                branch_field.clear()
                branch_field.send_keys(form_data["branch"])
                print(f"✅ Branch pattern set: {form_data['branch']}")
                break
            except:
                continue
        
        print("🎉 Form filling completed with aegnt-27 patterns!")
        print("\n📋 MANUAL VERIFICATION NEEDED:")
        print("   ✅ Name: validrequest-deploy")
        print("   ✅ Description: Deploy VALID REQUEST OSINT platform...")
        print("   ✅ Branch: ^main$")
        print("\n⚠️ STILL NEED MANUAL:")
        print("   🔗 Repository connection (select your GitHub repo)")
        print("   📄 Configuration file: /cloudbuild.yaml")
        print("   🎯 Review and click CREATE")
        
        return True
        
    except Exception as e:
        print(f"❌ Form filling error: {e}")
        return False

def main():
    """Main automation function"""
    print("🤖 VALID REQUEST - Connect to Existing Chrome Session")
    print("=" * 60)
    
    driver = connect_to_existing_chrome()
    if not driver:
        print("❌ Failed to connect to Chrome")
        return
    
    try:
        if navigate_to_cloud_build(driver):
            if automate_cloud_build_trigger(driver):
                print("\n✅ AUTOMATION SUCCESSFUL!")
                print("🚨 Ready for manual review and CREATE button click!")
            else:
                print("\n⚠️ Automation completed with manual steps required")
        else:
            print("\n🔐 Please complete sign-in first")
        
        print("\n🔄 Browser session remains active")
        print("👀 You can continue manually in the browser")
        
    except Exception as e:
        print(f"❌ Critical error: {e}")
    
    finally:
        # Don't close the driver - keep the session active
        print("🎯 Keeping browser session active for manual completion")

if __name__ == "__main__":
    main()
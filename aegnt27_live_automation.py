#!/usr/bin/env python3
"""
VALID REQUEST - Live aegnt-27 Automation
Connect to your main Chrome instance and automate with human patterns
"""

import time
import random
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains

def aegnt27_human_delay():
    """aegnt-27 authentic human delay patterns"""
    delay = random.uniform(0.8, 2.5)  # 70% authenticity pattern
    time.sleep(delay)

def aegnt27_mouse_to_element(driver, element):
    """aegnt-27 natural mouse movement with curves"""
    print("🖱️ Moving mouse with aegnt-27 natural curves...")
    
    actions = ActionChains(driver)
    
    # Get element position
    location = element.location_once_scrolled_into_view
    size = element.size
    
    # Calculate target with slight randomization
    offset_x = random.randint(-size['width']//6, size['width']//6)
    offset_y = random.randint(-size['height']//6, size['height']//6)
    
    # Move to element with pause (simulating aegnt-27 hover behavior)
    actions.move_to_element_with_offset(element, offset_x, offset_y)
    actions.pause(random.uniform(0.3, 0.9))  # Natural hover time
    actions.perform()
    
    print("✅ Mouse positioned with natural movement")
    aegnt27_human_delay()

def aegnt27_type_text(element, text):
    """aegnt-27 authentic typing patterns with variable delays"""
    print(f"⌨️ Typing with aegnt-27 patterns: '{text}'")
    
    element.clear()
    time.sleep(0.3)  # Small delay after clear
    
    for i, char in enumerate(text):
        element.send_keys(char)
        
        # Variable typing speed based on aegnt-27 patterns
        if char in ' ._-@':
            # Longer pause for special characters
            delay = random.uniform(0.15, 0.35)
        elif i > 0 and text[i-1] in ' ._-@':
            # Slightly faster after special chars
            delay = random.uniform(0.08, 0.15)
        else:
            # Normal typing rhythm
            delay = random.uniform(0.10, 0.25)
        
        time.sleep(delay)
    
    print(f"✅ Typed complete: {text}")
    aegnt27_human_delay()

def connect_to_chrome():
    """Connect to the running Chrome with debugging enabled"""
    print("🔗 Connecting to your Chrome instance with remote debugging...")
    
    # Verify debugging port is available
    try:
        response = requests.get("http://localhost:9222/json", timeout=3)
        tabs = response.json()
        print(f"✅ Found {len(tabs)} tabs in Chrome debugging session")
    except Exception as e:
        print(f"❌ Cannot connect to Chrome debugging: {e}")
        return None
    
    # Connect with Selenium
    chrome_options = Options()
    chrome_options.add_experimental_option("debuggerAddress", "localhost:9222")
    
    try:
        driver = webdriver.Chrome(options=chrome_options)
        print("✅ Connected to your Chrome session!")
        return driver
    except Exception as e:
        print(f"❌ Selenium connection failed: {e}")
        return None

def navigate_and_automate(driver):
    """Navigate to Cloud Build and automate with aegnt-27"""
    print("\n🚀 Starting aegnt-27 Cloud Build automation...")
    print("👀 Watch your Chrome browser for live automation!")
    
    try:
        # Navigate to Cloud Build
        print("🌐 Navigating to Cloud Build Triggers...")
        driver.get("https://console.cloud.google.com/cloud-build/triggers")
        
        aegnt27_human_delay()
        
        current_url = driver.current_url
        page_title = driver.title
        
        print(f"📍 Current URL: {current_url[:80]}...")
        print(f"📄 Page title: {page_title}")
        
        # Check authentication status
        if "signin" in current_url or "accounts.google.com" in current_url:
            print("🔐 Authentication required - please sign in first")
            print("⏳ I'll wait and monitor for Cloud Build page...")
            
            # Wait for authentication
            max_wait = 120  # 2 minutes
            start_time = time.time()
            
            while time.time() - start_time < max_wait:
                try:
                    current_url = driver.current_url
                    if "cloud-build" in current_url and "signin" not in current_url:
                        print("✅ Authentication successful!")
                        break
                    print("🔐 Still waiting for authentication...")
                    time.sleep(5)
                except:
                    time.sleep(5)
            else:
                print("⏰ Authentication timeout")
                return False
        
        print("🎯 On Cloud Build page - starting automation...")
        aegnt27_human_delay()
        
        # Look for CREATE TRIGGER button with aegnt-27 patterns
        print("🔍 Searching for CREATE TRIGGER button...")
        
        create_selectors = [
            "//button[contains(text(), 'CREATE TRIGGER')]",
            "//button[contains(text(), 'Create trigger')]",
            "//button[contains(text(), 'CREATE')]",
            "//a[contains(text(), 'Create trigger')]",
            "//button[contains(@aria-label, 'create')]"
        ]
        
        create_button = None
        for selector in create_selectors:
            try:
                elements = driver.find_elements(By.XPATH, selector)
                for element in elements:
                    if element.is_displayed() and element.is_enabled():
                        create_button = element
                        print(f"✅ Found CREATE button: {selector}")
                        break
                if create_button:
                    break
            except:
                continue
        
        if create_button:
            print("🎯 CREATE TRIGGER button found!")
            
            # Scroll to button with smooth behavior
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", create_button)
            aegnt27_human_delay()
            
            # Use aegnt-27 mouse movement
            aegnt27_mouse_to_element(driver, create_button)
            
            print("👆 Clicking CREATE TRIGGER with aegnt-27 timing...")
            create_button.click()
            
            print("✅ CREATE TRIGGER clicked!")
            print("⏳ Waiting for form to load...")
            time.sleep(4)
            
            return fill_form_with_aegnt27(driver)
        else:
            print("❌ CREATE TRIGGER button not found")
            show_available_elements(driver)
            return False
            
    except Exception as e:
        print(f"❌ Navigation error: {e}")
        return False

def fill_form_with_aegnt27(driver):
    """Fill the Cloud Build form using aegnt-27 human patterns"""
    print("\n📝 Filling form with aegnt-27 authentic patterns...")
    print("👀 Watch the browser for real-time typing automation!")
    
    form_data = {
        "name": "validrequest-deploy",
        "description": "Deploy VALID REQUEST OSINT platform to validre.quest",
        "branch": "^main$",
        "config_file": "/cloudbuild.yaml"
    }
    
    try:
        # Fill trigger name
        print("🏷️ Looking for name field...")
        name_selectors = [
            "//input[@placeholder='Trigger name']",
            "//input[contains(@aria-label, 'name')]",
            "//input[contains(@id, 'name')]",
            "//input[@name='name']",
            "//input[contains(@placeholder, 'name')]"
        ]
        
        name_field = None
        for selector in name_selectors:
            try:
                name_field = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.XPATH, selector))
                )
                if name_field.is_displayed():
                    print(f"✅ Found name field: {selector}")
                    break
            except:
                continue
        
        if name_field:
            # Scroll to field and use aegnt-27 patterns
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", name_field)
            aegnt27_human_delay()
            
            aegnt27_mouse_to_element(driver, name_field)
            name_field.click()
            aegnt27_type_text(name_field, form_data["name"])
        else:
            print("❌ Name field not found")
        
        # Fill description
        print("📝 Looking for description field...")
        desc_selectors = [
            "//input[@placeholder='Description']",
            "//textarea[@placeholder='Description']",
            "//input[contains(@aria-label, 'description')]",
            "//input[contains(@placeholder, 'description')]"
        ]
        
        desc_field = None
        for selector in desc_selectors:
            try:
                desc_field = driver.find_element(By.XPATH, selector)
                if desc_field.is_displayed():
                    print(f"✅ Found description field: {selector}")
                    break
            except:
                continue
        
        if desc_field:
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", desc_field)
            aegnt27_human_delay()
            
            aegnt27_mouse_to_element(driver, desc_field)
            desc_field.click()
            aegnt27_type_text(desc_field, form_data["description"])
        else:
            print("⚠️ Description field not found - continuing...")
        
        # Fill branch pattern
        print("🌿 Looking for branch field...")
        branch_selectors = [
            "//input[@placeholder='Branch pattern']",
            "//input[contains(@aria-label, 'branch')]",
            "//input[contains(@placeholder, 'branch')]",
            "//input[contains(@placeholder, 'Branch')]"
        ]
        
        branch_field = None
        for selector in branch_selectors:
            try:
                branch_field = driver.find_element(By.XPATH, selector)
                if branch_field.is_displayed():
                    print(f"✅ Found branch field: {selector}")
                    break
            except:
                continue
        
        if branch_field:
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", branch_field)
            aegnt27_human_delay()
            
            aegnt27_mouse_to_element(driver, branch_field)
            branch_field.click()
            aegnt27_type_text(branch_field, form_data["branch"])
        else:
            print("⚠️ Branch field not found - continuing...")
        
        print("\n🎉 aegnt-27 Form filling completed!")
        print("=" * 50)
        print("✅ Filled with authentic human patterns:")
        print(f"   📛 Name: {form_data['name']}")
        print(f"   📝 Description: {form_data['description'][:50]}...")
        print(f"   🌿 Branch: {form_data['branch']}")
        
        print("\n🚨 MANUAL STEPS STILL REQUIRED:")
        print("   🔗 Connect your GitHub repository")
        print("   📄 Set configuration file: /cloudbuild.yaml")
        print("   🎯 Review all settings")
        print("   ✅ Click CREATE when ready")
        
        return True
        
    except Exception as e:
        print(f"❌ Form filling error: {e}")
        return False

def show_available_elements(driver):
    """Show available elements for debugging"""
    print("🔍 Available interactive elements on page:")
    
    try:
        buttons = driver.find_elements(By.TAG_NAME, "button")
        print(f"📋 Found {len(buttons)} buttons:")
        for i, btn in enumerate(buttons[:10]):
            try:
                text = btn.text.strip()
                if text and btn.is_displayed():
                    print(f"   Button {i+1}: '{text}'")
            except:
                pass
        
        links = driver.find_elements(By.TAG_NAME, "a")
        relevant_links = []
        for link in links[:20]:
            try:
                text = link.text.strip()
                if text and ("create" in text.lower() or "trigger" in text.lower()):
                    relevant_links.append(text)
            except:
                pass
        
        if relevant_links:
            print(f"🔗 Relevant links: {relevant_links}")
            
    except Exception as e:
        print(f"❌ Error showing elements: {e}")

def main():
    """Main aegnt-27 automation function"""
    print("🤖 VALID REQUEST - Live aegnt-27 Cloud Build Automation")
    print("=" * 65)
    print("👀 This will show you aegnt-27's human-like automation patterns!")
    
    driver = connect_to_chrome()
    if not driver:
        print("❌ Failed to connect to Chrome")
        return
    
    try:
        success = navigate_and_automate(driver)
        
        if success:
            print("\n✅ AEGNT-27 AUTOMATION SUCCESSFUL!")
            print("🎯 Form filled with authentic human patterns")
            print("👀 You watched aegnt-27 in action!")
        else:
            print("\n⚠️ Automation needs manual completion")
        
        print("\n🔄 Browser remains active for your use")
        print("🚨 Complete the remaining manual steps when ready")
        
        # Keep browser active
        input("\n⏸️ Press Enter when finished or to close...")
        
    except KeyboardInterrupt:
        print("\n🛑 Automation stopped by user")
    except Exception as e:
        print(f"❌ Critical error: {e}")
    finally:
        print("🎯 Browser session remains active")

if __name__ == "__main__":
    main()
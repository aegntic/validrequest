#!/usr/bin/env python3
"""
Enhanced aegnt-27 automation that looks for links and buttons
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
    delay = random.uniform(0.8, 2.5)
    print(f"⏱️ aegnt-27 delay: {delay:.2f}s")
    time.sleep(delay)

def aegnt27_mouse_to_element(driver, element):
    """aegnt-27 natural mouse movement"""
    print("🖱️ Moving with aegnt-27 natural curves...")
    
    actions = ActionChains(driver)
    location = element.location_once_scrolled_into_view
    size = element.size
    
    offset_x = random.randint(-size['width']//6, size['width']//6)
    offset_y = random.randint(-size['height']//6, size['height']//6)
    
    actions.move_to_element_with_offset(element, offset_x, offset_y)
    actions.pause(random.uniform(0.3, 0.9))
    actions.perform()
    
    print("✅ Mouse positioned")
    aegnt27_human_delay()

def aegnt27_type_text(element, text):
    """aegnt-27 authentic typing"""
    print(f"⌨️ Typing with aegnt-27: '{text}'")
    
    element.clear()
    time.sleep(0.3)
    
    for i, char in enumerate(text):
        element.send_keys(char)
        
        if char in ' ._-@':
            delay = random.uniform(0.15, 0.35)
        elif i > 0 and text[i-1] in ' ._-@':
            delay = random.uniform(0.08, 0.15)
        else:
            delay = random.uniform(0.10, 0.25)
        
        time.sleep(delay)
    
    print(f"✅ Completed: {text}")
    aegnt27_human_delay()

def connect_to_chrome():
    """Connect to debugging Chrome"""
    print("🔗 Connecting to Chrome debugging session...")
    
    try:
        response = requests.get("http://localhost:9222/json", timeout=3)
        tabs = response.json()
        print(f"✅ Found {len(tabs)} tabs")
    except Exception as e:
        print(f"❌ Cannot connect: {e}")
        return None
    
    chrome_options = Options()
    chrome_options.add_experimental_option("debuggerAddress", "localhost:9222")
    
    try:
        driver = webdriver.Chrome(options=chrome_options)
        print("✅ Connected to Chrome!")
        return driver
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return None

def find_create_trigger_element(driver):
    """Enhanced search for CREATE TRIGGER button or link"""
    print("🔍 Enhanced search for CREATE TRIGGER element...")
    
    # More comprehensive selectors
    selectors = [
        # Button selectors
        "//button[contains(text(), 'CREATE TRIGGER')]",
        "//button[contains(text(), 'Create trigger')]",
        "//button[contains(text(), 'CREATE')]",
        "//button[contains(@aria-label, 'create') and contains(@aria-label, 'trigger')]",
        
        # Link selectors  
        "//a[contains(text(), 'Create trigger')]",
        "//a[contains(text(), 'CREATE TRIGGER')]",
        "//a[contains(@aria-label, 'create') and contains(@aria-label, 'trigger')]",
        
        # Div/span that might be clickable
        "//div[contains(text(), 'Create trigger') and contains(@class, 'button')]",
        "//span[contains(text(), 'Create trigger')]//parent::*[contains(@role, 'button')]",
        
        # Material Design button patterns
        "//*[contains(@class, 'mdc-button') and contains(text(), 'Create')]",
        "//*[contains(@class, 'mat-button') and contains(text(), 'Create')]"
    ]
    
    for selector in selectors:
        try:
            elements = driver.find_elements(By.XPATH, selector)
            for element in elements:
                if element.is_displayed() and element.is_enabled():
                    print(f"✅ Found CREATE element: {selector}")
                    print(f"   Text: '{element.text}'")
                    print(f"   Tag: {element.tag_name}")
                    return element
        except Exception as e:
            continue
    
    print("❌ CREATE TRIGGER not found with any selector")
    return None

def show_detailed_page_info(driver):
    """Show detailed page information for debugging"""
    print("\n🔍 DETAILED PAGE ANALYSIS:")
    print("=" * 50)
    
    try:
        # Check all clickable elements
        clickable_elements = driver.find_elements(By.XPATH, "//*[@role='button' or @type='button' or self::button or self::a]")
        print(f"📋 Found {len(clickable_elements)} clickable elements:")
        
        create_related = []
        for i, elem in enumerate(clickable_elements[:20]):  # Limit to first 20
            try:
                text = elem.text.strip()
                tag = elem.tag_name
                role = elem.get_attribute('role') or ''
                
                if text and ('create' in text.lower() or 'trigger' in text.lower()):
                    create_related.append({
                        'index': i,
                        'text': text,
                        'tag': tag,
                        'role': role,
                        'displayed': elem.is_displayed(),
                        'enabled': elem.is_enabled()
                    })
            except:
                continue
                    
        if create_related:
            print("\n🎯 CREATE/TRIGGER related elements:")
            for elem in create_related:
                print(f"   [{elem['index']}] {elem['tag'].upper()}: '{elem['text']}' (displayed: {elem['displayed']}, enabled: {elem['enabled']})")
        
        # Check page source for create trigger text
        page_source = driver.page_source.lower()
        if 'create trigger' in page_source:
            print("✅ 'Create trigger' text found in page source")
        else:
            print("❌ 'Create trigger' text NOT found in page source")
            
    except Exception as e:
        print(f"❌ Page analysis error: {e}")

def automate_cloud_build(driver):
    """Enhanced Cloud Build automation"""
    print("\n🤖 Enhanced aegnt-27 Cloud Build Automation")
    print("=" * 50)
    
    try:
        current_url = driver.current_url
        page_title = driver.title
        
        print(f"📍 URL: {current_url[:80]}...")
        print(f"📄 Title: {page_title}")
        
        if "cloud-build" not in current_url:
            print("🌐 Navigating to Cloud Build...")
            driver.get("https://console.cloud.google.com/cloud-build/triggers")
            aegnt27_human_delay()
        
        # Enhanced search for CREATE TRIGGER
        create_element = find_create_trigger_element(driver)
        
        if create_element:
            print("🎯 CREATE TRIGGER found! Starting aegnt-27 automation...")
            
            # Scroll to element
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", create_element)
            aegnt27_human_delay()
            
            # aegnt-27 mouse movement
            aegnt27_mouse_to_element(driver, create_element)
            
            print("👆 Clicking with aegnt-27 timing...")
            create_element.click()
            
            print("✅ CREATE TRIGGER clicked!")
            print("⏳ Waiting for form...")
            time.sleep(4)
            
            return fill_form_with_aegnt27(driver)
        else:
            print("❌ CREATE TRIGGER not found")
            show_detailed_page_info(driver)
            return False
            
    except Exception as e:
        print(f"❌ Automation error: {e}")
        return False

def fill_form_with_aegnt27(driver):
    """Fill trigger form with aegnt-27 patterns"""
    print("\n📝 Filling form with aegnt-27 authenticity...")
    
    form_data = {
        "name": "validrequest-deploy",
        "description": "Deploy VALID REQUEST OSINT platform to validre.quest",
        "branch": "^main$"
    }
    
    try:
        # Wait for form to load
        time.sleep(2)
        
        # Fill name field
        print("🏷️ Looking for name field...")
        name_selectors = [
            "//input[@placeholder='Trigger name']",
            "//input[contains(@aria-label, 'name')]",
            "//input[contains(@id, 'name')]",
            "//input[@name='name']"
        ]
        
        name_field = None
        for selector in name_selectors:
            try:
                name_field = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.XPATH, selector))
                )
                if name_field.is_displayed():
                    print(f"✅ Found name field")
                    break
            except:
                continue
        
        if name_field:
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth'});", name_field)
            aegnt27_human_delay()
            aegnt27_mouse_to_element(driver, name_field)
            name_field.click()
            aegnt27_type_text(name_field, form_data["name"])
        
        # Fill description
        print("📝 Looking for description field...")
        desc_selectors = [
            "//input[@placeholder='Description']",
            "//textarea[@placeholder='Description']",
            "//input[contains(@aria-label, 'description')]"
        ]
        
        for selector in desc_selectors:
            try:
                desc_field = driver.find_element(By.XPATH, selector)
                if desc_field.is_displayed():
                    print("✅ Found description field")
                    driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth'});", desc_field)
                    aegnt27_human_delay()
                    aegnt27_mouse_to_element(driver, desc_field)
                    desc_field.click()
                    aegnt27_type_text(desc_field, form_data["description"])
                    break
            except:
                continue
        
        print("\n🎉 aegnt-27 form automation completed!")
        print("✅ Filled with authentic human patterns")
        print("\n🚨 MANUAL STEPS REQUIRED:")
        print("   🔗 Connect GitHub repository")
        print("   🌿 Set branch: ^main$")
        print("   📄 Config file: /cloudbuild.yaml")
        print("   ✅ Click CREATE")
        
        return True
        
    except Exception as e:
        print(f"❌ Form error: {e}")
        return False

def main():
    """Main enhanced automation"""
    print("🤖 ENHANCED AEGNT-27 CLOUD BUILD AUTOMATION")
    print("=" * 60)
    
    driver = connect_to_chrome()
    if not driver:
        return
    
    try:
        success = automate_cloud_build(driver)
        
        if success:
            print("\n✅ AEGNT-27 AUTOMATION SUCCESSFUL!")
        else:
            print("\n⚠️ Manual completion needed")
        
        print("🔄 Browser remains active")
        input("⏸️ Press Enter when finished...")
        
    except KeyboardInterrupt:
        print("\n🛑 Stopped")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        print("🎯 Browser session active")

if __name__ == "__main__":
    main()
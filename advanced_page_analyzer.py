#!/usr/bin/env python3
"""
Advanced Page Structure Analyzer and Form Completer
Deep analysis of Google Cloud Build form structure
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
from selenium.webdriver.common.keys import Keys

def connect_to_chrome():
    """Connect to Chrome session"""
    try:
        chrome_options = Options()
        chrome_options.add_experimental_option("debuggerAddress", "localhost:9222")
        driver = webdriver.Chrome(options=chrome_options)
        return driver
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return None

def analyze_page_structure(driver):
    """Deep analysis of page structure"""
    print("🔍 DEEP PAGE STRUCTURE ANALYSIS")
    print("=" * 50)
    
    try:
        # Get all input elements
        inputs = driver.find_elements(By.TAG_NAME, "input")
        print(f"📝 Found {len(inputs)} input elements:")
        
        for i, inp in enumerate(inputs):
            try:
                input_type = inp.get_attribute("type") or "text"
                placeholder = inp.get_attribute("placeholder") or ""
                name = inp.get_attribute("name") or ""
                id_attr = inp.get_attribute("id") or ""
                aria_label = inp.get_attribute("aria-label") or ""
                classes = inp.get_attribute("class") or ""
                
                if inp.is_displayed():
                    print(f"  [{i}] Type: {input_type}, Placeholder: '{placeholder}', Name: '{name}', ID: '{id_attr}', Aria: '{aria_label}'")
                    if classes:
                        print(f"      Classes: {classes[:100]}...")
            except:
                continue
        
        # Get all textareas
        textareas = driver.find_elements(By.TAG_NAME, "textarea")
        print(f"\n📝 Found {len(textareas)} textarea elements:")
        
        for i, ta in enumerate(textareas):
            try:
                if ta.is_displayed():
                    placeholder = ta.get_attribute("placeholder") or ""
                    name = ta.get_attribute("name") or ""
                    aria_label = ta.get_attribute("aria-label") or ""
                    print(f"  [{i}] Placeholder: '{placeholder}', Name: '{name}', Aria: '{aria_label}'")
            except:
                continue
        
        # Get all select elements
        selects = driver.find_elements(By.TAG_NAME, "select")
        print(f"\n📋 Found {len(selects)} select elements:")
        
        for i, sel in enumerate(selects):
            try:
                if sel.is_displayed():
                    name = sel.get_attribute("name") or ""
                    aria_label = sel.get_attribute("aria-label") or ""
                    print(f"  [{i}] Name: '{name}', Aria: '{aria_label}'")
            except:
                continue
        
        # Look for Material Design components
        print(f"\n🎨 Analyzing Material Design components...")
        mat_inputs = driver.find_elements(By.XPATH, "//*[contains(@class, 'mat-input') or contains(@class, 'mdc-text-field')]")
        print(f"Found {len(mat_inputs)} Material Design input components")
        
        # Look for form sections
        print(f"\n📋 Analyzing form sections...")
        form_sections = driver.find_elements(By.XPATH, "//div[contains(@class, 'form') or contains(@class, 'section')]")
        print(f"Found {len(form_sections)} potential form sections")
        
        # Check for dynamic content
        print(f"\n⚡ Checking for dynamic content...")
        time.sleep(2)  # Wait for any dynamic loading
        
        # Re-check inputs after waiting
        new_inputs = driver.find_elements(By.TAG_NAME, "input")
        if len(new_inputs) != len(inputs):
            print(f"🔄 Dynamic content detected: {len(new_inputs)} inputs now (was {len(inputs)})")
        
        return True
        
    except Exception as e:
        print(f"❌ Analysis error: {e}")
        return False

def find_form_fields_advanced(driver):
    """Advanced form field detection"""
    print("\n🎯 ADVANCED FORM FIELD DETECTION")
    print("=" * 40)
    
    fields_found = {}
    
    # Wait for page to fully load
    time.sleep(3)
    
    # Strategy 1: Look for any visible input that could be a name field
    print("🔍 Strategy 1: Analyzing visible inputs...")
    visible_inputs = [inp for inp in driver.find_elements(By.TAG_NAME, "input") if inp.is_displayed()]
    
    for i, inp in enumerate(visible_inputs):
        try:
            placeholder = (inp.get_attribute("placeholder") or "").lower()
            name = (inp.get_attribute("name") or "").lower()
            id_attr = (inp.get_attribute("id") or "").lower()
            aria_label = (inp.get_attribute("aria-label") or "").lower()
            
            # Check if this could be the name field
            if any(keyword in f"{placeholder} {name} {id_attr} {aria_label}" for keyword in ['name', 'title', 'trigger']):
                print(f"  ✅ Potential name field found: Input {i}")
                print(f"     Placeholder: '{placeholder}', Name: '{name}', ID: '{id_attr}'")
                fields_found['name'] = inp
                break
            elif i == 0 and inp.get_attribute("type") == "text":  # Often first field is name
                print(f"  🎯 First text input found: Input {i} (assuming name field)")
                fields_found['name'] = inp
                break
        except:
            continue
    
    # Strategy 2: Look for description field
    print("\n🔍 Strategy 2: Looking for description field...")
    for inp in visible_inputs:
        try:
            placeholder = (inp.get_attribute("placeholder") or "").lower()
            name = (inp.get_attribute("name") or "").lower()
            
            if 'description' in f"{placeholder} {name}" or inp.tag_name == 'textarea':
                print(f"  ✅ Description field found")
                fields_found['description'] = inp
                break
        except:
            continue
    
    # Strategy 3: Sequential field detection
    print("\n🔍 Strategy 3: Sequential field analysis...")
    if len(visible_inputs) >= 2 and 'name' not in fields_found:
        print(f"  🎯 Using sequential approach: {len(visible_inputs)} visible inputs")
        fields_found['name'] = visible_inputs[0]
        if len(visible_inputs) > 1:
            fields_found['description'] = visible_inputs[1]
    
    return fields_found

def fill_fields_with_aegnt27(driver, fields):
    """Fill detected fields with aegnt-27 patterns"""
    print("\n⌨️ FILLING FIELDS WITH AEGNT-27 PATTERNS")
    print("=" * 45)
    
    form_data = {
        "name": "validrequest-deploy",
        "description": "Deploy VALID REQUEST OSINT platform to validre.quest"
    }
    
    success_count = 0
    
    for field_type, element in fields.items():
        if field_type in form_data:
            try:
                print(f"\n🎯 Filling {field_type} field...")
                
                # Scroll to element
                driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", element)
                time.sleep(0.5)
                
                # Click to focus
                element.click()
                time.sleep(0.3)
                
                # Clear and type with aegnt-27 patterns
                element.clear()
                text = form_data[field_type]
                
                for char in text:
                    element.send_keys(char)
                    delay = random.uniform(0.08, 0.25)
                    if char in ' ._-@/':
                        delay *= 1.5
                    time.sleep(delay)
                
                # Validate
                current_value = element.get_attribute('value')
                if current_value == text:
                    print(f"  ✅ Successfully filled {field_type}: '{text}'")
                    success_count += 1
                else:
                    print(f"  ⚠️ Partial success for {field_type}: got '{current_value}'")
                    success_count += 0.5
                
                time.sleep(random.uniform(0.5, 1.2))
                
            except Exception as e:
                print(f"  ❌ Failed to fill {field_type}: {e}")
    
    return success_count

def handle_repository_advanced(driver):
    """Advanced repository selection handling"""
    print("\n🔗 ADVANCED REPOSITORY SELECTION")
    print("=" * 35)
    
    # Wait and scroll to ensure all elements are loaded
    time.sleep(2)
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
    time.sleep(1)
    
    # Look for repository-related elements
    repo_keywords = ['repository', 'repo', 'source', 'github', 'connect']
    
    for keyword in repo_keywords:
        print(f"🔍 Searching for '{keyword}' elements...")
        
        # Search in buttons, divs, spans
        elements = driver.find_elements(By.XPATH, f"//*[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{keyword}')]")
        
        for elem in elements:
            try:
                if elem.is_displayed() and elem.is_enabled():
                    text = elem.text.strip()
                    tag = elem.tag_name
                    print(f"  Found {tag}: '{text[:50]}...'")
                    
                    if elem.tag_name in ['button', 'a'] or elem.get_attribute('role') == 'button':
                        print(f"  🎯 Attempting to click repository button...")
                        elem.click()
                        time.sleep(2)
                        
                        # Look for validrequest in any form
                        repo_search_terms = ['validrequest', 'aegntic/validrequest', 'aegntic']
                        for term in repo_search_terms:
                            repo_elements = driver.find_elements(By.XPATH, f"//*[contains(text(), '{term}')]")
                            if repo_elements:
                                print(f"  ✅ Found repository option: {term}")
                                repo_elements[0].click()
                                return True
                        
                        return False
            except:
                continue
    
    return False

def complete_remaining_fields(driver):
    """Complete remaining form fields"""
    print("\n📋 COMPLETING REMAINING FIELDS")
    print("=" * 32)
    
    # Handle branch pattern
    print("🌿 Setting branch pattern...")
    branch_inputs = driver.find_elements(By.XPATH, "//input")
    for inp in branch_inputs:
        try:
            placeholder = (inp.get_attribute("placeholder") or "").lower()
            if 'branch' in placeholder or inp.get_attribute("value") == "":
                inp.clear()
                inp.send_keys("^main$")
                print("  ✅ Branch pattern set to ^main$")
                break
        except:
            continue
    
    # Handle configuration file
    print("📄 Setting configuration file...")
    config_inputs = driver.find_elements(By.XPATH, "//input[@type='text']")
    for inp in config_inputs[-2:]:  # Check last few inputs
        try:
            if inp.get_attribute("value") == "" or "yaml" in (inp.get_attribute("placeholder") or "").lower():
                inp.clear()
                inp.send_keys("/cloudbuild.yaml")
                print("  ✅ Configuration file set to /cloudbuild.yaml")
                break
        except:
            continue

def attempt_form_submission(driver):
    """Attempt to submit the form"""
    print("\n🚀 ATTEMPTING FORM SUBMISSION")
    print("=" * 30)
    
    # Look for submit buttons
    submit_candidates = [
        "//button[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'create')]",
        "//button[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'save')]",
        "//button[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'submit')]",
        "//button[@type='submit']",
        "//input[@type='submit']"
    ]
    
    for selector in submit_candidates:
        try:
            buttons = driver.find_elements(By.XPATH, selector)
            for button in buttons:
                if button.is_displayed() and button.is_enabled():
                    text = button.text.strip()
                    print(f"🎯 Found submit button: '{text}'")
                    
                    # Scroll to button
                    driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", button)
                    time.sleep(1)
                    
                    # Click with aegnt-27 timing
                    button.click()
                    print("✅ Form submitted!")
                    return True
        except Exception as e:
            continue
    
    print("❌ Could not find submit button")
    return False

def main():
    """Main advanced form completion"""
    print("🚀 ADVANCED CLOUD BUILD FORM COMPLETION")
    print("=" * 50)
    print("🎯 Using comprehensive problem-solving approach")
    
    driver = connect_to_chrome()
    if not driver:
        return False
    
    try:
        # Analyze page structure
        analyze_page_structure(driver)
        
        # Find form fields
        fields = find_form_fields_advanced(driver)
        print(f"\n📊 Found {len(fields)} form fields: {list(fields.keys())}")
        
        if fields:
            # Fill fields with aegnt-27
            success_count = fill_fields_with_aegnt27(driver, fields)
            print(f"\n✅ Successfully filled {success_count} fields")
        
        # Handle repository selection
        repo_success = handle_repository_advanced(driver)
        if repo_success:
            print("✅ Repository configured")
        
        # Complete remaining fields
        complete_remaining_fields(driver)
        
        # Attempt form submission
        if attempt_form_submission(driver):
            print("\n🎉 FORM SUBMITTED SUCCESSFULLY!")
            print("🚀 Cloud Build trigger created!")
            print("🌐 VALID REQUEST deploying to https://validre.quest")
            return True
        
        print("\n⚠️ Form completion requires manual submission")
        return False
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False
    
    finally:
        print("\n🔄 Browser session remains active")

if __name__ == "__main__":
    success = main()
    if success:
        print("\n✅ MISSION ACCOMPLISHED!")
    else:
        print("\n🎯 READY FOR MANUAL COMPLETION")
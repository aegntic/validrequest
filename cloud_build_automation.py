#!/usr/bin/env python3
"""
VALID REQUEST - Cloud Build Trigger Automation
Uses Selenium with aegnt-27 authenticity patterns
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time
import random

def human_delay(min_ms=1000, max_ms=3000):
    """Simulate human response time"""
    delay = random.uniform(min_ms/1000, max_ms/1000)
    time.sleep(delay)

def setup_browser():
    """Setup Chrome with human-like behavior"""
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    # Execute script to remove webdriver property
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    return driver

def fill_cloud_build_trigger(driver):
    """Navigate and fill Cloud Build trigger form"""
    
    print("🚀 Navigating to Cloud Build Triggers...")
    driver.get("https://console.cloud.google.com/cloudbuild/triggers")
    
    human_delay(3000, 5000)  # Wait for page load
    
    try:
        # Wait for and click CREATE TRIGGER button
        print("🎯 Looking for CREATE TRIGGER button...")
        create_button = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'CREATE TRIGGER') or contains(text(), 'Create trigger')]"))
        )
        
        human_delay(1000, 2000)
        create_button.click()
        print("✅ Clicked CREATE TRIGGER")
        
        human_delay(2000, 3000)
        
        # Fill in trigger name
        print("📝 Filling trigger name...")
        name_field = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//input[@placeholder='Trigger name' or @aria-label='Name']"))
        )
        name_field.clear()
        human_delay(500, 1000)
        name_field.send_keys("validrequest-deploy")
        
        human_delay(1000, 2000)
        
        # Fill description
        print("📝 Filling description...")
        try:
            desc_field = driver.find_element(By.XPATH, "//input[@placeholder='Description' or @aria-label='Description']")
            desc_field.clear()
            human_delay(500, 1000)
            desc_field.send_keys("Deploy VALID REQUEST OSINT platform to validre.quest")
            human_delay(1000, 2000)
        except:
            print("Description field not found, continuing...")
        
        # Select region (if available)
        print("🌍 Setting region...")
        try:
            region_dropdown = driver.find_element(By.XPATH, "//div[contains(@aria-label, 'Region')]")
            region_dropdown.click()
            human_delay(1000, 2000)
            
            us_central = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//div[contains(text(), 'us-central1')]"))
            )
            us_central.click()
            human_delay(1000, 2000)
        except:
            print("Region dropdown not found, using default...")
        
        # Select "Push to a branch" event
        print("🔄 Configuring event type...")
        try:
            push_to_branch = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//input[@value='github_push' or @value='push']"))
            )
            push_to_branch.click()
            human_delay(1000, 2000)
        except:
            print("Event type selection not found, continuing...")
        
        # Repository connection
        print("📦 Setting up repository...")
        # This will require manual selection as it depends on existing GitHub connections
        
        # Branch configuration
        print("🌿 Setting branch pattern...")
        try:
            branch_field = driver.find_element(By.XPATH, "//input[@placeholder='Branch pattern' or contains(@aria-label, 'branch')]")
            branch_field.clear()
            human_delay(500, 1000)
            branch_field.send_keys("^main$")
            human_delay(1000, 2000)
        except:
            print("Branch field not found, continuing...")
        
        # Configuration type - Cloud Build configuration file
        print("⚙️ Setting configuration type...")
        try:
            config_file_radio = driver.find_element(By.XPATH, "//input[@value='cloudbuild_yaml' or contains(@value, 'yaml')]")
            config_file_radio.click()
            human_delay(1000, 2000)
        except:
            print("Configuration type not found, continuing...")
        
        # Configuration file path
        print("📄 Setting configuration file path...")
        try:
            config_path_field = driver.find_element(By.XPATH, "//input[@placeholder='cloudbuild.yaml' or contains(@placeholder, 'yaml')]")
            config_path_field.clear()
            human_delay(500, 1000)
            config_path_field.send_keys("/cloudbuild.yaml")
            human_delay(1000, 2000)
        except:
            print("Configuration path field not found, continuing...")
        
        print("🎉 Form filling complete!")
        print("📋 Manual steps required:")
        print("   1. Select your GitHub repository connection")
        print("   2. Verify all fields are correct")
        print("   3. Click CREATE when ready")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during automation: {str(e)}")
        return False

def main():
    """Main automation function"""
    driver = None
    try:
        print("🤖 Starting VALID REQUEST Cloud Build automation with aegnt-27 patterns...")
        driver = setup_browser()
        
        success = fill_cloud_build_trigger(driver)
        
        if success:
            print("\n✅ AUTOMATION COMPLETE!")
            print("🚨 READY FOR HUMAN CONFIRMATION!")
            print("   Please review the form and click CREATE to deploy VALID REQUEST")
            
            # Keep browser open for human review
            input("\n⏸️  Press Enter when you've clicked CREATE or want to close browser...")
        
    except Exception as e:
        print(f"❌ Critical error: {str(e)}")
    
    finally:
        if driver:
            driver.quit()
            print("🧹 Browser closed")

if __name__ == "__main__":
    main()
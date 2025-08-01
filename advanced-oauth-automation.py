#!/usr/bin/env python3
"""
Advanced OAuth Setup Automation for reCONTACT
Uses browser automation with intelligent form detection
"""

import time
import logging
import json
import requests
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class OAuthAutomator:
    def __init__(self):
        self.config = {
            "project_name": "recontactical-supabase",
            "homepage_url": "http://localhost",
            "description": "Advanced OSINT Contact Discovery Platform",
            "callback_url": "https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback",
            "supabase_url": "https://ydzspkchmpfmyofrgwqz.supabase.co",
            "supabase_project_id": "ydzspkchmpfmyofrgwqz"
        }
        self.credentials = {}
        self.setup_driver()
    
    def setup_driver(self):
        """Setup Chrome driver with optimal settings"""
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-web-security")
        chrome_options.add_argument("--disable-features=VizDisplayCompositor")
        chrome_options.add_argument("--window-size=1920,1080")
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            self.wait = WebDriverWait(self.driver, 20)
            logger.info("Chrome driver initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Chrome driver: {e}")
            raise

    def type_with_delay(self, element, text, delay=0.1):
        """Type text with human-like delay"""
        for char in text:
            element.send_keys(char)
            time.sleep(delay)

    def setup_google_oauth(self):
        """Automate Google OAuth application setup"""
        logger.info("Starting Google OAuth setup...")
        
        try:
            # Navigate to Google Cloud Console
            self.driver.get("https://console.cloud.google.com/apis/credentials")
            logger.info("Navigated to Google Cloud Console")
            
            # Wait for page load and check if logged in
            time.sleep(5)
            
            # Look for "Create Credentials" button
            try:
                create_btn = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'CREATE CREDENTIALS') or contains(text(), 'Create credentials')]"))
                )
                create_btn.click()
                logger.info("Clicked Create Credentials")
                
                # Select OAuth client ID
                oauth_option = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, "//div[contains(text(), 'OAuth client ID')]"))
                )
                oauth_option.click()
                logger.info("Selected OAuth client ID")
                
                # Wait for form
                time.sleep(3)
                
                # Select Web application
                web_app_radio = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, "//input[@value='WEB']"))
                )
                web_app_radio.click()
                logger.info("Selected Web application type")
                
                # Fill name field
                name_field = self.driver.find_element(By.XPATH, "//input[@aria-label='Name' or @placeholder='Name']")
                name_field.clear()
                self.type_with_delay(name_field, self.config["project_name"])
                logger.info("Filled application name")
                
                # Add authorized origins
                origins_button = self.driver.find_element(By.XPATH, "//button[contains(text(), 'ADD URI') and contains(@aria-label, 'origins')]")
                origins_button.click()
                origins_field = self.driver.find_element(By.XPATH, "//input[@placeholder='https://example-origins.com']")
                self.type_with_delay(origins_field, self.config["homepage_url"])
                logger.info("Added authorized origins")
                
                # Add redirect URIs
                redirect_button = self.driver.find_element(By.XPATH, "//button[contains(text(), 'ADD URI') and contains(@aria-label, 'redirect')]")
                redirect_button.click()
                redirect_field = self.driver.find_element(By.XPATH, "//input[@placeholder='https://example-redirect.com']")
                self.type_with_delay(redirect_field, self.config["callback_url"])
                logger.info("Added redirect URIs")
                
                # Create the application
                create_button = self.driver.find_element(By.XPATH, "//button[contains(text(), 'CREATE')]")
                create_button.click()
                logger.info("Created Google OAuth application")
                
                # Wait for credentials modal
                time.sleep(5)
                
                # Extract credentials
                client_id = self.driver.find_element(By.XPATH, "//input[@readonly and contains(@value, '.apps.googleusercontent.com')]").get_attribute("value")
                client_secret = self.driver.find_element(By.XPATH, "//input[@readonly and @type='password']").get_attribute("value")
                
                # Click to reveal secret
                show_secret = self.driver.find_element(By.XPATH, "//button[@aria-label='Show']")
                show_secret.click()
                time.sleep(1)
                client_secret = self.driver.find_element(By.XPATH, "//input[@readonly and not(@type='password')]").get_attribute("value")
                
                self.credentials["google"] = {
                    "client_id": client_id,
                    "client_secret": client_secret
                }
                
                logger.info("✅ Google OAuth setup completed successfully")
                return True
                
            except TimeoutException:
                logger.warning("Google Cloud Console requires manual login. Please login and run again.")
                return False
                
        except Exception as e:
            logger.error(f"Google OAuth setup failed: {e}")
            return False

    def setup_github_oauth(self):
        """Automate GitHub OAuth application setup"""
        logger.info("Starting GitHub OAuth setup...")
        
        try:
            # Navigate to GitHub Developer Settings
            self.driver.get("https://github.com/settings/developers")
            logger.info("Navigated to GitHub Developer Settings")
            
            time.sleep(3)
            
            # Click "New OAuth App"
            new_app_btn = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'New OAuth App') or contains(text(), 'Register a new application')]"))
            )
            new_app_btn.click()
            logger.info("Clicked New OAuth App")
            
            # Fill the form
            app_name = self.wait.until(EC.presence_of_element_located((By.ID, "oauth_application_name")))
            app_name.clear()
            self.type_with_delay(app_name, self.config["project_name"])
            
            homepage_url = self.driver.find_element(By.ID, "oauth_application_url")
            homepage_url.clear()
            self.type_with_delay(homepage_url, self.config["homepage_url"])
            
            description = self.driver.find_element(By.ID, "oauth_application_description")
            description.clear()
            self.type_with_delay(description, self.config["description"])
            
            callback_url = self.driver.find_element(By.ID, "oauth_application_callback_url")
            callback_url.clear()
            self.type_with_delay(callback_url, self.config["callback_url"])
            
            logger.info("Filled GitHub OAuth form")
            
            # Register application
            register_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Register application')]")
            register_btn.click()
            logger.info("Registered GitHub OAuth application")
            
            time.sleep(3)
            
            # Generate client secret
            try:
                generate_secret_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Generate a new client secret')]")
                generate_secret_btn.click()
                time.sleep(2)
            except NoSuchElementException:
                pass  # Secret might already exist
            
            # Extract credentials
            client_id = self.driver.find_element(By.XPATH, "//input[@aria-label='Client ID']").get_attribute("value")
            client_secret = self.driver.find_element(By.XPATH, "//input[@aria-label='Client secret']").get_attribute("value")
            
            self.credentials["github"] = {
                "client_id": client_id,
                "client_secret": client_secret
            }
            
            logger.info("✅ GitHub OAuth setup completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"GitHub OAuth setup failed: {e}")
            return False

    def setup_linkedin_oauth(self):
        """Automate LinkedIn OAuth application setup"""
        logger.info("Starting LinkedIn OAuth setup...")
        
        try:
            # Navigate to LinkedIn Developer Portal
            self.driver.get("https://www.linkedin.com/developers/apps")
            logger.info("Navigated to LinkedIn Developer Portal")
            
            time.sleep(5)
            
            # Click "Create app"
            create_app_btn = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Create app') or contains(@class, 'create-app')]"))
            )
            create_app_btn.click()
            logger.info("Clicked Create app")
            
            # Fill app name
            app_name = self.wait.until(EC.presence_of_element_located((By.NAME, "name")))
            app_name.clear()
            self.type_with_delay(app_name, self.config["project_name"])
            
            # Note: LinkedIn requires a company page, which needs manual selection
            logger.warning("LinkedIn OAuth requires manual company page selection")
            logger.info("Please manually complete LinkedIn OAuth setup and provide credentials")
            
            return False  # Requires manual completion
            
        except Exception as e:
            logger.error(f"LinkedIn OAuth setup failed: {e}")
            return False

    def configure_supabase(self):
        """Configure OAuth providers in Supabase dashboard"""
        logger.info("Configuring Supabase OAuth providers...")
        
        # This requires Supabase API or manual configuration
        # For now, provide instructions
        supabase_config = {
            "dashboard_url": f"https://supabase.com/dashboard/project/{self.config['supabase_project_id']}/auth/providers",
            "credentials": self.credentials
        }
        
        logger.info("Supabase configuration instructions:")
        logger.info(f"1. Go to: {supabase_config['dashboard_url']}")
        logger.info("2. Enable and configure OAuth providers with extracted credentials")
        
        return supabase_config

    def save_credentials(self):
        """Save credentials to environment file"""
        env_content = f"""# OAuth Credentials - Generated {datetime.now()}
GOOGLE_CLIENT_ID={self.credentials.get('google', {}).get('client_id', '')}
GOOGLE_CLIENT_SECRET={self.credentials.get('google', {}).get('client_secret', '')}
GITHUB_CLIENT_ID={self.credentials.get('github', {}).get('client_id', '')}
GITHUB_CLIENT_SECRET={self.credentials.get('github', {}).get('client_secret', '')}
LINKEDIN_CLIENT_ID={self.credentials.get('linkedin', {}).get('client_id', '')}
LINKEDIN_CLIENT_SECRET={self.credentials.get('linkedin', {}).get('client_secret', '')}

# Supabase Configuration
SUPABASE_URL={self.config['supabase_url']}
SUPABASE_PROJECT_ID={self.config['supabase_project_id']}
"""
        
        with open('/home/tabs/Documents/reCONTACT/oauth-credentials.env', 'w') as f:
            f.write(env_content)
        
        logger.info("Credentials saved to oauth-credentials.env")

    def run_automation(self):
        """Run the complete OAuth automation process"""
        logger.info("🚀 Starting OAuth automation for reCONTACT")
        
        try:
            # Setup Google OAuth
            if self.setup_google_oauth():
                logger.info("Google OAuth completed")
            
            time.sleep(2)
            
            # Setup GitHub OAuth
            if self.setup_github_oauth():
                logger.info("GitHub OAuth completed")
            
            time.sleep(2)
            
            # Setup LinkedIn OAuth (manual required)
            # self.setup_linkedin_oauth()
            
            # Configure Supabase
            supabase_config = self.configure_supabase()
            
            # Save credentials
            self.save_credentials()
            
            logger.info("🎉 OAuth automation completed!")
            logger.info("Next steps:")
            logger.info("1. Complete LinkedIn OAuth manually")
            logger.info("2. Configure providers in Supabase dashboard")
            logger.info("3. Test authentication flows")
            
            return True
            
        except Exception as e:
            logger.error(f"OAuth automation failed: {e}")
            return False
        
        finally:
            self.driver.quit()

if __name__ == "__main__":
    automator = OAuthAutomator()
    automator.run_automation()
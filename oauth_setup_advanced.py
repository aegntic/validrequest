#!/usr/bin/env python3
"""
Advanced OAuth Setup Script with Credential Extraction
Uses selenium for better browser control
"""

import os
import time
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from dotenv import load_dotenv, set_key

# Load existing .env file
load_dotenv()

class OAuthSetup:
    def __init__(self):
        self.credentials = {}
        self.env_file = "/home/tabs/Documents/reCONTACT/.env"
        
    def setup_github(self, driver):
        """Setup GitHub OAuth and extract credentials"""
        print("Setting up GitHub OAuth...")
        
        try:
            # Fill Application name
            app_name = driver.find_element(By.ID, "oauth_application_name")
            app_name.clear()
            app_name.send_keys("reCONTACTICAL by ae.ltd")
            
            # Fill Homepage URL
            homepage = driver.find_element(By.ID, "oauth_application_url")
            homepage.clear()
            homepage.send_keys("http://localhost:3000")
            
            # Fill Description
            description = driver.find_element(By.ID, "oauth_application_description")
            description.clear()
            description.send_keys("Advanced OSINT contact discovery platform by ae.ltd")
            
            # Fill Authorization callback URL
            callback = driver.find_element(By.ID, "oauth_application_callback_url")
            callback.clear()
            callback.send_keys("http://localhost:8000/api/v1/auth/oauth/github/callback")
            
            # Submit form
            submit_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            submit_button.click()
            
            # Wait for credentials page
            time.sleep(3)
            
            # Extract Client ID and Secret
            client_id = driver.find_element(By.CSS_SELECTOR, ".keys-field").text
            client_secret = driver.find_element(By.CSS_SELECTOR, ".keys-field:nth-of-type(2)").text
            
            self.credentials["GITHUB_CLIENT_ID"] = client_id
            self.credentials["GITHUB_CLIENT_SECRET"] = client_secret
            
            print(f"GitHub OAuth setup complete!")
            print(f"Client ID: {client_id}")
            
        except Exception as e:
            print(f"Error setting up GitHub OAuth: {e}")
            
    def setup_google(self, driver):
        """Setup Google OAuth"""
        print("Setting up Google OAuth...")
        # Google OAuth setup logic here
        pass
        
    def setup_linkedin(self, driver):
        """Setup LinkedIn OAuth"""
        print("Setting up LinkedIn OAuth...")
        # LinkedIn OAuth setup logic here
        pass
        
    def setup_twitter(self, driver):
        """Setup Twitter/X OAuth"""
        print("Setting up Twitter/X OAuth...")
        # Twitter OAuth setup logic here
        pass
        
    def save_credentials(self):
        """Save all credentials to .env file"""
        print("\nSaving credentials to .env file...")
        
        for key, value in self.credentials.items():
            set_key(self.env_file, key, value)
            
        print("Credentials saved successfully!")
        
    def print_summary(self):
        """Print summary of all credentials"""
        print("\n=== OAuth Credentials Summary ===")
        for key, value in self.credentials.items():
            if "SECRET" in key:
                display_value = value[:10] + "..." if len(value) > 10 else value
            else:
                display_value = value
            print(f"{key}: {display_value}")

def main():
    oauth = OAuthSetup()
    
    print("Advanced OAuth Setup Script")
    print("This script will help extract OAuth credentials from browser windows")
    print("\nPlease ensure you have the OAuth registration pages open in Chrome")
    
    # For now, print instructions for manual setup
    print("\nManual Setup Instructions:")
    print("\n1. GitHub OAuth:")
    print("   - Application name: reCONTACTICAL by ae.ltd")
    print("   - Homepage URL: http://localhost:3000")
    print("   - Description: Advanced OSINT contact discovery platform by ae.ltd")
    print("   - Callback URL: http://localhost:8000/api/v1/auth/oauth/github/callback")
    
    print("\n2. Google OAuth:")
    print("   - Application name: reCONTACTICAL")
    print("   - Authorized redirect URIs: http://localhost:8000/api/v1/auth/oauth/google/callback")
    print("   - Scopes: openid, email, profile")
    
    print("\n3. LinkedIn OAuth:")
    print("   - App name: reCONTACTICAL")
    print("   - Website URL: http://localhost:3000")
    print("   - Redirect URL: http://localhost:8000/api/v1/auth/oauth/linkedin/callback")
    
    print("\n4. Twitter/X OAuth:")
    print("   - App name: reCONTACTICAL by ae.ltd")
    print("   - Website URL: http://localhost:3000")
    print("   - Callback URL: http://localhost:8000/api/v1/auth/oauth/twitter/callback")
    
    print("\nAfter registering each app, add the credentials to your .env file:")
    print("GITHUB_CLIENT_ID=your_github_client_id")
    print("GITHUB_CLIENT_SECRET=your_github_client_secret")
    print("GOOGLE_CLIENT_ID=your_google_client_id")
    print("GOOGLE_CLIENT_SECRET=your_google_client_secret")
    print("LINKEDIN_CLIENT_ID=your_linkedin_client_id")
    print("LINKEDIN_CLIENT_SECRET=your_linkedin_client_secret")
    print("TWITTER_CLIENT_ID=your_twitter_client_id")
    print("TWITTER_CLIENT_SECRET=your_twitter_client_secret")

if __name__ == "__main__":
    main()
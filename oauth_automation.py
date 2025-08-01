#!/usr/bin/env python3
"""
OAuth Setup Automation Script for reCONTACTICAL
Automates the OAuth registration process for GitHub, Google, LinkedIn, and Twitter/X
"""

import pyautogui
import time
import json
from datetime import datetime

# Configuration for OAuth providers
oauth_configs = {
    "github": {
        "app_name": "reCONTACTICAL by ae.ltd",
        "homepage_url": "http://localhost:3000",
        "description": "Advanced OSINT contact discovery platform by ae.ltd",
        "callback_url": "http://localhost:8000/api/v1/auth/oauth/github/callback"
    },
    "google": {
        "app_name": "reCONTACTICAL",
        "homepage_url": "http://localhost:3000",
        "description": "Advanced OSINT contact discovery platform",
        "callback_url": "http://localhost:8000/api/v1/auth/oauth/google/callback",
        "scopes": ["openid", "email", "profile"]
    },
    "linkedin": {
        "app_name": "reCONTACTICAL",
        "homepage_url": "http://localhost:3000", 
        "description": "Advanced OSINT contact discovery platform",
        "callback_url": "http://localhost:8000/api/v1/auth/oauth/linkedin/callback"
    },
    "twitter": {
        "app_name": "reCONTACTICAL by ae.ltd",
        "homepage_url": "http://localhost:3000",
        "description": "Advanced OSINT contact discovery platform by ae.ltd",
        "callback_url": "http://localhost:8000/api/v1/auth/oauth/twitter/callback"
    }
}

def type_with_delay(text, delay=0.1):
    """Type text with human-like delay between characters"""
    for char in text:
        pyautogui.write(char)
        time.sleep(delay)

def fill_github_oauth():
    """Fill out GitHub OAuth registration form"""
    print("Filling GitHub OAuth form...")
    
    # Application name field
    pyautogui.click(x=500, y=400)  # Adjust coordinates based on form position
    time.sleep(0.5)
    pyautogui.hotkey('ctrl', 'a')
    type_with_delay(oauth_configs["github"]["app_name"])
    
    # Tab to Homepage URL
    pyautogui.press('tab')
    time.sleep(0.5)
    type_with_delay(oauth_configs["github"]["homepage_url"])
    
    # Tab to Description
    pyautogui.press('tab')
    time.sleep(0.5)
    type_with_delay(oauth_configs["github"]["description"])
    
    # Tab to Authorization callback URL
    pyautogui.press('tab')
    time.sleep(0.5)
    type_with_delay(oauth_configs["github"]["callback_url"])
    
    print("GitHub form filled. Please manually submit and copy credentials.")

def main():
    print("OAuth Setup Automation Starting...")
    print("Make sure the GitHub OAuth registration page is visible.")
    print("Starting in 5 seconds...")
    
    time.sleep(5)
    
    # Get current mouse position for reference
    x, y = pyautogui.position()
    print(f"Current mouse position: ({x}, {y})")
    
    # Fill GitHub form
    fill_github_oauth()
    
    print("\nAutomation complete!")
    print("Next steps:")
    print("1. Submit the GitHub form manually")
    print("2. Copy the Client ID and Client Secret")
    print("3. Switch to other OAuth provider windows")
    print("4. Run this script again for each provider")

if __name__ == "__main__":
    try:
        # Fail-safe: move mouse to upper-left corner to abort
        pyautogui.FAILSAFE = True
        main()
    except KeyboardInterrupt:
        print("\nAutomation cancelled by user.")
    except Exception as e:
        print(f"Error: {e}")
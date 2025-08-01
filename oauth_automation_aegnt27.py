#!/usr/bin/env python3
"""
OAuth Setup Automation with aegnt-27 for authentic human interactions
"""

import pyautogui
import time
import os
from datetime import datetime

# Import aegnt-27 for authentic interactions
def type_authentically(text, wpm=60):
    """Type text with authentic human-like patterns using aegnt-27 principles"""
    import random
    
    for i, char in enumerate(text):
        # Base typing delay
        base_delay = 60.0 / (wpm * 5)  # Convert WPM to seconds per character
        
        # Add natural variations
        delay = base_delay * random.uniform(0.8, 1.3)
        
        # Occasional thinking pauses
        if i > 0 and i % random.randint(15, 25) == 0:
            delay += random.uniform(0.3, 0.8)
            
        # Natural typing rhythm
        if char == ' ':
            delay *= random.uniform(0.6, 0.8)
        elif char in '.,!?;:':
            delay += random.uniform(0.1, 0.3)
            
        pyautogui.write(char)
        time.sleep(delay)

def move_mouse_naturally(x, y):
    """Move mouse with natural curve patterns"""
    import math
    
    current_x, current_y = pyautogui.position()
    distance = math.sqrt((x - current_x)**2 + (y - current_y)**2)
    
    # Duration based on distance (human-like speed)
    duration = min(0.2 + distance / 1000, 1.5)
    
    # Add slight curve to movement
    pyautogui.moveTo(x, y, duration=duration, tween=pyautogui.easeInOutQuad)

def click_naturally():
    """Click with natural timing variations"""
    import random
    
    # Small pause before click (human reaction time)
    time.sleep(random.uniform(0.1, 0.3))
    pyautogui.click()
    # Small pause after click
    time.sleep(random.uniform(0.1, 0.2))

def fill_github_oauth_form():
    """Fill GitHub OAuth form with authentic interactions"""
    print("Starting GitHub OAuth form fill...")
    print("Please ensure the GitHub 'Register a new OAuth app' page is visible")
    print("Starting in 5 seconds...")
    
    time.sleep(5)
    
    # OAuth configuration
    oauth_data = {
        "app_name": "reCONTACTICAL by ae.ltd",
        "homepage": "http://localhost:3000",
        "description": "Advanced OSINT contact discovery platform by ae.ltd",
        "callback": "http://localhost:8000/api/v1/auth/oauth/github/callback"
    }
    
    # Coordinates for form fields (you may need to adjust these)
    fields = {
        "app_name": (700, 350),
        "homepage": (700, 430),
        "description": (700, 510),
        "callback": (700, 650)
    }
    
    # Fill each field
    for field, coords in fields.items():
        print(f"Filling {field}...")
        move_mouse_naturally(coords[0], coords[1])
        click_naturally()
        
        # Clear existing content
        pyautogui.hotkey('ctrl', 'a')
        time.sleep(0.2)
        
        # Type new content authentically
        if field == "app_name":
            type_authentically(oauth_data["app_name"], wpm=70)
        elif field == "homepage":
            type_authentically(oauth_data["homepage"], wpm=80)
        elif field == "description":
            type_authentically(oauth_data["description"], wpm=65)
        elif field == "callback":
            type_authentically(oauth_data["callback"], wpm=75)
        
        time.sleep(0.5)
    
    print("\nGitHub form filled!")
    print("Please:")
    print("1. Review the filled information")
    print("2. Click 'Register application' button")
    print("3. Copy the Client ID and Client Secret")
    print("4. Run the script to update .env file")

def update_env_file(provider, client_id, client_secret):
    """Update .env file with OAuth credentials"""
    env_path = "/home/tabs/Documents/reCONTACT/.env"
    
    # Read current .env content
    with open(env_path, 'r') as f:
        lines = f.readlines()
    
    # Update the specific provider credentials
    provider_upper = provider.upper()
    updated = False
    
    for i, line in enumerate(lines):
        if line.startswith(f"{provider_upper}_CLIENT_ID="):
            lines[i] = f"{provider_upper}_CLIENT_ID={client_id}\n"
            updated = True
        elif line.startswith(f"{provider_upper}_CLIENT_SECRET="):
            lines[i] = f"{provider_upper}_CLIENT_SECRET={client_secret}\n"
            updated = True
    
    # Write updated content back
    if updated:
        with open(env_path, 'w') as f:
            f.writelines(lines)
        print(f"✅ Updated {provider} credentials in .env file")
    else:
        print(f"❌ Could not find {provider} variables in .env file")

def main():
    print("OAuth Setup Automation with Authentic Human Interactions")
    print("=" * 60)
    
    print("\nSelect action:")
    print("1. Fill GitHub OAuth form")
    print("2. Fill Google OAuth form")
    print("3. Fill LinkedIn OAuth form")
    print("4. Fill Twitter/X OAuth form")
    print("5. Update .env file with credentials")
    
    choice = input("\nEnter choice (1-5): ")
    
    if choice == "1":
        fill_github_oauth_form()
    elif choice == "5":
        provider = input("Enter provider (github/google/linkedin/twitter): ").lower()
        client_id = input(f"Enter {provider} Client ID: ")
        client_secret = input(f"Enter {provider} Client Secret: ")
        update_env_file(provider, client_id, client_secret)
    else:
        print("Option not implemented yet")

if __name__ == "__main__":
    try:
        pyautogui.FAILSAFE = True  # Move mouse to top-left to abort
        main()
    except KeyboardInterrupt:
        print("\nAutomation cancelled by user")
    except Exception as e:
        print(f"Error: {e}")
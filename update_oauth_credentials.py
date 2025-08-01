#!/usr/bin/env python3
"""
Quick OAuth Credential Updater for reCONTACTICAL
Updates .env file with OAuth credentials
"""

import os
import re
from datetime import datetime

def update_env_variable(env_path, key, value):
    """Update a specific environment variable in .env file"""
    with open(env_path, 'r') as f:
        content = f.read()
    
    # Pattern to match the key
    pattern = rf'^{re.escape(key)}=.*$'
    
    # Check if key exists
    if re.search(pattern, content, re.MULTILINE):
        # Replace existing value
        content = re.sub(pattern, f'{key}={value}', content, flags=re.MULTILINE)
        print(f"✅ Updated {key}")
    else:
        # Add new key-value pair
        content += f'\n{key}={value}'
        print(f"✅ Added {key}")
    
    # Write back to file
    with open(env_path, 'w') as f:
        f.write(content)

def main():
    env_path = '/home/tabs/Documents/reCONTACT/.env'
    
    print("OAuth Credential Updater for reCONTACTICAL")
    print("=" * 50)
    print("\nThis tool will help you quickly update OAuth credentials in your .env file\n")
    
    # Backup .env file first
    backup_path = f'{env_path}.backup.{datetime.now().strftime("%Y%m%d_%H%M%S")}'
    with open(env_path, 'r') as f:
        backup_content = f.read()
    with open(backup_path, 'w') as f:
        f.write(backup_content)
    print(f"📋 Created backup: {backup_path}\n")
    
    providers = {
        '1': 'GitHub',
        '2': 'Google',
        '3': 'LinkedIn',
        '4': 'Twitter/X',
        '5': 'All providers'
    }
    
    print("Select provider to update:")
    for key, value in providers.items():
        print(f"{key}. {value}")
    
    choice = input("\nEnter choice (1-5): ").strip()
    
    if choice == '5':
        # Update all providers
        for provider in ['GITHUB', 'GOOGLE', 'LINKEDIN', 'TWITTER']:
            print(f"\n{provider} Credentials:")
            client_id = input(f"{provider} Client ID: ").strip()
            client_secret = input(f"{provider} Client Secret: ").strip()
            
            if client_id and client_secret:
                update_env_variable(env_path, f'{provider}_CLIENT_ID', client_id)
                update_env_variable(env_path, f'{provider}_CLIENT_SECRET', client_secret)
    
    elif choice in providers:
        provider_map = {
            '1': 'GITHUB',
            '2': 'GOOGLE',
            '3': 'LINKEDIN',
            '4': 'TWITTER'
        }
        
        provider = provider_map[choice]
        print(f"\nEnter {providers[choice]} OAuth credentials:")
        
        client_id = input("Client ID: ").strip()
        client_secret = input("Client Secret: ").strip()
        
        if client_id and client_secret:
            update_env_variable(env_path, f'{provider}_CLIENT_ID', client_id)
            update_env_variable(env_path, f'{provider}_CLIENT_SECRET', client_secret)
        else:
            print("❌ Client ID and Secret are required")
            return
    
    else:
        print("❌ Invalid choice")
        return
    
    print(f"\n✅ OAuth credentials updated successfully!")
    print(f"📁 .env file: {env_path}")
    print(f"🔐 Backup saved: {backup_path}")
    
    # Show current OAuth configuration
    print("\n📋 Current OAuth Configuration:")
    with open(env_path, 'r') as f:
        for line in f:
            if any(provider in line for provider in ['GITHUB_CLIENT', 'GOOGLE_CLIENT', 'LINKEDIN_CLIENT', 'TWITTER_CLIENT']):
                key = line.split('=')[0]
                if 'SECRET' in key:
                    value = line.split('=')[1].strip()
                    masked_value = value[:10] + '...' if len(value) > 10 else value
                    print(f"   {key}={masked_value}")
                else:
                    print(f"   {line.strip()}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Operation cancelled by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
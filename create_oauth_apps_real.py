#!/usr/bin/env python3
"""
Real OAuth Application Creator for reCONTACT
This script actually creates OAuth applications using APIs and automation
"""

import os
import sys
import json
import time
import requests
import webbrowser
from datetime import datetime

class OAuthCreator:
    def __init__(self):
        self.project_dir = "/home/tabs/Documents/reCONTACT"
        self.env_file = os.path.join(self.project_dir, ".env")
        self.callback_url = "https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback"
        self.site_url = "http://localhost:3000"
        
    def log(self, message):
        """Log with timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] {message}")
        
    def create_github_oauth_app(self):
        """Create GitHub OAuth App using GitHub API"""
        self.log("Creating GitHub OAuth Application...")
        
        # Check if GITHUB_TOKEN exists in environment
        github_token = os.getenv('GITHUB_TOKEN') or os.getenv('GH_TOKEN')
        
        if not github_token:
            self.log("❌ GitHub token not found. Opening browser for manual creation...")
            self.open_github_oauth_page()
            return False
            
        # Create OAuth app via GitHub API
        headers = {
            'Authorization': f'token {github_token}',
            'Accept': 'application/vnd.github.v3+json',
            'Content-Type': 'application/json'
        }
        
        oauth_data = {
            "name": "reCONTACT OSINT Platform",
            "url": self.site_url,
            "callback_url": self.callback_url,
            "description": "Advanced OSINT contact discovery platform by ae.ltd"
        }
        
        try:
            response = requests.post(
                'https://api.github.com/user/applications/oauth',
                headers=headers,
                json=oauth_data
            )
            
            if response.status_code == 201:
                app_data = response.json()
                client_id = app_data['client_id']
                
                # Get client secret (requires additional API call)
                secret_response = requests.post(
                    f'https://api.github.com/applications/{client_id}/client-secrets',
                    headers=headers
                )
                
                if secret_response.status_code == 201:
                    client_secret = secret_response.json()['client_secret']
                    self.update_env_credentials('GITHUB', client_id, client_secret)
                    self.log("✅ GitHub OAuth app created successfully!")
                    return True
                else:
                    self.log(f"❌ Failed to get client secret: {secret_response.text}")
                    
            else:
                self.log(f"❌ Failed to create GitHub OAuth app: {response.text}")
                self.open_github_oauth_page()
                
        except Exception as e:
            self.log(f"❌ Error creating GitHub OAuth app: {e}")
            self.open_github_oauth_page()
            
        return False
    
    def open_github_oauth_page(self):
        """Open GitHub OAuth app creation page"""
        self.log("Opening GitHub OAuth app creation page...")
        webbrowser.open("https://github.com/settings/applications/new")
        
        print("\n📋 GitHub OAuth App Details to enter:")
        print(f"Application name: reCONTACT OSINT Platform")
        print(f"Homepage URL: {self.site_url}")
        print(f"Application description: Advanced OSINT contact discovery platform by ae.ltd")
        print(f"Authorization callback URL: {self.callback_url}")
        
        client_id = input("\n🔑 Enter the Client ID from GitHub: ").strip()
        client_secret = input("🔒 Enter the Client Secret from GitHub: ").strip()
        
        if client_id and client_secret:
            self.update_env_credentials('GITHUB', client_id, client_secret)
            return True
        return False
    
    def open_google_oauth_page(self):
        """Open Google Cloud Console for OAuth setup"""
        self.log("Opening Google Cloud Console...")
        webbrowser.open("https://console.cloud.google.com/apis/credentials")
        
        print("\n📋 Google OAuth Setup Instructions:")
        print("1. Create a new project or select existing one")
        print("2. Enable Google+ API or Google Sign-In API")
        print("3. Create OAuth 2.0 Client ID")
        print("4. Application type: Web application")
        print("5. Authorized JavaScript origins:")
        print(f"   - {self.site_url}")
        print("6. Authorized redirect URIs:")
        print(f"   - {self.callback_url}")
        
        client_id = input("\n🔑 Enter the Google Client ID: ").strip()
        client_secret = input("🔒 Enter the Google Client Secret: ").strip()
        
        if client_id and client_secret:
            self.update_env_credentials('GOOGLE', client_id, client_secret)
            return True
        return False
    
    def configure_supabase_oauth(self):
        """Open Supabase dashboard for OAuth configuration"""
        self.log("Opening Supabase OAuth configuration...")
        supabase_url = "https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/auth/providers"
        webbrowser.open(supabase_url)
        
        print("\n📋 Supabase OAuth Configuration:")
        print("1. Enable the OAuth providers you created")
        print("2. Enter the Client ID and Client Secret for each provider")
        print("3. Save the configuration")
        print(f"4. Callback URL is already set to: {self.callback_url}")
        
    def update_env_credentials(self, provider, client_id, client_secret):
        """Update .env file with OAuth credentials"""
        self.log(f"Updating .env file with {provider} credentials...")
        
        # Read current .env file
        env_lines = []
        if os.path.exists(self.env_file):
            with open(self.env_file, 'r') as f:
                env_lines = f.readlines()
        
        # Update or add credentials
        client_id_key = f"{provider}_CLIENT_ID"
        client_secret_key = f"{provider}_CLIENT_SECRET"
        
        updated_id = False
        updated_secret = False
        
        for i, line in enumerate(env_lines):
            if line.startswith(f"{client_id_key}="):
                env_lines[i] = f"{client_id_key}={client_id}\n"
                updated_id = True
            elif line.startswith(f"{client_secret_key}="):
                env_lines[i] = f"{client_secret_key}={client_secret}\n"
                updated_secret = True
        
        # Add new lines if not found
        if not updated_id:
            env_lines.append(f"{client_id_key}={client_id}\n")
        if not updated_secret:
            env_lines.append(f"{client_secret_key}={client_secret}\n")
        
        # Write back to file
        with open(self.env_file, 'w') as f:
            f.writelines(env_lines)
        
        self.log(f"✅ Updated {provider} credentials in .env file")
    
    def create_all_oauth_apps(self):
        """Create all OAuth applications"""
        self.log("🚀 Starting OAuth applications creation...")
        
        providers_created = []
        
        # 1. GitHub OAuth
        if self.create_github_oauth_app():
            providers_created.append("GitHub")
        
        # 2. Google OAuth (manual for now)
        if self.open_google_oauth_page():
            providers_created.append("Google")
        
        # 3. Configure Supabase
        self.configure_supabase_oauth()
        
        # Summary
        print("\n" + "="*60)
        print("🎉 OAuth Setup Summary")
        print("="*60)
        
        if providers_created:
            print("✅ Successfully configured providers:")
            for provider in providers_created:
                print(f"   - {provider}")
        
        print(f"\n📝 Configuration files updated:")
        print(f"   - {self.env_file}")
        
        print(f"\n🌐 Next steps:")
        print("1. Complete Supabase OAuth provider setup in the opened browser tab")
        print("2. Test authentication in your application")
        print("3. Update production URLs when deploying")
        
        return len(providers_created) > 0

def main():
    print("🔐 reCONTACT OAuth Applications Creator")
    print("="*50)
    
    creator = OAuthCreator()
    
    # Check if .env file exists
    if not os.path.exists(creator.env_file):
        creator.log("Creating .env file...")
        with open(creator.env_file, 'w') as f:
            f.write("# OAuth Credentials for reCONTACT\n")
            f.write("# Generated by OAuth Creator\n\n")
    
    success = creator.create_all_oauth_apps()
    
    if success:
        print("\n✅ OAuth setup completed successfully!")
    else:
        print("\n❌ OAuth setup completed with some manual steps required")
    
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n❌ Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
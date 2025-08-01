#!/usr/bin/env python3
"""
Interactive OAuth Creator - Actually creates OAuth applications
"""

import os
import sys
import json
import time
import subprocess
import webbrowser
from datetime import datetime

class InteractiveOAuthCreator:
    def __init__(self):
        self.project_dir = "/home/tabs/Documents/reCONTACT"
        self.env_file = os.path.join(self.project_dir, ".env")
        self.callback_url = "https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback"
        self.site_url = "http://localhost:3000"
        self.credentials = {}
        
    def log(self, message):
        """Log with timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] {message}")
        
    def create_github_oauth(self):
        """Create GitHub OAuth application"""
        print("\n" + "="*60)
        print("🐙 CREATING GITHUB OAUTH APPLICATION")
        print("="*60)
        
        # Open GitHub OAuth creation page
        github_url = "https://github.com/settings/applications/new"
        self.log(f"Opening {github_url}")
        
        try:
            webbrowser.open(github_url)
            time.sleep(2)
        except Exception as e:
            self.log(f"Could not open browser: {e}")
            print(f"Please manually navigate to: {github_url}")
        
        print("\n📋 GITHUB OAUTH APP CONFIGURATION:")
        print(f"Application name: reCONTACT OSINT Platform")
        print(f"Homepage URL: {self.site_url}")
        print(f"Application description: Advanced OSINT contact discovery platform by ae.ltd")
        print(f"Authorization callback URL: {self.callback_url}")
        
        print("\n⚡ INSTRUCTIONS:")
        print("1. Fill in the form with the details above")
        print("2. Click 'Register application'")
        print("3. Copy the Client ID and Client Secret")
        
        # Wait for user to complete
        input("\n⏸️  Press ENTER when you have completed the GitHub OAuth app creation...")
        
        # Get credentials
        client_id = input("🔑 Enter the GitHub Client ID: ").strip()
        client_secret = input("🔒 Enter the GitHub Client Secret: ").strip()
        
        if client_id and client_secret:
            self.credentials['GITHUB_CLIENT_ID'] = client_id
            self.credentials['GITHUB_CLIENT_SECRET'] = client_secret
            self.log("✅ GitHub OAuth credentials collected!")
            return True
        else:
            self.log("❌ GitHub OAuth credentials not provided")
            return False
    
    def create_google_oauth(self):
        """Create Google OAuth application"""
        print("\n" + "="*60)
        print("🔍 CREATING GOOGLE OAUTH APPLICATION")
        print("="*60)
        
        # Open Google Cloud Console
        google_url = "https://console.cloud.google.com/apis/credentials"
        self.log(f"Opening {google_url}")
        
        try:
            webbrowser.open(google_url)
            time.sleep(2)
        except Exception as e:
            self.log(f"Could not open browser: {e}")
            print(f"Please manually navigate to: {google_url}")
        
        print("\n📋 GOOGLE OAUTH APP CONFIGURATION:")
        print("1. Create a new project or select existing one")
        print("2. Enable Google+ API or Google Sign-In API")
        print("3. Click 'Create Credentials' → 'OAuth client ID'")
        print("4. Configure OAuth consent screen if prompted:")
        print("   - App name: reCONTACT")
        print("   - User support email: your-email@domain.com")
        print("5. Create OAuth client ID:")
        print("   - Application type: Web application")
        print("   - Name: reCONTACT Web Client")
        print(f"   - Authorized JavaScript origins: {self.site_url}")
        print(f"   - Authorized redirect URIs: {self.callback_url}")
        
        # Wait for user to complete
        input("\n⏸️  Press ENTER when you have completed the Google OAuth app creation...")
        
        # Get credentials
        client_id = input("🔑 Enter the Google Client ID: ").strip()
        client_secret = input("🔒 Enter the Google Client Secret: ").strip()
        
        if client_id and client_secret:
            self.credentials['GOOGLE_CLIENT_ID'] = client_id
            self.credentials['GOOGLE_CLIENT_SECRET'] = client_secret
            self.log("✅ Google OAuth credentials collected!")
            return True
        else:
            self.log("❌ Google OAuth credentials not provided")
            return False
    
    def configure_supabase_oauth(self):
        """Configure OAuth providers in Supabase"""
        print("\n" + "="*60)
        print("🚀 CONFIGURING SUPABASE OAUTH PROVIDERS")
        print("="*60)
        
        # Open Supabase OAuth settings
        supabase_url = "https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/auth/providers"
        self.log(f"Opening {supabase_url}")
        
        try:
            webbrowser.open(supabase_url)
            time.sleep(2)
        except Exception as e:
            self.log(f"Could not open browser: {e}")
            print(f"Please manually navigate to: {supabase_url}")
        
        print("\n📋 SUPABASE OAUTH CONFIGURATION:")
        print("1. Enable the OAuth providers you want to use")
        print("2. For each enabled provider, enter the credentials:")
        
        if 'GITHUB_CLIENT_ID' in self.credentials:
            print(f"\n🐙 GITHUB:")
            print(f"   Client ID: {self.credentials['GITHUB_CLIENT_ID']}")
            print(f"   Client Secret: {self.credentials['GITHUB_CLIENT_SECRET']}")
        
        if 'GOOGLE_CLIENT_ID' in self.credentials:
            print(f"\n🔍 GOOGLE:")
            print(f"   Client ID: {self.credentials['GOOGLE_CLIENT_ID']}")
            print(f"   Client Secret: {self.credentials['GOOGLE_CLIENT_SECRET']}")
        
        print(f"\n📋 Additional Settings:")
        print(f"   Site URL: {self.site_url}")
        print(f"   Redirect URLs: {self.callback_url}")
        
        # Wait for user to complete
        input("\n⏸️  Press ENTER when you have completed the Supabase OAuth configuration...")
        
        self.log("✅ Supabase OAuth configuration completed!")
        return True
    
    def update_env_file(self):
        """Update .env file with collected credentials"""
        self.log("Updating .env file with OAuth credentials...")
        
        # Create .env file if it doesn't exist
        if not os.path.exists(self.env_file):
            with open(self.env_file, 'w') as f:
                f.write("# OAuth Credentials for reCONTACT\n")
                f.write(f"# Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        # Read existing content
        with open(self.env_file, 'r') as f:
            lines = f.readlines()
        
        # Update credentials
        for key, value in self.credentials.items():
            updated = False
            for i, line in enumerate(lines):
                if line.startswith(f"{key}="):
                    lines[i] = f"{key}={value}\n"
                    updated = True
                    break
            
            if not updated:
                lines.append(f"{key}={value}\n")
        
        # Write back
        with open(self.env_file, 'w') as f:
            f.writelines(lines)
        
        self.log(f"✅ Updated {len(self.credentials)} credentials in .env file")
    
    def create_oauth_applications(self):
        """Main workflow to create OAuth applications"""
        print("🔐 reCONTACT OAUTH APPLICATIONS CREATOR")
        print("="*60)
        print("This script will help you create OAuth applications for:")
        print("- GitHub (for social login)")
        print("- Google (for social login)")
        print("- Configure Supabase OAuth providers")
        print("\nThe script will open browser windows and guide you through each step.")
        
        proceed = input("\n🚀 Ready to start? (y/N): ").lower().strip()
        if proceed != 'y':
            print("❌ Setup cancelled")
            return False
        
        success_count = 0
        
        # Create GitHub OAuth
        if self.create_github_oauth():
            success_count += 1
        
        # Create Google OAuth
        create_google = input("\n🔍 Create Google OAuth application? (y/N): ").lower().strip()
        if create_google == 'y':
            if self.create_google_oauth():
                success_count += 1
        
        # Update .env file
        if self.credentials:
            self.update_env_file()
        
        # Configure Supabase
        if success_count > 0:
            configure_supabase = input("\n🚀 Configure Supabase OAuth providers? (y/N): ").lower().strip()
            if configure_supabase == 'y':
                self.configure_supabase_oauth()
        
        # Summary
        print("\n" + "="*60)
        print("🎉 OAUTH SETUP SUMMARY")
        print("="*60)
        
        if self.credentials:
            print("✅ Successfully configured OAuth applications:")
            for key in self.credentials.keys():
                provider = key.split('_')[0]
                print(f"   - {provider}")
        
        print(f"\n📁 Configuration files:")
        print(f"   - {self.env_file}")
        
        print(f"\n🌐 Next steps:")
        print("1. Test OAuth login in your application")
        print("2. Update production URLs when deploying")
        print("3. Enable additional OAuth providers as needed")
        
        return success_count > 0

def main():
    creator = InteractiveOAuthCreator()
    success = creator.create_oauth_applications()
    
    if success:
        print("\n✅ OAuth setup completed successfully!")
        return 0
    else:
        print("\n❌ OAuth setup was not completed")
        return 1

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n❌ Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
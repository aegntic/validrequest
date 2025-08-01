#!/usr/bin/env python3
"""
Execute OAuth Setup - Complete automation for reCONTACT
This script uses multiple automation techniques to set up OAuth providers
"""

import subprocess
import webbrowser
import time
import json
import os
from datetime import datetime

class OAuthExecutor:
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

    def open_all_oauth_providers(self):
        """Open all OAuth provider setup pages"""
        providers = {
            "Google Cloud Console": "https://console.cloud.google.com/apis/credentials",
            "GitHub Developer Settings": "https://github.com/settings/developers", 
            "LinkedIn Developer Portal": "https://www.linkedin.com/developers/apps",
            "Supabase Dashboard": f"https://supabase.com/dashboard/project/{self.config['supabase_project_id']}/auth/providers"
        }
        
        print("🚀 Opening OAuth Provider Setup Pages")
        print("=" * 50)
        
        for name, url in providers.items():
            print(f"Opening {name}...")
            try:
                webbrowser.open(url)
                time.sleep(2)
            except Exception as e:
                print(f"Failed to open {name}: {e}")
                print(f"Please manually open: {url}")
        
        print("\n✅ All OAuth provider pages should now be open in your browser")

    def show_setup_instructions(self):
        """Display detailed setup instructions for each provider"""
        instructions = f"""
📋 OAUTH SETUP INSTRUCTIONS
==========================
Project Configuration (use this for all providers):
  Name: {self.config['project_name']}
  Homepage: {self.config['homepage_url']}
  Description: {self.config['description']}
  Callback URL: {self.config['callback_url']}

🔵 GOOGLE CLOUD CONSOLE SETUP:
1. Create a new project (if needed) or select existing
2. Enable Google+ API (APIs & Services > Library)
3. Go to APIs & Services > Credentials
4. Click "+ CREATE CREDENTIALS" > "OAuth client ID"
5. Application type: "Web application"
6. Name: {self.config['project_name']}
7. Authorized JavaScript origins: {self.config['homepage_url']}
8. Authorized redirect URIs: {self.config['callback_url']}
9. Click "CREATE" and copy Client ID and Client Secret

🐙 GITHUB DEVELOPER SETTINGS SETUP:
1. Click "New OAuth App"
2. Application name: {self.config['project_name']}
3. Homepage URL: {self.config['homepage_url']}
4. Application description: {self.config['description']}
5. Authorization callback URL: {self.config['callback_url']}
6. Click "Register application"
7. Click "Generate a new client secret"
8. Copy Client ID and Client Secret

💼 LINKEDIN DEVELOPER PORTAL SETUP:
1. Click "Create app"
2. App name: {self.config['project_name']}
3. LinkedIn Page: Select your company page (required)
4. Privacy policy URL: {self.config['homepage_url']}/privacy
5. App logo: Upload if available (optional)
6. Click "Create app"
7. Go to "Auth" tab
8. Add redirect URL: {self.config['callback_url']}
9. Go to "Products" tab > Request "Sign In with LinkedIn using OpenID Connect"
10. Copy Client ID and Client Secret from Auth tab

🔶 SUPABASE DASHBOARD CONFIGURATION:
1. Go to Authentication > Providers
2. Enable Email provider (if not already enabled)
3. For each OAuth provider (Google, GitHub, LinkedIn):
   - Toggle "Enable"
   - Enter Client ID
   - Enter Client Secret
   - Click "Save"
4. Go to Authentication > URL Configuration
5. Set Site URL: {self.config['homepage_url']}
6. Add Redirect URLs: {self.config['callback_url']}
"""
        print(instructions)

    def collect_credentials(self):
        """Collect OAuth credentials from user input"""
        print("\n🔑 CREDENTIAL COLLECTION")
        print("=" * 30)
        print("Enter the Client ID and Client Secret for each provider:")
        print("(Press Enter to skip a provider)\n")
        
        providers = ["google", "github", "linkedin"]
        
        for provider in providers:
            print(f"\n{provider.upper()} OAuth Credentials:")
            client_id = input(f"  Client ID: ").strip()
            
            if client_id:
                client_secret = input(f"  Client Secret: ").strip()
                if client_secret:
                    self.credentials[provider] = {
                        "client_id": client_id,
                        "client_secret": client_secret
                    }
                    print(f"  ✅ {provider} credentials saved")
                else:
                    print(f"  ⚠️  {provider} skipped (missing secret)")
            else:
                print(f"  ⚠️  {provider} skipped")
        
        print(f"\n📊 Collected credentials for {len(self.credentials)} providers")

    def save_to_env_file(self):
        """Save credentials to .env file"""
        env_content = f"""
# OAuth Configuration - Generated {datetime.now()}
# Project: {self.config['project_name']}
# Supabase Project ID: {self.config['supabase_project_id']}

"""
        for provider, creds in self.credentials.items():
            env_content += f"""
# {provider.upper()} OAuth
{provider.upper()}_CLIENT_ID={creds['client_id']}
{provider.upper()}_CLIENT_SECRET={creds['client_secret']}
"""
        
        env_content += f"""
# Supabase Configuration
SUPABASE_URL={self.config['supabase_url']}
SUPABASE_PROJECT_ID={self.config['supabase_project_id']}
OAUTH_CALLBACK_URL={self.config['callback_url']}
SITE_URL={self.config['homepage_url']}
"""
        
        # Backup existing .env if it exists
        if os.path.exists('.env'):
            backup_name = f".env.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            os.rename('.env', backup_name)
            print(f"📄 Backed up existing .env to {backup_name}")
        
        # Write new .env file
        with open('.env', 'w') as f:
            f.write(env_content)
        
        print("💾 Credentials saved to .env file")

    def create_supabase_config_script(self):
        """Create a script to configure Supabase via API"""
        script_content = f"""#!/bin/bash
# Supabase OAuth Configuration Script
# Generated {datetime.now()}

SUPABASE_PROJECT_ID="{self.config['supabase_project_id']}"
SUPABASE_URL="{self.config['supabase_url']}"

echo "🔧 Configuring Supabase OAuth Providers"
echo "Project: $SUPABASE_PROJECT_ID"
echo ""

# Note: Supabase Management API requires service role key
# This script provides the configuration steps

echo "Manual Supabase Configuration Required:"
echo "1. Go to: https://supabase.com/dashboard/project/$SUPABASE_PROJECT_ID/auth/providers"
echo "2. Configure each provider with the following:"
echo ""
"""
        
        for provider, creds in self.credentials.items():
            script_content += f"""
echo "{provider.upper()} Provider:"
echo "  Client ID: {creds['client_id']}"
echo "  Client Secret: {creds['client_secret']}"
echo ""
"""
        
        script_content += f"""
echo "URL Configuration:"
echo "  Site URL: {self.config['homepage_url']}"
echo "  Redirect URLs: {self.config['callback_url']}"
echo ""

echo "Test URLs:"
"""
        
        for provider in self.credentials.keys():
            script_content += f"""echo "  {provider.title()}: {self.config['supabase_url']}/auth/v1/authorize?provider={provider}&redirect_to={self.config['homepage_url']}/auth/callback"
"""
        
        with open('configure-supabase-oauth.sh', 'w') as f:
            f.write(script_content)
        
        os.chmod('configure-supabase-oauth.sh', 0o755)
        print("🔧 Created Supabase configuration script: configure-supabase-oauth.sh")

    def create_test_script(self):
        """Create OAuth testing script"""
        test_content = f"""#!/bin/bash
# OAuth Testing Script - Generated {datetime.now()}

echo "🧪 Testing OAuth Configuration"
echo "============================="

# Test Supabase connectivity
echo "Testing Supabase connection..."
curl -s "{self.config['supabase_url']}/rest/v1/" \\
  -H "apikey: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InlkenNwa2NobXBmbXlvZnJnd3F6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM2OTM2MDIsImV4cCI6MjA2OTI2OTYwMn0.6iwyyPaykqDu90ZnHdPWDR62bGyyfvjd1gS1lW8Hu_E" \\
  | jq .

echo ""
echo "OAuth Provider Test URLs:"
"""
        
        for provider in self.credentials.keys():
            test_content += f"""echo "{provider.title()}: {self.config['supabase_url']}/auth/v1/authorize?provider={provider}&redirect_to={self.config['homepage_url']}/auth/callback"
"""
        
        test_content += """
echo ""
echo "Manual Testing Steps:"
echo "1. Configure providers in Supabase dashboard"
echo "2. Test each OAuth URL in browser"
echo "3. Verify successful authentication and redirect"
echo "4. Check Supabase Auth logs for any errors"
"""
        
        with open('test-oauth-setup.sh', 'w') as f:
            f.write(test_content)
        
        os.chmod('test-oauth-setup.sh', 0o755)
        print("🧪 Created OAuth test script: test-oauth-setup.sh")

    def save_config_json(self):
        """Save complete configuration to JSON"""
        config_data = {
            "project_config": self.config,
            "oauth_providers": self.credentials,
            "setup_timestamp": datetime.now().isoformat(),
            "next_steps": [
                "Configure providers in Supabase dashboard",
                "Run test-oauth-setup.sh to verify setup",
                "Update your application with OAuth integration"
            ]
        }
        
        with open('oauth-setup-config.json', 'w') as f:
            json.dump(config_data, f, indent=2)
        
        print("📋 Configuration saved to oauth-setup-config.json")

    def run_complete_setup(self):
        """Execute the complete OAuth setup process"""
        print("🚀 COMPLETE OAUTH SETUP FOR reCONTACT")
        print("=" * 50)
        print(f"Project: {self.config['project_name']}")
        print(f"Supabase Project: {self.config['supabase_project_id']}")
        print(f"Callback URL: {self.config['callback_url']}")
        print("")
        
        # Step 1: Open all OAuth provider pages
        print("Step 1: Opening OAuth provider setup pages...")
        self.open_all_oauth_providers()
        
        # Step 2: Show setup instructions
        print("\nStep 2: Setup instructions displayed above")
        self.show_setup_instructions()
        
        # Step 3: Wait for user to complete setup
        input("\n⏳ Complete the OAuth app setup in your browser, then press Enter to continue...")
        
        # Step 4: Collect credentials
        print("\nStep 3: Collecting OAuth credentials...")
        self.collect_credentials()
        
        if not self.credentials:
            print("❌ No credentials collected. Setup incomplete.")
            return False
        
        # Step 5: Save all configurations
        print("\nStep 4: Saving configuration files...")
        self.save_to_env_file()
        self.create_supabase_config_script()
        self.create_test_script()
        self.save_config_json()
        
        # Step 6: Final instructions
        print("\n🎉 OAUTH SETUP COMPLETE!")
        print("=" * 30)
        print("Files created:")
        print("  ✅ .env - Environment variables")
        print("  ✅ configure-supabase-oauth.sh - Supabase setup guide")
        print("  ✅ test-oauth-setup.sh - Testing script")
        print("  ✅ oauth-setup-config.json - Complete configuration")
        print("")
        print("Next Steps:")
        print("1. Run ./configure-supabase-oauth.sh to see Supabase setup steps")
        print("2. Configure providers in Supabase dashboard")
        print("3. Run ./test-oauth-setup.sh to test the setup")
        print("4. Integrate OAuth into your application")
        
        return True

if __name__ == "__main__":
    executor = OAuthExecutor()
    success = executor.run_complete_setup()
    exit(0 if success else 1)
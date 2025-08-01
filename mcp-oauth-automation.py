#!/usr/bin/env python3
"""
MCP-based OAuth Setup Automation for reCONTACT
Uses available MCP tools for browser automation
"""

import time
import json
import os
import subprocess
from datetime import datetime

class MCPOAuthAutomator:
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

    def open_oauth_pages(self):
        """Open all OAuth provider setup pages"""
        urls = {
            "google": "https://console.cloud.google.com/apis/credentials",
            "github": "https://github.com/settings/developers",
            "linkedin": "https://www.linkedin.com/developers/apps"
        }
        
        print("🚀 Opening OAuth provider setup pages...")
        
        for provider, url in urls.items():
            print(f"Opening {provider.title()}...")
            try:
                subprocess.run(['xdg-open', url], check=True)
                time.sleep(2)
            except subprocess.CalledProcessError:
                print(f"Failed to open {provider} URL: {url}")
                print("Please open manually")

    def collect_credentials_interactive(self):
        """Collect OAuth credentials interactively"""
        print("\n📋 OAuth Credential Collection")
        print("=" * 40)
        
        providers = ["google", "github", "linkedin"]
        
        for provider in providers:
            print(f"\n{provider.upper()} OAuth Setup")
            print("-" * 30)
            
            print(f"Configuration for {provider}:")
            print(f"  Name: {self.config['project_name']}")
            print(f"  Homepage: {self.config['homepage_url']}")
            print(f"  Description: {self.config['description']}")
            print(f"  Callback URL: {self.config['callback_url']}")
            print()
            
            client_id = input(f"Enter {provider} Client ID: ").strip()
            client_secret = input(f"Enter {provider} Client Secret: ").strip()
            
            if client_id and client_secret:
                self.credentials[provider] = {
                    "client_id": client_id,
                    "client_secret": client_secret
                }
                print(f"✅ {provider} credentials saved")
            else:
                print(f"⚠️  {provider} credentials skipped")

    def generate_supabase_instructions(self):
        """Generate Supabase configuration instructions"""
        dashboard_url = f"https://supabase.com/dashboard/project/{self.config['supabase_project_id']}/auth/providers"
        
        instructions = f"""
🔧 SUPABASE OAUTH CONFIGURATION INSTRUCTIONS
============================================

1. Open Supabase Dashboard:
   {dashboard_url}

2. Configure OAuth Providers:

"""
        
        for provider, creds in self.credentials.items():
            instructions += f"""
   {provider.upper()}:
   - Enable {provider.title()} provider
   - Client ID: {creds['client_id']}
   - Client Secret: {creds['client_secret']}
   - Save configuration
"""
        
        instructions += f"""
3. URL Configuration:
   - Site URL: {self.config['homepage_url']}
   - Redirect URLs: {self.config['callback_url']}

4. Test Authentication:
   {self.config['supabase_url']}/auth/v1/authorize?provider=google&redirect_to={self.config['homepage_url']}/auth/callback
"""
        
        return instructions

    def save_credentials(self):
        """Save credentials to environment files"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save to .env format
        env_content = f"""# OAuth Credentials - Generated {datetime.now()}
# Supabase Project: {self.config['supabase_project_id']}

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
CALLBACK_URL={self.config['callback_url']}
"""
        
        # Save to file
        env_file = f'/home/tabs/Documents/reCONTACT/oauth-credentials-{timestamp}.env'
        with open(env_file, 'w') as f:
            f.write(env_content)
        
        # Also save to main .env file if it exists
        if os.path.exists('/home/tabs/Documents/reCONTACT/.env'):
            backup_file = f'/home/tabs/Documents/reCONTACT/.env.backup.{timestamp}'
            subprocess.run(['cp', '/home/tabs/Documents/reCONTACT/.env', backup_file])
            print(f"📄 Backed up existing .env to {backup_file}")
        
        with open('/home/tabs/Documents/reCONTACT/.env', 'a') as f:
            f.write(f"\n# OAuth Credentials - Added {datetime.now()}\n")
            f.write(env_content)
        
        print(f"💾 Credentials saved to:")
        print(f"  - {env_file}")
        print(f"  - /home/tabs/Documents/reCONTACT/.env")

    def save_json_credentials(self):
        """Save credentials to JSON format"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        json_data = {
            "project_config": self.config,
            "oauth_credentials": self.credentials,
            "generated_at": datetime.now().isoformat(),
            "supabase_dashboard": f"https://supabase.com/dashboard/project/{self.config['supabase_project_id']}/auth/providers"
        }
        
        json_file = f'/home/tabs/Documents/reCONTACT/oauth-setup-{timestamp}.json'
        with open(json_file, 'w') as f:
            json.dump(json_data, f, indent=2)
        
        print(f"📋 Configuration saved to: {json_file}")

    def create_verification_script(self):
        """Create a script to verify OAuth setup"""
        verification_script = f"""#!/bin/bash
# OAuth Verification Script - Generated {datetime.now()}

echo "🧪 Testing OAuth Configuration"
echo "============================="

# Test Supabase connection
echo "Testing Supabase connection..."
curl -s "{self.config['supabase_url']}/rest/v1/" \\
  -H "apikey: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InlkenNwa2NobXBmbXlvZnJnd3F6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM2OTM2MDIsImV4cCI6MjA2OTI2OTYwMn0.6iwyyPaykqDu90ZnHdPWDR62bGyyfvjd1gS1lW8Hu_E" \\
  | jq . || echo "❌ Supabase connection failed"

echo ""
echo "OAuth Provider URLs to test:"
"""
        
        for provider in self.credentials.keys():
            verification_script += f"""echo "  {provider.title()}: {self.config['supabase_url']}/auth/v1/authorize?provider={provider}&redirect_to={self.config['homepage_url']}/auth/callback"
"""
        
        verification_script += """
echo ""
echo "Manual verification steps:"
echo "1. Open each OAuth URL in browser"
echo "2. Complete authentication flow"
echo "3. Verify redirect to callback URL"
echo "4. Check Supabase Auth logs"
"""
        
        script_file = '/home/tabs/Documents/reCONTACT/verify-oauth-setup.sh'
        with open(script_file, 'w') as f:
            f.write(verification_script)
        
        os.chmod(script_file, 0o755)
        print(f"🧪 Verification script created: {script_file}")

    def run_automation(self):
        """Run the complete OAuth setup process"""
        print("🚀 OAuth Setup Automation for reCONTACT")
        print("=" * 50)
        print(f"Project: {self.config['project_name']}")
        print(f"Supabase: {self.config['supabase_url']}")
        print(f"Callback: {self.config['callback_url']}")
        print()
        
        # Step 1: Open OAuth pages
        self.open_oauth_pages()
        print("✅ OAuth provider pages opened")
        
        # Step 2: Wait for user to set up applications
        input("\nPress Enter after you've created the OAuth applications...")
        
        # Step 3: Collect credentials
        self.collect_credentials_interactive()
        
        if not self.credentials:
            print("❌ No credentials collected. Exiting...")
            return False
        
        # Step 4: Generate Supabase instructions
        instructions = self.generate_supabase_instructions()
        print(instructions)
        
        # Step 5: Save credentials
        self.save_credentials()
        self.save_json_credentials()
        
        # Step 6: Create verification script
        self.create_verification_script()
        
        print("\n🎉 OAuth Setup Automation Complete!")
        print("=" * 40)
        print("Next Steps:")
        print("1. Follow the Supabase configuration instructions above")
        print("2. Run verification script: ./verify-oauth-setup.sh")
        print("3. Test authentication flows in your application")
        
        return True

if __name__ == "__main__":
    automator = MCPOAuthAutomator()
    success = automator.run_automation()
    exit(0 if success else 1)
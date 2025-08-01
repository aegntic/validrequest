#!/usr/bin/env python3
"""
Supabase OAuth Configurator
Automates the configuration of OAuth providers in Supabase dashboard
"""

import json
import time
import webbrowser
from datetime import datetime

class SupabaseOAuthConfigurator:
    def __init__(self):
        self.config_file = '/home/tabs/Documents/reCONTACT/oauth-setup-config.json'
        self.load_config()
        
    def load_config(self):
        """Load OAuth configuration from JSON file"""
        try:
            with open(self.config_file, 'r') as f:
                data = json.load(f)
                self.project_config = data['project_config']
                self.oauth_providers = data['oauth_providers']
                print(f"✅ Loaded configuration for {len(self.oauth_providers)} OAuth providers")
        except FileNotFoundError:
            print("❌ OAuth configuration file not found. Run execute-oauth-setup.py first.")
            exit(1)
        except Exception as e:
            print(f"❌ Error loading configuration: {e}")
            exit(1)

    def open_supabase_dashboard(self):
        """Open Supabase authentication providers page"""
        providers_url = f"https://supabase.com/dashboard/project/{self.project_config['supabase_project_id']}/auth/providers"
        url_config_url = f"https://supabase.com/dashboard/project/{self.project_config['supabase_project_id']}/auth/url-configuration"
        
        print("🌐 Opening Supabase Dashboard pages...")
        print(f"Providers: {providers_url}")
        print(f"URL Config: {url_config_url}")
        
        webbrowser.open(providers_url)
        time.sleep(2)
        webbrowser.open(url_config_url)
        
        return providers_url, url_config_url

    def display_configuration_guide(self):
        """Display detailed Supabase configuration instructions"""
        print("\n🔧 SUPABASE OAUTH CONFIGURATION GUIDE")
        print("=" * 50)
        print(f"Project ID: {self.project_config['supabase_project_id']}")
        print(f"Project URL: {self.project_config['supabase_url']}")
        print()
        
        print("📋 STEP 1: Configure OAuth Providers")
        print("Navigate to: Authentication > Providers")
        print()
        
        for provider, creds in self.oauth_providers.items():
            print(f"🔸 {provider.upper()} Provider Configuration:")
            print(f"   1. Find '{provider.title()}' in the provider list")
            print(f"   2. Toggle 'Enable' to ON")
            print(f"   3. Client ID: {creds['client_id']}")
            print(f"   4. Client Secret: {creds['client_secret']}")
            print(f"   5. Click 'Save'")
            print()
        
        print("📋 STEP 2: Configure URL Settings")
        print("Navigate to: Authentication > URL Configuration")
        print(f"   1. Site URL: {self.project_config['homepage_url']}")
        print(f"   2. Redirect URLs: {self.project_config['callback_url']}")
        print("   3. Click 'Save'")
        print()
        
        print("📋 STEP 3: Test OAuth Flows")
        print("Use these URLs to test each provider:")
        for provider in self.oauth_providers.keys():
            test_url = f"{self.project_config['supabase_url']}/auth/v1/authorize?provider={provider}&redirect_to={self.project_config['homepage_url']}/auth/callback"
            print(f"   {provider.title()}: {test_url}")
        print()

    def create_supabase_config_json(self):
        """Create a JSON file with Supabase configuration"""
        supabase_config = {
            "project_info": {
                "project_id": self.project_config['supabase_project_id'],
                "project_url": self.project_config['supabase_url'],
                "dashboard_url": f"https://supabase.com/dashboard/project/{self.project_config['supabase_project_id']}"
            },
            "url_configuration": {
                "site_url": self.project_config['homepage_url'],
                "redirect_urls": [self.project_config['callback_url']]
            },
            "oauth_providers": {},
            "test_urls": {},
            "configuration_timestamp": datetime.now().isoformat()
        }
        
        # Add provider configurations
        for provider, creds in self.oauth_providers.items():
            supabase_config["oauth_providers"][provider] = {
                "enabled": True,
                "client_id": creds['client_id'],
                "client_secret": creds['client_secret']
            }
            
            # Add test URLs
            supabase_config["test_urls"][provider] = f"{self.project_config['supabase_url']}/auth/v1/authorize?provider={provider}&redirect_to={self.project_config['homepage_url']}/auth/callback"
        
        # Save configuration
        config_filename = f"supabase-oauth-config-{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(config_filename, 'w') as f:
            json.dump(supabase_config, f, indent=2)
        
        print(f"💾 Supabase configuration saved to: {config_filename}")
        return config_filename

    def create_test_script(self):
        """Create a comprehensive testing script"""
        test_script = f"""#!/bin/bash
# Supabase OAuth Testing Script
# Generated: {datetime.now()}

echo "🧪 Testing Supabase OAuth Configuration"
echo "======================================="
echo "Project: {self.project_config['supabase_project_id']}"
echo "URL: {self.project_config['supabase_url']}"
echo ""

# Test Supabase connectivity
echo "Testing Supabase API connectivity..."
curl -s "{self.project_config['supabase_url']}/rest/v1/" \\
  -H "apikey: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InlkenNwa2NobXBmbXlvZnJnd3F6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM2OTM2MDIsImV4cCI6MjA2OTI2OTYwMn0.6iwyyPaykqDu90ZnHdPWDR62bGyyfvjd1gS1lW8Hu_E" \\
  | jq .

echo ""
echo "OAuth Provider Test URLs:"
echo "========================="
"""
        
        for provider, creds in self.oauth_providers.items():
            test_url = f"{self.project_config['supabase_url']}/auth/v1/authorize?provider={provider}&redirect_to={self.project_config['homepage_url']}/auth/callback"
            test_script += f"""
echo "{provider.title()} OAuth Test:"
echo "  URL: {test_url}"
echo "  Client ID: {creds['client_id'][:20]}..."
echo ""
"""
        
        test_script += f"""
echo "Manual Testing Instructions:"
echo "=========================="
echo "1. Open each test URL in a new browser tab"
echo "2. Complete the OAuth authentication flow"
echo "3. Verify successful redirect to callback URL"
echo "4. Check Supabase Authentication logs for any errors"
echo "5. Verify user data is created in Supabase Auth tables"
echo ""

echo "Supabase Dashboard Links:"
echo "========================"
echo "Auth Providers: https://supabase.com/dashboard/project/{self.project_config['supabase_project_id']}/auth/providers"
echo "Auth Users: https://supabase.com/dashboard/project/{self.project_config['supabase_project_id']}/auth/users"
echo "Auth Logs: https://supabase.com/dashboard/project/{self.project_config['supabase_project_id']}/logs/auth-logs"
"""
        
        script_filename = 'test-supabase-oauth.sh'
        with open(script_filename, 'w') as f:
            f.write(test_script)
        
        import os
        os.chmod(script_filename, 0o755)
        print(f"🧪 Test script created: {script_filename}")
        return script_filename

    def run_configuration(self):
        """Run the complete Supabase OAuth configuration process"""
        print("🚀 SUPABASE OAUTH CONFIGURATION")
        print("=" * 40)
        print(f"Project: {self.project_config['project_name']}")
        print(f"Providers: {', '.join(self.oauth_providers.keys())}")
        print()
        
        # Step 1: Open Supabase dashboard
        print("Step 1: Opening Supabase Dashboard...")
        providers_url, url_config_url = self.open_supabase_dashboard()
        
        # Step 2: Display configuration guide
        print("\nStep 2: Configuration Guide")
        self.display_configuration_guide()
        
        # Step 3: Create configuration files
        print("Step 3: Creating configuration files...")
        config_file = self.create_supabase_config_json()
        test_script = self.create_test_script()
        
        # Step 4: Wait for user confirmation
        print("\n⏳ Complete the Supabase OAuth configuration in your browser...")
        input("Press Enter when you've finished configuring all providers...")
        
        # Step 5: Final instructions
        print("\n🎉 SUPABASE OAUTH CONFIGURATION COMPLETE!")
        print("=" * 45)
        print("Files created:")
        print(f"  ✅ {config_file} - Complete Supabase configuration")
        print(f"  ✅ {test_script} - OAuth testing script")
        print()
        print("Next Steps:")
        print(f"1. Run ./{test_script} to test OAuth flows")
        print("2. Verify all providers work correctly")
        print("3. Integrate OAuth into your application")
        print("4. Monitor Supabase Auth logs for any issues")
        print()
        print("Dashboard URLs:")
        print(f"  📊 Providers: {providers_url}")
        print(f"  🔗 URL Config: {url_config_url}")
        print(f"  👥 Auth Users: https://supabase.com/dashboard/project/{self.project_config['supabase_project_id']}/auth/users")
        
        return True

if __name__ == "__main__":
    configurator = SupabaseOAuthConfigurator()
    success = configurator.run_configuration()
    exit(0 if success else 1)
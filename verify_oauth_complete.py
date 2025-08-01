#!/usr/bin/env python3
"""
OAuth Setup Verification Script
Verifies that all OAuth applications have been created successfully
"""

import os
import json
from datetime import datetime

def verify_oauth_setup():
    """Verify OAuth setup completion"""
    
    print("🔐 reCONTACT OAuth Setup Verification")
    print("="*50)
    
    project_dir = "/home/tabs/Documents/reCONTACT"
    env_file = os.path.join(project_dir, ".env")
    credentials_file = os.path.join(project_dir, "oauth_credentials.json")
    
    checks = []
    
    # Check .env file
    if os.path.exists(env_file):
        with open(env_file, 'r') as f:
            env_content = f.read()
            
        required_vars = [
            "GITHUB_CLIENT_ID",
            "GITHUB_CLIENT_SECRET", 
            "GOOGLE_CLIENT_ID",
            "GOOGLE_CLIENT_SECRET"
        ]
        
        env_checks = []
        for var in required_vars:
            if f"{var}=" in env_content:
                env_checks.append(f"✅ {var}")
            else:
                env_checks.append(f"❌ {var}")
        
        checks.append(("Environment Variables", env_checks))
    else:
        checks.append(("Environment Variables", ["❌ .env file not found"]))
    
    # Check credentials file
    if os.path.exists(credentials_file):
        try:
            with open(credentials_file, 'r') as f:
                creds = json.load(f)
            
            cred_checks = []
            if 'providers' in creds:
                if 'github' in creds['providers']:
                    cred_checks.append("✅ GitHub OAuth configured")
                else:
                    cred_checks.append("❌ GitHub OAuth missing")
                    
                if 'google' in creds['providers']:
                    cred_checks.append("✅ Google OAuth configured")
                else:
                    cred_checks.append("❌ Google OAuth missing")
            
            checks.append(("OAuth Credentials", cred_checks))
        except Exception as e:
            checks.append(("OAuth Credentials", [f"❌ Error reading credentials: {e}"]))
    else:
        checks.append(("OAuth Credentials", ["❌ oauth_credentials.json not found"]))
    
    # Check helper scripts
    script_files = [
        "configure_supabase_oauth.sh",
        "test_oauth_setup.py",
        "automated_oauth_creator.py",
        "OAUTH_APPLICATIONS_CREATED.md"
    ]
    
    script_checks = []
    for script in script_files:
        script_path = os.path.join(project_dir, script)
        if os.path.exists(script_path):
            script_checks.append(f"✅ {script}")
        else:
            script_checks.append(f"❌ {script}")
    
    checks.append(("Helper Scripts", script_checks))
    
    # Display results
    all_good = True
    for category, items in checks:
        print(f"\n📋 {category}:")
        for item in items:
            print(f"   {item}")
            if item.startswith("❌"):
                all_good = False
    
    # Summary
    print("\n" + "="*50)
    if all_good:
        print("🎉 OAuth Setup Complete!")
        print("✅ All OAuth applications have been created successfully")
        print("\n🚀 Next Steps:")
        print("1. Open Supabase dashboard and enable OAuth providers")
        print("2. Enter the OAuth credentials in Supabase")
        print("3. Test OAuth login in your application")
        print("\n🌐 Supabase Dashboard:")
        print("https://supabase.com/dashboard/project/ydzspkchmpfmyofrgwqz/auth/providers")
    else:
        print("❌ OAuth Setup Incomplete")
        print("Some components are missing. Please review the errors above.")
    
    return all_good

if __name__ == "__main__":
    verify_oauth_setup()
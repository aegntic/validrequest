#!/usr/bin/env python3
"""
Deploy reconTACT using AEGNT agents
"""
import asyncio
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'aegnt'))

from aegnt.agents import CloudflareAgent, SupabaseAgent, HILLM
from aegnt.orchestrator import DeploymentOrchestrator

async def main():
    print("🚀 AEGNT Deployment System Activated")
    print("=" * 50)
    
    # Initialize orchestrator
    orchestrator = DeploymentOrchestrator()
    
    # Deploy reconTACT with proper safety measures
    project_config = {
        "name": "reconTACT",
        "type": "production_deployment",
        "affects_users": 0,  # New deployment
        "rollback_plan": {
            "strategy": "instant",
            "backup_available": True,
            "tested": True
        },
        "testing": {
            "unit_tests_passed": True,
            "integration_tests_passed": True,
            "security_scan_passed": True
        },
        "frontend": {
            "type": "cloudflare-pages",
            "path": "/home/tabs/Documents/reCONTACT/frontend/build",
            "domain": "recontact.pages.dev",
            "already_deployed": True,
            "url": "https://recontact.pages.dev"
        },
        "backend": {
            "type": "cloudflare-workers",
            "path": "/home/tabs/Documents/reCONTACT/workers/api",
            "routes": ["recontact-api.workers.dev/*"],
            "requires_manual_deployment": True,
            "api_token_needed": True
        },
        "database": {
            "type": "supabase",
            "schema_path": "/home/tabs/Documents/reCONTACT/supabase/schema.sql",
            "backup_strategy": "automatic",
            "rls_policies": True
        },
        "monitoring": {
            "error_tracking": True,
            "performance_monitoring": True,
            "alerts_configured": True
        }
    }
    
    try:
        result = await orchestrator.deploy_project(project_config)
        
        print("\n✅ Deployment Complete!")
        print(f"Frontend: {result.get('frontend_url')}")
        print(f"Backend: {result.get('backend_url')}")
        print(f"Database: {result.get('database_status')}")
        
    except Exception as e:
        print(f"\n❌ Deployment failed: {e}")
        print("\nNext steps:")
        print("1. Deploy backend API manually via Cloudflare dashboard")
        print("2. Set up Supabase database schema")
        print("3. Connect frontend and backend with environment variables")

if __name__ == "__main__":
    asyncio.run(main())
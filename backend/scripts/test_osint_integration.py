#!/usr/bin/env python3
"""
Test script to demonstrate OSINT integration capabilities
"""
import asyncio
import json
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from app.services.osint_engine_v2 import osint_engine_v2


async def test_name_search():
    """Test searching by name"""
    print("\n=== Testing Name Search ===")
    result = await osint_engine_v2.aggregate_results(
        query="John Doe",
        deep_search=False
    )
    
    print(f"Query: {result['query']}")
    print(f"Query Type: {result['query_type']}")
    print(f"Email Addresses Found: {len(result['email_addresses'])}")
    if result['email_addresses']:
        print("Sample emails:", result['email_addresses'][:5])
    print(f"Social Profiles Found: {len(result['social_profiles'])}")
    print(f"Confidence Score: {result['confidence_score']:.2f}")
    print(f"Sources Used: {', '.join(result['sources_used'])}")
    print(f"Sources Failed: {', '.join(result['sources_failed'])}")


async def test_email_search():
    """Test searching by email"""
    print("\n=== Testing Email Search ===")
    result = await osint_engine_v2.aggregate_results(
        query="john.doe@example.com",
        deep_search=True
    )
    
    print(f"Query: {result['query']}")
    print(f"Query Type: {result['query_type']}")
    print(f"Related Emails: {len(result['email_addresses'])}")
    print(f"Websites Found: {len(result['websites'])}")
    if result['websites']:
        print("Sample websites:", result['websites'][:5])
    print(f"Social Profiles: {list(result['social_profiles'].keys())}")
    print(f"Confidence Score: {result['confidence_score']:.2f}")
    
    # Show email validation if available
    if "email_validation" in result.get("additional_info", {}):
        validation = result["additional_info"]["email_validation"]
        print(f"Email Validation: MX={validation.get('mx_valid')}, Deliverable={validation.get('deliverable')}")


async def test_linkedin_search():
    """Test searching by LinkedIn URL"""
    print("\n=== Testing LinkedIn Search ===")
    result = await osint_engine_v2.aggregate_results(
        query="https://linkedin.com/in/john-doe-12345",
        deep_search=False
    )
    
    print(f"Query: {result['query']}")
    print(f"Query Type: {result['query_type']}")
    print(f"Email Addresses Generated: {len(result['email_addresses'])}")
    print(f"Social Profiles Found: {len(result['social_profiles'])}")
    print(f"Confidence Score: {result['confidence_score']:.2f}")


async def main():
    """Run all tests"""
    print("OSINT Integration Test Suite")
    print("=" * 50)
    
    try:
        # Test different search types
        await test_name_search()
        await asyncio.sleep(1)  # Brief pause between tests
        
        await test_email_search()
        await asyncio.sleep(1)
        
        await test_linkedin_search()
        
        print("\n" + "=" * 50)
        print("All tests completed!")
        
    except Exception as e:
        print(f"\nError during testing: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
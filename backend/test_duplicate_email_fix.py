#!/usr/bin/env python3
"""
Test script to verify the duplicate email registration fix.
This tests that the API returns a proper 400 error instead of 500.
"""
import asyncio
import httpx
import json

# Test configuration
API_BASE_URL = "http://localhost:8000"
REGISTER_ENDPOINT = f"{API_BASE_URL}/api/v1/auth/register"

async def test_duplicate_email_registration():
    """Test that duplicate email registration returns 400 error."""
    
    # Test user data
    user_data = {
        "email": "test_duplicate@example.com",
        "username": "test_duplicate_user",
        "full_name": "Test Duplicate User",
        "password": "SecurePassword123!"
    }
    
    async with httpx.AsyncClient() as client:
        print("1. Testing initial registration...")
        # First registration should succeed
        response1 = await client.post(REGISTER_ENDPOINT, json=user_data)
        print(f"   Status: {response1.status_code}")
        print(f"   Response: {response1.json()}")
        
        if response1.status_code == 200:
            print("   ✓ Initial registration successful")
        else:
            print("   ✗ Initial registration failed")
            return
        
        print("\n2. Testing duplicate email registration...")
        # Change username but keep same email
        user_data["username"] = "different_username"
        
        # Second registration with same email should fail with 400
        response2 = await client.post(REGISTER_ENDPOINT, json=user_data)
        print(f"   Status: {response2.status_code}")
        print(f"   Response: {response2.json()}")
        
        if response2.status_code == 400:
            detail = response2.json().get("detail", "")
            if "Email already registered" in detail or "Email or username already registered" in detail:
                print("   ✓ Duplicate email properly rejected with 400 error")
                print("   ✓ Error message:", detail)
            else:
                print("   ⚠ Got 400 error but unexpected message:", detail)
        elif response2.status_code == 500:
            print("   ✗ Got 500 error - IntegrityError not properly handled!")
            print("   Error details:", response2.json())
        else:
            print(f"   ⚠ Unexpected status code: {response2.status_code}")
        
        print("\n3. Testing duplicate username registration...")
        # Now test duplicate username with different email
        user_data["email"] = "different_email@example.com"
        user_data["username"] = "test_duplicate_user"  # Original username
        
        response3 = await client.post(REGISTER_ENDPOINT, json=user_data)
        print(f"   Status: {response3.status_code}")
        print(f"   Response: {response3.json()}")
        
        if response3.status_code == 400:
            detail = response3.json().get("detail", "")
            if "Username already taken" in detail or "Email or username already registered" in detail:
                print("   ✓ Duplicate username properly rejected with 400 error")
                print("   ✓ Error message:", detail)
            else:
                print("   ⚠ Got 400 error but unexpected message:", detail)
        elif response3.status_code == 500:
            print("   ✗ Got 500 error - IntegrityError not properly handled!")
            print("   Error details:", response3.json())
        else:
            print(f"   ⚠ Unexpected status code: {response3.status_code}")

if __name__ == "__main__":
    print("Testing duplicate email registration fix...\n")
    print("Make sure the backend is running at http://localhost:8000")
    print("=" * 50)
    asyncio.run(test_duplicate_email_registration())
    print("\n" + "=" * 50)
    print("Test complete!")
#!/usr/bin/env python3
"""
Test script for Advanced Features Sprint 2
Tests WebSocket enhancements, Export functionality, and Logging system
"""

import asyncio
import aiohttp
import json
import sys
from datetime import datetime

# Test configuration
BASE_URL = "http://localhost:8000"
WS_URL = "ws://localhost:8000/api/v1/ws"
API_BASE = f"{BASE_URL}/api/v1"

# Test credentials (update these based on your setup)
TEST_USER = {
    "email": "test@example.com",
    "password": "testpassword123"
}


async def test_websocket_features():
    """Test enhanced WebSocket functionality"""
    print("\n=== Testing WebSocket Features ===")
    
    async with aiohttp.ClientSession() as session:
        # First, get auth token
        async with session.post(f"{API_BASE}/auth/login", json=TEST_USER) as resp:
            if resp.status != 200:
                print(f"❌ Login failed: {await resp.text()}")
                return
            auth_data = await resp.json()
            token = auth_data.get("access_token")
            print(f"✅ Authentication successful")
        
        # Connect to WebSocket
        headers = {"Authorization": f"Bearer {token}"}
        async with session.ws_connect(f"{WS_URL}?token={token}") as ws:
            print("✅ WebSocket connected")
            
            # Test 1: Connection established message
            msg = await ws.receive()
            data = json.loads(msg.data)
            if data.get("type") == "connection_established":
                print(f"✅ Received connection confirmation: {data}")
            
            # Test 2: Join room
            await ws.send_json({
                "type": "join_room",
                "room_id": "test_room_123"
            })
            
            msg = await ws.receive()
            data = json.loads(msg.data)
            if data.get("type") == "room_joined":
                print(f"✅ Successfully joined room: {data}")
            
            # Test 3: Subscribe to search with progress tracking
            search_id = "test_search_123"
            await ws.send_json({
                "type": "subscribe",
                "search_id": search_id
            })
            
            # Should receive room join confirmation
            msg = await ws.receive()
            data = json.loads(msg.data)
            print(f"✅ Subscription response: {data}")
            
            # Test 4: Ping/Pong
            await ws.send_json({"type": "ping"})
            msg = await ws.receive()
            data = json.loads(msg.data)
            if data.get("type") == "pong":
                print(f"✅ Ping/Pong working: {data}")
            
            # Test 5: Unsubscribe
            await ws.send_json({
                "type": "unsubscribe",
                "search_id": search_id
            })
            
            msg = await ws.receive()
            data = json.loads(msg.data)
            if data.get("type") == "unsubscribed":
                print(f"✅ Successfully unsubscribed: {data}")
            
            # Test 6: Invalid message
            await ws.send_json({
                "type": "invalid_type"
            })
            
            msg = await ws.receive()
            data = json.loads(msg.data)
            if data.get("type") == "error":
                print(f"✅ Error handling working: {data}")
            
            await ws.close()
            print("✅ WebSocket tests completed")


async def test_export_features():
    """Test CSV/JSON export functionality"""
    print("\n=== Testing Export Features ===")
    
    async with aiohttp.ClientSession() as session:
        # Login
        async with session.post(f"{API_BASE}/auth/login", json=TEST_USER) as resp:
            auth_data = await resp.json()
            token = auth_data.get("access_token")
            headers = {"Authorization": f"Bearer {token}"}
        
        # Create a test search first
        search_data = {
            "query": "john.doe@example.com",
            "sources": ["theharvester", "sherlock"]
        }
        
        async with session.post(f"{API_BASE}/search", json=search_data, headers=headers) as resp:
            if resp.status == 200:
                result = await resp.json()
                search_id = result.get("search_id")
                print(f"✅ Created test search: {search_id}")
                
                # Wait a bit for processing
                await asyncio.sleep(2)
                
                # Test JSON export
                async with session.get(f"{API_BASE}/export/json/{search_id}", headers=headers) as resp:
                    if resp.status == 200:
                        content = await resp.text()
                        print(f"✅ JSON export successful - Size: {len(content)} bytes")
                        print(f"   Headers: {dict(resp.headers)}")
                    else:
                        print(f"❌ JSON export failed: {resp.status}")
                
                # Test CSV export
                async with session.get(f"{API_BASE}/export/csv/{search_id}", headers=headers) as resp:
                    if resp.status == 200:
                        content = await resp.text()
                        print(f"✅ CSV export successful - Size: {len(content)} bytes")
                        # Show first few lines
                        lines = content.split('\n')[:3]
                        for line in lines:
                            print(f"   {line[:80]}...")
                    else:
                        print(f"❌ CSV export failed: {resp.status}")
                
                # Test bulk export
                export_data = {
                    "search_ids": [search_id],
                    "format": "json",
                    "include_metadata": True
                }
                
                async with session.post(f"{API_BASE}/export/bulk", json=export_data, headers=headers) as resp:
                    if resp.status == 200:
                        content = await resp.text()
                        print(f"✅ Bulk export successful - Size: {len(content)} bytes")
                    else:
                        print(f"❌ Bulk export failed: {resp.status}")
            else:
                print(f"❌ Failed to create test search: {resp.status}")


async def test_logging_features():
    """Test logging system functionality"""
    print("\n=== Testing Logging Features ===")
    
    async with aiohttp.ClientSession() as session:
        # Test correlation ID propagation
        correlation_id = f"test-{datetime.utcnow().timestamp()}"
        headers = {"X-Correlation-ID": correlation_id}
        
        # Make a request with correlation ID
        async with session.get(f"{API_BASE}/health", headers=headers) as resp:
            if "X-Correlation-ID" in resp.headers:
                print(f"✅ Correlation ID returned in response: {resp.headers['X-Correlation-ID']}")
            else:
                print("❌ Correlation ID not found in response headers")
        
        # Test request with sensitive data (should be masked in logs)
        sensitive_data = {
            "email": "test@example.com",
            "password": "super_secret_password",
            "api_key": "sk-1234567890abcdef",
            "credit_card": "4111111111111111"
        }
        
        async with session.post(f"{API_BASE}/test-logging", json=sensitive_data, headers=headers) as resp:
            print(f"✅ Sensitive data request sent (check logs for masking)")
        
        # Test performance metrics by making multiple requests
        print("\n   Testing performance logging...")
        for i in range(5):
            start = datetime.utcnow()
            async with session.get(f"{API_BASE}/health") as resp:
                duration = (datetime.utcnow() - start).total_seconds() * 1000
                if "X-Process-Time" in resp.headers:
                    print(f"   Request {i+1}: {duration:.2f}ms (Server: {float(resp.headers['X-Process-Time'])*1000:.2f}ms)")
        
        print("\n✅ Logging tests completed - Check log files for structured output")


async def test_integration():
    """Test integration of all features"""
    print("\n=== Testing Feature Integration ===")
    
    async with aiohttp.ClientSession() as session:
        # Login
        async with session.post(f"{API_BASE}/auth/login", json=TEST_USER) as resp:
            auth_data = await resp.json()
            token = auth_data.get("access_token")
            headers = {"Authorization": f"Bearer {token}"}
        
        # Create search and monitor via WebSocket
        search_data = {
            "query": "integration.test@example.com",
            "sources": ["theharvester"]
        }
        
        # Connect WebSocket first
        async with session.ws_connect(f"{WS_URL}?token={token}") as ws:
            # Wait for connection
            msg = await ws.receive()
            
            # Create search
            async with session.post(f"{API_BASE}/search", json=search_data, headers=headers) as resp:
                result = await resp.json()
                search_id = result.get("search_id")
                print(f"✅ Created search: {search_id}")
            
            # Subscribe to search updates
            await ws.send_json({
                "type": "subscribe",
                "search_id": search_id
            })
            
            # Collect progress updates
            updates = []
            timeout = 30  # 30 second timeout
            start_time = asyncio.get_event_loop().time()
            
            while asyncio.get_event_loop().time() - start_time < timeout:
                try:
                    msg = await asyncio.wait_for(ws.receive(), timeout=1.0)
                    data = json.loads(msg.data)
                    updates.append(data)
                    
                    print(f"   Received: {data.get('type')} - Progress: {data.get('progress_percentage', 'N/A')}%")
                    
                    if data.get("type") == "search_complete":
                        print(f"✅ Search completed with status: {data.get('status')}")
                        break
                except asyncio.TimeoutError:
                    continue
            
            # Export the completed search
            if search_id:
                async with session.get(f"{API_BASE}/export/json/{search_id}", headers=headers) as resp:
                    if resp.status == 200:
                        print(f"✅ Exported search results successfully")
            
            await ws.close()
        
        print("\n✅ Integration test completed")


async def main():
    """Run all tests"""
    print("=" * 60)
    print("Advanced Features Test Suite - g00gle-me Sprint 2")
    print("=" * 60)
    
    try:
        # Test individual features
        await test_websocket_features()
        await test_export_features()
        await test_logging_features()
        
        # Test integration
        await test_integration()
        
        print("\n" + "=" * 60)
        print("✅ All tests completed!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Test suite failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
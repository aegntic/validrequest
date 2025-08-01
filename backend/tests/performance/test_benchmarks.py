"""
Performance benchmark tests for RECONTACTICAL backend.
"""
import pytest
import asyncio
import time
from statistics import mean, stdev
from concurrent.futures import ThreadPoolExecutor
import httpx

from app.services.osint_engine import OSINTEngine


class TestPerformanceBenchmarks:
    """Performance benchmark tests."""
    
    @pytest.mark.asyncio
    async def test_osint_engine_query_detection_performance(self):
        """Benchmark query type detection performance."""
        engine = OSINTEngine()
        
        test_queries = [
            "john.doe@example.com",
            "+1234567890",
            "John Doe",
            "https://linkedin.com/in/johndoe",
            "username123",
            "test@example.com",
            "555-123-4567",
            "Jane Smith",
            "testuser",
            "invalid!@#$"
        ] * 100  # 1000 queries
        
        start_time = time.time()
        
        for query in test_queries:
            await engine.detect_query_type(query)
        
        end_time = time.time()
        total_time = end_time - start_time
        avg_time = total_time / len(test_queries)
        
        print(f"\nQuery Detection Performance:")
        print(f"Total queries: {len(test_queries)}")
        print(f"Total time: {total_time:.3f}s")
        print(f"Average per query: {avg_time*1000:.3f}ms")
        print(f"Queries per second: {len(test_queries)/total_time:.0f}")
        
        # Performance assertion - should process at least 1000 queries/second
        assert len(test_queries) / total_time > 1000
    
    @pytest.mark.asyncio
    async def test_email_permutation_performance(self):
        """Benchmark email permutation generation."""
        engine = OSINTEngine()
        
        names = [
            "John Doe",
            "Jane Smith",
            "Robert Johnson",
            "Maria Garcia",
            "David Brown"
        ] * 20  # 100 names
        
        start_time = time.time()
        
        for name in names:
            await engine.generate_email_permutations(name)
        
        end_time = time.time()
        total_time = end_time - start_time
        avg_time = total_time / len(names)
        
        print(f"\nEmail Permutation Performance:")
        print(f"Total names: {len(names)}")
        print(f"Total time: {total_time:.3f}s")
        print(f"Average per name: {avg_time*1000:.3f}ms")
        
        # Should generate permutations in under 10ms per name
        assert avg_time < 0.01
    
    @pytest.mark.asyncio
    async def test_confidence_score_calculation_performance(self):
        """Benchmark confidence score calculation."""
        engine = OSINTEngine()
        
        # Create various result sets
        result_sets = []
        for i in range(1000):
            results = [
                {"source": f"source{j}", "emails": [f"test{j}@example.com"] * (j+1)}
                for j in range(i % 5 + 1)
            ]
            result_sets.append(results)
        
        start_time = time.time()
        
        for results in result_sets:
            engine._calculate_confidence_score(results)
        
        end_time = time.time()
        total_time = end_time - start_time
        avg_time = total_time / len(result_sets)
        
        print(f"\nConfidence Score Calculation Performance:")
        print(f"Total calculations: {len(result_sets)}")
        print(f"Total time: {total_time:.3f}s")
        print(f"Average per calculation: {avg_time*1000:.3f}ms")
        
        # Should calculate in under 1ms
        assert avg_time < 0.001
    
    @pytest.mark.asyncio
    async def test_api_endpoint_latency(self, client, auth_headers):
        """Benchmark API endpoint response times."""
        # Warm up
        await client.get("/api/v1/health")
        
        endpoints = [
            ("/api/v1/health", "GET", None),
            ("/api/v1/auth/me", "GET", None),
        ]
        
        results = {}
        
        for endpoint, method, data in endpoints:
            times = []
            
            for _ in range(50):
                start = time.time()
                
                if method == "GET":
                    response = await client.get(endpoint, headers=auth_headers)
                else:
                    response = await client.post(endpoint, json=data, headers=auth_headers)
                
                times.append((time.time() - start) * 1000)  # Convert to ms
                
                # All requests should succeed
                assert response.status_code in [200, 201]
            
            avg = mean(times)
            std = stdev(times) if len(times) > 1 else 0
            
            results[endpoint] = {
                "avg": avg,
                "min": min(times),
                "max": max(times),
                "std": std
            }
        
        print(f"\nAPI Endpoint Latency (50 requests each):")
        for endpoint, stats in results.items():
            print(f"\n{endpoint}:")
            print(f"  Average: {stats['avg']:.2f}ms")
            print(f"  Min: {stats['min']:.2f}ms")
            print(f"  Max: {stats['max']:.2f}ms")
            print(f"  Std Dev: {stats['std']:.2f}ms")
        
        # All endpoints should respond in under 100ms on average
        for endpoint, stats in results.items():
            assert stats['avg'] < 100
    
    @pytest.mark.asyncio
    async def test_concurrent_request_handling(self, client, auth_headers):
        """Test performance under concurrent load."""
        base_url = "http://test"
        
        async def make_request(session, i):
            start = time.time()
            response = await session.get(
                f"{base_url}/api/v1/health",
                headers=auth_headers
            )
            end = time.time()
            return {
                "status": response.status_code,
                "time": (end - start) * 1000,
                "request_id": i
            }
        
        # Test with different concurrency levels
        concurrency_levels = [10, 25, 50]
        
        for concurrent in concurrency_levels:
            async with httpx.AsyncClient(app=client.app, base_url=base_url) as session:
                start_time = time.time()
                
                tasks = [make_request(session, i) for i in range(concurrent)]
                results = await asyncio.gather(*tasks)
                
                total_time = time.time() - start_time
                
                successful = sum(1 for r in results if r["status"] == 200)
                response_times = [r["time"] for r in results]
                
                print(f"\nConcurrent Requests Test ({concurrent} concurrent):")
                print(f"  Total time: {total_time:.3f}s")
                print(f"  Successful: {successful}/{concurrent}")
                print(f"  Avg response time: {mean(response_times):.2f}ms")
                print(f"  Max response time: {max(response_times):.2f}ms")
                print(f"  Requests/second: {concurrent/total_time:.0f}")
                
                # All requests should succeed
                assert successful == concurrent
                # Average response time should be reasonable
                assert mean(response_times) < 200
    
    @pytest.mark.asyncio
    async def test_database_query_performance(self, db_session, test_user):
        """Benchmark database query performance."""
        from app.models.search import Search
        from sqlalchemy import select
        
        # Create test data
        searches = []
        for i in range(100):
            search = Search(
                search_id=f"perf_test_{i}",
                user_id=test_user.id,
                query=f"test{i}@example.com",
                query_type="email"
            )
            searches.append(search)
        
        # Benchmark insert
        start = time.time()
        db_session.add_all(searches)
        await db_session.commit()
        insert_time = time.time() - start
        
        # Benchmark select
        start = time.time()
        result = await db_session.execute(
            select(Search).where(Search.user_id == test_user.id)
        )
        all_searches = result.scalars().all()
        select_time = time.time() - start
        
        print(f"\nDatabase Performance:")
        print(f"  Insert 100 records: {insert_time:.3f}s")
        print(f"  Select 100 records: {select_time:.3f}s")
        
        # Should complete in reasonable time
        assert insert_time < 1.0
        assert select_time < 0.5
        assert len(all_searches) >= 100
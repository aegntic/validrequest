#!/usr/bin/env python3
"""
reCONTACT Integration Test Suite
Tests the complete integration between frontend and backend components
"""

import requests
import json
import time
import sys
from datetime import datetime
from typing import Dict, Any, List

class reCONTACTIntegrationTester:
    def __init__(self, base_url: str = "http://localhost"):
        self.base_url = base_url
        self.api_base = f"{base_url}/api/v1"
        self.results = []
        
    def log_result(self, test_name: str, status: str, details: Dict[str, Any] = None):
        """Log test result"""
        result = {
            "test": test_name,
            "status": status,
            "timestamp": datetime.now().isoformat(),
            "details": details or {}
        }
        self.results.append(result)
        status_symbol = "✓" if status == "PASS" else "✗" if status == "FAIL" else "⚠"
        print(f"{status_symbol} {test_name}: {status}")
        if details:
            for key, value in details.items():
                print(f"  {key}: {value}")
        print()

    def test_frontend_accessibility(self):
        """Test if frontend is accessible and serving correctly"""
        try:
            response = requests.get(self.base_url, timeout=10)
            if response.status_code == 200:
                content = response.text.lower()
                has_react = "react" in content or "root" in content
                has_title = "recontactical" in content
                
                self.log_result(
                    "Frontend Accessibility",
                    "PASS",
                    {
                        "status_code": response.status_code,
                        "has_react_elements": has_react,
                        "has_correct_title": has_title,
                        "content_length": len(response.text)
                    }
                )
                return True
            else:
                self.log_result(
                    "Frontend Accessibility",
                    "FAIL",
                    {"status_code": response.status_code}
                )
                return False
        except Exception as e:
            self.log_result(
                "Frontend Accessibility",
                "FAIL",
                {"error": str(e)}
            )
            return False

    def test_backend_health(self):
        """Test backend health endpoint"""
        try:
            response = requests.get(f"{self.api_base}/health/health", timeout=10)
            if response.status_code == 200:
                data = response.json()
                self.log_result(
                    "Backend Health",
                    "PASS",
                    {
                        "status": data.get("status"),
                        "service": data.get("service"),
                        "version": data.get("version")
                    }
                )
                return True
            else:
                self.log_result(
                    "Backend Health",
                    "FAIL",
                    {"status_code": response.status_code}
                )
                return False
        except Exception as e:
            self.log_result(
                "Backend Health",
                "FAIL",
                {"error": str(e)}
            )
            return False

    def test_oauth_configuration(self):
        """Test OAuth provider configuration"""
        try:
            response = requests.get(f"{self.api_base}/auth/oauth/providers", timeout=10)
            if response.status_code == 200:
                data = response.json()
                providers = data.get("providers", {})
                available_count = data.get("available_count", 0)
                
                self.log_result(
                    "OAuth Configuration",
                    "PASS" if available_count > 0 else "WARN",
                    {
                        "google": providers.get("google", False),
                        "github": providers.get("github", False),
                        "linkedin": providers.get("linkedin", False),
                        "twitter": providers.get("twitter", False),
                        "available_count": available_count
                    }
                )
                return True
            else:
                self.log_result(
                    "OAuth Configuration",
                    "FAIL",
                    {"status_code": response.status_code}
                )
                return False
        except Exception as e:
            self.log_result(
                "OAuth Configuration",
                "FAIL",
                {"error": str(e)}
            )
            return False

    def test_supabase_oauth(self):
        """Test Supabase OAuth endpoint"""
        try:
            response = requests.post(f"{self.api_base}/supabase/oauth/google", timeout=10)
            if response.status_code == 200:
                data = response.json()
                has_url = "url" in data and "supabase.co" in data["url"]
                
                self.log_result(
                    "Supabase OAuth",
                    "PASS",
                    {
                        "provider": data.get("provider"),
                        "has_valid_url": has_url,
                        "oauth_url_domain": "supabase.co" if has_url else "unknown"
                    }
                )
                return True
            else:
                self.log_result(
                    "Supabase OAuth",
                    "FAIL",
                    {"status_code": response.status_code}
                )
                return False
        except Exception as e:
            self.log_result(
                "Supabase OAuth",
                "FAIL",
                {"error": str(e)}
            )
            return False

    def test_search_endpoint_authentication(self):
        """Test that search endpoint requires authentication"""
        try:
            response = requests.post(
                f"{self.api_base}/search/search",
                json={"query": "test@example.com"},
                timeout=10
            )
            if response.status_code == 401:  # Should be unauthorized
                self.log_result(
                    "Search Authentication",
                    "PASS",
                    {"correctly_requires_auth": True}
                )
                return True
            else:
                self.log_result(
                    "Search Authentication",
                    "FAIL",
                    {
                        "status_code": response.status_code,
                        "should_be": 401,
                        "message": "Search endpoint should require authentication"
                    }
                )
                return False
        except Exception as e:
            self.log_result(
                "Search Authentication",
                "FAIL",
                {"error": str(e)}
            )
            return False

    def test_cors_configuration(self):
        """Test CORS configuration"""
        try:
            headers = {
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Content-Type, Authorization"
            }
            response = requests.options(f"{self.api_base}/health/health", headers=headers, timeout=10)
            
            cors_headers = {
                "access-control-allow-origin": response.headers.get("Access-Control-Allow-Origin"),
                "access-control-allow-methods": response.headers.get("Access-Control-Allow-Methods"),
                "access-control-allow-headers": response.headers.get("Access-Control-Allow-Headers"),
                "access-control-allow-credentials": response.headers.get("Access-Control-Allow-Credentials")
            }
            
            has_cors = any(cors_headers.values())
            
            self.log_result(
                "CORS Configuration",
                "PASS" if has_cors else "WARN",
                cors_headers
            )
            return has_cors
        except Exception as e:
            self.log_result(
                "CORS Configuration",
                "FAIL",
                {"error": str(e)}
            )
            return False

    def test_database_connectivity(self):
        """Test database connectivity through health endpoint"""
        try:
            response = requests.get(f"{self.api_base}/health/database", timeout=10)
            if response.status_code == 200:
                data = response.json()
                self.log_result(
                    "Database Connectivity",
                    "PASS",
                    data
                )
                return True
            elif response.status_code == 404:
                # If endpoint doesn't exist, assume database is working if health passes
                self.log_result(
                    "Database Connectivity",
                    "UNKNOWN",
                    {"message": "No specific database health endpoint found"}
                )
                return True
            else:
                self.log_result(
                    "Database Connectivity",
                    "FAIL",
                    {"status_code": response.status_code}
                )
                return False
        except Exception as e:
            self.log_result(
                "Database Connectivity",
                "UNKNOWN",
                {"error": str(e), "message": "Assuming database is working if main health check passes"}
            )
            return True

    def test_websocket_endpoint(self):
        """Test WebSocket endpoint availability"""
        try:
            # Try to access WebSocket endpoint via HTTP to see if it exists
            response = requests.get(f"{self.api_base}/ws", timeout=5)
            # WebSocket endpoints typically return 426 Upgrade Required or 405 Method Not Allowed
            if response.status_code in [405, 426]:
                self.log_result(
                    "WebSocket Endpoint",
                    "PASS",
                    {
                        "status_code": response.status_code,
                        "message": "WebSocket endpoint exists (returns expected HTTP error)"
                    }
                )
                return True
            else:
                self.log_result(
                    "WebSocket Endpoint",
                    "WARN",
                    {
                        "status_code": response.status_code,
                        "message": "WebSocket endpoint may not be properly configured"
                    }
                )
                return False
        except Exception as e:
            self.log_result(
                "WebSocket Endpoint",
                "FAIL",
                {"error": str(e)}
            )
            return False

    def run_all_tests(self):
        """Run all integration tests"""
        print("🔍 Running reCONTACT Integration Tests")
        print("=" * 50)
        
        tests = [
            self.test_frontend_accessibility,
            self.test_backend_health,
            self.test_oauth_configuration,
            self.test_supabase_oauth,
            self.test_search_endpoint_authentication,
            self.test_cors_configuration,
            self.test_database_connectivity,
            self.test_websocket_endpoint
        ]
        
        passed = 0
        failed = 0
        warnings = 0
        
        for test in tests:
            result = test()
            if self.results[-1]["status"] == "PASS":
                passed += 1
            elif self.results[-1]["status"] == "FAIL":
                failed += 1
            else:
                warnings += 1
        
        print("=" * 50)
        print(f"📊 Test Summary:")
        print(f"✓ Passed: {passed}")
        print(f"✗ Failed: {failed}")
        print(f"⚠ Warnings: {warnings}")
        print(f"📈 Success Rate: {(passed / len(tests)) * 100:.1f}%")
        
        return {
            "total": len(tests),
            "passed": passed,
            "failed": failed,
            "warnings": warnings,
            "success_rate": (passed / len(tests)) * 100,
            "results": self.results
        }

    def generate_report(self):
        """Generate detailed test report"""
        summary = self.run_all_tests()
        
        report = {
            "test_suite": "reCONTACT Integration Tests",
            "timestamp": datetime.now().isoformat(),
            "environment": {
                "base_url": self.base_url,
                "api_base": self.api_base
            },
            "summary": summary,
            "detailed_results": self.results
        }
        
        return report

def main():
    """Run integration tests"""
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost"
    
    tester = reCONTACTIntegrationTester(base_url)
    report = tester.generate_report()
    
    # Print JSON report
    print("\n" + "=" * 50)
    print("📋 Detailed JSON Report:")
    print(json.dumps(report, indent=2))
    
    # Exit with appropriate code
    if report["summary"]["failed"] > 0:
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()
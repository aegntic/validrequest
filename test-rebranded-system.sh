#!/bin/bash

# VALID REQUEST Platform Integration Test Script
# Tests the fully rebranded system for production readiness

echo "🔍 VALID REQUEST Platform Integration Test"
echo "=========================================="
echo "Testing rebranded system for production readiness..."
echo ""

# Wait for services to be ready
echo "⏳ Waiting for services to stabilize..."
sleep 15

# Test container naming
echo "📦 Container Naming Test:"
containers=$(docker ps --format "table {{.Names}}" | grep validrequest | wc -l)
if [ $containers -gt 0 ]; then
    echo "✅ Containers using validrequest-* naming: $containers"
    docker ps --format "table {{.Names}}\t{{.Status}}" | grep validrequest
else
    echo "❌ No containers with validrequest naming found"
fi
echo ""

# Test API health endpoint
echo "🏥 API Health Test:"
health_response=$(curl -s http://localhost/api/v1/health/health)
if echo "$health_response" | grep -q "VALID REQUEST API"; then
    echo "✅ API Health endpoint shows correct branding"
    echo "   Response: $health_response"
else
    echo "❌ API Health endpoint failed or shows incorrect branding"
    echo "   Response: $health_response"
fi
echo ""

# Test backend root endpoint
echo "🚀 Backend Root Endpoint Test:"
root_response=$(docker exec validrequest-backend python -c "import requests; r = requests.get('http://localhost:8000/'); print(r.json())" 2>/dev/null)
if echo "$root_response" | grep -q "VALID REQUEST"; then
    echo "✅ Backend root endpoint shows correct branding"
    echo "   Platform: $(echo "$root_response" | grep -o "'platform': '[^']*'" | cut -d"'" -f4)"
    echo "   Subtitle: $(echo "$root_response" | grep -o "'subtitle': '[^']*'" | cut -d"'" -f4)"
    echo "   Domain: $(echo "$root_response" | grep -o "'domain': '[^']*'" | cut -d"'" -f4)"
else
    echo "❌ Backend root endpoint failed or shows incorrect branding"
    echo "   Response: $root_response"
fi
echo ""

# Test database connectivity
echo "🗄️  Database Connectivity Test:"
db_response=$(docker exec validrequest-postgres psql -U validrequest -d validrequest_db -c "SELECT 'Database connection successful' as status;" 2>&1)
if echo "$db_response" | grep -q "Database connection successful"; then
    echo "✅ Database connected with new validrequest credentials"
elif echo "$db_response" | grep -q "role.*does not exist"; then
    # Try old credentials
    old_db_response=$(docker exec validrequest-postgres psql -U recontactical -d recontactical_db -c "SELECT 'Old database still active' as status;" 2>&1)
    if echo "$old_db_response" | grep -q "Old database still active"; then
        echo "⚠️  Database still using old recontactical credentials"
        echo "   Action needed: Database migration required"
    else
        echo "❌ Database connection failed with both old and new credentials"
    fi
else
    echo "❌ Database connection test failed"
    echo "   Response: $db_response"
fi
echo ""

# Test Redis connectivity
echo "📦 Redis Connectivity Test:"
redis_response=$(docker exec validrequest-redis redis-cli --pass validrequest_redis_password_2025 ping 2>/dev/null)
if [ "$redis_response" = "PONG" ]; then
    echo "✅ Redis connected with new password"
elif [ "$(docker exec validrequest-redis redis-cli --pass your-secure-redis-password ping 2>/dev/null)" = "PONG" ]; then
    echo "⚠️  Redis still using old password"
    echo "   Action needed: Redis password update required"
else
    echo "❌ Redis connection failed"
fi
echo ""

# Test Elasticsearch
echo "🔍 Elasticsearch Health Test:"
es_status=$(curl -s http://localhost:9200/_cluster/health | jq -r '.status' 2>/dev/null)
if [ "$es_status" = "green" ]; then
    echo "✅ Elasticsearch cluster healthy"
elif [ "$es_status" = "yellow" ]; then
    echo "⚠️  Elasticsearch cluster in yellow state (acceptable for single node)"
else
    echo "❌ Elasticsearch cluster unhealthy or unreachable"
    echo "   Status: $es_status"
fi
echo ""

# Test OSINT tools
echo "🔧 OSINT Tools Test:"
osint_response=$(docker exec validrequest-osint-tools python -c "print('OSINT tools container accessible')" 2>/dev/null)
if echo "$osint_response" | grep -q "accessible"; then
    echo "✅ OSINT tools container accessible"
else
    echo "❌ OSINT tools container not accessible"
fi
echo ""

# Test monitoring services
echo "📊 Monitoring Services Test:"
# Prometheus
prom_response=$(curl -s http://localhost:9090/api/v1/status/config 2>/dev/null)
if echo "$prom_response" | grep -q "prometheus"; then
    echo "✅ Prometheus accessible"
else
    echo "❌ Prometheus not accessible"
fi

# Grafana
grafana_response=$(curl -s http://localhost:3005/ 2>/dev/null)
if echo "$grafana_response" | grep -q "Grafana"; then
    echo "✅ Grafana accessible"
else
    echo "❌ Grafana not accessible"
fi
echo ""

# Test frontend branding
echo "🌐 Frontend Branding Test:"
frontend_response=$(curl -s http://localhost/)
if echo "$frontend_response" | grep -q "VALID REQUEST"; then
    echo "✅ Frontend shows new branding"
    echo "   Title: $(echo "$frontend_response" | grep -o '<title>[^<]*' | cut -d'>' -f2)"
else
    echo "⚠️  Frontend still shows old branding (needs rebuild)"
    echo "   Title: $(echo "$frontend_response" | grep -o '<title>[^<]*' | cut -d'>' -f2)"
fi
echo ""

# Test OpenAPI documentation
echo "📚 API Documentation Test:"
openapi_title=$(curl -s http://localhost/api/v1/openapi.json | jq -r '.info.title' 2>/dev/null)
if echo "$openapi_title" | grep -q "VALID REQUEST"; then
    echo "✅ OpenAPI documentation shows new branding"
    echo "   Title: $openapi_title"
else
    echo "⚠️  OpenAPI documentation shows old branding"
    echo "   Title: $openapi_title"
fi
echo ""

# Test API endpoints
echo "🔌 API Endpoints Test:"
auth_providers=$(curl -s http://localhost/api/v1/auth/providers 2>/dev/null)
if echo "$auth_providers" | grep -q "Method Not Allowed"; then
    echo "⚠️  Auth providers endpoint returns Method Not Allowed"
    echo "   This may indicate routing issues"
else
    echo "✅ Auth providers endpoint accessible"
fi
echo ""

# Performance metrics
echo "⚡ Performance Metrics:"
health_time=$(curl -w "%{time_total}" -s -o /dev/null http://localhost/api/v1/health/health)
frontend_time=$(curl -w "%{time_total}" -s -o /dev/null http://localhost/)
echo "   Health endpoint response time: ${health_time}s"
echo "   Frontend load time: ${frontend_time}s"
echo ""

# Final assessment
echo "📋 INTEGRATION TEST SUMMARY"
echo "=========================="
echo ""

# Count passed/failed tests
passed=0
warnings=0
failed=0

# Container naming
if [ $containers -gt 0 ]; then ((passed++)); else ((failed++)); fi

# API health
if echo "$health_response" | grep -q "VALID REQUEST API"; then ((passed++)); else ((failed++)); fi

# Backend root
if echo "$root_response" | grep -q "VALID REQUEST"; then ((passed++)); else ((failed++)); fi

# Database
if echo "$db_response" | grep -q "Database connection successful"; then 
    ((passed++))
elif echo "$old_db_response" | grep -q "Old database still active"; then 
    ((warnings++))
else 
    ((failed++))
fi

# Redis
if [ "$redis_response" = "PONG" ]; then 
    ((passed++))
elif [ "$(docker exec validrequest-redis redis-cli --pass your-secure-redis-password ping 2>/dev/null)" = "PONG" ]; then 
    ((warnings++))
else 
    ((failed++))
fi

# Elasticsearch
if [ "$es_status" = "green" ] || [ "$es_status" = "yellow" ]; then ((passed++)); else ((failed++)); fi

# OSINT tools
if echo "$osint_response" | grep -q "accessible"; then ((passed++)); else ((failed++)); fi

# Monitoring
if echo "$prom_response" | grep -q "prometheus" && echo "$grafana_response" | grep -q "Grafana"; then 
    ((passed++))
else 
    ((failed++))
fi

# Frontend
if echo "$frontend_response" | grep -q "VALID REQUEST"; then ((passed++)); else ((warnings++)); fi

# OpenAPI
if echo "$openapi_title" | grep -q "VALID REQUEST"; then ((passed++)); else ((warnings++)); fi

echo "✅ PASSED: $passed tests"
echo "⚠️  WARNINGS: $warnings tests"
echo "❌ FAILED: $failed tests"
echo ""

# Overall status
total_score=$((passed * 100 / (passed + warnings + failed)))
if [ $total_score -ge 80 ]; then
    echo "🎉 OVERALL STATUS: READY FOR PRODUCTION ($total_score% success rate)"
    echo "   The system is substantially ready for deployment."
elif [ $total_score -ge 60 ]; then
    echo "🔧 OVERALL STATUS: NEEDS MINOR FIXES ($total_score% success rate)"
    echo "   The system needs some adjustments before production deployment."
else
    echo "🚨 OVERALL STATUS: MAJOR ISSUES DETECTED ($total_score% success rate)"
    echo "   The system requires significant fixes before production deployment."
fi

echo ""
echo "For detailed recommendations, see: INTEGRATION_TEST_REPORT.md"
echo "Test completed at: $(date)"
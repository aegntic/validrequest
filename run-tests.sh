#!/bin/bash

# RECONTACTICAL REMIX Test Runner
# Comprehensive testing script for backend and frontend

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Configuration
BACKEND_DIR="backend"
FRONTEND_DIR="frontend"
DOCS_DIR="docs"
TEST_RESULTS_DIR="test-results"
COVERAGE_THRESHOLD=80

# Create test results directory
mkdir -p $TEST_RESULTS_DIR

# Parse command line arguments
RUN_BACKEND=true
RUN_FRONTEND=true
RUN_INTEGRATION=true
RUN_PERFORMANCE=false
RUN_SECURITY=false
GENERATE_REPORT=true
VERBOSE=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --backend-only)
            RUN_FRONTEND=false
            RUN_INTEGRATION=false
            shift
            ;;
        --frontend-only)
            RUN_BACKEND=false
            RUN_INTEGRATION=false
            shift
            ;;
        --unit-only)
            RUN_INTEGRATION=false
            RUN_PERFORMANCE=false
            RUN_SECURITY=false
            shift
            ;;
        --performance)
            RUN_PERFORMANCE=true
            shift
            ;;
        --security)
            RUN_SECURITY=true
            shift
            ;;
        --verbose)
            VERBOSE=true
            shift
            ;;
        --no-report)
            GENERATE_REPORT=false
            shift
            ;;
        --help)
            echo "RECONTACTICAL REMIX Test Runner"
            echo ""
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  --backend-only    Run only backend tests"
            echo "  --frontend-only   Run only frontend tests"
            echo "  --unit-only       Run only unit tests (skip integration)"
            echo "  --performance     Include performance benchmarks"
            echo "  --security        Include security vulnerability tests"
            echo "  --verbose         Verbose output"
            echo "  --no-report       Skip HTML report generation"
            echo "  --help            Show this help message"
            echo ""
            echo "Examples:"
            echo "  $0                          # Run all tests"
            echo "  $0 --backend-only           # Backend tests only"
            echo "  $0 --unit-only --verbose    # Unit tests with verbose output"
            echo "  $0 --performance --security # Include performance and security tests"
            exit 0
            ;;
        *)
            log_error "Unknown option: $1"
            exit 1
            ;;
    esac
done

# Header
echo "========================================"
echo "    RECONTACTICAL REMIX TEST RUNNER"
echo "========================================"
echo ""
log_info "Test configuration:"
echo "  Backend tests: $RUN_BACKEND"
echo "  Frontend tests: $RUN_FRONTEND" 
echo "  Integration tests: $RUN_INTEGRATION"
echo "  Performance tests: $RUN_PERFORMANCE"
echo "  Security tests: $RUN_SECURITY"
echo "  Generate report: $GENERATE_REPORT"
echo ""

# Check prerequisites
log_info "Checking prerequisites..."

if [ ! -d "$BACKEND_DIR" ]; then
    log_error "Backend directory not found: $BACKEND_DIR"
    exit 1
fi

if [ ! -d "$FRONTEND_DIR" ]; then
    log_error "Frontend directory not found: $FRONTEND_DIR"
    exit 1
fi

# Test counters
TOTAL_TESTS=0
PASSED_TESTS=0
FAILED_TESTS=0
START_TIME=$(date +%s)

# Backend Tests
if [ "$RUN_BACKEND" = true ]; then
    log_info "Running backend tests..."
    
    cd $BACKEND_DIR
    
    # Check if virtual environment exists
    if [ ! -d "venv" ]; then
        log_warning "Virtual environment not found. Creating one..."
        python3 -m venv venv
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Install dependencies
    log_info "Installing backend dependencies..."
    pip install -q -r requirements.txt
    pip install -q pytest pytest-cov pytest-asyncio pytest-mock
    
    # Unit Tests
    log_info "Running backend unit tests..."
    if [ "$VERBOSE" = true ]; then
        python -m pytest tests/unit/ -v --tb=short --cov=app --cov-report=html:../test-results/backend-coverage --cov-report=term
    else
        python -m pytest tests/unit/ -q --cov=app --cov-report=html:../test-results/backend-coverage --cov-report=term-missing
    fi
    BACKEND_UNIT_EXIT=$?
    
    if [ $BACKEND_UNIT_EXIT -eq 0 ]; then
        log_success "Backend unit tests passed"
        PASSED_TESTS=$((PASSED_TESTS + 1))
    else
        log_error "Backend unit tests failed"
        FAILED_TESTS=$((FAILED_TESTS + 1))
    fi
    TOTAL_TESTS=$((TOTAL_TESTS + 1))
    
    # Integration Tests
    if [ "$RUN_INTEGRATION" = true ]; then
        log_info "Running backend integration tests..."
        if [ "$VERBOSE" = true ]; then
            python -m pytest tests/integration/ -v --tb=short
        else
            python -m pytest tests/integration/ -q
        fi
        BACKEND_INTEGRATION_EXIT=$?
        
        if [ $BACKEND_INTEGRATION_EXIT -eq 0 ]; then
            log_success "Backend integration tests passed"
            PASSED_TESTS=$((PASSED_TESTS + 1))
        else
            log_error "Backend integration tests failed"
            FAILED_TESTS=$((FAILED_TESTS + 1))
        fi
        TOTAL_TESTS=$((TOTAL_TESTS + 1))
    fi
    
    # Performance Tests
    if [ "$RUN_PERFORMANCE" = true ]; then
        log_info "Running backend performance tests..."
        if [ "$VERBOSE" = true ]; then
            python -m pytest tests/performance/ -v --tb=short
        else
            python -m pytest tests/performance/ -q
        fi
        BACKEND_PERFORMANCE_EXIT=$?
        
        if [ $BACKEND_PERFORMANCE_EXIT -eq 0 ]; then
            log_success "Backend performance tests passed"
            PASSED_TESTS=$((PASSED_TESTS + 1))
        else
            log_error "Backend performance tests failed"
            FAILED_TESTS=$((FAILED_TESTS + 1))
        fi
        TOTAL_TESTS=$((TOTAL_TESTS + 1))
    fi
    
    # Security Tests
    if [ "$RUN_SECURITY" = true ]; then
        log_info "Running backend security tests..."
        if [ "$VERBOSE" = true ]; then
            python -m pytest tests/security/ -v --tb=short
        else
            python -m pytest tests/security/ -q
        fi
        BACKEND_SECURITY_EXIT=$?
        
        if [ $BACKEND_SECURITY_EXIT -eq 0 ]; then
            log_success "Backend security tests passed"
            PASSED_TESTS=$((PASSED_TESTS + 1))
        else
            log_error "Backend security tests failed"
            FAILED_TESTS=$((FAILED_TESTS + 1))
        fi
        TOTAL_TESTS=$((TOTAL_TESTS + 1))
    fi
    
    # Code Quality Checks
    log_info "Running backend code quality checks..."
    
    # Linting with flake8 (if available)
    if command -v flake8 &> /dev/null; then
        flake8 app/ --count --select=E9,F63,F7,F82 --show-source --statistics > ../test-results/flake8-report.txt 2>&1
        if [ $? -eq 0 ]; then
            log_success "Flake8 linting passed"
        else
            log_warning "Flake8 linting found issues (see test-results/flake8-report.txt)"
        fi
    fi
    
    # Type checking with mypy (if available)
    if command -v mypy &> /dev/null; then
        mypy app/ --ignore-missing-imports > ../test-results/mypy-report.txt 2>&1
        if [ $? -eq 0 ]; then
            log_success "MyPy type checking passed"
        else
            log_warning "MyPy type checking found issues (see test-results/mypy-report.txt)"
        fi
    fi
    
    deactivate
    cd ..
fi

# Frontend Tests
if [ "$RUN_FRONTEND" = true ]; then
    log_info "Running frontend tests..."
    
    cd $FRONTEND_DIR
    
    # Check if node_modules exists
    if [ ! -d "node_modules" ]; then
        log_info "Installing frontend dependencies..."
        npm install
    fi
    
    # Unit Tests
    log_info "Running frontend unit tests..."
    if [ "$VERBOSE" = true ]; then
        npm test -- --coverage --watchAll=false --verbose
    else
        npm test -- --coverage --watchAll=false --silent
    fi
    FRONTEND_UNIT_EXIT=$?
    
    if [ $FRONTEND_UNIT_EXIT -eq 0 ]; then
        log_success "Frontend unit tests passed"
        PASSED_TESTS=$((PASSED_TESTS + 1))
    else
        log_error "Frontend unit tests failed"
        FAILED_TESTS=$((FAILED_TESTS + 1))
    fi
    TOTAL_TESTS=$((TOTAL_TESTS + 1))
    
    # Move coverage report
    if [ -d "coverage" ]; then
        mv coverage ../test-results/frontend-coverage
    fi
    
    # Integration Tests
    if [ "$RUN_INTEGRATION" = true ]; then
        log_info "Running frontend integration tests..."
        if [ "$VERBOSE" = true ]; then
            npm test -- src/__tests__/integration --watchAll=false --verbose
        else
            npm test -- src/__tests__/integration --watchAll=false --silent
        fi
        FRONTEND_INTEGRATION_EXIT=$?
        
        if [ $FRONTEND_INTEGRATION_EXIT -eq 0 ]; then
            log_success "Frontend integration tests passed"
            PASSED_TESTS=$((PASSED_TESTS + 1))
        else
            log_error "Frontend integration tests failed"
            FAILED_TESTS=$((FAILED_TESTS + 1))
        fi
        TOTAL_TESTS=$((TOTAL_TESTS + 1))
    fi
    
    # Code Quality Checks
    log_info "Running frontend code quality checks..."
    
    # ESLint
    if [ -f ".eslintrc.json" ] || [ -f ".eslintrc.js" ]; then
        npx eslint src/ --ext .ts,.tsx --format json > ../test-results/eslint-report.json 2>&1
        if [ $? -eq 0 ]; then
            log_success "ESLint checking passed"
        else
            log_warning "ESLint found issues (see test-results/eslint-report.json)"
        fi
    fi
    
    # TypeScript compilation
    npx tsc --noEmit > ../test-results/typescript-check.txt 2>&1
    if [ $? -eq 0 ]; then
        log_success "TypeScript compilation passed"
    else
        log_warning "TypeScript compilation found issues (see test-results/typescript-check.txt)"
    fi
    
    cd ..
fi

# End-to-End Tests (if integration enabled)
if [ "$RUN_INTEGRATION" = true ] && [ "$RUN_BACKEND" = true ] && [ "$RUN_FRONTEND" = true ]; then
    log_info "Running end-to-end tests..."
    
    # Start services for E2E testing
    log_info "Starting services for E2E testing..."
    docker-compose up -d --build
    
    # Wait for services to be ready
    log_info "Waiting for services to be ready..."
    sleep 30
    
    # Health check
    for i in {1..10}; do
        if curl -s http://localhost:8000/api/v1/health > /dev/null; then
            log_success "Backend is ready"
            break
        else
            log_info "Waiting for backend... ($i/10)"
            sleep 5
        fi
    done
    
    for i in {1..10}; do
        if curl -s http://localhost:3000 > /dev/null; then
            log_success "Frontend is ready"
            break
        else
            log_info "Waiting for frontend... ($i/10)"
            sleep 5
        fi
    done
    
    # Run E2E tests (using existing integration tests)
    cd $FRONTEND_DIR
    npm test -- src/__tests__/integration --watchAll=false --testTimeout=60000
    E2E_EXIT=$?
    
    if [ $E2E_EXIT -eq 0 ]; then
        log_success "End-to-end tests passed"
        PASSED_TESTS=$((PASSED_TESTS + 1))
    else
        log_error "End-to-end tests failed"
        FAILED_TESTS=$((FAILED_TESTS + 1))
    fi
    TOTAL_TESTS=$((TOTAL_TESTS + 1))
    
    cd ..
    
    # Clean up
    log_info "Stopping test services..."
    docker-compose down
fi

# Generate Test Report
if [ "$GENERATE_REPORT" = true ]; then
    log_info "Generating test report..."
    
    END_TIME=$(date +%s)
    DURATION=$((END_TIME - START_TIME))
    
    cat > $TEST_RESULTS_DIR/test-report.html << EOF
<!DOCTYPE html>
<html>
<head>
    <title>RECONTACTICAL REMIX Test Report</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .header { background-color: #f8f9fa; padding: 20px; border-radius: 5px; margin-bottom: 20px; }
        .summary { display: flex; gap: 20px; margin-bottom: 20px; }
        .metric { background-color: #e9ecef; padding: 15px; border-radius: 5px; text-align: center; }
        .passed { background-color: #d4edda; color: #155724; }
        .failed { background-color: #f8d7da; color: #721c24; }
        .section { margin-bottom: 30px; }
        .test-item { padding: 10px; margin: 5px 0; border-radius: 3px; }
        .test-passed { background-color: #d4edda; }
        .test-failed { background-color: #f8d7da; }
    </style>
</head>
<body>
    <div class="header">
        <h1>RECONTACTICAL REMIX Test Report</h1>
        <p>Generated on: $(date)</p>
        <p>Test Duration: ${DURATION} seconds</p>
    </div>
    
    <div class="summary">
        <div class="metric">
            <h3>Total Tests</h3>
            <div style="font-size: 24px;">${TOTAL_TESTS}</div>
        </div>
        <div class="metric passed">
            <h3>Passed</h3>
            <div style="font-size: 24px;">${PASSED_TESTS}</div>
        </div>
        <div class="metric failed">
            <h3>Failed</h3>
            <div style="font-size: 24px;">${FAILED_TESTS}</div>
        </div>
        <div class="metric">
            <h3>Success Rate</h3>
            <div style="font-size: 24px;">$((PASSED_TESTS * 100 / TOTAL_TESTS))%</div>
        </div>
    </div>
    
    <div class="section">
        <h2>Test Results</h2>
EOF

    # Add backend results
    if [ "$RUN_BACKEND" = true ]; then
        echo "<h3>Backend Tests</h3>" >> $TEST_RESULTS_DIR/test-report.html
        if [ ${BACKEND_UNIT_EXIT:-1} -eq 0 ]; then
            echo '<div class="test-item test-passed">✅ Backend Unit Tests</div>' >> $TEST_RESULTS_DIR/test-report.html
        else
            echo '<div class="test-item test-failed">❌ Backend Unit Tests</div>' >> $TEST_RESULTS_DIR/test-report.html
        fi
        
        if [ "$RUN_INTEGRATION" = true ] && [ ${BACKEND_INTEGRATION_EXIT:-1} -eq 0 ]; then
            echo '<div class="test-item test-passed">✅ Backend Integration Tests</div>' >> $TEST_RESULTS_DIR/test-report.html
        elif [ "$RUN_INTEGRATION" = true ]; then
            echo '<div class="test-item test-failed">❌ Backend Integration Tests</div>' >> $TEST_RESULTS_DIR/test-report.html
        fi
    fi
    
    # Add frontend results
    if [ "$RUN_FRONTEND" = true ]; then
        echo "<h3>Frontend Tests</h3>" >> $TEST_RESULTS_DIR/test-report.html
        if [ ${FRONTEND_UNIT_EXIT:-1} -eq 0 ]; then
            echo '<div class="test-item test-passed">✅ Frontend Unit Tests</div>' >> $TEST_RESULTS_DIR/test-report.html
        else
            echo '<div class="test-item test-failed">❌ Frontend Unit Tests</div>' >> $TEST_RESULTS_DIR/test-report.html
        fi
    fi
    
    cat >> $TEST_RESULTS_DIR/test-report.html << EOF
    </div>
    
    <div class="section">
        <h2>Coverage Reports</h2>
        <ul>
            <li><a href="backend-coverage/index.html">Backend Coverage Report</a></li>
            <li><a href="frontend-coverage/lcov-report/index.html">Frontend Coverage Report</a></li>
        </ul>
    </div>
    
    <div class="section">
        <h2>Code Quality Reports</h2>
        <ul>
            <li><a href="flake8-report.txt">Flake8 Report</a></li>
            <li><a href="mypy-report.txt">MyPy Report</a></li>
            <li><a href="eslint-report.json">ESLint Report</a></li>
            <li><a href="typescript-check.txt">TypeScript Check</a></li>
        </ul>
    </div>
</body>
</html>
EOF

    log_success "Test report generated: $TEST_RESULTS_DIR/test-report.html"
fi

# Summary
echo ""
echo "========================================"
echo "           TEST SUMMARY"
echo "========================================"
echo "Total Tests: $TOTAL_TESTS"
echo "Passed: $PASSED_TESTS"
echo "Failed: $FAILED_TESTS"
echo "Success Rate: $((PASSED_TESTS * 100 / TOTAL_TESTS))%"
echo "Duration: $((END_TIME - START_TIME)) seconds"
echo "========================================"

if [ $FAILED_TESTS -eq 0 ]; then
    log_success "All tests passed! 🎉"
    exit 0
else
    log_error "$FAILED_TESTS test(s) failed!"
    exit 1
fi
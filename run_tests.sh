#!/bin/bash
# Test Runner Script for Stock Analysis Agent

set -e

echo "=================================================="
echo "  Stock Analysis Agent - Test Runner"
echo "=================================================="
echo ""

# Activate virtual environment
echo "📦 Activating virtual environment..."
source ../.venv/bin/activate

# Install test dependencies if not already installed
echo "📥 Installing test dependencies..."
pip install -q pytest pytest-asyncio pytest-cov pytest-mock

# Set test environment variables
export GOOGLE_API_KEY="test-google-api-key"
export FMP_API_KEY="test-fmp-api-key"

echo ""
echo "=================================================="
echo "  Running Tests"
echo "=================================================="
echo ""

# Run tests with coverage
echo "Running all tests with coverage..."
pytest tests/ \
    -v \
    --tb=short \
    --cov=agents \
    --cov-report=term-missing \
    --cov-report=html:htmlcov \
#    --html=test-report.html \
#    --self-contained-html \
    -ra

echo ""
echo "=================================================="
echo "  Test Results"
echo "=================================================="
echo ""
echo "✅ Coverage report: htmlcov/index.html"
echo "✅ HTML report: test-report.html"
echo ""
echo "To view coverage report:"
echo "  open htmlcov/index.html"

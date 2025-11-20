#!/bin/bash

set -e

echo ""

if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Please run ./start.sh first or create venv manually."
    exit 1
fi

source venv/bin/activate

if ! python -c "import pytest" 2>/dev/null; then
    echo "Installing test dependencies..."
    pip install -q -r requirements.txt
fi

echo "Running tests..."
echo ""

if python -c "import pytest_cov" 2>/dev/null; then
    echo "Running tests with coverage report..."
    pytest --cov=app --cov-report=term-missing --cov-report=html -v
    echo ""
    echo "Coverage report generated in htmlcov/index.html"
else
    pytest -v
fi

echo ""
echo "Tests completed!"


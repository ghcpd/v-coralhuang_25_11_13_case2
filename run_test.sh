#!/bin/bash

# run_test.sh - Run pytest test suite on Linux/macOS

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    echo "Activating virtual environment..."
    source .venv/bin/activate
else
    echo "WARNING: .venv not found. Make sure Python dependencies are installed."
    echo "Run ./setup.sh first if needed."
fi

echo "=== Running pytest test suite ==="
echo ""

# Run pytest with verbose output
python -m pytest tests/ -v --tb=short

TEST_EXIT_CODE=$?

echo ""
if [ $TEST_EXIT_CODE -eq 0 ]; then
    echo "=== All tests passed! ==="
else
    echo "=== Some tests failed. See output above. ==="
fi

exit $TEST_EXIT_CODE

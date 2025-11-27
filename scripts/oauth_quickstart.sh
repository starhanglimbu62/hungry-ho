#!/bin/bash
# OAuth Quick Start - Setup environment variables and test OAuth

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

echo "=================================="
echo "🍴 HUNGRY HO - OAUTH QUICK START"
echo "=================================="

# Check if .env file exists
if [ ! -f .env ]; then
    echo ""
    echo "No .env file found. Creating one..."
    touch .env
fi

# Run the setup script
echo ""
echo "Starting OAuth configuration setup..."
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    if ! command -v python &> /dev/null; then
        echo "❌ Python not found. Please install Python 3.11+"
        exit 1
    fi
    PYTHON="python"
else
    PYTHON="python3"
fi

# Run setup script
$PYTHON scripts/setup_oauth.py

echo ""
echo "=================================="
echo "TESTING SETUP"
echo "=================================="
echo ""
echo "Run these commands to test:"
echo ""
echo "1. Start the development server:"
echo "   python manage.py runserver"
echo ""
echo "2. Visit the login page in your browser:"
echo "   http://localhost:8000/login/"
echo ""
echo "3. Test the OAuth buttons"
echo ""
echo "4. If testing tokens, use:"
echo "   python scripts/test_oauth_flows.py --show-endpoints"
echo ""

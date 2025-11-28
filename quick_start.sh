#!/bin/sh

################################################################################
# Hungry Ho Application - Setup & Launch (POSIX-compatible)
# Works with both bash and sh shells
################################################################################

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$SCRIPT_DIR/env"

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║     🍔 HUNGRY HO - Quick Start Setup & Launch 🍔           ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Step 1: Activate Virtual Environment
echo "✓ Step 1: Activating virtual environment..."
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment..."
    python3 -m venv "$VENV_DIR"
fi
. "$VENV_DIR/bin/activate"
echo "✓ Virtual environment activated"

# Step 2: Install Dependencies
echo ""
echo "✓ Step 2: Installing dependencies..."
pip install --upgrade pip setuptools wheel > /dev/null 2>&1
pip install -q -r "$SCRIPT_DIR/requirement.txt"
echo "✓ Dependencies installed"

# Step 3: Check Environment Configuration
echo ""
echo "✓ Step 3: Checking environment configuration..."
if [ ! -f "$SCRIPT_DIR/.env" ]; then
    echo "  Creating .env from .env.example..."
    cp "$SCRIPT_DIR/.env.example" "$SCRIPT_DIR/.env"
    echo "  ⚠  Please edit .env with your configuration"
else
    echo "  .env file exists"
fi
echo "✓ Environment ready"

# Step 4: Run Django Checks
echo ""
echo "✓ Step 4: Running Django system checks..."
cd "$SCRIPT_DIR"
python3 manage.py check > /dev/null
echo "✓ Django checks passed"

# Step 5: Run Migrations
echo ""
echo "✓ Step 5: Running database migrations..."
python3 manage.py migrate --noinput > /dev/null 2>&1
echo "✓ Migrations completed"

# Step 6: Collect Static Files
echo ""
echo "✓ Step 6: Collecting static files..."
python3 manage.py collectstatic --noinput > /dev/null 2>&1
echo "✓ Static files collected"

# Step 7: Create Superuser Check
echo ""
echo "✓ Step 7: Checking superuser..."
SUPERUSER_EXISTS=$(python3 -c "
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hungryho.settings')
import django
django.setup()
from django.contrib.auth.models import User
print('YES' if User.objects.filter(is_superuser=True).exists() else 'NO')
" 2>/dev/null)

if [ "$SUPERUSER_EXISTS" = "NO" ]; then
    echo "  No superuser found. Creating one..."
    python3 manage.py createsuperuser
else
    echo "  Superuser already exists"
fi
echo "✓ Superuser check completed"

# Display Server Information
echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║  ✓ Setup Complete! Starting Development Server...         ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "🌐 Access your application:"
echo "   Website:  http://localhost:8000"
echo "   Admin:    http://localhost:8000/admin"
echo "   API:      http://localhost:8000/api"
echo ""
echo "📝 Management Commands:"
echo "   ./manage.sh migrate       - Run migrations"
echo "   ./manage.sh runserver     - Start dev server"
echo "   ./manage.sh shell         - Django shell"
echo "   ./manage.sh superuser     - Create superuser"
echo "   ./manage.sh test          - Run tests"
echo "   ./manage.sh help          - Show all commands"
echo ""
echo "⏹️  Press CTRL+C to stop the server"
echo ""

# Start Development Server
python3 manage.py runserver

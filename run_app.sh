#!/bin/bash

################################################################################
# Hungry Ho Application - Complete Setup & Run Script
# This script handles all setup, migration, and server startup tasks
################################################################################

set -e  # Exit on any error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_CMD="python3"
PIP_CMD="pip3"
VENV_DIR="$SCRIPT_DIR/env"

################################################################################
# Helper Functions
################################################################################

print_header() {
    echo -e "\n${BLUE}================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}================================${NC}\n"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

################################################################################
# 1. Check Python Installation
################################################################################

check_python() {
    print_header "STEP 1: Checking Python Installation"
    
    if ! command -v "$PYTHON_CMD" &> /dev/null; then
        print_error "Python 3 not found. Please install Python 3.8 or higher."
        exit 1
    fi
    
    PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | awk '{print $2}')
    print_success "Python $PYTHON_VERSION found"
}

################################################################################
# 2. Create Virtual Environment
################################################################################

setup_venv() {
    print_header "STEP 2: Setting Up Virtual Environment"
    
    if [ ! -d "$VENV_DIR" ]; then
        print_info "Creating virtual environment..."
        $PYTHON_CMD -m venv "$VENV_DIR"
        print_success "Virtual environment created"
    else
        print_success "Virtual environment already exists"
    fi
    
    # Activate virtual environment
    source "$VENV_DIR/bin/activate"
    print_success "Virtual environment activated"
}

################################################################################
# 3. Install Dependencies
################################################################################

install_dependencies() {
    print_header "STEP 3: Installing Dependencies"
    
    print_info "Upgrading pip, setuptools, and wheel..."
    $PIP_CMD install --upgrade pip setuptools wheel > /dev/null 2>&1
    print_success "pip upgraded"
    
    if [ -f "$SCRIPT_DIR/requirement.txt" ]; then
        print_info "Installing packages from requirement.txt..."
        $PIP_CMD install -r "$SCRIPT_DIR/requirement.txt"
        print_success "All dependencies installed"
    else
        print_error "requirement.txt not found!"
        exit 1
    fi
}

################################################################################
# 4. Check Environment Configuration
################################################################################

check_env_config() {
    print_header "STEP 4: Checking Environment Configuration"
    
    if [ ! -f "$SCRIPT_DIR/.env" ]; then
        print_warning ".env file not found. Creating from .env.example..."
        if [ -f "$SCRIPT_DIR/.env.example" ]; then
            cp "$SCRIPT_DIR/.env.example" "$SCRIPT_DIR/.env"
            print_success ".env file created from template"
            print_info "Please edit .env with your configuration values"
        else
            print_error ".env.example not found!"
            exit 1
        fi
    else
        print_success ".env file exists"
    fi
}

################################################################################
# 5. Verify Django Configuration
################################################################################

verify_django_config() {
    print_header "STEP 5: Verifying Django Configuration"
    
    print_info "Running Django system checks..."
    cd "$SCRIPT_DIR"
    $PYTHON_CMD manage.py check
    print_success "Django configuration is valid"
}

################################################################################
# 6. Database Migrations
################################################################################

run_migrations() {
    print_header "STEP 6: Running Database Migrations"
    
    cd "$SCRIPT_DIR"
    
    print_info "Checking for pending migrations..."
    $PYTHON_CMD manage.py makemigrations --dry-run --check > /dev/null 2>&1 || {
        print_warning "Pending migrations found. Creating migrations..."
        $PYTHON_CMD manage.py makemigrations
    }
    
    print_info "Applying migrations..."
    $PYTHON_CMD manage.py migrate
    print_success "Database migrations completed"
}

################################################################################
# 7. Create Superuser (if needed)
################################################################################

create_superuser() {
    print_header "STEP 7: Superuser Setup"
    
    cd "$SCRIPT_DIR"
    
    # Check if any superuser exists
    SUPERUSER_EXISTS=$($PYTHON_CMD -c "
from django.contrib.auth.models import User
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hungryho.settings')
import django
django.setup()
print('YES' if User.objects.filter(is_superuser=True).exists() else 'NO')
" 2>/dev/null)
    
    if [ "$SUPERUSER_EXISTS" = "NO" ]; then
        print_warning "No superuser found. Creating superuser..."
        print_info "You will be prompted to create a superuser account"
        $PYTHON_CMD manage.py createsuperuser
        print_success "Superuser created"
    else
        print_success "Superuser already exists"
    fi
}

################################################################################
# 8. Collect Static Files
################################################################################

collect_static_files() {
    print_header "STEP 8: Collecting Static Files"
    
    cd "$SCRIPT_DIR"
    
    print_info "Collecting static files..."
    $PYTHON_CMD manage.py collectstatic --noinput
    print_success "Static files collected"
}

################################################################################
# 9. Create Cache Tables
################################################################################

create_cache_tables() {
    print_header "STEP 9: Creating Cache Tables"
    
    cd "$SCRIPT_DIR"
    
    print_info "Creating cache tables (if using database cache)..."
    $PYTHON_CMD manage.py createcachetable 2>/dev/null || true
    print_success "Cache tables ready"
}

################################################################################
# 10. Display Server Information
################################################################################

display_server_info() {
    print_header "STEP 10: Server Information"
    
    print_success "All setup steps completed successfully!"
    echo ""
    echo -e "${BLUE}Server Information:${NC}"
    echo "  URL: http://localhost:8000"
    echo "  Admin: http://localhost:8000/admin"
    echo "  API: http://localhost:8000/api"
    echo ""
    echo -e "${BLUE}Development Server:${NC}"
    echo "  Python: $PYTHON_VERSION"
    echo "  Virtual Env: $VENV_DIR"
    echo "  Working Dir: $SCRIPT_DIR"
    echo ""
    echo -e "${YELLOW}Press CTRL+C to stop the server${NC}"
    echo ""
}

################################################################################
# 11. Start Development Server
################################################################################

start_development_server() {
    print_header "STEP 11: Starting Development Server"
    
    cd "$SCRIPT_DIR"
    
    print_info "Starting Django development server..."
    print_success "Server is running at http://localhost:8000"
    echo ""
    
    # Run the development server
    $PYTHON_CMD manage.py runserver
}

################################################################################
# Main Execution Flow
################################################################################

main() {
    clear
    
    echo -e "${BLUE}"
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║     🍔 HUNGRY HO - Application Setup & Launch Script 🍔    ║"
    echo "║              Automated Development Environment             ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    
    # Execute all setup steps
    check_python
    setup_venv
    install_dependencies
    check_env_config
    verify_django_config
    run_migrations
    create_superuser
    collect_static_files
    create_cache_tables
    display_server_info
    start_development_server
}

# Trap errors and provide helpful messages
trap 'print_error "Setup failed. Please check the errors above."; exit 1' ERR

# Run main function
main "$@"

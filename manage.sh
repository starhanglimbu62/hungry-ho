#!/bin/bash

################################################################################
# Hungry Ho Application - Management Script
# Quick commands for common development and deployment tasks
################################################################################

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$SCRIPT_DIR/env"
PYTHON_CMD="$VENV_DIR/bin/python"
MANAGE_PY="$SCRIPT_DIR/manage.py"

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_header() {
    echo -e "${BLUE}================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}================================${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

# Check if virtual environment exists
check_venv() {
    if [ ! -d "$VENV_DIR" ]; then
        print_error "Virtual environment not found. Run './run_app.sh' first."
        exit 1
    fi
}

activate_venv() {
    source "$VENV_DIR/bin/activate"
}

################################################################################
# Commands
################################################################################

case "$1" in
    
    # ==================== DEVELOPMENT COMMANDS ====================
    
    migrate)
        print_header "Running Migrations"
        check_venv
        activate_venv
        cd "$SCRIPT_DIR"
        $PYTHON_CMD $MANAGE_PY makemigrations
        $PYTHON_CMD $MANAGE_PY migrate
        print_success "Migrations completed"
        ;;
    
    makemigrations)
        print_header "Creating Migrations"
        check_venv
        activate_venv
        cd "$SCRIPT_DIR"
        $PYTHON_CMD $MANAGE_PY makemigrations "${@:2}"
        print_success "Migrations created"
        ;;
    
    shell)
        print_header "Django Shell"
        check_venv
        activate_venv
        cd "$SCRIPT_DIR"
        $PYTHON_CMD $MANAGE_PY shell
        ;;
    
    dbshell)
        print_header "Database Shell"
        check_venv
        activate_venv
        cd "$SCRIPT_DIR"
        $PYTHON_CMD $MANAGE_PY dbshell
        ;;
    
    runserver)
        print_header "Starting Development Server"
        check_venv
        activate_venv
        cd "$SCRIPT_DIR"
        print_success "Server running at http://localhost:8000"
        print_info "Press CTRL+C to stop"
        $PYTHON_CMD $MANAGE_PY runserver
        ;;
    
    superuser)
        print_header "Creating Superuser"
        check_venv
        activate_venv
        cd "$SCRIPT_DIR"
        $PYTHON_CMD $MANAGE_PY createsuperuser
        print_success "Superuser created"
        ;;
    
    # ==================== DATABASE COMMANDS ====================
    
    flush)
        print_header "Flushing Database"
        check_venv
        activate_venv
        cd "$SCRIPT_DIR"
        read -p "Are you sure? This will delete all data. Type 'yes' to confirm: " confirm
        if [ "$confirm" = "yes" ]; then
            $PYTHON_CMD $MANAGE_PY flush --noinput
            print_success "Database flushed"
        else
            print_error "Cancelled"
        fi
        ;;
    
    dump)
        print_header "Dumping Database Data"
        check_venv
        activate_venv
        cd "$SCRIPT_DIR"
        TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
        DUMP_FILE="data/dump_$TIMESTAMP.json"
        $PYTHON_CMD $MANAGE_PY dumpdata > "$DUMP_FILE"
        print_success "Database dumped to $DUMP_FILE"
        ;;
    
    load)
        print_header "Loading Database Data"
        check_venv
        activate_venv
        cd "$SCRIPT_DIR"
        if [ -z "$2" ]; then
            print_error "Usage: ./manage.sh load <file>"
            exit 1
        fi
        $PYTHON_CMD $MANAGE_PY loaddata "$2"
        print_success "Data loaded from $2"
        ;;
    
    # ==================== TESTING COMMANDS ====================
    
    test)
        print_header "Running Tests"
        check_venv
        activate_venv
        cd "$SCRIPT_DIR"
        $PYTHON_CMD $MANAGE_PY test "${@:2}"
        print_success "Tests completed"
        ;;
    
    coverage)
        print_header "Running Tests with Coverage"
        check_venv
        activate_venv
        cd "$SCRIPT_DIR"
        coverage run --source='.' manage.py test "${@:2}"
        coverage report
        print_success "Coverage report generated"
        ;;
    
    # ==================== STATIC FILES & ASSETS ====================
    
    collectstatic)
        print_header "Collecting Static Files"
        check_venv
        activate_venv
        cd "$SCRIPT_DIR"
        $PYTHON_CMD $MANAGE_PY collectstatic --noinput
        print_success "Static files collected"
        ;;
    
    clean-static)
        print_header "Cleaning Static Files"
        check_venv
        cd "$SCRIPT_DIR"
        rm -rf staticfiles
        print_success "Static files directory cleaned"
        ;;
    
    # ==================== MAINTENANCE COMMANDS ====================
    
    check)
        print_header "Django System Check"
        check_venv
        activate_venv
        cd "$SCRIPT_DIR"
        $PYTHON_CMD $MANAGE_PY check
        print_success "All checks passed"
        ;;
    
    clearcache)
        print_header "Clearing Cache"
        check_venv
        activate_venv
        cd "$SCRIPT_DIR"
        $PYTHON_CMD $MANAGE_PY shell -c "from django.core.cache import cache; cache.clear(); print('Cache cleared')"
        print_success "Cache cleared"
        ;;
    
    clearlog)
        print_header "Clearing Logs"
        rm -f logs/*.log
        print_success "Log files cleared"
        ;;
    
    # ==================== BACKUP & RESTORE ====================
    
    backup)
        print_header "Creating Backup"
        TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
        BACKUP_DIR="backups/backup_$TIMESTAMP"
        mkdir -p "$BACKUP_DIR"
        
        print_info "Backing up database..."
        cp "$SCRIPT_DIR/db.sqlite3" "$BACKUP_DIR/"
        
        print_info "Backing up media files..."
        cp -r "$SCRIPT_DIR/media" "$BACKUP_DIR/"
        
        print_info "Backing up .env..."
        cp "$SCRIPT_DIR/.env" "$BACKUP_DIR/" 2>/dev/null || true
        
        print_success "Backup created in $BACKUP_DIR"
        ;;
    
    # ==================== INSTALLATION ====================
    
    install)
        print_header "Installing Dependencies"
        check_venv
        activate_venv
        cd "$SCRIPT_DIR"
        pip install -r requirement.txt
        print_success "Dependencies installed"
        ;;
    
    freeze)
        print_header "Freezing Requirements"
        check_venv
        activate_venv
        pip freeze > requirements_frozen.txt
        print_success "Requirements frozen to requirements_frozen.txt"
        ;;
    
    # ==================== HELP ====================
    
    help|--help|-h)
        echo -e "${BLUE}"
        echo "╔════════════════════════════════════════════════════════════╗"
        echo "║   🍔 HUNGRY HO - Management Commands 🍔                    ║"
        echo "╚════════════════════════════════════════════════════════════╝"
        echo -e "${NC}"
        echo ""
        echo -e "${GREEN}DEVELOPMENT COMMANDS:${NC}"
        echo "  migrate              Create and apply database migrations"
        echo "  makemigrations       Create new migrations (optional app)"
        echo "  shell                Start Django interactive shell"
        echo "  dbshell              Start database shell"
        echo "  runserver            Start development server (port 8000)"
        echo "  superuser            Create superuser account"
        echo ""
        echo -e "${GREEN}DATABASE COMMANDS:${NC}"
        echo "  flush                Delete all data from database"
        echo "  dump                 Export database to JSON"
        echo "  load <file>          Import database from JSON file"
        echo ""
        echo -e "${GREEN}TESTING COMMANDS:${NC}"
        echo "  test [app]           Run tests (optional: specific app)"
        echo "  coverage [app]       Run tests with coverage report"
        echo ""
        echo -e "${GREEN}STATIC FILES & ASSETS:${NC}"
        echo "  collectstatic        Collect static files"
        echo "  clean-static         Remove static files directory"
        echo ""
        echo -e "${GREEN}MAINTENANCE COMMANDS:${NC}"
        echo "  check                Run Django system checks"
        echo "  clearcache           Clear application cache"
        echo "  clearlog             Clear log files"
        echo ""
        echo -e "${GREEN}BACKUP & RESTORE:${NC}"
        echo "  backup               Create database and media backup"
        echo ""
        echo -e "${GREEN}INSTALLATION:${NC}"
        echo "  install              Install dependencies from requirement.txt"
        echo "  freeze               Freeze current dependencies"
        echo ""
        echo -e "${GREEN}EXAMPLES:${NC}"
        echo "  ./manage.sh migrate"
        echo "  ./manage.sh runserver"
        echo "  ./manage.sh test users"
        echo "  ./manage.sh dump"
        echo "  ./manage.sh load data/dump_20241128_120000.json"
        echo ""
        ;;
    
    *)
        print_error "Unknown command: $1"
        echo "Use './manage.sh help' for available commands"
        exit 1
        ;;
esac

#!/bin/bash

################################################################################
# Hungry Ho Application - Production Deployment Script
# This script handles production setup with Gunicorn and Nginx
################################################################################

set -e  # Exit on any error

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_CMD="python3"
APP_USER="www-data"
APP_GROUP="www-data"
GUNICORN_WORKERS=4
GUNICORN_BIND="127.0.0.1:8000"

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
# 1. Check if running as root
################################################################################

check_root() {
    print_header "STEP 1: Checking Permissions"
    
    if [[ $EUID -ne 0 ]]; then
        print_error "This script must be run as root for production deployment"
        exit 1
    fi
    
    print_success "Running as root"
}

################################################################################
# 2. Install System Dependencies
################################################################################

install_system_deps() {
    print_header "STEP 2: Installing System Dependencies"
    
    print_info "Updating package manager..."
    apt-get update > /dev/null 2>&1
    
    print_info "Installing required packages..."
    apt-get install -y \
        python3 \
        python3-pip \
        python3-venv \
        postgresql \
        postgresql-contrib \
        redis-server \
        nginx \
        certbot \
        python3-certbot-nginx \
        curl \
        wget \
        git \
        supervisor \
        > /dev/null 2>&1
    
    print_success "System dependencies installed"
}

################################################################################
# 3. Set Up PostgreSQL Database
################################################################################

setup_postgresql() {
    print_header "STEP 3: Setting Up PostgreSQL Database"
    
    print_info "Starting PostgreSQL..."
    systemctl start postgresql || true
    systemctl enable postgresql
    print_success "PostgreSQL started"
    INFO code 400, message Bad request version ('\x00\x12\x00\x10\x04\x03\x08\x04\x04\x01\x05\x03\x08\x05\x05\x01\x08\x06\x06\x01ÿ\x01\x00\x01\x00\x00')
ERROR You're accessing the development server over HTTPS, but it only supports HTTP.
INFO code 400, message Bad request version ('\x00\x02\x01\x00\x00#\x00\x00DÍ\x00\x05\x00\x03\x02h2\x00\x17\x00\x00\x00\x05\x00\x05\x01\x00\x00\x00\x00\x00\x1b\x00\x03\x02\x00\x02\x00')
ERROR You're accessing the development server over HTTPS, but it only supports HTTP.
INFO code 400, message Bad request version ('LAìÁð\x84\x9a¤\x173\x00w\x19±')
ERROR You're accessing the development server over HTTPS, but it only supports HTTP.
INFO code 400, message Bad request syntax ('\x16\x03\x01\x06à\x01\x00\x06Ü\x03\x03X¡¹;ì\x82\x11í\x08Ã\x9cÿZ\x89÷S\x00°\x035ñäz~{Ù\x96Â\x7f')
ERROR You're accessing the development server over HTTPS, but it only supports HTTP.
INFO code 400, message Bad request version ('åÍ¾1rÜÆ\x96/Öz¡Ö')
ERROR You're accessing the development server over HTTPS, but it only supports HTTP.
INFO code 400, message Bad request version (':_')
ERROR You're accessing the development server over HTTPS, but it only supports HTTP.
INFO code 400, message Bad request version ('jj\x13\x01\x13\x02\x13\x03À+À/À,À0Ì©Ì¨À\x13À\x14\x00\x9c\x00\x9d\x00/\x005\x01\x00\x06s\x8a\x8a\x00\x00\x00#\x00\x00\x00')
ERROR You're accessing the development server over HTTPS, but it only supports HTTP.
INFO code 400, message Bad request version ('@')
ERROR You're accessing the development server over HTTPS, but it only supports HTTP.
    print_info "Creating database and user..."
    sudo -u postgres psql <<EOF || true
CREATE USER hungryho_user WITH PASSWORD 'secure-password-change-this';
CREATE DATABASE hungryho_db OWNER hungryho_user;
ALTER ROLE hungryho_user SET client_encoding TO 'utf8';
ALTER ROLE hungryho_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE hungryho_user SET default_transaction_deferrable TO on;
ALTER ROLE hungryho_user SET default_transaction_level TO 'read committed';
EOF
    
    print_success "PostgreSQL database created"
}

################################################################################
# 4. Set Up Redis Cache
################################################################################

setup_redis() {
    print_header "STEP 4: Setting Up Redis Cache"
    
    print_info "Starting Redis server..."
    systemctl start redis-server || true
    systemctl enable redis-server
    print_success "Redis started"
}

################################################################################
# 5. Install Python Dependencies
################################################################################

install_python_deps() {
    print_header "STEP 5: Installing Python Dependencies"
    
    cd "$SCRIPT_DIR"
    
    print_info "Creating virtual environment..."
    $PYTHON_CMD -m venv env
    
    print_info "Activating virtual environment and installing packages..."
    source env/bin/activate
    pip install --upgrade pip setuptools wheel > /dev/null 2>&1
    pip install -r requirement.txt
    pip install gunicorn psycopg2-binary
    
    print_success "Python dependencies installed"
}

################################################################################
# 6. Configure Environment
################################################################################

configure_environment() {
    print_header "STEP 6: Configuring Environment"
    
    if [ ! -f "$SCRIPT_DIR/.env" ]; then
        print_warning "Creating .env from .env.example..."
        cp "$SCRIPT_DIR/.env.example" "$SCRIPT_DIR/.env"
        
        print_info "Please edit .env with production settings:"
        print_info "  - SECRET_KEY: Generate with: python -c \"from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())\""
        print_info "  - DEBUG: Set to False"
        print_info "  - ALLOWED_HOSTS: Set your domain"
        print_info "  - Database credentials"
        print_info "  - Cache settings"
        
        print_warning "Edit .env file and run this script again"
        exit 1
    fi
    
    print_success ".env configured"
}

################################################################################
# 7. Run Django Migrations
################################################################################

run_django_migrations() {
    print_header "STEP 7: Running Django Migrations"
    
    cd "$SCRIPT_DIR"
    source env/bin/activate
    
    print_info "Running migrations..."
    $PYTHON_CMD manage.py migrate
    
    print_info "Collecting static files..."
    $PYTHON_CMD manage.py collectstatic --noinput
    
    print_success "Django migrations completed"
}

################################################################################
# 8. Create Gunicorn Configuration
################################################################################

create_gunicorn_config() {
    print_header "STEP 8: Creating Gunicorn Configuration"
    
    cat > "$SCRIPT_DIR/gunicorn_config.py" << 'EOF'
import os
import multiprocessing

# Server socket
bind = "127.0.0.1:8000"
backlog = 2048

# Worker processes
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
worker_connections = 1000
timeout = 30
keepalive = 2

# Logging
accesslog = "/var/log/gunicorn/access.log"
errorlog = "/var/log/gunicorn/error.log"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'

# Process naming
proc_name = "hungry-ho-gunicorn"

# Server mechanics
daemon = False
pidfile = "/var/run/gunicorn/hungry-ho.pid"
umask = 0o022
user = "www-data"
group = "www-data"
tmp_upload_dir = None

# Reload workers when code changes
reload = False
reload_extra_files = []

# SSL (if needed)
# keyfile = "/path/to/keyfile"
# certfile = "/path/to/certfile"
# ca_certs = "/path/to/ca_certs"

# Application
raw_env = ["DJANGO_SETTINGS_MODULE=hungryho.settings"]
EOF
    
    print_success "Gunicorn configuration created"
}

################################################################################
# 9. Create Systemd Service
################################################################################

create_systemd_service() {
    print_header "STEP 9: Creating Systemd Service"
    
    cat > "/etc/systemd/system/hungry-ho.service" << EOF
[Unit]
Description=Hungry Ho Gunicorn Application Server
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=$SCRIPT_DIR
ExecStart=$SCRIPT_DIR/env/bin/gunicorn \\
    --config $SCRIPT_DIR/gunicorn_config.py \\
    hungryho.wsgi:application
ExecReload=/bin/kill -s HUP \$MAINPID
KillMode=mixed
KillSignal=SIGTERM
Restart=on-failure
RestartSec=5s

[Install]
WantedBy=multi-user.target
EOF
    
    systemctl daemon-reload
    systemctl enable hungry-ho.service
    
    print_success "Systemd service created"
}

################################################################################
# 10. Configure Nginx
################################################################################

configure_nginx() {
    print_header "STEP 10: Configuring Nginx"
    
    read -p "Enter your domain name: " DOMAIN
    
    cat > "/etc/nginx/sites-available/hungry-ho" << EOF
upstream hungry_ho {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name $DOMAIN www.$DOMAIN;
    client_max_body_size 10M;

    # Redirect HTTP to HTTPS
    return 301 https://\$server_name\$request_uri;
}

server {
    listen 443 ssl http2;
    server_name $DOMAIN www.$DOMAIN;
    client_max_body_size 10M;

    # SSL certificates (Let's Encrypt)
    ssl_certificate /etc/letsencrypt/live/$DOMAIN/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/$DOMAIN/privkey.pem;

    # SSL configuration
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "DENY" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Gzip compression
    gzip on;
    gzip_types text/plain text/css text/xml text/javascript application/json application/javascript application/xml+rss;
    gzip_min_length 1000;
    gzip_vary on;

    # Proxy settings
    location / {
        proxy_pass http://hungry_ho;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }

    # Static files
    location /static/ {
        alias $SCRIPT_DIR/staticfiles/;
        expires 30d;
    }

    # Media files
    location /media/ {
        alias $SCRIPT_DIR/media/;
        expires 7d;
    }
}
EOF
    
    ln -sf /etc/nginx/sites-available/hungry-ho /etc/nginx/sites-enabled/
    rm -f /etc/nginx/sites-enabled/default
    
    nginx -t > /dev/null
    systemctl restart nginx
    
    print_success "Nginx configured"
}

################################################################################
# 11. Set Up SSL Certificate
################################################################################

setup_ssl_certificate() {
    print_header "STEP 11: Setting Up SSL Certificate"
    
    read -p "Enter your email for Let's Encrypt: " EMAIL
    read -p "Enter your domain: " DOMAIN
    
    print_info "Obtaining SSL certificate..."
    certbot certonly --nginx -d $DOMAIN -d www.$DOMAIN --non-interactive --agree-tos -m $EMAIL
    
    # Set up auto-renewal
    systemctl enable certbot.timer
    systemctl start certbot.timer
    
    print_success "SSL certificate installed and auto-renewal enabled"
}

################################################################################
# 12. Set File Permissions
################################################################################

set_permissions() {
    print_header "STEP 12: Setting File Permissions"
    
    chown -R www-data:www-data "$SCRIPT_DIR"
    chmod -R 755 "$SCRIPT_DIR"
    chmod -R 775 "$SCRIPT_DIR/media"
    chmod -R 775 "$SCRIPT_DIR/logs"
    
    # Create log directories
    mkdir -p /var/log/gunicorn
    mkdir -p /var/run/gunicorn
    chown -R www-data:www-data /var/log/gunicorn
    chown -R www-data:www-data /var/run/gunicorn
    
    print_success "File permissions set"
}

################################################################################
# 13. Start Services
################################################################################

start_services() {
    print_header "STEP 13: Starting Services"
    
    print_info "Starting Hungry Ho service..."
    systemctl start hungry-ho
    systemctl status hungry-ho
    
    print_info "Restarting Nginx..."
    systemctl restart nginx
    
    print_success "All services started"
}

################################################################################
# 14. Display Summary
################################################################################

display_summary() {
    print_header "DEPLOYMENT COMPLETE"
    
    print_success "Hungry Ho is now deployed in production!"
    echo ""
    echo -e "${BLUE}Access your application:${NC}"
    read -p "Enter your domain: " DOMAIN
    echo "  URL: https://$DOMAIN"
    echo "  Admin: https://$DOMAIN/admin"
    echo "  API: https://$DOMAIN/api"
    echo ""
    echo -e "${BLUE}Service Management:${NC}"
    echo "  View logs: sudo journalctl -u hungry-ho -f"
    echo "  Restart: sudo systemctl restart hungry-ho"
    echo "  Status: sudo systemctl status hungry-ho"
    echo ""
    echo -e "${BLUE}Database:${NC}"
    echo "  PostgreSQL: psql -U hungryho_user -d hungryho_db"
    echo "  Redis: redis-cli"
    echo ""
    echo -e "${BLUE}Nginx:${NC}"
    echo "  Restart: sudo systemctl restart nginx"
    echo "  Test config: sudo nginx -t"
    echo ""
    echo -e "${YELLOW}Important: Update .env with production settings!${NC}"
    echo ""
}

################################################################################
# Main Execution Flow
################################################################################

main() {
    clear
    
    echo -e "${BLUE}"
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║   🍔 HUNGRY HO - Production Deployment Script 🍔           ║"
    echo "║          Automated Production Environment Setup            ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    
    check_root
    install_system_deps
    setup_postgresql
    setup_redis
    install_python_deps
    configure_environment
    run_django_migrations
    create_gunicorn_config
    create_systemd_service
    configure_nginx
    setup_ssl_certificate
    set_permissions
    start_services
    display_summary
}

trap 'print_error "Deployment failed. Please check errors above."; exit 1' ERR

main "$@"

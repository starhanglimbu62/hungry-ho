# 🍔 Hungry Ho - Executable Scripts Guide

## Overview

The Hungry Ho application now has **3 executable shell scripts** for complete setup, management, and deployment:

- **`quick_start.sh`** - Development setup and launch (POSIX-compatible)
- **`manage.sh`** - Daily management and development commands
- **`run_app.sh`** - Comprehensive setup with detailed steps (bash)
- **`deploy_production.sh`** - Production deployment (requires root)

---

## 🚀 Quick Start (Recommended for Development)

### Run Everything in One Command

```bash
./quick_start.sh
```

This script automatically:
1. ✓ Activates virtual environment
2. ✓ Installs all dependencies
3. ✓ Checks environment configuration (.env)
4. ✓ Verifies Django configuration
5. ✓ Runs database migrations
6. ✓ Collects static files
7. ✓ Checks/creates superuser
8. ✓ Starts development server on http://localhost:8000

**Output:**
```
╔════════════════════════════════════════════════════════════╗
║     🍔 HUNGRY HO - Quick Start Setup & Launch 🍔           ║
╚════════════════════════════════════════════════════════════╝

✓ Step 1: Activating virtual environment...
✓ Step 2: Installing dependencies...
✓ Step 3: Checking environment configuration...
✓ Step 4: Running Django system checks...
✓ Step 5: Running database migrations...
✓ Step 6: Collecting static files...
✓ Step 7: Checking superuser...

🌐 Access your application:
   Website:  http://localhost:8000
   Admin:    http://localhost:8000/admin
   API:      http://localhost:8000/api
```

---

## 📋 Management Commands (`manage.sh`)

Quick access to common development tasks:

### Development Commands

```bash
./manage.sh runserver      # Start development server
./manage.sh shell          # Django interactive shell
./manage.sh dbshell        # Database shell
./manage.sh superuser      # Create superuser account
```

### Database Commands

```bash
./manage.sh migrate        # Create and apply migrations
./manage.sh makemigrations # Create new migrations for an app
./manage.sh flush          # Delete all database data (with confirmation)
./manage.sh dump           # Export database to JSON (data/dump_TIMESTAMP.json)
./manage.sh load <file>    # Import database from JSON file
```

### Testing Commands

```bash
./manage.sh test                    # Run all tests
./manage.sh test users              # Run tests for specific app
./manage.sh coverage                # Run tests with coverage report
./manage.sh coverage users          # Coverage for specific app
```

### Static Files & Assets

```bash
./manage.sh collectstatic   # Collect static files
./manage.sh clean-static    # Remove static files directory
```

### Maintenance Commands

```bash
./manage.sh check           # Run Django system checks
./manage.sh clearcache      # Clear application cache
./manage.sh clearlog        # Clear log files
```

### Backup & Restore

```bash
./manage.sh backup          # Create backup of database and media files
```

### Installation

```bash
./manage.sh install         # Install dependencies from requirement.txt
./manage.sh freeze          # Export current environment to requirements_frozen.txt
```

### Help

```bash
./manage.sh help            # Show all available commands
./manage.sh --help
./manage.sh -h
```

### Examples

```bash
./manage.sh runserver          # Start development server
./manage.sh migrate            # Run migrations
./manage.sh test users         # Run tests for users app
./manage.sh dump               # Backup database
./manage.sh load data/dump_20241128_120000.json  # Restore database
```

---

## 🔧 Comprehensive Setup (`run_app.sh`)

For detailed step-by-step setup with comprehensive output:

```bash
./run_app.sh
```

**11-Step Process:**
1. Check Python installation
2. Setup virtual environment
3. Install dependencies
4. Check environment configuration
5. Verify Django configuration
6. Run database migrations
7. Create superuser (interactive)
8. Collect static files
9. Create cache tables
10. Display server information
11. Start development server

**Features:**
- Color-coded output (red/green/yellow/blue)
- Detailed progress indicators
- Error handling with helpful messages
- Virtual environment management

---

## 🌐 Production Deployment (`deploy_production.sh`)

For deploying to a production server (Ubuntu/Debian):

```bash
sudo ./deploy_production.sh
```

**Requirements:**
- Root/sudo access
- Ubuntu or Debian-based system
- Internet connection

**13-Step Process:**
1. Check root privileges
2. Install system dependencies (Python, PostgreSQL, Redis, Nginx, Certbot)
3. Setup PostgreSQL database
4. Setup Redis cache
5. Install Python dependencies
6. Configure environment (.env)
7. Run Django migrations
8. Create Gunicorn configuration
9. Create systemd service
10. Configure Nginx
11. Setup SSL certificate (Let's Encrypt)
12. Set file permissions
13. Start services

**Features:**
- Automatic PostgreSQL setup
- Redis cache configuration
- Gunicorn with multiple workers
- Nginx reverse proxy
- Let's Encrypt SSL/TLS
- Systemd service management
- Automatic service startup

---

## 📁 Project Structure

```
hungry-ho/
├── quick_start.sh          # ⭐ Recommended: Quick development setup
├── manage.sh               # Daily management commands
├── run_app.sh              # Comprehensive setup script
├── deploy_production.sh     # Production deployment
├── .env                    # Development environment (created by scripts)
├── .env.example            # Environment template
├── manage.py               # Django management
├── requirement.txt         # Python dependencies
├── db.sqlite3              # Development database
└── hungryho/               # Main Django project
```

---

## 🎯 Typical Development Workflow

### First Time Setup

```bash
# Clone/extract the project
cd hungry-ho

# Run complete setup and start server
./quick_start.sh
```

### Daily Development

```bash
# Terminal 1: Start server
./manage.sh runserver

# Terminal 2: Django shell for testing
./manage.sh shell

# Run tests
./manage.sh test

# Make migrations for new models
./manage.sh makemigrations
./manage.sh migrate
```

### Before Commit

```bash
# Run all tests
./manage.sh test

# Check Django system
./manage.sh check

# Backup database
./manage.sh backup
```

---

## 🔒 Environment Configuration

The scripts use `.env` for configuration:

```bash
# Copy the template
cp .env.example .env

# Edit with your settings
nano .env
```

### Development `.env` (created automatically)

```env
DEBUG=True
SECRET_KEY=django-insecure-dev-key
ALLOWED_HOSTS=localhost,127.0.0.1
DB_ENGINE=django.db.backends.sqlite3
SECURE_SSL_REDIRECT=False
SESSION_COOKIE_SECURE=False
```

### Production `.env` (for deploy_production.sh)

```env
DEBUG=False
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DB_ENGINE=django.db.backends.postgresql
DB_NAME=hungryho_db
DB_USER=hungryho_user
DB_PASSWORD=secure-password
DB_HOST=localhost
DB_PORT=5432
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
```

---

## 🌐 Access the Application

Once the server is running:

### Web Interface
- **Main Site:** http://localhost:8000
- **Admin Panel:** http://localhost:8000/admin
- **API:** http://localhost:8000/api

### Create Superuser for Admin

```bash
# Interactive method
./manage.sh superuser

# Or after server is running, use the command:
python manage.py createsuperuser
```

### API Documentation

- **OpenAPI Schema:** http://localhost:8000/api/schema/
- **Swagger UI:** http://localhost:8000/api/docs/

---

## ⚠️ Troubleshooting

### Virtual Environment Issues

```bash
# Recreate virtual environment
rm -rf env
python3 -m venv env
source env/bin/activate
pip install -r requirement.txt
```

### Database Issues

```bash
# Reset database (WARNING: Deletes all data)
./manage.sh flush

# Or delete and recreate
rm db.sqlite3
./manage.sh migrate
```

### Port Already in Use

```bash
# Run on different port
python3 manage.py runserver 8001
```

### Permission Issues

```bash
# Fix script permissions
chmod +x *.sh

# Fix directory permissions
chmod -R 755 .
```

---

## 📊 Service Management (Production)

After deployment with `deploy_production.sh`:

```bash
# View service status
sudo systemctl status hungry-ho

# View logs
sudo journalctl -u hungry-ho -f

# Restart service
sudo systemctl restart hungry-ho

# Stop service
sudo systemctl stop hungry-ho

# Start service
sudo systemctl start hungry-ho
```

---

## 🔄 CI/CD Integration

### GitHub Actions Example

```yaml
name: Test & Deploy
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Setup Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.11
      - name: Install dependencies
        run: pip install -r requirement.txt
      - name: Run tests
        run: ./manage.sh test
      - name: Check Django
        run: ./manage.sh check
```

---

## 📚 Additional Resources

### Django Documentation
- https://docs.djangoproject.com/en/5.2/

### SEO & Deployment
- See `DEPLOYMENT_GUIDE.md` for complete production setup
- See `.env.example` for all configuration options
- See `hungyho/seo_config.py` for SEO utilities

### Management
- `hungryho/utils.py` - Utility functions and decorators
- `documentation/` - Architecture and design docs

---

## 🎉 Quick Reference Card

```bash
# Setup & Run
./quick_start.sh                    # Complete setup + run
./manage.sh help                    # Show all commands

# Development
./manage.sh runserver               # Start server
./manage.sh shell                   # Python shell
./manage.sh test                    # Run tests
./manage.sh migrate                 # Database migrations
./manage.sh makemigrations          # Create migrations

# Database
./manage.sh dump                    # Backup database
./manage.sh load <file>             # Restore database
./manage.sh flush                   # Delete all data

# Maintenance
./manage.sh check                   # System check
./manage.sh collectstatic           # Static files
./manage.sh clearcache              # Clear cache

# Production
sudo ./deploy_production.sh          # Full deployment
sudo systemctl status hungry-ho      # Service status
sudo journalctl -u hungry-ho -f      # View logs
```

---

## 📝 Notes

- All scripts are POSIX-compatible (bash and sh)
- Color output works in most modern terminals
- Scripts handle errors gracefully with helpful messages
- Virtual environment is managed automatically
- Database migrations are applied automatically
- Static files are collected automatically
- `.env` is created from `.env.example` if missing

---

**Happy Coding! 🍔**

For issues or questions, refer to:
- `DEPLOYMENT_GUIDE.md` - Production deployment
- `documentation/QUICK_START.md` - Getting started
- `documentation/DEVELOPER_GUIDE.md` - Development setup

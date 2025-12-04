<div align="center">
  <img src="static/images/logo.png" alt="Hungry Ho Logo" width="300" height="auto">
</div>

# Hungry Ho

A recipe discovery and meal planning application with a web-first design and PWA support.

## Overview

Hungry Ho is a full-stack application designed to help users discover, save, and manage recipes. The project features a Django backend with Tailwind CSS frontend and Progressive Web App (PWA) support for cross-platform accessibility.

**Tech Stack:**
- **Backend**: Django 5.2 + Django REST Framework
- **Frontend**: Tailwind CSS, Django Templates
- **Database**: SQLite (development) / PostgreSQL (production)
- **Recipe Data**: Local dataset at `data/local_recipes.json`
- **Authentication**: Custom User model with emergency login support

## ✨ Key Features

### ✅ **Working Features**
- **Recipe Discovery**: Search and browse recipes with responsive UI
- **Detailed Recipe Pages**: View full ingredient lists, instructions, and preparation details
- **Pantry Management**: Track ingredients with expiration dates and locations
- **Emotion Recognition**: AI-powered emotion detection (mock mode for demo)
- **User Authentication**: Secure login with emergency demo access
- **PWA Support**: Install as standalone app with offline capabilities

### 🔧 **Recent Fixes & Improvements**
1. **Code Cleanup**: Removed duplicate `nutrition_tracker` app and unnecessary files
2. **Emotion Recognition**: Fixed service with mock AI detection for demo
3. **Pantry System**: Fixed ingredient linkage and item creation
4. **URL Routing**: Cleaned broken imports and optimized endpoints
5. **Project Structure**: Streamlined for better maintainability

## 🚀 Quick Start

### Prerequisites
- Python 3.11 or higher
- Git

### Local Development Setup

```bash
# 1. Clone the repository
git clone https://github.com/LakheLimbu/hungry-ho.git
cd hungry-ho

# 2. Create virtual environment
python -m venv env

# 3. Activate environment
# Windows:
.\env\Scripts\activate
# Linux/Mac:
source env/bin/activate

# 4. Install dependencies
pip install -r requirement.txt

# 5. Setup database
python manage.py migrate

# 6. Import recipe data
python manage.py import_local_recipes data/local_recipes.json

# 7. Create admin user (optional)
python manage.py createsuperuser

# 8. Run development server
python manage.py runserver
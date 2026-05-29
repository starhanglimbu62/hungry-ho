<div align="center">
  <img src="static/images/logo.png" alt="Hungry Ho Logo" width="280" height="auto">

  <h1>Hungry Ho</h1>
  <p><strong>Recipe discovery and meal planning — built with Django, powered by AI emotion detection, deployable as a PWA.</strong></p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
    <img src="https://img.shields.io/badge/Django-5.2-092E20?style=flat-square&logo=django&logoColor=white" alt="Django">
    <img src="https://img.shields.io/badge/DRF-REST_API-red?style=flat-square" alt="DRF">
    <img src="https://img.shields.io/badge/Tailwind_CSS-3.x-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white" alt="Tailwind">
    <img src="https://img.shields.io/badge/PWA-Supported-5A0FC8?style=flat-square&logo=pwa&logoColor=white" alt="PWA">
  </p>

  <p>
    <a href="#what-is-hungry-ho">Overview</a> •
    <a href="#features">Features</a> •
    <a href="#tech-stack">Tech Stack</a> •
    <a href="#quick-start">Quick Start</a> •
    <a href="#api-endpoints">API</a> •
    <a href="#project-structure">Structure</a>
  </p>
</div>

---

## What Is Hungry Ho?

Hungry Ho is a full-stack recipe discovery and meal planning web app. Users search and browse recipes, manage their pantry with expiration tracking, and get meal suggestions — including an AI-powered emotion detection layer that recommends food based on mood.

Built on Django 5.2 with a REST API backend, Tailwind CSS frontend, and Progressive Web App support so it installs and runs offline on any device.

---

## Features

### Core Functionality

| Feature | Description |
|--------|-------------|
| Recipe Discovery | Search and browse a local recipe dataset with a responsive UI |
| Detailed Recipe Pages | Full ingredient lists, step-by-step instructions, and prep details |
| Pantry Management | Track ingredients with expiration dates and storage locations |
| Emotion-Based Suggestions | AI emotion detection recommends recipes based on detected mood |
| User Authentication | Custom user model with secure login and emergency demo access |
| PWA Support | Installable as a standalone app with offline capabilities |
| REST API | DRF-powered endpoints for all core resources |

### Technical Highlights

- Custom Django user model with extended authentication
- Modular app architecture: `recipes`, `pantry`, `emotion_recognition`, `accounts`
- Local JSON recipe dataset imported via custom management command
- PWA manifest + service worker for offline-first behavior
- Tailwind CSS compiled with Django integration
- SQLite in development, PostgreSQL-ready for production

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Django 5.2, Django REST Framework |
| Frontend | Tailwind CSS, Django Templates |
| Database | SQLite (dev) / PostgreSQL (prod) |
| AI Layer | Emotion recognition module (mock + real mode) |
| Auth | Custom User model, session-based |
| Deployment | PWA-ready, WSGI/ASGI compatible |
| Data | Local recipe JSON dataset |

---

## Quick Start

### Prerequisites

- Python 3.11+
- Git

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/LakheLimbu/hungry-ho.git
cd hungry-ho

# 2. Create and activate virtual environment
python -m venv env

# Windows
.\env\Scripts\activate

# Linux / Mac
source env/bin/activate

# 3. Install dependencies
pip install -r requirement.txt

# 4. Apply migrations
python manage.py migrate

# 5. Import recipe data
python manage.py import_local_recipes data/local_recipes.json

# 6. (Optional) Create admin user
python manage.py createsuperuser

# 7. Run development server
python manage.py runserver
```

Visit `http://127.0.0.1:8000` in your browser.

---

## Project Structure

```
hungry-ho/
├── accounts/                  # Custom user model + authentication
├── recipes/                   # Recipe discovery, search, detail views
├── pantry/                    # Ingredient tracking with expiry + location
├── emotion_recognition/       # AI mood detection + recipe suggestions
├── data/
│   └── local_recipes.json     # Local recipe dataset
├── static/
│   └── images/logo.png
├── templates/                 # Django HTML templates
├── manage.py
├── requirement.txt
└── README.md
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/recipes/` | List all recipes |
| GET | `/api/recipes/<id>/` | Recipe detail |
| GET | `/api/pantry/` | List pantry items |
| POST | `/api/pantry/` | Add pantry item |
| POST | `/api/emotion/detect/` | Submit emotion, get suggestions |

Full API documentation available at `/api/docs/` when the server is running.

---

## Environment Variables

Create a `.env` file in the root directory:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
DATABASE_URL=sqlite:///db.sqlite3
ALLOWED_HOSTS=localhost,127.0.0.1
```

---

## Roadmap

- [ ] Real-time emotion detection via webcam
- [ ] PostgreSQL production deployment guide
- [ ] Meal planning calendar view
- [ ] Recipe rating and bookmarking
- [ ] Docker + CI/CD pipeline

---

## Contributing

Pull requests are welcome. For major changes, open an issue first to discuss what you would like to change.

```bash
# Create a feature branch
git checkout -b feature/your-feature-name

# Commit your changes
git commit -m "feat: describe your change"

# Push and open a PR
git push origin feature/your-feature-name
```

---

## License

MIT License. See `LICENSE` for details.

---

<div align="center">
  <p>Built by <a href="https://github.com/LakheLimbu">Lakhe Limbu</a></p>
</div>

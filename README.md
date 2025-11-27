<div align="center">
  <img src="static/images/logo.png" alt="Hungry Ho Logo" width="300" height="auto">
</div>

# Hungry Ho

A recipe discovery and meal planning application with a web-first design and PWA support.

## Overview

Hungry Ho is a full-stack application designed to help users discover, save, and manage recipes. The project includes a Django backend with a Tailwind CSS frontend, a native mobile app built with Expo, and Progressive Web App (PWA) support for cross-platform accessibility.

**Tech Stack:**
- Backend: Django 5.2 + Django REST Framework
- Frontend: Tailwind CSS
- Database: SQLite (development)
 - Recipe Data: local dataset at `data/local_recipes.json` (app prefers local data now)

## Features

- **Recipe Discovery**: Search and browse recipes with a responsive UI
- **Detailed Recipe Pages**: View full ingredient lists, instructions, and preparation details on-site
- **Caching**: Optimized API calls with server-side caching for improved performance
- **PWA Support**: Install as a standalone app on supported devices with offline-first service worker
-- **Web & PWA**: Primary targets — responsive web UI and installable PWA
- **User Features**: Authentication, dietary preferences, pantry tracking, meal planning, and emotion logging

### Managing Recipe Images

Recipes reference `strMealThumb` which can be local (`/media/recipe_images/<id>.jpg`) or a remote URL.

To automatically download remote images and update the project's dataset, use the provided CLI tool:

```sh
# dry-run (shows what would be done)
python scripts/fetch_recipe_images.py --dry-run

# fetch remote images and update data/local_recipes.json
python scripts/fetch_recipe_images.py

# optionally try TheMealDB search to discover images for recipes without a remote thumb
python scripts/fetch_recipe_images.py --try-themealdb
```

You can also use the Django management command to import a new dataset and fetch images during import:

```sh
python manage.py import_local_recipes path/to/myrecipes.json --fetch-images
```

## Installation & Setup

### Prerequisites

- Python 3.11 or higher
- Node.js 16+ and npm
- Git

### Backend Setup (Django)

1. **Clone the repository and navigate to the project:**

```powershell

### Docker-based development (no host OS changes required)

If you cannot or don't want to install OS packages on your host, the project includes a Dockerfile + docker-compose configuration that sets up the development environment with the necessary system libraries.

Quick start (requires Docker / Docker Compose):

```sh
# build & start services (web + redis + optional frontend)
docker compose up --build

# the web server will be reachable at http://127.0.0.1:8000/
```

The `web` container will run migrations automatically (see `docker-compose.yml`). The compose file also exposes Redis for Celery and an optional `frontend` service that runs Vite for development on port 5173.

### Legacy UI retired

This repository previously contained a set of legacy static templates and assets (e.g. `templates/index.html`, `templates/dashboard.html`, `static/css/main.css`, `static/css/style.css`, `static/js/main.js`).

Those legacy pages have been retired in favor of the new Tailwind-based templates under `templates/app/` (the canonical UI). If you still see the old UI on your machine after pulling the latest changes, follow these steps:

1. Restart the Django development server:

```sh
# in project root
. .venv/bin/activate
python manage.py runserver
```

2. Clear browser cache and refresh (service workers can cache old files). You can open DevTools → Application → Service Workers and unregister any service workers, and clear site data.

3. If running in production with collected static files, re-run:

```sh
python manage.py collectstatic --noinput
```

These changes ensure the modern, Tailwind-powered UI is the default app experience.
git clone https://github.com/LakheLimbu/hungry-ho.git
cd hungry-ho
```

2. **Create and activate a Python virtual environment:**

```powershell
python -m venv env
.\env\Scripts\Activate.ps1
```

3. **Install Python dependencies:**

```powershell
pip install -r requirement.txt
```

4. **Run database migrations:**

```powershell
python manage.py migrate
```

5. **Start the development server:**

```powershell
.\scripts\run_dev.ps1
```

The server will start on `http://0.0.0.0:8000/` and is accessible via `http://127.0.0.1:8000/` on your local machine.

### Frontend

The web frontend is built into the Django templates and uses Tailwind CSS for styling. No additional build step is required for development.

**Color Scheme:** Green and Yellow
**Responsive:** Yes, works on desktop, tablet, and mobile browsers

> This project is now focused on the web and PWA experience. Mobile-specific code (Expo/React Native) has been removed from the main repository to simplify maintenance. If you need the archived mobile sources they are available in the `mobile-archive/` directory in the repository root.
### Google Sign-In (web)

The project supports Google Sign-In via Google Identity Services. To enable fully on the web:

1. Create an OAuth client for "Web application" in the Google Cloud Console and add your local dev origin (e.g., http://localhost:8000) to the authorized JavaScript origins.
2. Set the client id in your environment before running Django:

```sh
export GOOGLE_CLIENT_ID="<YOUR_GOOGLE_CLIENT_ID>.apps.googleusercontent.com"
```

3. Confirm `hungryho/settings.py` exposes `GOOGLE_CLIENT_ID` (the templates pull this via a context processor) and restart the server.

On the login and register pages the Google button will render next to the primary action and will either sign the user in (if the account exists) or create/register a new account and redirect to onboarding.

### Local ML-based Emotion Recognition (optional)

This project includes an optional on-premise emotion recognition pipeline using an ONNX model (FER+).

How it works
- The backend will attempt to load a local ONNX model (emotion-ferplus-8.onnx) via onnxruntime.
- If the model is present or can be downloaded automatically, the Django endpoint `/api/emotions/analyze/` will run the model locally and return `{ "emotion": "Happiness", "confidence": 0.92 }`.
- If the local model is missing or inference fails, the endpoint falls back to OpenAI (if configured) or returns a neutral default.

Enable locally
1. Install Python dependencies (onnxruntime added to `requirement.txt`):

```sh
pip install -r requirement.txt
```

2. The first call to the endpoint will attempt to download the ONNX model to `emotions/models/` automatically. You can pre-download it to avoid runtime delays.

3. The service uses OpenCV Haar cascades to detect the face and runs inference on the detected crop.

Notes: ONNX runtime is CPU-only in this repository; for GPU you may need to install a different onnxruntime wheel appropriate for your platform.

- For network issues, use Expo's tunnel mode: `npx expo start --tunnel`

## Progressive Web App (PWA)

The application supports PWA installation with offline capabilities.

### Features

- Installable manifest (`static/manifest.json`)
- Service worker for caching (`static/js/sw.js`)
- Add to home screen on supported browsers

### Testing PWA Locally

1. Open the app in a Chromium-based browser (Chrome, Edge, etc.)
2. Open DevTools (F12) → Application tab
3. Check the "Manifest" and "Service Workers" sections
4. Click "Install" when prompted or use the browser's install button

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Home page with recipe dashboard |
| `/recipes/meal/<meal_id>/` | GET | Full recipe detail page |
| `/api/ping/` | GET | Health check endpoint (JSON) |
| `/search?search=<query>` | GET | Search recipes |

## Project Structure

```
hungry-ho/
├── hungryho/              # Django project settings
├── recipes/               # Recipe management app
├── emotions/              # Emotion tracking app
├── nutrition/             # Nutrition tracking app
├── pantry/                # Pantry management app
├── users/                 # User management and authentication
├── templates/             # Django HTML templates
├── static/                # Static files (CSS, JS, images)
├── mobile-app/            # Expo/React Native mobile app
├── documentation/         # Project documentation
├── scripts/               # Development scripts
└── manage.py              # Django management command
```

## Deployment

### Production Checklist

Before deploying to production:

1. **Security**
   - Set `DEBUG = False` in `hungryho/settings.py`
   - Use environment variables for `SECRET_KEY` and sensitive data
   - Update `ALLOWED_HOSTS` with your domain
   - Configure CORS origins properly (replace `CORS_ALLOW_ALL_ORIGINS = True`)

2. **Server Setup**
   - Use a production WSGI server (Gunicorn, uWSGI)
   - Run behind a reverse proxy (Nginx, Apache)
   - Use HTTPS with valid SSL certificates
   - Configure HSTS headers

3. **Database**
   - Migrate to PostgreSQL or MySQL for production
   - Set up regular backups
   - Configure connection pooling

4. **Static Files**
   - Collect static files: `python manage.py collectstatic`
   - Serve via CDN or static file server

5. **Mobile App**
   - Build production app with EAS: `eas build --platform all`
   - Generate and sign APK/IPA for app stores

See `documentation/PRODUCTION_MOBILE.md` for detailed deployment instructions.

## Troubleshooting

### Missing Files After Git Operations

If you encounter missing files after pushing or cloning:

```powershell
git fetch origin
git checkout main
git pull origin main
```

This project maintains a backup branch `backup-recovered` if you need to reference or restore previous state.

### Server Connection Issues (Mobile)


### Recipe Data Not Loading
- The API has rate limits; wait a few seconds and try again

## Contributing

We welcome contributions to Hungry Ho. Please follow these guidelines:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Make your changes and test thoroughly
4. Commit with clear messages: `git commit -m "Add feature: description"`
5. Push to your fork and create a pull request

**Testing:** Run any existing tests before submitting a PR.

**Code Style:** Follow PEP 8 for Python and standard JavaScript/TypeScript conventions.

## License

This project is provided as-is without a specified license. If you plan to distribute or reuse this code, please add an appropriate license file (MIT recommended).

## Support

For issues, questions, or feature requests, please open an issue on GitHub or contact the maintainers.

---

**Last Updated:** November 2025



<div align="center">
  <img src="static/images/logo.png" alt="Hungry Ho Logo" width="300" height="auto">
</div>

# Hungry Ho

A recipe discovery and meal planning application with web, mobile, and PWA support.

## Overview

Hungry Ho is a full-stack application designed to help users discover, save, and manage recipes. The project includes a Django backend with a Tailwind CSS frontend, a native mobile app built with Expo, and Progressive Web App (PWA) support for cross-platform accessibility.

**Tech Stack:**
- Backend: Django 5.2 + Django REST Framework
- Frontend: Tailwind CSS
- Mobile: Expo / React Native
- Database: SQLite (development)
- Recipe Data: TheMealDB (free, no API key required)

## Features

- **Recipe Discovery**: Search and browse recipes with a responsive UI
- **Detailed Recipe Pages**: View full ingredient lists, instructions, and preparation details on-site
- **Caching**: Optimized API calls with server-side caching for improved performance
- **PWA Support**: Install as a standalone app on supported devices with offline-first service worker
- **Mobile Client**: Native iOS and Android support via Expo
- **User Features**: Authentication, dietary preferences, pantry tracking, meal planning, and emotion logging

## Installation & Setup

### Prerequisites

- Python 3.11 or higher
- Node.js 16+ and npm
- Git

### Backend Setup (Django)

1. **Clone the repository and navigate to the project:**

```powershell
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

## Mobile Development (Expo)

The Expo mobile app is located in the `mobile-app/` directory.

### Setup

1. **Navigate to the mobile app directory:**

```powershell
cd mobile-app
npm install
```

2. **Configure the backend connection:**

For development, you need to point the mobile app at your running Django server. The project includes a helper script:

```powershell
npm run set-backend -- http://10.0.2.2:8000
```

For Android emulator, use `http://10.0.2.2:8000`. For physical devices on your LAN, use your machine's IP address (e.g., `http://192.168.1.100:8000`).

3. **Start the Expo development server:**

```powershell
npx expo start
```

Then select your target platform:
- Press `a` for Android emulator
- Press `i` for iOS simulator
- Press `w` for web preview

### Additional Notes

- For testing on a physical device, ensure it's on the same network as your development machine
- The helper script creates a `src/config/backend.js` file that overrides the default backend URL during development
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

- Verify Django server is running and accessible on your machine
- Check firewall settings allow incoming connections on port 8000
- For physical devices, ensure they're on the same network
- Try using the LAN IP address instead of localhost

### Recipe Data Not Loading

- Verify internet connection (recipes are fetched from TheMealDB)
- Check browser console for API errors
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



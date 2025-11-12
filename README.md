# Hungry Ho

A friendly, slightly hungry recipe web app and companion Expo mobile client.

Think of this as a place where recipes and code meet — no actual cooking required (but hey, if your phone starts sizzling, unplug it).

This repository contains:

- A Django backend (web pages + small JSON endpoints)
- A Tailwind-styled web UI (green & yellow theme)
- PWA support (manifest + simple service worker)
- An Expo-based mobile client in `mobile-app/` with developer helpers

Table of contents
- Features
- Quick start (Web / Backend)
- Mobile (Expo) development
- PWA notes
- Useful endpoints
- Production checklist
- Troubleshooting & git recovery notes
- Contributing
- License

## Features

- Browse recipes on the dashboard (powered by an embedded recipe integration)
- View full recipe pages on-site (no redirecting to external recipe pages)
- Lightweight caching for recipe lookups (keeps TheMealDB calls polite)
- PWA-ready: installable manifest + service worker for offline-ish behavior
- Expo mobile client: use `mobile-app/` for Android/iOS development

## Quick start — Web / Backend (development)

Prerequisites

- Windows / macOS / Linux
- Python 3.11+ (a virtual environment is recommended)
- Node.js + npm (for the mobile app and some helper scripts)

Recommended (PowerShell on Windows):

1. Create & activate the venv

```powershell
python -m venv env
.\env\Scripts\Activate.ps1
```

2. Install Python dependencies

```powershell
pip install -r requirement.txt
```

3. Apply migrations and collect static (if needed)

```powershell
python manage.py migrate
# (optional) python manage.py collectstatic --noinput
```

4. Start the dev server (recommended — uses helper that binds to 0.0.0.0 for device testing)

```powershell
.\scripts\run_dev.ps1
# or, if you prefer plain Django:
python manage.py runserver 0.0.0.0:8000
```

Notes

- The `scripts/run_dev.ps1` helper starts the Django dev server bound to all interfaces so you can test from mobile devices on the same LAN.
- There is a lightweight health endpoint at `/api/ping/` to verify the backend is reachable.

## Mobile development (Expo)

The mobile code lives in `mobile-app/`.

1. Install node deps

```powershell
cd mobile-app
npm install
```

2. Point the mobile app at your running backend

The mobile client includes a tiny helper script that writes a `src/config/backend.js` developer override. For Android emulators use `http://10.0.2.2:8000` as the backend URL.

```powershell
# from repository root
cd mobile-app
npm run set-backend -- http://10.0.2.2:8000
# then start expo
npx expo start --tunnel
```

Tips

- If you use a physical device, start the Django server with `scripts/run_dev.ps1` (binds to 0.0.0.0) and set the backend URL to your machine's LAN IP, e.g. `http://192.168.1.42:8000`.
- If your phone can't reach your machine directly, use a tunnel (ngrok) or Expo's tunnel mode (`expo start --tunnel`).

## PWA notes

- A minimal `static/manifest.json` and `static/js/sw.js` (service worker) are included.
- For local testing: visit the site in a Chromium browser, open DevTools > Application to inspect the manifest and service worker, and try "Install" to add to home screen.
- The current service worker uses a simple cache-first approach for a few static assets. For production, consider using Workbox or a more robust caching strategy.

## Useful endpoints & pages

- Homepage / dashboard — lists recipes and search (see `/`)
- Full recipe page — `/recipes/meal/<id>/` (replace `<id>` with the recipe id)
- Health check — `/api/ping/` (returns JSON with status and timestamp)

Note: recipes are fetched from a free public source and cached on the backend so the site serves recipe detail pages locally.

## Production checklist (short)

1. SECURITY

- Set `DEBUG = False` in `hungryho/settings.py` for production.
- Use a strong `SECRET_KEY` (do not commit it). Prefer environment variables.
- Limit CORS to required origins (replace `CORS_ALLOW_ALL_ORIGINS = True` with `CORS_ALLOWED_ORIGINS` in production).

2. DEPLOY

- Use a production WSGI server (gunicorn/uvicorn) behind a reverse proxy (nginx).
- Serve static files from a CDN or via the web server.
- Use HTTPS and configure HSTS.

3. MOBILE

- For Expo apps, set up EAS or build pipelines for production builds.

## Troubleshooting & git recovery notes

- If files seem missing after a push or after opening the repo elsewhere, try a safe refresh:

```powershell
git fetch origin
git checkout main
git pull origin main
```

- This project has a recovery snapshot in the `backup-recovered` branch (if you ever need to compare or restore).

- If you're not sure about a command, ask — better to be cautious than to accidentally delete a file you love.

## Contributing

All contributions are welcome. Small, human-looking commits are preferred (short message, explain why). A few guidelines:

- Run linters/tests (if present) before opening a PR.
- Keep UI changes focused and incremental.
- For mobile changes, test both Android and iOS where possible.

If you want, open an issue with the feature idea and I (or someone else) can help implement it. Bonus points for including a tasty recipe.

## License

This repository does not include a license file by default — add one (MIT is friendly) if you intend to allow reuse.

---

Thanks for building Hungry Ho! If the README hasn't convinced you to make dinner yet, at least your codebase will look a little more appetizing. Questions? Ask away — I promise not to critique your spice choices.



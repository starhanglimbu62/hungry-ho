# Hungry Ho - Frontend SPA (minimal)

This folder contains a minimal Vite + React SPA intended to replace the server-rendered onboarding with a single-page experience.

Quick start (frontend only):

1. From `frontend/` install dependencies:

```bash
cd frontend
npm install
```

2. Start dev server:

```bash
npm run dev
```

3. Build for production (places files into `static/frontend`):

```bash
npm run build
```

Notes:
- The Vite build is configured to output into `static/frontend` so Django can serve the built assets via `STATICFILES`.
- The SPA is intentionally minimal: it includes pages `Register`, `Login` (Google Identity), and `Onboarding`.
- On Google sign-in success the SPA will call `POST /api/auth/google/`. For local testing set `window.GOOGLE_CLIENT_ID` in the browser console or adapt the code to expose a config.

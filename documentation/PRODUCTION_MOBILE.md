# Production & Release Guide — Mobile and Backend

This document summarizes recommended steps to prepare the Hungry Ho backend and mobile app for production (Android and iOS), plus deployment notes and security recommendations.

## Overview
Two shipping targets:
- Native apps (Expo/EAS) for Android (Play Store) and iOS (App Store).
- Progressive Web App (PWA) served from the Django backend for quick install on mobile browsers.

Both require a secure, production-ready backend (HTTPS, proper CORS and allowed hosts, environment variables, and logging).

---

## Backend (Django) production checklist
1. Secrets & env config
   - Never store `SECRET_KEY` or credentials in source. Use environment variables or a secrets manager.
   - Example: set `SECRET_KEY`, `DATABASE_URL`, broker URLs, `OPENAI_API_KEY` in env.
2. DEBUG = False
   - Set `DEBUG = False` in production.
3. ALLOWED_HOSTS
   - Set `ALLOWED_HOSTS` to the exact hostnames you will serve (e.g., `['api.yourdomain.com']`).
4. CORS
   - Replace `CORS_ALLOW_ALL_ORIGINS = True` with a whitelist:
     ```py
     CORS_ALLOWED_ORIGINS = [
       'https://your-frontend-domain.com',
       'https://app.yourdomain.com',
     ]
     ```
   - Do NOT leave `CORS_ALLOW_ALL_ORIGINS = True` in production.
5. Static files and media
   - Collect static files: `python manage.py collectstatic`
   - Serve static files via CDN or Nginx in front of your application server.
6. WSGI/ASGI server
   - Use Gunicorn/Uvicorn + Nginx as reverse proxy. Configure timeouts and keepalive appropriately.
7. HTTPS
   - Terminate TLS at the reverse proxy (Nginx) or use a managed TLS load balancer. Use Let's Encrypt for certificates.
8. Rate limiting & security
   - Consider adding throttling in DRF and request size limits.
   - Add monitoring (Sentry), log aggregation, and a basic intrusion detection alerting policy.
9. Database
   - Use a production-grade DB (Postgres recommended). Configure backups and migrations strategy.
10. CI/CD
   - Add continuous testing and automated deploys. Run migrations safely on deploy.

---

## PWA (web) production notes
- Keep `manifest.json` and icons stored in `static/` and served over HTTPS.
- Use a more robust service worker (e.g., Workbox) for caching strategies and offline fallbacks.
- Test installability using Lighthouse and on multiple devices.
- Configure proper caching headers for API responses where appropriate (Cache-Control).

---

## Native apps (Expo / EAS) — release flow
### Pre-reqs
- Create developer accounts:
  - Google Play Console (Android): one-time $25 USD fee.
  - Apple Developer Program (iOS): annual fee.
- Install and configure EAS (Expo Application Services) if you want managed builds.

### Steps (high-level)
1. Configure runtime config / environment
   - Put the production API base URL in runtime config or environment. Do not hardcode secrets in the app bundle.
   - With Expo, use `app.config.js` and EAS secrets or environment variables at build time.
2. Test signing
   - Android: configure keystore (EAS handles this or you can provide one).
   - iOS: configure certificates/profiles (EAS simplifies this but you still need Apple account).
3. Build
   - With EAS:
     ```bash
     npm install -g eas-cli
     eas login
     eas build --platform android
     eas build --platform ios
     ```
   - Or use `expo build` (classic) but EAS is recommended.
4. Testing
   - Install test builds on real devices (internal testing / TestFlight on iOS, internal testing or closed tracks on Play Store).
5. Publish
   - Upload the AAB/APK to Google Play Console.
   - Upload the iOS build to App Store Connect and submit for review.

### App updates & backend compatibility
- Design the backend API to support backward-compatible changes where possible.
- Use API versioning if you anticipate breaking changes.

---

## Networking and security
- Use HTTPS everywhere and enforce HSTS.
- Secure JWT secrets and rotate them if compromised.
- For mobile apps, prefer short-lived access tokens + refresh tokens and revoke on logout.
- Consider using refresh tokens stored in secure storage (iOS keychain / Android Keystore) and refresh endpoints.

---

## Quick commands and tips
- Collect static files:
```powershell
python manage.py collectstatic --noinput
```
- Example production start (systemd + gunicorn behind nginx):
  - Use `gunicorn hungryho.wsgi:application --bind 127.0.0.1:8000 --workers 3`
- Use `nginx` to proxy and serve static assets.

---

## References
- Expo EAS: https://docs.expo.dev/eas/
- Django deployment checklist: https://docs.djangoproject.com/en/stable/howto/deployment/
- django-cors-headers: https://github.com/adamchainz/django-cors-headers


If you want, I can add a concrete `app.config.js` example for your Expo project and a sample Nginx + Gunicorn config.

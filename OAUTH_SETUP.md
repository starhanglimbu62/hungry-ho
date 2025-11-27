# OAuth Configuration Guide

This guide explains how to configure Google and Facebook OAuth sign-in for the Hungry Ho application.

## Overview

The app now supports OAuth sign-in via:
- **Google** - Using Google Identity Services
- **Facebook** - Using Facebook SDK

Both are displayed as GitHub-style buttons on the login page.

## Google OAuth Setup

### 1. Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the "Google Identity Services" API
4. Go to **APIs & Services** → **Credentials**
5. Click **Create Credentials** → **OAuth 2.0 Client ID**
6. Choose **Web application**
7. Add authorized redirect URIs:
   - `http://localhost:8000` (development)
   - `https://yourdomain.com` (production)
8. Copy the **Client ID**

### 2. Configure in Django

Set the environment variable:
```bash
export GOOGLE_CLIENT_ID="your-client-id-here.apps.googleusercontent.com"
```

Or in `.env` file:
```env
GOOGLE_CLIENT_ID=your-client-id-here.apps.googleusercontent.com
```

The setting will be read from `hungryho/settings.py`:
```python
GOOGLE_CLIENT_ID = os.getenv('GOOGLE_CLIENT_ID', '')
```

## Facebook OAuth Setup

### 1. Create a Facebook App

1. Go to [Facebook Developers](https://developers.facebook.com/)
2. Click **Create App** → Choose **Consumer** type
3. Fill in the app details
4. Go to **Settings** → **Basic**
5. Copy your **App ID**
6. Go to **Products** → Add **Facebook Login**
7. In **Facebook Login Settings**, add redirect URIs:
   - `http://localhost:8000/` (development)
   - `https://yourdomain.com/` (production)

### 2. Configure in Django

Set the environment variable:
```bash
export FACEBOOK_APP_ID="your-app-id-here"
```

Or in `.env` file:
```env
FACEBOOK_APP_ID=your-app-id-here
```

The setting will be read from `hungryho/settings.py`:
```python
FACEBOOK_APP_ID = os.getenv('FACEBOOK_APP_ID', '')
```

## Backend API Endpoints

### Google Sign-In
**POST** `/api/auth/google/`

Request:
```json
{
  "id_token": "eyJhbGciOiJSUzI1NiIsImtpZCI6IjEiLCJ0eXAiOiJKV1QifQ..."
}
```

Response (200):
```json
{
  "token": "drf-token-here",
  "user": {
    "id": 1,
    "username": "john",
    "email": "john@example.com",
    "is_setup_complete": false,
    ...
  }
}
```

### Facebook Sign-In
**POST** `/api/auth/facebook/`

Request:
```json
{
  "access_token": "EAABs..."
}
```

Response (200):
```json
{
  "token": "drf-token-here",
  "user": {
    "id": 1,
    "username": "jane",
    "email": "jane@example.com",
    "is_setup_complete": false,
    ...
  }
}
```

## Frontend Implementation

### Login Template (`templates/app/login.html`)

The login page now includes:
1. **Traditional login form** (username/password)
2. **OAuth buttons section** styled like GitHub login page:
   - Google sign-in button with Google logo
   - Facebook sign-in button with Facebook logo

### JavaScript Flow

1. User clicks "Sign in with Google" or "Sign in with Facebook"
2. OAuth provider redirects to their consent screen
3. User approves access
4. Frontend receives access token
5. Frontend sends token to `/api/auth/google/` or `/api/auth/facebook/`
6. Backend verifies token with OAuth provider
7. Backend creates/updates user and returns DRF auth token
8. Frontend stores token in localStorage
9. Frontend redirects to home or onboarding based on `is_setup_complete`

## Security Notes

### Token Verification
- **Google**: Tokens verified with `https://oauth2.googleapis.com/tokeninfo`
- **Facebook**: Tokens verified with `https://graph.facebook.com/me`

### User Creation
- New OAuth users are automatically created with:
  - `is_active = True`
  - `email_confirmed = True` (email from OAuth provider is trusted)
  - Unusable password (OAuth-only accounts)
  - Extracted name from OAuth provider when available

### CSRF Protection
- All OAuth endpoints protected with Django CSRF tokens
- Passed via `X-CSRFToken` header in fetch requests

## Testing

### Local Development with no OAuth configured

If `GOOGLE_CLIENT_ID` or `FACEBOOK_APP_ID` are not set:
- Buttons will display but show a configuration alert when clicked
- Traditional login form still works

### Testing with Real OAuth

1. Configure app IDs in `.env`
2. Start development server: `python manage.py runserver`
3. Visit `http://localhost:8000/login/`
4. Click OAuth buttons
5. Complete OAuth flow
6. Should redirect to home or onboarding

## Environment Variables Summary

```bash
# Google OAuth (required for Google sign-in)
GOOGLE_CLIENT_ID=your-client-id-here.apps.googleusercontent.com

# Facebook OAuth (required for Facebook sign-in)
FACEBOOK_APP_ID=your-app-id-here
```

## Troubleshooting

### Google sign-in fails with "Token audience does not match"
- Ensure `GOOGLE_CLIENT_ID` matches the one from Google Cloud Console
- Check that the frontend is using the correct client ID

### Facebook sign-in fails with "email not accessible"
- Ensure user's Facebook account has a public email
- Check Facebook app permissions include `email` scope

### OAuth buttons not showing up
- Check browser console for JavaScript errors
- Verify SDKs are loading:
  - Google: `https://accounts.google.com/gsi/client`
  - Facebook: `https://connect.facebook.net/en_US/sdk.js`

### "Missing access_token" or "Missing id_token"
- Verify OAuth flows are completing
- Check browser console for SDK initialization errors
- Ensure callbacks are properly bound

## Production Deployment

1. Set environment variables in your production environment:
   ```bash
   export GOOGLE_CLIENT_ID="your-production-client-id"
   export FACEBOOK_APP_ID="your-production-app-id"
   ```

2. Update OAuth app URIs to production domain

3. Verify CORS settings in `hungryho/settings.py`:
   ```python
   CORS_ALLOWED_ORIGINS = [
       'https://yourdomain.com',
   ]
   ```

4. Ensure `DEBUG = False` and `SECRET_KEY` is secure

5. Use HTTPS for all OAuth redirects

## References

- [Google Identity Services](https://developers.google.com/identity/gsi/web)
- [Facebook Login for Web](https://developers.facebook.com/docs/facebook-login/web)
- [Django REST Framework Authentication](https://www.django-rest-framework.org/api-guide/authentication/)

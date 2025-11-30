# OAuth Setup Guide - Hungry Ho

This guide explains how to configure Google and Facebook authentication for Hungry Ho.

## Quick Start

1. **Get OAuth Credentials** (see steps below)
2. **Add to `.env`** file in project root:
   ```
   GOOGLE_CLIENT_ID=your-google-client-id-here
   FACEBOOK_APP_ID=your-facebook-app-id-here
   ```
3. **Rebuild frontend**: `cd frontend && npm run build`
4. **Start app**: `.\run.ps1`

---

## Google Sign-In Setup

### Step 1: Create Google Project
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or use existing)
3. Enable **Google+ API**

### Step 2: Create OAuth 2.0 Credentials
1. Go to **Credentials** → **Create Credentials** → **OAuth Client ID**
2. Choose **Web application**
3. Add Authorized redirect URIs:
   - `http://localhost:8000`
   - `http://localhost:8000/login/`
   - `http://localhost:8000/register/`
   - `http://localhost:8000/dashboard/`
   - Your production domain (e.g., `https://hungryho.example.com`)
4. Copy the **Client ID** (not the secret)

### Step 3: Add to .env
```
GOOGLE_CLIENT_ID=your-client-id-from-step-2
```

### Step 4: How It Works
- Frontend loads Google Sign-In SDK at: `https://accounts.google.com/gsi/client`
- User clicks "Sign in with Google" button
- Google returns an ID token
- Frontend sends token to `/api/auth/google/` endpoint
- Backend verifies token with Google's servers
- User is logged in or created automatically

---

## Facebook Sign-In Setup

### Step 1: Create Facebook App
1. Go to [Facebook Developers](https://developers.facebook.com/)
2. Click **My Apps** → **Create App**
3. Choose **Consumer** as app type
4. Fill in app details and create

### Step 2: Configure Facebook Login
1. In app dashboard, find **Settings** → **Basic**
2. Copy **App ID** (this is your FACEBOOK_APP_ID)
3. Go to **Products** → **Facebook Login** → **Settings**
4. Add Valid OAuth Redirect URIs:
   - `http://localhost:8000/`
   - `http://localhost:8000/login/`
   - `http://localhost:8000/register/`
   - `http://localhost:8000/dashboard/`
   - Your production domain

### Step 3: Add to .env
```
FACEBOOK_APP_ID=your-app-id-from-step-2
```

### Step 4: How It Works
- Frontend loads Facebook SDK at: `https://connect.facebook.net/en_US/sdk.js`
- User clicks "Sign in with Facebook" button
- Facebook returns an access token
- Frontend sends token to `/api/auth/facebook/` endpoint
- Backend verifies token with Facebook's Graph API
- User is logged in or created automatically

---

## Environment Variables

Add these to your `.env` file in the project root:

```bash
# Google OAuth
GOOGLE_CLIENT_ID=123456789-abcdefghijklmnop.apps.googleusercontent.com

# Facebook OAuth
FACEBOOK_APP_ID=1234567890123456

# Django settings
DEBUG=True
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1
```

## Frontend Configuration

The frontend automatically reads these from the `.env` file via Vite during build:

```javascript
// In frontend code, these are available as:
window.GOOGLE_CLIENT_ID = process.env.VITE_GOOGLE_CLIENT_ID
window.FACEBOOK_APP_ID = process.env.VITE_FACEBOOK_APP_ID
```

## Testing

### Test Google Sign-In
1. Go to http://localhost:8000/login
2. Click "Sign in with Google"
3. Choose or enter a Google account
4. Should redirect to dashboard if successful

### Test Facebook Sign-In
1. Go to http://localhost:8000/login
2. Click "Sign in with Facebook"
3. Choose or enter a Facebook account
4. Should redirect to dashboard if successful

### Test New User Creation
Both OAuth providers automatically create users on first login:
- Google: Uses email + verified email status
- Facebook: Uses email + verified email status
- Both: Set `email_confirmed=True`, `is_active=True`

## Backend API Endpoints

### Google Auth
- **URL**: `/api/auth/google/`
- **Method**: POST
- **Body**: `{ "id_token": "..." }`
- **Response**: `{ "token": "drf-auth-token", "user": {...} }`

### Facebook Auth
- **URL**: `/api/auth/facebook/`
- **Method**: POST
- **Body**: `{ "access_token": "..." }`
- **Response**: `{ "token": "drf-auth-token", "user": {...} }`

## Troubleshooting

### Google SDK not loading?
- Check browser console for CORS errors
- Ensure GOOGLE_CLIENT_ID is set in `.env`
- Rebuild frontend: `cd frontend && npm run build`
- Restart app: `.\run.ps1`

### Facebook SDK not loading?
- Check browser console for errors
- Ensure FACEBOOK_APP_ID is set in `.env`
- Verify redirect URIs in Facebook app settings
- Clear browser cache and restart

### "Token audience does not match application client id"?
- Ensure GOOGLE_CLIENT_ID in `.env` matches Google Cloud credentials
- Rebuild frontend after updating `.env`

### User not created on signup?
- Check browser console for API errors
- Verify OAuth credentials are correct
- Check Django logs for backend errors
- Ensure user's email is verified in OAuth provider

## Production Deployment

Before deploying to production:

1. Update `.env` with production domain:
   ```
   GOOGLE_CLIENT_ID=production-client-id
   FACEBOOK_APP_ID=production-app-id
   ```

2. Add production redirect URIs to both Google & Facebook consoles

3. Update Django settings:
   ```
   ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']
   DEBUG = False
   ```

4. Rebuild frontend:
   ```
   cd frontend && npm run build
   ```

5. Serve via production WSGI server (Gunicorn, uWSGI, etc.)

---

## Support

For issues:
- Google: Check [Google Sign-In Documentation](https://developers.google.com/identity/gsi/web)
- Facebook: Check [Facebook Login Documentation](https://developers.facebook.com/docs/facebook-login)
- Django Backend: Check `/api/auth/google/` and `/api/auth/facebook/` endpoints in `users/api.py`

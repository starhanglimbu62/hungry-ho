# Quick OAuth Setup Instructions

## ✅ What's Already Configured

- ✅ Google Sign-In SDK integrated
- ✅ Facebook SDK integrated  
- ✅ Backend API endpoints ready (`/api/auth/google/`, `/api/auth/facebook/`)
- ✅ Frontend buttons implemented on Login & Sign Up pages
- ✅ Automatic user creation on first login
- ✅ Error handling and validation

## 🚀 Get Your OAuth Credentials

### For Google:
1. Go to: https://console.cloud.google.com/
2. Create a project (or use existing)
3. Enable **Google+ API**
4. Go to **Credentials** → **Create Credentials** → **OAuth Client ID** → **Web application**
5. Add redirect URI: `http://localhost:8000`
6. Copy the **Client ID**

### For Facebook:
1. Go to: https://developers.facebook.com/
2. Create an app → **Consumer** type
3. Go to **Settings** → **Basic** and copy the **App ID**
4. Go to **Products** → **Facebook Login** → **Settings**
5. Add redirect URI: `http://localhost:8000/`

## 🔧 Configure the App

Edit the `.env` file in your project root and add:

```bash
GOOGLE_CLIENT_ID=your-client-id-here
FACEBOOK_APP_ID=your-app-id-here
```

Example:
```bash
DEBUG=True
SECRET_KEY=django-insecure-dev-key-change-in-production
ALLOWED_HOSTS=localhost,127.0.0.1,*
CORS_ALLOW_ALL_ORIGINS=True

GOOGLE_CLIENT_ID=123456789-abc.apps.googleusercontent.com
FACEBOOK_APP_ID=1234567890
```

## 🏗️ Rebuild Frontend

After updating `.env`, rebuild:

```powershell
cd frontend
npm run build
cd ..
```

## ✨ Test

1. Start the app: `.\run.ps1`
2. Go to: http://localhost:8000/login
3. Click "Sign in with Google" or "Sign in with Facebook"
4. You should be logged in and redirected to dashboard

## 📚 More Details

See `OAUTH_SETUP.md` for:
- Full step-by-step setup
- Troubleshooting
- Production deployment
- API endpoint details

## 🐛 Troubleshooting

**"SDK not loading"?**
- Check `.env` has correct credentials
- Run: `cd frontend && npm run build`
- Restart: `.\run.ps1`

**"Token not valid"?**
- Make sure you copied the **Client ID** (not secret) for Google
- Make sure you copied the **App ID** for Facebook
- Check redirect URIs match your domain

**"User not created"?**
- Check browser console (F12) for errors
- Check Django logs for backend errors
- Make sure email is verified in your OAuth account

---

**All set!** Your app now supports Google and Facebook login. 🎉

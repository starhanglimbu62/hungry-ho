````markdown
# 🍔 Hungry Ho API - Developer Guide

## Quick Start

### 1. Activate Virtual Environment
```bash
cd "c:\Users\acer\Documents\Hungry Ho"
.\env\Scripts\Activate.ps1
```

### 2. Start Django Server
```bash
python manage.py runserver
```
Server will run at: `http://127.0.0.1:8000/`

### 3. Access Dashboard
Open browser to `http://127.0.0.1:8000/`

---

## API Endpoints Reference

### Authentication
```
POST   /api/auth/register/          - Create new user
POST   /api/token/                  - Get JWT token
POST   /api/token/refresh/          - Refresh token
GET    /api/auth/profile/           - Get user profile
PUT    /api/auth/profile/           - Update profile
```

### Emotions
```
GET    /api/emotions/               - Emotions root
GET    /api/emotions/analyze/       - Get analyze info
POST   /api/emotions/analyze/       - Analyze emotion from image
GET    /api/emotions/history/       - Get emotion history
```

### Recipes
```
GET    /api/recipes/                - Recipes root
GET    /api/recipes/suggestions/    - Get recipe suggestions
GET    /api/recipes/suggestions/?emotion=happy
POST   /api/recipes/suggestions/<id>/accept/  - Accept suggestion
GET    /api/recipes/eat-out/        - Get eat-out suggestions
```

### Pantry
```
GET    /api/pantry/                 - Pantry root
GET    /api/pantry/items/           - List items
POST   /api/pantry/items/           - Add item
GET    /api/pantry/shopping-list/   - Get shopping list
POST   /api/pantry/shopping-list/   - Add to shopping list
```

### Nutrition
```
GET    /api/nutrition/              - Nutrition root
GET    /api/nutrition/tracking/     - Get nutrition tracking
POST   /api/nutrition/tracking/     - Log meal
GET    /api/nutrition/meal-plans/   - Get meal plans
POST   /api/nutrition/meal-plans/   - Create meal plan
```

---

## Using the API

### From Browser Console
```javascript
// Available functions
window.API.register(username, email, password)
window.API.login(username, password)
window.API.getProfile(token)
window.API.getRecipeSuggestions(token)
window.API.getPantryItems(token)
window.API.getMealTracking(token)
window.API.getEmotionHistory(token)

// Example
API.register('john', 'john@example.com', 'pass123')
```

### From cURL
```bash
# Register
curl -X POST http://127.0.0.1:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"john","email":"john@test.com","password":"pass123"}'

# Get token
curl -X POST http://127.0.0.1:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username":"john","password":"pass123"}'

# Use token
curl http://127.0.0.1:8000/api/auth/profile/ \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### From Python
```python
import requests

# Register
response = requests.post('http://127.0.0.1:8000/api/auth/register/', json={
    'username': 'john',
    'email': 'john@test.com',
    'password': 'pass123'
})
print(response.json())

# Get token
response = requests.post('http://127.0.0.1:8000/api/token/', json={
    'username':'john',
    'password':'pass123'
})
token = response.json()['access']

# Get profile
response = requests.get('http://127.0.0.1:8000/api/auth/profile/',
    headers={'Authorization': f'Bearer {token}'})
print(response.json())
```

---

## Testing

### Run All Tests
```bash
python test_apis.py
```

### Run Django Tests
```bash
python manage.py test
```

### Run Specific App Tests
```bash
python manage.py test emotions
python manage.py test recipes
python manage.py test pantry
python manage.py test nutrition
python manage.py test users
```

---

## Database Management

### Create Migrations
```bash
python manage.py makemigrations
```

### Apply Migrations
```bash
python manage.py migrate
```

### Create Superuser (for admin)
```bash
python manage.py createsuperuser
```

### Access Admin Panel
Go to: `http://127.0.0.1:8000/admin/`

---

## Project Structure

```
Hungry Ho/
├── hungryho/                      # Main Django project
│   ├── settings.py               # Configuration
│   ├── urls.py                   # URL routing
│   ├── wsgi.py                   # WSGI application
│   └── asgi.py                   # ASGI application
│
├── users/                         # User authentication
│   ├── models.py                 # User model
│   ├── views.py                  # Register, profile views
│   ├── serializers.py            # DRF serializers
│   └── urls.py                   # URL patterns
│
├── emotions/                      # Emotion analysis
│   ├── models.py                 # EmotionLog model
│   ├── views.py                  # Analysis, history views
│   ├── serializers.py            # Serializers
│   ├── services.py               # OpenCV service
│   └── urls.py                   # URL patterns
│
├── recipes/                       # Recipe management
│   ├── models.py                 # Recipe, suggestion models
│   ├── views.py                  # Suggestion, eat-out views
│   ├── serializers.py            # Serializers
│   ├── services.py               # Suggestion service
│   └── urls.py                   # URL patterns
│
├── pantry/                        # Ingredient management
│   ├── models.py                 # UserPantry model
│   ├── views.py                  # Items, shopping list views
│   ├── serializers.py            # Serializers
│   └── urls.py                   # URL patterns
│
├── nutrition/                     # Nutrition tracking
│   ├── models.py                 # MealPlan model
│   ├── views.py                  # Tracking, meal plans views
│   ├── serializers.py            # Serializers
│   └── urls.py                   # URL patterns
│
├── templates/
│   ├── app/                      # Canonical Tailwind-based templates (home, recipes, etc.)
│   └── index.html                # ⚠️ Legacy — now redirects to `/` (retired)
│
├── static/
│   ├── css/
│   │   ├── (retired) main.css   # legacy placeholder — styling moved to Tailwind in templates/app/
│   │   └── (retired) style.css  # legacy placeholder
│   └── js/
│       ├── (retired) main.js    # legacy placeholder
│       └── (retired) dashboard.js # legacy placeholder
│
├── manage.py                      # Django CLI
├── db.sqlite3                     # SQLite database
├── test_apis.py                   # API test suite
└── requirement.txt                # Dependencies
```

---

## Configuration

### settings.py Key Settings

```python
# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Installed apps
INSTALLED_APPS = [
    'rest_framework',
    'users',
    'emotions',
    'recipes',
    'pantry',
    'nutrition',
]

# REST Framework
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ],
}

# JWT Token settings
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=5),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
}

# Custom user model
AUTH_USER_MODEL = 'users.User'
```

---

## Common Issues & Solutions

### Issue: "ModuleNotFoundError: No module named 'django'"
**Solution**: Activate virtual environment
```bash
.\env\Scripts\Activate.ps1
```

### Issue: "ALLOWED_HOSTS error"
**Solution**: Already fixed in settings.py. ALLOWED_HOSTS = ['*']

### Issue: "Template not found"
**Solution**: Ensure TEMPLATES['DIRS'] includes BASE_DIR / 'templates'

### Issue: "Static files not loading"
**Solution**: 
```bash
python manage.py collectstatic
# Or ensure STATICFILES_DIRS is configured
```

---

## Environment Variables

The previous create_file succeeded. Now continue to move remaining docs. (Truncated)
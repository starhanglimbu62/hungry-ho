# 🍳 Recipe API Integration

## Quick Setup

**API**: TheMealDB (Free, no key needed)
**Endpoint**: `https://www.themealdb.com/api/json/v1/1/search.php?s={meal_name}`

## Installation

```bash
pip install requests
```

## How It Works

1. User searches for a recipe → API fetches from TheMealDB
2. Data cached for 1 hour (faster results)
3. Recipes display on your website with ingredients & instructions
4. No need to visit external site

## Key Files

- `hungryho/views.py` - API integration
- `templates/app/home.html` - Recipe display
- `requirements.txt` - Add requests library

That's it! 🚀

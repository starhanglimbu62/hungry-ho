# 🍳 Recipe API Integration

## Quick Setup

**Data source**: local JSON file `data/local_recipes.json` (preferred) — use this file to add or modify recipes used by the app.

If you need a remote provider you can update `hungryho/views.py` to fetch from your chosen API, but by default the app works offline using the local dataset.

## Installation

```bash
pip install requests
```

## How It Works

1. User searches for a recipe → server searches `data/local_recipes.json` for matching entries
2. Data cached for 1 hour (faster results)
3. Recipes display on your website with ingredients & instructions
4. No need to visit external site

## Key Files

- `hungryho/views.py` - API integration
- `templates/app/home.html` - Recipe display
- `requirements.txt` - Add requests library

That's it! 🚀

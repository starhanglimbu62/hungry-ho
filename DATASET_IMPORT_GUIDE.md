# Dataset Import Guide

## Current Status

✅ **6 recipes** in `data/local_recipes.json` with **placeholder images** generated
- Uttapam, Medu Vada, Chicken Tikka, Baingan Bharta, Haleem, Dal Makhani
- Images: 800x600 JPEG with recipe names, stored in `media/recipe_images/`
- All images gitignored (not committed to repo)
- Caching: 300s TTL on recipe dataset to optimize repeated loads

## Import a Larger Dataset

### Step 1: Prepare Your Recipe JSON

Your JSON should have this structure:

```json
{
  "meals": [
    {
      "idMeal": "unique_id",
      "strMeal": "Recipe Name",
      "strCategory": "Breakfast/Lunch/Dinner/Snack/Appetizer/Main/Dessert",
      "strArea": "Region/Country",
      "strTags": "tag1,tag2,tag3",
      "strInstructions": "Step-by-step instructions...",
      "strMealThumb": "/media/recipe_images/unique_id.jpg",
      "strIngredient1": "ingredient name",
      "strMeasure1": "quantity",
      "strIngredient2": "...",
      "strMeasure2": "...",
      "... up to strIngredient20 & strMeasure20"
    }
  ]
}
```

### Step 2: Replace or Merge Dataset

**Option A: Replace existing dataset**
```bash
cp your_recipes.json data/local_recipes.json
python scripts/import_local_recipes.py data/local_recipes.json
```

**Option B: Merge with existing recipes**
```bash
python scripts/import_local_recipes.py your_recipes.json --merge
```

### Step 3: Generate Images (Optional)

Choose one:

**Generate Placeholders** (recommended for large datasets):
```bash
python scripts/generate_recipe_placeholders.py
```

**Fetch from Online Sources** (with fallbacks):
```bash
python scripts/fetch_recipe_images.py --force --use-generic
```

The image fetcher uses:
1. **TheMealDB API** - searches by recipe name
2. **Unsplash Source** - random food images
3. **loremflickr** - random food photos
4. **Fallback** - generates placeholders if all sources fail

### Step 4: Verify & Commit

```bash
python manage.py test recipes.tests_localdata
git add -A
git commit -m "data: import [N] recipes from [source]"
git push origin main
```

## Tools Reference

| Script | Purpose | Usage |
|--------|---------|-------|
| `scripts/import_local_recipes.py` | CLI to import recipes JSON | `python scripts/import_local_recipes.py file.json [--merge] [--fetch-images]` |
| `scripts/fetch_recipe_images.py` | Download images for recipes | `python scripts/fetch_recipe_images.py [--force] [--use-generic] [--threads 8]` |
| `scripts/generate_recipe_placeholders.py` | Create placeholder images | `python scripts/generate_recipe_placeholders.py` |
| `recipes/management/commands/import_local_recipes.py` | Django management command | `python manage.py import_local_recipes file.json [options]` |

## API Response Format

When calling API endpoints, the response follows TheMealDB format:

```json
{
  "meals": [
    {
      "idMeal": "52772",
      "strMeal": "Teriyaki Chicken Casserole",
      "strDrinkAlternate": null,
      "strCategory": "Seafood",
      "strArea": "Japanese",
      "strInstructions": "...",
      "strMealThumb": "/media/recipe_images/52772.jpg",
      "strTags": "....",
      "strYoutube": "...",
      "strIngredient1": "...",
      "strMeasure1": "...",
      ...
    }
  ]
}
```

## Performance Notes

- **Caching**: Local recipes cached for 300 seconds to reduce disk I/O
- **Concurrent Downloads**: Images downloaded with 8 threads by default
- **Image Generation**: ~50-100ms per placeholder image (Pillow)
- **File Size**: Each placeholder ~30-115KB; actual downloads vary by source
- **Database**: SQLite for development; migrations ready for scaling

## Troubleshooting

**Images not showing?**
- Check that image paths in JSON point to `/media/recipe_images/`
- Verify `MEDIA_ROOT` and `MEDIA_URL` in `hungryho/settings.py`
- Run `python manage.py collectstatic` if serving in production

**Tests failing?**
- Ensure `data/local_recipes.json` exists and is valid JSON
- Check that recipe has at least `idMeal`, `strMeal` keys
- Run `python manage.py test recipes.tests_localdata -v 2`

**Images not downloading?**
- Network timeout: increase `DEFAULT_TIMEOUT` in `tools/recipes_images.py`
- API rate limit: use `--use-generic` flag to skip TheMealDB
- Missing Pillow: `pip install Pillow` for placeholder generation

## Future Enhancements

- [ ] Full-text search on ingredients and instructions
- [ ] Nutrition data integration (carbs, protein, fat per serving)
- [ ] Difficulty level filtering (easy/medium/hard)
- [ ] Bulk image upload with CDN integration
- [ ] Recipe versioning and history tracking

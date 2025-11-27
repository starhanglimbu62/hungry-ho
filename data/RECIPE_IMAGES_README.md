Images for recipes (when using `data/local_recipes.json`) should be placed in `media/recipe_images/` with filenames matching the recipe `idMeal`.

Example:
- For recipe id `ind_026` place image at `media/recipe_images/ind_026.jpg` and `strMealThumb` in `local_recipes.json` should point to `/media/recipe_images/ind_026.jpg`.

Automated fetching
-------------------

If your `strMealThumb` values in `data/local_recipes.json` contain remote URLs (http/https), you can automatically download them into `media/recipe_images/` and update the JSON to point at the downloaded files.

CLI (dry-run):
```sh
python scripts/fetch_recipe_images.py --dry-run
```

CLI (download and update JSON):
```sh
python scripts/fetch_recipe_images.py
```

If some recipes do not include remote URLs, you can pass `--try-themealdb` to attempt to discover an image via TheMealDB search API (optional):

```sh
python scripts/fetch_recipe_images.py --try-themealdb
```

Note: images are saved under `media/recipe_images/` and are not committed by default (media is gitignored). If you want to keep downloaded images under version control, add them to the repository explicitly.

If the Django app serves media in development, `/media/...` URLs will resolve. In production configure your web server (nginx/apache) or cloud storage accordingly.

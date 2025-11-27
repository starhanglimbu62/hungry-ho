Images for recipes (when using `data/local_recipes.json`) should be placed in `media/recipe_images/` with filenames matching the recipe `idMeal`.

Example:
- For recipe id `ind_026` place image at `media/recipe_images/ind_026.jpg` and `strMealThumb` in `local_recipes.json` should point to `/media/recipe_images/ind_026.jpg`.

If the Django app serves media in development, `/media/...` URLs will resolve. In production configure your web server (nginx/apache) or cloud storage accordingly.

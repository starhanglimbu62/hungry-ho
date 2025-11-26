# Codebase Analysis - Hungry Ho (Auto-generated)

Date: 2025-11-23

## Overview
This analysis summarizes the current repository state and identifies the key artifacts relevant to migrating the project to a full web application focused on Nepali meal planning.

## Django apps present
- `users/` — custom user model and profile
- `emotions/` — emotion logging and related models
- `pantry/` — pantry models
- `recipes/` — recipe models and import helpers
- `nutrition/` — meal plans and nutrition-related models
- `hungryho/` — project settings and main views

These are registered in `hungryho/settings.py` (`INSTALLED_APPS`).

## Key files and locations
- Project settings: `hungryho/settings.py`
- Main views: `hungryho/views.py`
- App routes (site): `hungryho/urls_app.py`
- Templates: `templates/app/` (home, recipes, emotions, etc.)
-- Static JS helper: `static/js/main.js` (legacy placeholder — replaced by Tailwind-based templates and component JS in `templates/app/`)
- Web emotion capture: `templates/app/emotion_capture.html` (added)
- Web emotion capture React component (legacy/mobile Web): `src/screens/EmotionCaptureWeb.js`

## Emotion analysis endpoint
- `/api/emotions/analyze/` is referenced in the frontend and documentation. It appears to be the API used to submit base64 images for emotion recognition.
- The project contains docs referencing the endpoint in `documentation/` and `templates/index.html`.

## Mobile-specific code removed
- Removed Expo/React Native mobile screens and components.
- Files removed earlier: `src/screens/EmotionCaptureScreen.js`, `src/screens/ReceipeSuggestionScreen.js`, and several mobile-only components and hooks.

## Dependencies
- Python dependencies are listed in `requirement.txt` (Django, DRF, OpenAI, OpenCV, Celery, Redis, etc.).
- JavaScript dependencies (mobile/expo) are in `package.json` (expo, react-native, etc.). The front-end is currently a hybrid of Django templates and a small static JS helper.

## Database
- Current database: SQLite at `db.sqlite3` (configured in `hungryho/settings.py`).
- No `postgres` configuration currently in use (the repo uses SQLite by default for development).

## Nepali recipes JSON
- I did not find an included Nepali recipes JSON file in the repository (searched for `nepali`, `recipes.json`, and similar). Please provide the JSON file (100-200 recipes) or confirm its path so I can add the management command import step.

## New files added in this iteration
- `templates/app/emotion_capture.html` — web page for capturing webcam images and sending to `/api/emotions/analyze/`.
- `migration_skeletons/*.py` — model skeletons for `users`, `recipes`, `meal_plans`, `pantry`, `tracking`, and `restaurants` (for migration planning). These are safe skeletons and not active Django apps; they are reference files.
- `recipes/management/commands/import_nepali_recipes.py` — management command to import recipes from a JSON file (placeholder logic included).
- `MIGRATION_PLAN.md` — migration plan summary.

## Next recommended steps
1. Provide or point to the Nepali recipes JSON to import using `python manage.py import_nepali_recipes path/to/file.json`.
2. Create a production-grade PostgreSQL database and update `hungryho/settings.py` or environment variables accordingly.
3. Convert the `migration_skeletons` into real Django model definitions within the existing apps (or create new apps) and run `makemigrations` / `migrate`.
4. Implement or verify the `/api/emotions/analyze/` endpoint which accepts `image_base64` and returns an `emotion`.
5. Add unit tests for the import command and the discovery/generation algorithms.

If you'd like, I can now:
- Wire the skeleton models into real apps and create migrations.
- Implement a simple server-side `/api/emotions/analyze/` view that uses the OpenAI key in settings to run image analysis (requires the model specification and permissions).
- Search for or generate a sample Nepali recipes JSON that we can import for development.


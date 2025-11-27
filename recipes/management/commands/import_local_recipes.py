"""Django management command: import a local JSON dataset into data/local_recipes.json

This command mirrors the behavior of the developer helper script and adds
options to optionally fetch remote thumbnails after writing the dataset.

Usage:
    python manage.py import_local_recipes path/to/file.json [--fetch-images]
"""

from django.core.management.base import BaseCommand, CommandError
import json
import os
import shutil
import time
from typing import Any, Dict


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
DATA_PATH = os.path.join(ROOT, 'data', 'local_recipes.json')


def normalize_meal(meal: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize a recipe dictionary to the canonical shape used by templates.

    The function returns a copy of the meal dictionary with keys guaranteed to
    exist for downstream consumers (templates, image-fetcher, etc.).
    """
    out = dict(meal)
    if not out.get('idMeal'):
        out['idMeal'] = out.get('id') or f"auto_{abs(hash(json.dumps(out))) % 100000}"
    if not out.get('strMeal'):
        out['strMeal'] = out.get('name', 'Untitled recipe')
    if not out.get('strMealThumb'):
        out['strMealThumb'] = f"/media/recipe_images/{out['idMeal']}.jpg"
    if not out.get('strInstructions'):
        out['strInstructions'] = out.get('instructions', 'Instructions not provided.')
    return out


class Command(BaseCommand):
    help = 'Import a local recipe JSON into data/local_recipes.json (backup existing copy)'

    def add_arguments(self, parser):
        parser.add_argument('source', type=str, help='Path to the recipes JSON file')
        parser.add_argument('--fetch-images', action='store_true', dest='fetch_images',
                            help='Download remote images found in the dataset and update local JSON')
        parser.add_argument('--try-themealdb', action='store_true', dest='try_themealdb',
                            help='When image is missing try to discover a remote image from TheMealDB')
        parser.add_argument(
            '--force', action='store_true', dest='force',
            help='Force remote image lookup/download for all recipes (may overwrite existing files)'
        )
        parser.add_argument(
            '--use-generic', action='store_true', dest='use_generic',
            help='Use public image sources (Unsplash / loremflickr) to discover images when necessary',
        )

    def handle(self, *args, **options):
        src = options['source']
        if not os.path.exists(src):
            raise CommandError(f'Source file not found: {src}')

        with open(src, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError as e:
                raise CommandError('Invalid JSON file: ' + str(e))

        if 'meals' not in data or not isinstance(data['meals'], list):
            raise CommandError('Provided JSON must be an object with a top-level "meals" array')

        normalized = [normalize_meal(m) for m in data['meals']]

        if os.path.exists(DATA_PATH):
            bak = DATA_PATH + f'.{int(time.time())}.bak'
            self.stdout.write(f'Backing up {DATA_PATH} -> {bak}')
            shutil.copyfile(DATA_PATH, bak)

        with open(DATA_PATH, 'w', encoding='utf-8') as f:
            json.dump({'meals': normalized}, f, indent=2, ensure_ascii=False)

        self.stdout.write(self.style.SUCCESS(f'Wrote {len(normalized)} recipes to {DATA_PATH}'))

        if options.get('fetch_images'):
            try:
                from tools.recipes_images import fetch_images_for_meals
            except Exception:
                raise CommandError('Could not import tools.recipes_images; ensure the tools package is available')

            self.stdout.write('Fetching remote images (this may take a while) ...')

            res = fetch_images_for_meals(
                normalized,
                out_dir=os.path.join(ROOT, 'media', 'recipe_images'),
                update_json_path=DATA_PATH,
                threads=8,
                try_themealdb=options.get('try_themealdb', False),
                verbose=True,
                force=options.get('force', False),
                try_generic=options.get('use_generic', False),
            )

            self.stdout.write(self.style.SUCCESS('Image fetching completed - see results for details.'))

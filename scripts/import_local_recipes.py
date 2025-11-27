#!/usr/bin/env python3
"""Small helper to normalize and install recipes into ``data/local_recipes.json``.

This script is intentionally small and focused: it validates a supplied JSON file
contains a ``meals`` array and normalizes each recipe so core fields exist.

It writes the normalized dataset to ``data/local_recipes.json`` after creating a
backup of the previous file. Optionally the script can fetch remote images and
update the dataset to point to downloaded local paths.

Usage:
    scripts/import_local_recipes.py path/to/recipes.json [--fetch-images]

Notes:
 - This is a convenience tool for developers; it intentionally does not touch the
     project database. Use the Django management command if you want DB operations.
"""
import argparse
import json
import os
import shutil
import sys
from typing import Any, Dict

try:
    # ensure project root is in path so tools package is importable
    PROJ_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    if PROJ_ROOT not in sys.path:
        sys.path.insert(0, PROJ_ROOT)
    from tools.recipes_images import fetch_images_for_meals, DATA_PATH as TOOLS_DATA_PATH
except Exception:
    fetch_images_for_meals = None

ROOT = os.path.dirname(os.path.dirname(__file__))
DATA_PATH = os.path.join(ROOT, 'data', 'local_recipes.json')


def normalize_meal(meal: Dict[str, Any], default_thumb: str = '/media/recipe_images/placeholder.jpg') -> Dict[str, Any]:
    """Return a normalized copy of a recipe dictionary.

    The function ensures the presence of the common TheMealDB-style keys used by
    the templates: ``idMeal``, ``strMeal``, ``strMealThumb`` and ``strInstructions``.
    Missing values are filled with reasonable defaults so templates don't need to
    check for every key in multiple places.
    """
    out: Dict[str, Any] = dict(meal)

    if not out.get('idMeal'):
        out['idMeal'] = out.get('id') or out.get('ID') or f"auto_{abs(hash(json.dumps(out))) % 100000}"

    if not out.get('strMeal'):
        out['strMeal'] = out.get('name', 'Untitled recipe')

    if not out.get('strMealThumb'):
        # Prefer a local media path by default (templates can still handle missing files)
        out['strMealThumb'] = f"/media/recipe_images/{out['idMeal']}.jpg"

    if not out.get('strInstructions'):
        out['strInstructions'] = out.get('instructions', 'Instructions not provided.')

    return out


def main() -> None:
    parser = argparse.ArgumentParser(description='Normalize and write recipes JSON into data/local_recipes.json')
    parser.add_argument('source', help='Path to the recipes JSON file')
    parser.add_argument('--fetch-images', action='store_true', help='Download remote images and update dataset')
    parser.add_argument('--try-themealdb', action='store_true', help='If image missing, try to lookup via TheMealDB API')
    args = parser.parse_args()

    in_path = args.source
    if not os.path.exists(in_path):
        print('File not found:', in_path)
        sys.exit(2)

    with open(in_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    if 'meals' not in data or not isinstance(data['meals'], list):
        print('Provided file must be JSON with a top-level "meals" list')
        sys.exit(3)

    normalized = [normalize_meal(m) for m in data['meals']]

    # backup
    if os.path.exists(DATA_PATH):
        bak = DATA_PATH + '.bak'
        print('Backing up', DATA_PATH, '->', bak)
        shutil.copyfile(DATA_PATH, bak)

    print(f'Writing {len(normalized)} meals to {DATA_PATH}')
    with open(DATA_PATH, 'w', encoding='utf-8') as f:
        json.dump({'meals': normalized}, f, indent=2, ensure_ascii=False)

    print('Done.')

    # optionally fetch images (developer convenience)
    if args.fetch_images:
        if fetch_images_for_meals is None:
            print('Image fetcher not available: tools.recipes_images could not be imported')
            return

        print('Fetching remote images (this may take a while) ...')
        try:
            res = fetch_images_for_meals(
                normalized,
                out_dir=os.path.join(os.path.dirname(__file__), '..', 'media', 'recipe_images'),
                update_json_path=DATA_PATH,
                threads=8,
                try_themealdb=args.try_themealdb,
                verbose=True,
            )
            print('Fetch results:', {k: v for k, v in list(res.items())[:5]})
        except Exception as e:
            print('Image fetching failed:', e)


if __name__ == '__main__':
    main()

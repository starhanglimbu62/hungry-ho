#!/usr/bin/env python3
"""Command-line helper to download recipe image thumbnails.

Reads ``data/local_recipes.json`` and attempts to download remote `strMealThumb`
URLs into ``media/recipe_images/``. When invoked without ``--dry-run`` the
script will update the JSON file to point at the downloaded images.

The tool intentionally focuses on clarity and traceable results; it returns a
per-meal result map printed to stdout. Use the management command for Django-based
workflows.
"""
import argparse
import json
import logging
import os
import sys
from pathlib import Path
from typing import Any, Dict

LOG = logging.getLogger(__name__)

# make sure project root is on sys.path so `tools` can be imported reliably
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tools.recipes_images import fetch_images_for_meals, DATA_PATH


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true', help='Do not write files; show what would be done')
    parser.add_argument('--try-themealdb', action='store_true', help='Try discovering images via TheMealDB when missing')
    parser.add_argument('--force', action='store_true', help='Force remote lookup/download for every recipe (overwrite existing images)')
    parser.add_argument('--use-generic', action='store_true', help='When searching for images, use public image sources (Unsplash / loremflickr) as fallback')
    parser.add_argument('--threads', type=int, default=8, help='Number of concurrent downloads')
    args = parser.parse_args()

    if not os.path.exists(DATA_PATH):
        print("data/local_recipes.json not found - nothing to do")
        return

    with open(DATA_PATH, 'r', encoding='utf-8') as fh:
        data = json.load(fh)

    meals = data.get('meals', [])  # type: ignore[var-annotated]
    out_dir = os.path.normpath(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'media', 'recipe_images')))

    # When dry-run, still call fetch_images_for_meals but don't update JSON
    update_path = None if args.dry_run else DATA_PATH

    print('Starting image fetcher...')
    res = fetch_images_for_meals(
        meals,
        out_dir=out_dir,
        update_json_path=update_path,
        threads=args.threads,
        try_themealdb=args.try_themealdb,
        verbose=True,
        force=args.force,
        try_generic=args.use_generic,
    )

    print('\nResults:')
    success = sum(1 for r in res.values() if r.get('success'))
    total = len(meals)
    print(f'  {success}/{total} images downloaded or updated')

    # show per-meal status (helpful for debugging)
    for mid, info in res.items():
        ok = info.get('success')
        if ok:
            print(f"  {mid}: OK -> {info.get('relative')}")
        else:
            print(f"  {mid}: FAILED -> {info.get('error')}")


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Create simple placeholder images for recipes in ``data/local_recipes.json``.

This helper is intentionally small and dependency-light: it uses Pillow to create
minimal JPEG images that serve as understandable placeholders while real images
are being acquired.

By default it will not overwrite existing images unless ``--force`` is provided.
"""
import argparse
import json
import logging
import os
from typing import Dict, Iterable

from PIL import Image, ImageDraw, ImageFont

LOG = logging.getLogger(__name__)

ROOT = os.path.dirname(os.path.dirname(__file__))
DATA_PATH = os.path.join(ROOT, 'data', 'local_recipes.json')
OUT_DIR = os.path.join(ROOT, 'media', 'recipe_images')


def ensure_out() -> None:
    """Ensure the output directory exists (idempotent)."""
    os.makedirs(OUT_DIR, exist_ok=True)


def load_meals() -> Iterable[Dict]:
    if not os.path.exists(DATA_PATH):
        LOG.warning('data/local_recipes.json not found. Nothing to do.')
        return []
    with open(DATA_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data.get('meals', [])


def make_placeholder(path: str, title: str, size: tuple[int, int] = (800, 600)) -> None:
    """Create and save a tiny placeholder JPEG with the recipe title centered.

    The function tries to use DejaVuSans if available; otherwise it falls back to
    Pillow's default font to ensure the function is reliable in CI/dev envs.
    """
    img = Image.new('RGB', size, (52, 73, 94))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype('DejaVuSans.ttf', 36)
    except Exception:
        font = ImageFont.load_default()

    try:
        bbox = draw.textbbox((0, 0), title, font=font)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
    except Exception:
        # fallback for older pillow versions
        w, h = font.getsize(title)
    draw.text(((size[0]-w)/2, (size[1]-h)/2), title, font=font, fill=(239, 246, 255))
    img.save(path, 'JPEG', quality=85)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--force', action='store_true', help='overwrite existing placeholders')
    args = parser.parse_args()

    ensure_out()
    meals = load_meals()
    if not meals:
        LOG.info('No meals found in data/local_recipes.json')
        return

    created = 0
    for m in meals:
        idm = m.get('idMeal')
        name = m.get('strMeal', idm)
        if not idm:
            continue
        out_path = os.path.join(OUT_DIR, f"{idm}.jpg")
        if os.path.exists(out_path) and not args.force:
            continue
        make_placeholder(out_path, name)
        created += 1

    LOG.info('Created %d placeholder images in %s', created, OUT_DIR)


if __name__ == '__main__':
    main()

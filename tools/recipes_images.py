"""recipes_images.py

Utility functions for downloading / updating recipe images.

Design goals:
- Clear, typed public functions with small, testable helpers.
- Conservative networking (timeouts and small retry counts) and streamed file writes.
- No external side-effects unless explicitly requested (e.g. update_json_path).

Usage summary:
    - Call :func:`fetch_images_for_meals` with an iterable of meal dicts. This will
        attempt to download remote images and optionally update the local JSON dataset.

The module avoids introducing new runtime dependencies (only requests required)
and provides helpful logging output for developers to inspect operation results.
"""
from __future__ import annotations

import json
import logging
import mimetypes
import os
import shutil
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Iterable, Optional, Tuple
from urllib.parse import quote_plus, urlparse

import requests

LOG = logging.getLogger(__name__)
DEFAULT_OUT = os.path.join(os.path.dirname(os.path.dirname(__file__)), "media", "recipe_images")
DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "local_recipes.json")

# Small defaults for network operations
DEFAULT_TIMEOUT = 8
DEFAULT_THREADS = 8


def _ensure_outdir(path: str) -> None:
    """Create the output directory if it does not exist.

    This is an idempotent convenience wrapper around :pyfunc:`os.makedirs`.
    """
    os.makedirs(path, exist_ok=True)


def _guess_ext_from_url(url: str) -> str:
    path = urlparse(url).path
    _, ext = os.path.splitext(path)
    if ext and len(ext) <= 5:
        return ext
    # fallback from content-type will be applied later
    return '.jpg'


def _get_ext_from_content_type(ct: Optional[str]) -> str:
    if not ct:
        return ".jpg"
    ext = mimetypes.guess_extension(ct.split(';', 1)[0].strip())
    return ext or '.jpg'


def _download(session: requests.Session, url: str, dst: str, timeout: int = DEFAULT_TIMEOUT) -> Optional[str]:
        """Download a remote URL to `dst` and return the final file path if successful.

        Behavior:
            - Streams the response to disk in chunks to bound memory usage.
            - If the provided `dst` has no extension, the function will examine the
                response Content-Type header to choose a reasonable extension and
                append it to `dst` before writing.

        On error the function returns ``None`` (callers should log or handle this).
        """
    try:
        resp = session.get(url, timeout=timeout, stream=True)
        resp.raise_for_status()
        # determine extension if dst has no extension
        if '.' not in os.path.basename(dst):
            ext = _get_ext_from_content_type(resp.headers.get('Content-Type'))
            dst = dst + ext

        # write content in chunks to avoid large memory spikes
        with open(dst, "wb") as fh:
            for chunk in resp.iter_content(chunk_size=8192):
                if chunk:
                    fh.write(chunk)

        return dst
    except Exception as e:  # pragma: no cover - network error branch
        LOG.debug("download failed %s -> %s: %s", url, dst, e)
        return None


def _attempt_themealdb_lookup(session: requests.Session, meal_name: str) -> Optional[str]:
    """Query TheMealDB search API for a meal name and return strMealThumb if found."""
    try:
        url = f"https://www.themealdb.com/api/json/v1/1/search.php?s={quote_plus(meal_name)}"
        resp = session.get(url, timeout=DEFAULT_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        meals = data.get('meals')
        if meals:
            first = meals[0]
            thumb = first.get('strMealThumb')
            if thumb and thumb.startswith('http'):
                return thumb
    except Exception:
        LOG.debug("TheMealDB lookup failed for %s", meal_name)
    return None


def _attempt_generic_image_lookup(session: requests.Session, meal_name: str) -> Optional[str]:
    """Try public no-auth image endpoints to get a relevant image for meal_name.

    Returns a URL which we can attempt to download. Uses Unsplash Source or loremflickr as fallback.
    Note: these services return a 302 redirect to a real image; the downloader follows redirects.
    """
    if not meal_name:
        return None

    # Try Unsplash Source (no API key required) -> returns a redirect to a hosted photo
    try:
        # request the source URL (it will redirect to an actual photo)
        candidate = f"https://source.unsplash.com/800x600/?{quote_plus(meal_name)}"
        # do a HEAD to ensure remote reachable (follow redirects)
        r = session.head(candidate, allow_redirects=True, timeout=DEFAULT_TIMEOUT)
        if r.status_code == 200 and r.headers.get("content-type", "").startswith("image"):
            # r.url will be the final redirected URL
            return r.url
    except Exception:
        LOG.debug("Unsplash head failed for %s", meal_name)

    # fallback to loremflickr
    try:
        candidate = f"https://loremflickr.com/800/600/{quote_plus(meal_name)}"
        r = session.head(candidate, allow_redirects=True, timeout=DEFAULT_TIMEOUT)
        if r.status_code == 200 and r.headers.get("content-type", "").startswith("image"):
            return r.url
    except Exception:
        LOG.debug('loremflickr head failed for %s', meal_name)

    return None


def fetch_images_for_meals(
    meals: Iterable[Dict],
    out_dir: str = DEFAULT_OUT,
    update_json_path: Optional[str] = None,
    threads: int = DEFAULT_THREADS,
    timeout: int = DEFAULT_TIMEOUT,
    try_themealdb: bool = False,
    verbose: bool = False,
    force: bool = False,
    try_generic: bool = False,
) -> Dict[str, Dict]:
    """Download images for an iterable of meal dicts.

    Args:
        meals: Iterable of recipe dicts (each should contain idMeal and strMealThumb or strMeal)
        out_dir: directory where images will be saved
        update_json_path: if provided, update this JSON file's `meals` array with new strMealThumbs
        threads: concurrency
        timeout: per-request timeout
        try_themealdb: when recipe has no remote thumb, try TheMealDB search for an image
        verbose: enable logging to stdout

    Returns:
        Dictionary mapping idMeal -> result dict (success, path, error)
    """
    _ensure_outdir(out_dir)
    session = requests.Session()
    adapter = requests.adapters.HTTPAdapter(max_retries=2)
    session.mount('http://', adapter)
    session.mount('https://', adapter)

    # build tasks
    tasks = []
    results = {}

    # Build a list of download tasks. Each task contains enough context to
    # update the original meal dict on success (we keep a reference to it).
    for meal in meals:
        idm = meal.get('idMeal')
        name = meal.get('strMeal') or ''
        src = meal.get('strMealThumb')
        # If force=True, attempt to lookup/download a remote image even if strMealThumb is a local path
        if (src and isinstance(src, str) and src.startswith(("http://", "https://"))) or force:
            # prefer remote URL if provided; if src is a local path and force=True we will attempt a TheMealDB lookup
            if src and isinstance(src, str) and src.startswith(('http://', 'https://')):
                candidate = src
            else:
                candidate = None

            if not candidate and try_themealdb and name:
                candidate = _attempt_themealdb_lookup(session, name)

            # As a last resort, attempt generic public image services for a relevant photo
            if not candidate and try_generic:
                candidate = _attempt_generic_image_lookup(session, name)

            if candidate:
                tasks.append((idm, name, candidate, meal))
            else:
                results[idm] = {'success': False, 'error': 'no-remote-thumb'}
        elif try_themealdb and name:
            # try to discover an image via TheMealDB
            thumb = _attempt_themealdb_lookup(session, name)
            if thumb:
                tasks.append((idm, name, thumb, meal))
            else:
                results[idm] = {'success': False, 'error': 'no-image-found'}
        else:
            results[idm] = {'success': False, 'error': 'no-remote-thumb'}

    if not tasks:
        if verbose:
            LOG.info('No remote images to download')
        return results

    # We use a thread pool for IO-bound downloads. Future => metadata mapping
    with ThreadPoolExecutor(max_workers=max(1, threads)) as ex:
        future_map = {}
        for idm, name, url, meal_ref in tasks:
            # Derive filename from meal id + guessed extension. If multiple downloads
            # happen concurrently with the same id, the out_path is deterministic.
            ext = _guess_ext_from_url(url)
            out_name = f"{idm}{ext}"
            out_path = os.path.join(out_dir, out_name)
            # if file exists and we are not forcing a fresh download, skip
            # Skip downloading if the exact file already exists and force==False.
            if os.path.exists(out_path) and not force:
                LOG.debug('skipping existing image for %s (file exists): %s', idm, out_path)
                results[idm] = {'success': True, 'path': out_path, 'relative': '/media/recipe_images/' + os.path.basename(out_path)}
                # ensure meal object updated
                try:
                    meal_ref['strMealThumb'] = '/media/recipe_images/' + os.path.basename(out_path)
                except Exception:
                    pass
                continue

            future = ex.submit(_download, session, url, out_path, timeout)
            future_map[future] = (idm, name, url, out_path, meal_ref)

        for fut in as_completed(future_map):
            idm, name, url, out_path, meal_ref = future_map[fut]
            try:
                result = fut.result()
            except Exception as exc:
                LOG.debug('download task exception for %s: %s', idm, exc)
                results[idm] = {'success': False, 'error': str(exc)}
                continue

            if result and isinstance(result, str):
                # result is the final path (may have ext added)
                # strip out project root and save path as /media/recipe_images/<filename>
                filename = os.path.basename(result)
                relative = '/media/recipe_images/' + filename
                results[idm] = {'success': True, 'path': result, 'relative': relative}
                # update meal object
                # mutate the correct meal dict in-place
                try:
                    meal_ref['strMealThumb'] = relative
                except Exception:
                    pass
                if verbose:
                    LOG.info('Downloaded %s -> %s', url, result)
            else:
                results[idm] = {'success': False, 'error': 'download_failed'}

    # If requested, update the JSON file with new strMealThumbs
    if update_json_path:
        try:
            # make a timestamped backup to avoid accidental overwrites
            bak = f"{update_json_path}.{int(time.time())}.bak"
            shutil.copyfile(update_json_path, bak)
            LOG.info("Backup of json created: %s", bak)
        except Exception:
            LOG.debug("Could not create json backup")

        try:
            with open(update_json_path, 'r', encoding='utf-8') as fh:
                data = json.load(fh)
        except Exception:
            data = {"meals": []}

        # create lookup by id
        by_id = {m.get('idMeal'): m for m in data.get('meals', [])}
        for meal in meals:
            idm = meal.get('idMeal')
            if idm in by_id:
                by_id[idm].update(meal)

        outlist = list(by_id.values())
        with open(update_json_path, 'w', encoding='utf-8') as fh:
            json.dump({"meals": outlist}, fh, indent=2, ensure_ascii=False)
        LOG.info("Updated JSON written to %s", update_json_path)

    return results

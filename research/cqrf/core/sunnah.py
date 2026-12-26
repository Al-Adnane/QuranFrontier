"""Client for the sunnah.com API (api.sunnah.com/v1).

Requires a free API key from https://sunnah.com/developers. Register the key as the
environment variable SUNNAH_API_KEY in .env. Without the key, available() returns False
and all fetch functions raise RuntimeError rather than silently returning empty data.

Supported disciplines (from DISCIPLINES): hadith, fadail, adab_tilawah, khawas_quran.

Usage::

    from research.cqrf.core.sunnah import available, collections, hadith_by_number

    if available():
        cols = collections()
        h = hadith_by_number("bukhari", 1)
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List

from .kalimat import _load_dotenv

_ALLOWED_HOST = "api.sunnah.com"
_API_BASE = "https://api.sunnah.com/v1"
_CACHE = Path(__file__).resolve().parents[1] / "data" / "cache" / "sunnah"


def available() -> bool:
    _load_dotenv()
    return bool(os.environ.get("SUNNAH_API_KEY", "").strip())


def _key() -> str:
    _load_dotenv()
    key = os.environ.get("SUNNAH_API_KEY", "").strip()
    if not key:
        raise RuntimeError(
            "SUNNAH_API_KEY not set. Register a free key at https://sunnah.com/developers "
            "and add it to .env as SUNNAH_API_KEY=<key>"
        )
    return key


def _get(path: str, *, timeout: float = 20.0) -> Any:
    cache_key = path.replace("/", "_").strip("_") + ".json"
    cache_file = _CACHE / cache_key
    if cache_file.exists():
        return json.loads(cache_file.read_text(encoding="utf-8"))

    url = f"{_API_BASE}/{path.lstrip('/')}"
    from urllib.parse import urlparse
    if urlparse(url).hostname != _ALLOWED_HOST:
        raise ValueError(f"host not in allow-list: {urlparse(url).hostname!r}")

    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "cqrf-research/1.0",
            "X-API-Key": _key(),
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 403:
            raise RuntimeError(
                "sunnah.com returned 403 — API key may be invalid or rate-limited"
            ) from exc
        raise RuntimeError(f"sunnah.com {url}: HTTP {exc.code}") from exc

    _CACHE.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return data


# ---------------------------------------------------------------------------
def collections() -> List[Dict[str, Any]]:
    """List all hadith collections available on sunnah.com."""
    data = _get("collections")
    return data.get("data", []) if isinstance(data, dict) else data


def hadith_by_number(collection: str, number: int) -> Dict[str, Any]:
    """Fetch a single hadith by collection name and in-collection number."""
    if not all(c.isalnum() or c in "-_" for c in collection):
        raise ValueError(f"collection name contains invalid characters: {collection!r}")
    if number < 1:
        raise ValueError(f"hadith number must be ≥ 1, got {number}")
    return _get(f"collections/{collection}/hadiths/{number}")


def hadiths_for_book(collection: str, book_number: int, *,
                     limit: int = 50, page: int = 1) -> Dict[str, Any]:
    """Fetch a page of hadiths from one book within a collection."""
    if not all(c.isalnum() or c in "-_" for c in collection):
        raise ValueError(f"collection name contains invalid characters: {collection!r}")
    return _get(f"collections/{collection}/books/{book_number}/hadiths"
                f"?limit={limit}&page={page}")

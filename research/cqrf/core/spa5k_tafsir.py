"""Client for the spa5k/tafsir_api CDN (123 tafsīr works, MIT licence).

Data is served via jsDelivr CDN from the GitHub repository spa5k/tafsir_api.
Each tafsīr edition is a directory; within it, files are named {surah}/{ayah}.json.

URL pattern::

    https://cdn.jsdelivr.net/gh/spa5k/tafsir_api@main/tafsir/{slug}/{surah}/{ayah}.json

The edition manifest is at::

    https://cdn.jsdelivr.net/gh/spa5k/tafsir_api@main/tafsir.json

Usage::

    from research.cqrf.core.spa5k_tafsir import verse, sources_manifest

    manifest = sources_manifest()           # list[dict] with id, name, author, language
    text = verse("en-tafseer-ibn-kathir", 1, 1)
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

_ALLOWED_HOST = "cdn.jsdelivr.net"
_CDN_BASE = "https://cdn.jsdelivr.net/gh/spa5k/tafsir_api@main"
_CACHE = Path(__file__).resolve().parents[1] / "data" / "cache" / "spa5k"


def _get(path: str, *, timeout: float = 30.0) -> Any:
    """HTTPS GET with host validation and disk cache."""
    cache_key = path.replace("/", "_").strip("_") + ".json"
    cache_file = _CACHE / cache_key
    if cache_file.exists():
        return json.loads(cache_file.read_text(encoding="utf-8"))

    url = f"{_CDN_BASE}/{path.lstrip('/')}"
    from urllib.parse import urlparse
    if urlparse(url).hostname != _ALLOWED_HOST:
        raise ValueError(f"host not in allow-list: {urlparse(url).hostname!r}")

    req = urllib.request.Request(
        url,
        headers={"User-Agent": "cqrf-research/1.0", "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"spa5k CDN {url}: HTTP {exc.code}") from exc

    data = json.loads(raw.decode("utf-8"))
    _CACHE.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return data


def available() -> bool:
    """spa5k CDN needs no authentication — always nominally available."""
    return True


def _validate_slug(slug: str) -> None:
    if not all(c.isalnum() or c in "-_" for c in slug):
        raise ValueError(f"tafsir slug contains invalid characters: {slug!r}")


# ---------------------------------------------------------------------------
def sources_manifest() -> List[Dict[str, Any]]:
    """Edition manifest: id, name, author, language for all 123 tafsīrs."""
    data = _get("tafsir.json")
    if isinstance(data, list):
        return data
    # Some versions wrap in a dict
    if isinstance(data, dict):
        return data.get("tafsir", data.get("data", []))
    return []


def verse(slug: str, surah: int, ayah: int) -> Dict[str, Any]:
    """Fetch the tafsīr text for one verse.

    Returns a dict with at least ``text`` (the tafsīr in its original language)
    and ``number`` (the absolute verse number).  Additional fields vary by edition.
    """
    _validate_slug(slug)
    if not (1 <= surah <= 114):
        raise ValueError(f"surah must be 1–114, got {surah}")
    if not (1 <= ayah <= 286):
        raise ValueError(f"ayah must be 1–286, got {ayah}")

    data = _get(f"tafsir/{slug}/{surah}/{ayah}.json")
    # Normalise: some editions wrap in {tafsir: {...}}, others return the obj directly
    if isinstance(data, dict) and "tafsir" in data:
        return data["tafsir"]
    return data


def surah(slug: str, surah_num: int) -> List[Dict[str, Any]]:
    """All verses of a surah for one tafsīr edition (fetches per-verse, cached)."""
    _validate_slug(slug)
    if not (1 <= surah_num <= 114):
        raise ValueError(f"surah must be 1–114, got {surah_num}")

    # We don't know exact verse counts per surah without a table; use a standard lookup
    _AYAH_COUNT = [
        7, 286, 200, 176, 120, 165, 206, 75, 129, 109, 123, 111, 43, 52, 99, 128,
        111, 110, 98, 135, 112, 78, 118, 64, 77, 227, 93, 88, 69, 60, 34, 30, 73,
        54, 45, 83, 182, 88, 75, 85, 54, 53, 89, 59, 37, 35, 38, 29, 18, 45, 60,
        49, 62, 55, 78, 96, 29, 22, 24, 13, 14, 11, 11, 18, 12, 12, 30, 52, 52,
        44, 28, 28, 20, 56, 40, 31, 50, 40, 46, 42, 29, 19, 36, 25, 22, 17, 19,
        26, 30, 20, 15, 21, 11, 8, 8, 19, 5, 8, 8, 11, 11, 8, 3, 9, 5, 4, 7,
        3, 6, 3, 5, 4, 5, 6,
    ]
    n_ayah = _AYAH_COUNT[surah_num - 1] if surah_num <= len(_AYAH_COUNT) else 7
    return [verse(slug, surah_num, a) for a in range(1, n_ayah + 1)]

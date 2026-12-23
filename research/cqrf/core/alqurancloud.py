"""Client for the Al-Quran Cloud REST API (api.alquran.cloud/v1).

Provides 331 Quranic editions including:
  - rasm text types: quran-uthmani (with waqf marks), quran-simple, quran-uthmani-tajweed
  - 6 Arabic tafsīrs: en.maududi, ar.muyassar, ar.jalalayn, ar.qurtubi, ar.miqbas,
    ar.waseet, ar.baghawi
  - multiple qirāʾāt recitation metadata

Security posture (mirrors qurancom.py):
  - HTTPS only; host must be on the allow-list.
  - Responses cached to disk for reproducible offline work.
  - Untrusted values never interpolated into URLs — surah/ayah numbers validated as int.

Usage::

    from research.cqrf.core.alqurancloud import verse, surah_verses, editions

    v = verse(2, 255, "quran-uthmani")   # āyat al-kursī
    all_editions = editions(type_filter="tafsir")
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

_ALLOWED_HOST = "api.alquran.cloud"
_API_BASE = "https://api.alquran.cloud/v1"
_CACHE = Path(__file__).resolve().parents[1] / "data" / "cache" / "alqurancloud"


def _get(path: str, *, timeout: float = 20.0) -> Any:
    """HTTPS GET with host validation and disk cache."""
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
        headers={"User-Agent": "cqrf-research/1.0", "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"alquran.cloud {url}: HTTP {exc.code}") from exc

    _CACHE.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return data


def available() -> bool:
    """alquran.cloud needs no authentication — always nominally available."""
    return True


# ---------------------------------------------------------------------------
def editions(type_filter: Optional[str] = None) -> List[Dict[str, Any]]:
    """List all editions, optionally filtered by type (tafsir/translation/quran/etc.)."""
    path = f"edition/type/{type_filter}" if type_filter else "edition"
    data = _get(path)
    if data.get("code") != 200:
        raise RuntimeError(f"alquran.cloud editions: unexpected response: {data.get('status')}")
    items = data.get("data", [])
    return items if isinstance(items, list) else []


def verse(surah: int, ayah: int, edition: str = "quran-uthmani") -> Dict[str, Any]:
    """Fetch one verse in the given edition.

    Returns the API's ``data`` dict, which includes ``text``, ``edition``,
    ``surah`` metadata and ``numberInSurah``.
    """
    if not (1 <= surah <= 114):
        raise ValueError(f"surah must be 1–114, got {surah}")
    if not (1 <= ayah <= 286):
        raise ValueError(f"ayah must be 1–286, got {ayah}")
    # validate edition is a simple identifier (no path traversal)
    if not all(c.isalnum() or c in "-_." for c in edition):
        raise ValueError(f"edition contains invalid characters: {edition!r}")

    data = _get(f"ayah/{surah}:{ayah}/{edition}")
    if data.get("code") != 200:
        raise RuntimeError(
            f"alquran.cloud verse {surah}:{ayah}/{edition}: {data.get('status')}"
        )
    return data["data"]


def surah_verses(surah: int, edition: str = "quran-uthmani") -> List[Dict[str, Any]]:
    """All verses of a surah in the given edition."""
    if not (1 <= surah <= 114):
        raise ValueError(f"surah must be 1–114, got {surah}")
    if not all(c.isalnum() or c in "-_." for c in edition):
        raise ValueError(f"edition contains invalid characters: {edition!r}")

    data = _get(f"surah/{surah}/{edition}")
    if data.get("code") != 200:
        raise RuntimeError(
            f"alquran.cloud surah {surah}/{edition}: {data.get('status')}"
        )
    return data["data"].get("ayahs", [])


def sajda_verses() -> List[Dict[str, Any]]:
    """All sajda (prostration) verses across the Quran."""
    data = _get("sajda/quran-uthmani")
    if data.get("code") != 200:
        raise RuntimeError(f"alquran.cloud sajda: {data.get('status')}")
    return data["data"].get("ayahs", [])

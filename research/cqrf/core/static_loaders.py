"""Loaders for static downloaded datasets.

Each dataset is downloaded once by download_sources.py and stored under
data/external/.  Every loader has an available() function that returns False
gracefully when the data is absent, so callers can skip loading without crashing.

Datasets:
  - mutashabihat  (CC0, ahmadjz/quran-mutashabihat)   → load_mutashabihat()
  - asbab al-nuzul (MIT, mostafaahmed97)               → load_asbab()
  - Tanzil waqf / metadata (permissive, tanzil.net)    → load_tanzil_metadata()
  - HEQ-Werdk-Open (CC BY-NC 4.0, HuzhaifaEqbal)      → load_heq_tajweed()
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

_ROOT = Path(__file__).resolve().parents[3]
_EXT = _ROOT / "data" / "external"


# ---------------------------------------------------------------------------
# Mutashabihat
# ---------------------------------------------------------------------------
_MUTASHABIHAT_DIR = _EXT / "mutashabihat"


def mutashabihat_available() -> bool:
    return _MUTASHABIHAT_DIR.exists() and any(_MUTASHABIHAT_DIR.iterdir())


def load_mutashabihat() -> Dict[str, Any]:
    """Return the mutashabihat dataset keyed by verse reference (e.g. '2:255').

    Raw format: list of objects {verse, pairs: [{surah, ayah, text}]}, or
    a single JSON dict depending on the upstream file. We normalise to
    {verse_ref: [pairs]}.
    """
    if not mutashabihat_available():
        raise RuntimeError(
            "mutashabihat dataset not present. "
            "Run: python -m research.cqrf.core.download_sources mutashabihat"
        )
    out: Dict[str, Any] = {}
    for f in sorted(_MUTASHABIHAT_DIR.rglob("*.json")):
        raw = json.loads(f.read_text(encoding="utf-8"))
        if isinstance(raw, list):
            for entry in raw:
                ref = f"{entry.get('surah', '?')}:{entry.get('ayah', '?')}"
                out.setdefault(ref, []).append(entry)
        elif isinstance(raw, dict):
            out.update(raw)
    return out


# ---------------------------------------------------------------------------
# Asbab al-nuzul
# ---------------------------------------------------------------------------
_ASBAB_DIR = _EXT / "asbab_nuzul"


def asbab_available() -> bool:
    return _ASBAB_DIR.exists() and any(_ASBAB_DIR.iterdir())


def load_asbab() -> Dict[str, List[Dict[str, Any]]]:
    """Return occasions of revelation keyed by verse reference ('surah:ayah').

    Handles the mostafaahmed97/asbab-al-nuzul-dataset structure:
    data/structured/json/{002..114}.json — one file per surah.
    Returns {ref: [{text, source, ...}]}.
    """
    if not asbab_available():
        raise RuntimeError(
            "asbab al-nuzul dataset not present. "
            "Run: python -m research.cqrf.core.download_sources asbab"
        )
    out: Dict[str, List[Dict[str, Any]]] = {}
    for f in sorted(_ASBAB_DIR.rglob("*.json")):
        raw = json.loads(f.read_text(encoding="utf-8"))
        # mostafaahmed97 format: list of {surah, ayahs: [..], occasions: [..]}.
        # An entry can name several āyāt; each gets the same occasion.
        if isinstance(raw, list):
            for entry in raw:
                s = entry.get("surah") or entry.get("chapter") or "?"
                a = entry.get("ayahs") or entry.get("ayah") or entry.get("verse") or ["?"]
                if not isinstance(a, list):
                    a = [a]
                for ay in a:
                    out.setdefault(f"{s}:{ay}", []).append(entry)
        elif isinstance(raw, dict):
            for ref, entries in raw.items():
                if isinstance(entries, list):
                    out.setdefault(ref, []).extend(entries)
    return out


# ---------------------------------------------------------------------------
# Tanzil metadata
# ---------------------------------------------------------------------------
_TANZIL_DIR = _EXT / "tanzil"


def tanzil_available() -> bool:
    # Accept either the metadata JS or any JSON file
    return _TANZIL_DIR.exists() and (
        (_TANZIL_DIR / "quran_data.js").exists()
        or any(_TANZIL_DIR.glob("*.json"))
    )


def load_tanzil_metadata() -> Dict[str, Any]:
    """Return Tanzil sura/juz metadata parsed from quran_data.js.

    The JS file contains a var declaration; we extract the JSON object inside.
    """
    if not tanzil_available():
        raise RuntimeError(
            "Tanzil metadata not present. "
            "Run: python -m research.cqrf.core.download_sources tanzil"
        )
    # Prefer a plain JSON file if present
    json_candidates = list(_TANZIL_DIR.glob("*.json"))
    if json_candidates:
        return json.loads(json_candidates[0].read_text(encoding="utf-8"))
    # Parse QuranData.X = [...] assignments from tanzil quran_data.js
    import re as _re
    js_text = (_TANZIL_DIR / "quran_data.js").read_text(encoding="utf-8")
    result: Dict[str, Any] = {}
    import ast as _ast
    for m in _re.finditer(r"QuranData\.(\w+)\s*=\s*(\[.*?\]);", js_text, _re.DOTALL):
        key, raw = m.group(1), m.group(2)
        # Strip JS line comments before parsing
        raw_clean = _re.sub(r"//[^\n]*", "", raw)
        try:
            # JS uses single-quoted strings; ast.literal_eval handles that
            result[key] = _ast.literal_eval(raw_clean)
        except (ValueError, SyntaxError):
            try:
                result[key] = json.loads(raw_clean)
            except json.JSONDecodeError:
                result[key] = raw
    return result


def load_tanzil_waqf(edition: str = "quran-uthmani") -> Optional[Dict[str, Any]]:
    """Return waqf-encoded Uthmanic text from Tanzil XML, if present.

    Returns a dict keyed by '{surah}:{ayah}' with the encoded verse text, or
    None if the XML file is absent (use alqurancloud.py as fallback in that case).
    """
    # Tanzil clone puts XML at the repo root
    xml_file = _TANZIL_DIR / f"{edition}.xml"
    if not xml_file.exists():
        # Try without the hyphen variant used in some mirrors
        xml_file = _TANZIL_DIR / f"{edition.replace('-', '_')}.xml"
    if not xml_file.exists():
        return None
    import xml.etree.ElementTree as ET
    tree = ET.parse(xml_file)   # noqa: S314 — file is local, trusted source
    root = tree.getroot()
    ns = {"q": "http://www.tanzil.net/res/"}
    out: Dict[str, str] = {}
    for sura in root.findall(".//q:sura", ns) or root.findall(".//sura"):
        s_num = sura.get("index") or sura.get("number")
        for aya in sura.findall("q:aya", ns) or sura.findall("aya"):
            a_num = aya.get("index") or aya.get("number")
            text = aya.get("text", "")
            if s_num and a_num:
                out[f"{s_num}:{a_num}"] = text
    return out if out else None


# ---------------------------------------------------------------------------
# HEQ-Werdk-Open tajweed rules
# ---------------------------------------------------------------------------
_HEQ_DIR = _EXT / "heq_werdk"


def heq_available() -> bool:
    return _HEQ_DIR.exists() and any(_HEQ_DIR.iterdir())


def load_heq_tajweed() -> Dict[str, Any]:
    """Return HEQ-Werdk-Open tajweed rules dataset (CC BY-NC 4.0 — research only)."""
    if not heq_available():
        raise RuntimeError(
            "HEQ-Werdk-Open dataset not present. "
            "Run: python -m research.cqrf.core.download_sources heq"
        )
    out: Dict[str, Any] = {}
    for f in sorted(_HEQ_DIR.rglob("*.json")):
        raw = json.loads(f.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            out.update(raw)
        elif isinstance(raw, list):
            out[f.stem] = raw
    return out

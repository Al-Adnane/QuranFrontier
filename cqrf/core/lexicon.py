"""Qurashi classical lexicon (Level 2) — curated trilateral roots with classical meanings.

Source: ``infra/database/quran_frontier.db`` table ``qurashi_lexicon`` (86 curated roots,
tier TIER_1_CLASSICAL), each carrying a classical gloss (drawn from *Lisān al-ʿArab*),
a semantic range, an iʿjāz-risk note and a scholarly tier.

This is the ONE genuinely curated morphology/lexicography asset found in the repo:
these are real radicals ("ع ظ م", "ر ح م"), unlike the letter-split "roots" in
``quran/indexes/root_index.json``. Read-only; no SQL interpolation.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Dict, List, Optional

from .normalizer import normalize_sigma28

_DB = Path(__file__).resolve().parents[2] / "database" / "quran_frontier.db"
_COLS = ("lexicon_id", "root_ar", "root_transliteration", "primary_meaning_classical",
         "semantic_range", "lisan_al_arab", "technical_islamic", "scholarly_tier",
         "ijaz_risk", "frequency", "classical_validated")
_ROOT_LEXICON: Optional[Dict[str, Dict[str, object]]] = None


def available() -> bool:
    return _DB.exists()


def load() -> Dict[str, Dict[str, object]]:
    """Load and cache the lexicon, keyed by Sigma-28-normalized root."""
    global _ROOT_LEXICON
    if _ROOT_LEXICON is not None:
        return _ROOT_LEXICON
    out: Dict[str, Dict[str, object]] = {}
    if not available():
        _ROOT_LEXICON = out
        return out
    con = sqlite3.connect(f"file:{_DB}?mode=ro", uri=True)   # read-only, no interpolation
    try:
        cur = con.execute("SELECT " + ", ".join(_COLS) + " FROM qurashi_lexicon")
        for row in cur.fetchall():
            rec = dict(zip(_COLS, row))
            key = normalize_sigma28(str(rec["root_ar"]))
            if key:
                out[key] = rec
    finally:
        con.close()
    _ROOT_LEXICON = out
    return out


def lookup(root: str) -> Optional[Dict[str, object]]:
    """Return the classical lexicon entry for a root, or None."""
    return load().get(normalize_sigma28(root))


def lookup_many(roots) -> Dict[str, Dict[str, object]]:
    """Return {root: entry} for those roots present in the lexicon."""
    lex = load()
    return {r: lex[normalize_sigma28(r)] for r in roots if normalize_sigma28(r) in lex}


def as_citations(roots: List[str]) -> List[Dict[str, object]]:
    """Level-2 citation form for a verse's roots (only the curated ones)."""
    return [{"root": e["root_ar"], "transliteration": e["root_transliteration"],
             "classicalMeaning": e["primary_meaning_classical"],
             "semanticRange": e["semantic_range"], "tier": e["scholarly_tier"],
             "ijazRisk": e["ijaz_risk"],
             "role": "Level-2 classical-lexicon citation — not generated content"}
            for e in lookup_many(roots).values()]

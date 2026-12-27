"""The one model's answer for a verse.

In the repository the trained translator computes it. The installed package carries that output for every
verse, so it needs neither the training libraries nor the training data."""
from __future__ import annotations

import functools
import gzip
import json
from pathlib import Path
from typing import Any, Dict

SHIPPED = Path(__file__).resolve().parents[1] / "data" / "model"


@functools.lru_cache(maxsize=1)
def _trained() -> Any:
    from research.cqrf.ml.quran_math_translator import QuranMathTranslator
    return QuranMathTranslator.load()


@functools.lru_cache(maxsize=4)
def _shipped(path: Path) -> Dict[str, Any]:
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def record(verse_key: str) -> Dict[str, Any]:
    """Everything the model holds on one verse, under Ḥafṣ. Raises KeyError for a verse it does not know."""
    head = verse_key.split(":")[0]
    if not head.isdigit():
        raise KeyError(f"not a verse: {verse_key!r}")
    path = SHIPPED / f"sura_{int(head):03d}.json.gz"
    out = _shipped(path)[verse_key] if path.exists() else _trained().translate_verse(verse_key)
    return {k: v for k, v in out.items() if k not in ("translation", "translationProvenance")}

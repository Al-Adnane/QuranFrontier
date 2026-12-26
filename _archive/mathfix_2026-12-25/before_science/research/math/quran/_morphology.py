#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Real word morphology per verse, and a JSON reader that accepts ``.json.gz``.

Roots and word classes come from the quran.ai morphology stored in
``ARTIFACTS_OUT/qurancom_morphology_<nnn>.json`` (all 114 surahs, 6,236 verses).

``data/corpus/word_corpus.json(.gz)`` is deliberately NOT used. Its ``root``
column is a cut of the first letters of each word (``ٱلك`` for ``ٱلكتاب``): the
root set it gives is right for 23 of the 6,236 verses. Its ``semantic_fields``
come from finding a word INSIDE a keyword (``من`` inside ``مؤمن`` = "faith"), so
they carry no meaning either. ``cqrf/tools/build_corpus.py`` rejects the same
table. There is no valid semantic-field source, so that layer is reported absent
(``None``), never as zero.
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional

from ._paths import ARTIFACTS_OUT
from .alphabet import normalize_to_alphabet

# The source has three classes and names the third "preposition"; it also holds
# negations and other particles (la, for example), so it is the particle class.
_CLASS = {"noun": "noun", "verb": "verb", "preposition": "particle"}


class Word(NamedTuple):
    root: Optional[str]
    cls: str


def load_json(path: Path):
    """Read ``path``; fall back to ``path.gz`` when only that one is present."""
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    gz = path.with_name(path.name + ".gz")
    if gz.exists():
        with gzip.open(gz, "rt", encoding="utf-8") as fh:
            return json.load(fh)
    raise FileNotFoundError(f"{path} (nor {gz.name})")


def words(surah: int) -> Dict[str, List[Word]]:
    """Verse key -> its words in order. An unknown word class is an error."""
    doc = load_json(ARTIFACTS_OUT / f"qurancom_morphology_{surah:03d}.json")
    return {k: [Word(w.get("root") or None, _CLASS[w["pos"]])
                for w in sorted(v["words"], key=lambda w: w["position"])]
            for k, v in doc["verses"].items()}


def count_words(text: str) -> int:
    """Words of a verse. Pause and section marks stand alone but are not words."""
    return sum(1 for t in text.split() if normalize_to_alphabet(t))


def distinct_roots(ws: List[Word]) -> List[str]:
    """The verse's roots, once each, in order of first appearance."""
    return list(dict.fromkeys(w.root for w in ws if w.root))

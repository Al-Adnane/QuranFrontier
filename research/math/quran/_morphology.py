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
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, NamedTuple, Optional

from ._paths import ARTIFACTS_OUT, DATA_CORPUS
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


# written as two tokens, one word in the morphology (2:181, 8:6, 13:37; 37:130)
_ONE_WORD = {("بعد", "ما"), ("ال", "ياسين")}


def written_words(text: str, count: int, verse_key: str) -> List[str]:
    """The verse's words as written, one per morphology word (marks dropped)."""
    toks = [t for t in text.split() if normalize_to_alphabet(t)]
    if len(toks) != count:
        for i, pair in enumerate(zip(toks, toks[1:])):
            if tuple(map(normalize_to_alphabet, pair)) in _ONE_WORD:
                toks[i:i + 2] = [" ".join(pair)]
                break
    if len(toks) != count:
        raise ValueError(f"{verse_key}: {len(toks)} written words, {count} in the morphology")
    return toks


@lru_cache(maxsize=1)
def word_records() -> List[Dict[str, Any]]:
    """All 77,429 words as dicts, in the shape ``word_corpus.json`` used.

    ``position_in_verse`` counts from 0 as before. ``word_id`` is ``surah:ayah:word``
    from 1, since the old ids also numbered pause marks. ``root`` is "" for particles.
    ``form_number``, ``has_definite_article`` and ``semantic_fields`` have no valid
    source and are None. The list is cached and shared: copy a record to change it.
    """
    out: List[Dict[str, Any]] = []
    text = {(v["surah_number"], v["ayah_number"]): v
            for v in load_json(DATA_CORPUS / "normalized_quran_searchable.json")["verses"]}
    for surah in range(1, 115):
        for vk, ws in words(surah).items():
            v = text[surah, int(vk.split(":")[1])]
            full = written_words(v["text_ar"], len(ws), vk)
            plain = written_words(v["text_ar_searchable"], len(ws), vk)
            for i, (f, s, w) in enumerate(zip(full, plain, ws)):
                out.append({"word_id": f"{vk}:{i + 1}", "text_ar_full": f, "text_ar_stripped": s,
                            "verse_key": vk, "verse_id": v["verse_id"], "surah_number": surah,
                            "position_in_verse": i, "root": w.root or "", "word_class": w.cls,
                            "form_number": None, "has_definite_article": None,
                            "semantic_fields": None})
    return out


# hamza is one root letter whatever carries it (فؤد and فأد)
_HAMZA = str.maketrans("ءآأإؤئ", "ا" * 6)


def root_key(root: str) -> str:
    """Spelling-independent form of a root: س-م-و, س م و and سمو are the same root."""
    return normalize_to_alphabet(root.translate(_HAMZA))

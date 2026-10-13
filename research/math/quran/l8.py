#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Populate the L8 multi-dimensional layer from repo corpora.

L8 is computed from the qirāʾāt, asbāb and tafsīr corpora, so it cannot be
derived inside :func:`math_framework.quran.framework.build_all_frameworks`.
It used to live in a root-level ``postprocess_l8.py`` that had to be run by
hand *after* :func:`math_framework.quran.generate.main` — which meant a plain
regenerate silently reset every surah's L8 fields to ``None``.

Folding the population into the build makes the artifact self-consistent:
whatever ``generate`` writes always carries L8.
"""

from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

from .framework import SurahFramework

ROOT = Path(__file__).resolve().parents[3]

QIRAAT_FILES: Tuple[Path, ...] = (
    ROOT / "corpus" / "qiraat_variants_1_28.json",
    ROOT / "corpus" / "qiraat_variants_29_57.json",
    ROOT / "corpus" / "qiraat_variants_58_114.json",
)
ASBAB_JSON = ROOT / "corpus" / "asbab_corpus.json"
TAFSIR_JSON = ROOT / "corpus" / "normalized_tafsir.json"
EMBEDDING_JSON = ROOT / "corpus" / "integrations" / "verse_embedding_index.json"

QIRAAT_TRADITIONS = 10


def _qiraat_by_surah() -> Dict[int, List[Tuple[int, dict]]]:
    out: Dict[int, List[Tuple[int, dict]]] = defaultdict(list)
    for fp in QIRAAT_FILES:
        if not fp.exists():
            continue
        doc = json.loads(fp.read_text(encoding="utf-8"))
        for verse_key, variant in doc.get("variants", {}).items():
            try:
                s, a = (int(x) for x in verse_key.split(":"))
            except (ValueError, AttributeError):
                continue
            out[s].append((a, variant))
    return out


def _asbab_by_surah() -> Tuple[Dict[int, Dict[str, int]], Dict[int, int]]:
    periods: Dict[int, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
    specific: Dict[int, int] = defaultdict(int)
    if not ASBAB_JSON.exists():
        return {}, {}
    entries = json.loads(ASBAB_JSON.read_text(encoding="utf-8")).get("entries", {})
    for key, entry in entries.items():
        try:
            s = int(key.split(":")[0])
        except (ValueError, AttributeError):
            continue
        if p := entry.get("period"):
            periods[s][p] += 1
        if entry.get("has_specific_sabab"):
            specific[s] += 1
    return periods, specific


def _embedding_dim() -> int:
    if not EMBEDDING_JSON.exists():
        return 0
    return int(json.loads(EMBEDDING_JSON.read_text(encoding="utf-8"))
               .get("metadata", {}).get("embedding_dim", 0))


def _entropy_mean(entries: List[Tuple[int, dict]]) -> float | None:
    """Mean Shannon entropy of the per-ayah variant-count distribution."""
    entropies = [
        math.log(n)
        for _, v in entries
        if (n := len(v.get("variants", {}))) > 0
    ]
    return sum(entropies) / len(entropies) if entropies else None


def _mean_length_delta(entries: List[Tuple[int, dict]]) -> float | None:
    """Mean absolute length difference Hafs vs. variant (edit-distance proxy)."""
    deltas = [
        abs(len(v.get("hafs_text", "")) - len(info.get("text", "")))
        for _, v in entries
        for info in v.get("variants", {}).values()
    ]
    return sum(deltas) / len(deltas) if deltas else None


def populate_l8(frameworks: Dict[int, SurahFramework]) -> Dict[int, SurahFramework]:
    """Fill ``fw.multidimensional`` for every surah from the repo corpora."""
    qiraat = _qiraat_by_surah()
    periods, specific = _asbab_by_surah()
    dim = _embedding_dim()

    for s, fw in frameworks.items():
        entries = qiraat.get(s, [])
        period_counts = periods.get(s, {})
        fw.multidimensional.qiraat_variants_available = QIRAAT_TRADITIONS
        fw.multidimensional.qiraat_ayah_entropy_mean = _entropy_mean(entries)
        fw.multidimensional.qiraat_mean_edit_distance = _mean_length_delta(entries)
        fw.multidimensional.tafsir_embedding_dim = dim or None
        fw.multidimensional.asbab_label = (
            max(period_counts, key=period_counts.get) if period_counts else None
        )
        fw.multidimensional.asbab_category = (
            f"specific_asbab_count:{specific.get(s, 0)}"
        )
        fw.multidimensional.notes = "Populated from repo corpora"
    return frameworks


__all__ = ["populate_l8"]

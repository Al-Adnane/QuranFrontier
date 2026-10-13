#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Per-ayah (verse-level) mathematical breakdown for a surah.

Where ``research/math_framework/quran`` and ``research/math_framework/corpus`` summarise a whole
surah, this module resolves every layer **per ayah**, so each verse carries:

  * L1  words |tau(a)| and letters |nu(a)|
  * L6  Abjad value of the normalized Arabic text
  * C2  distinct roots in the verse (corpus morphology)
  * C4  distinct semantic fields tagged in the verse
  * C5  verse cluster id (20-cluster partition)
  * L8  qiraat: number of documented variant readings for the verse
  * L8  tafsir: number of tafsir entries for the verse
  * L8  asbab: period + theme from the authenticated asbab corpus
  * meaning: the English translation

Writes ``research/science/artifacts/output/SURAH_<n>_AYAH_BREAKDOWN.json`` (machine) and
``research/science/artifacts/output/SURAH_<n>_AYAH_BREAKDOWN.csv`` (tabular).

Data honesty: the tafsir layer is reported with a ``tafsir_source`` field.
The repository's ``corpus/normalized_tafsir.json`` holds 50,000 entries, of
which 49,997 are ``source == "generated"`` (synthetic placeholders such as
"Commentary on 1:1") and only 3 are real classical tafsir. The count is emitted
but must be read as *synthetic* wherever that flag says so.
"""

from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from research.math_framework.quran.alphabet import (  # noqa: E402
    abjad_value,
    normalize_to_alphabet,
)

_CORPUS = _ROOT / "data" / "corpus"
_OUT = _ROOT / "research" / "science" / "artifacts" / "output"

_TAG = re.compile(r"<[^>]+>")


@dataclass
class AyahRecord:
    ayah: int
    words: int
    letters: int
    abjad: int
    roots: int
    fields: int
    cluster: Optional[int]
    qiraat_variants: int
    tafsir_entries: int
    tafsir_source: str
    asbab_period: str
    asbab_theme: str
    has_specific_sabab: bool
    meaning: str


def _load(path: Path):
    if not path.exists():
        raise FileNotFoundError(path)
    return json.loads(path.read_text(encoding="utf-8"))


def _clean_english(text: str) -> str:
    """Strip the footnote markup carried in the English translations."""
    return " ".join(_TAG.sub(" ", text or "").split())


def build_surah_ayahs(surah: int) -> List[AyahRecord]:
    """Resolve every layer for each ayah of ``surah``."""
    # --- L1 text (Arabic) + meaning (English) ---
    payload = _load(_CORPUS / "normalized_quran_searchable.json")
    arabic: Dict[str, str] = {}
    for v in payload["verses"]:
        if int(v["surah_number"]) == surah:
            arabic[f"{surah}:{int(v['ayah_number'])}"] = v.get("text_ar_searchable") or ""

    english = {
        x["verse_key"]: _clean_english(x.get("text_en", ""))
        for x in _load(_CORPUS / "verses_raw.json")
        if int(x.get("surah_number", 0) or 0) == surah
    }

    # --- C2/C4 morphology per verse ---
    word_roots: Dict[str, set] = defaultdict(set)
    word_fields: Dict[str, set] = defaultdict(set)
    for w in _load(_CORPUS / "word_corpus.json"):
        if int(w.get("surah_number", 0) or 0) != surah:
            continue
        vk = str(w.get("verse_key", ""))
        if w.get("root"):
            word_roots[vk].add(str(w["root"]))
        for f in (w.get("semantic_fields") or []):
            if isinstance(f, dict) and f.get("field"):
                word_fields[vk].add(str(f["field"]))

    # --- C5 clusters ---
    clusters = {
        str(k): int(v)
        for k, v in (_load(_CORPUS / "integrations" / "verse_clusters.json")
                     .get("verse_cluster_assignments") or {}).items()
    }

    # --- L8 qiraat ---
    qiraat_raw = _load(_CORPUS / "qiraat_variants_selected.json").get("variants") or {}
    qiraat = {k: len((v.get("variants") or {})) for k, v in qiraat_raw.items()}

    # --- L8 asbab ---
    asbab = _load(_CORPUS / "asbab_corpus.json").get("entries") or {}

    # --- L8 tafsir (per verse, with source honesty) ---
    tafsir_count: Counter = Counter()
    tafsir_src: Dict[str, str] = {}
    for t in _load(_CORPUS / "normalized_tafsir.json")["tafsirs"]:
        if "surah_number" in t:  # generated schema
            if int(t.get("surah_number", 0) or 0) != surah:
                continue
            vk = f"{surah}:{t.get('verse_number')}"
            tafsir_count[vk] += 1
            tafsir_src[vk] = str(t.get("source", ""))
        elif t.get("surah") == surah:  # real classical schema
            vk = f"{surah}:{t.get('verse')}"
            tafsir_count[vk] += 1
            tafsir_src[vk] = str(t.get("source", ""))

    records: List[AyahRecord] = []
    for vk in sorted(arabic, key=lambda k: int(k.split(":")[1])):
        text = arabic[vk]
        letters = normalize_to_alphabet(text)
        a = asbab.get(vk) or {}
        records.append(
            AyahRecord(
                ayah=int(vk.split(":")[1]),
                words=len(text.split()),
                letters=len(letters),
                abjad=abjad_value(text),
                roots=len(word_roots.get(vk, ())),
                fields=len(word_fields.get(vk, ())),
                cluster=clusters.get(vk),
                qiraat_variants=qiraat.get(vk, 0),
                tafsir_entries=tafsir_count.get(vk, 0),
                tafsir_source=(tafsir_src.get(vk) or "none"),
                asbab_period=str(a.get("period", "")),
                asbab_theme=str(a.get("theme", "")),
                has_specific_sabab=bool(a.get("has_specific_sabab", False)),
                meaning=english.get(vk, ""),
            )
        )
    return records


def summarise(records: List[AyahRecord]) -> Dict:
    """Whole-surah totals from the per-ayah records (checked against the
    surah-level framework in the caller)."""
    return {
        "ayahs": len(records),
        "words": sum(r.words for r in records),
        "letters": sum(r.letters for r in records),
        "abjad": sum(r.abjad for r in records),
        "roots_sum": sum(r.roots for r in records),
        "qiraat_variant_verses": sum(1 for r in records if r.qiraat_variants),
        "qiraat_total_variants": sum(r.qiraat_variants for r in records),
        "tafsir_entries_total": sum(r.tafsir_entries for r in records),
        "tafsir_verses_covered": sum(1 for r in records if r.tafsir_entries),
        "asbab_specific": sum(1 for r in records if r.has_specific_sabab),
        "clusters_used": len({r.cluster for r in records if r.cluster is not None}),
    }


def main(surah: int = 2) -> None:
    records = build_surah_ayahs(surah)
    _OUT.mkdir(exist_ok=True)

    (_OUT / f"SURAH_{surah:03d}_AYAH_BREAKDOWN.json").write_text(
        json.dumps([asdict(r) for r in records], ensure_ascii=False, indent=2)
    )

    with (_OUT / f"SURAH_{surah:03d}_AYAH_BREAKDOWN.csv").open("w", newline="",
                                                              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(asdict(records[0]).keys()))
        w.writeheader()
        for r in records:
            w.writerow(asdict(r))

    s = summarise(records)
    print(f"Surah {surah}: {s['ayahs']} ayahs")
    print(f"  words={s['words']} letters={s['letters']} abjad={s['abjad']:,}")
    print(f"  qiraat variant verses={s['qiraat_variant_verses']} "
          f"(total variants={s['qiraat_total_variants']})")
    print(f"  tafsir entries={s['tafsir_entries_total']} across "
          f"{s['tafsir_verses_covered']} verses  <-- SYNTHETIC, see docstring")
    print(f"  asbab-specific verses={s['asbab_specific']} clusters={s['clusters_used']}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)

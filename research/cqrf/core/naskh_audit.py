"""Audit of the Ibn Ḥazm naskh records: which ones the evidence actually supports.

Found 2026-10-23 while testing the wujūh matcher. The first naskh record reads

    "فصل السور التي لم يدخلها ناسخ ومنسوخ …"   (the sūrahs that contain NO naskh)

and is stored as `11:111 abrogated by 12:111, isNaskh: true` — the extractor read
"وعدد آياتها (111)" (a sūrah's verse *count*) as a verse *reference*. 75 of the 94 records
were resolved from the OCR number alone, so a count of 94 overstated the layer.

This module does not edit the corpus (its build and tests belong to the classical package);
it grades every record and returns the grade with it:

    confirmed       the reference was confirmed (or corrected) against the quoted verse
    number_only     resolved from an OCR number; nothing contradicts it, nothing supports it
    contradicted    the record's own wording undermines it: a verse-count sentence
                    ("آياتها (N)"), a sūrah heading, or the no-naskh chapter

and, independently, whether **Makkī's *al-Īḍāḥ*** (fetched from tafsir.app) discusses the
abrogated verse — a second classical witness, which corroborates a verse as a *locus of
naskh discussion* without settling the determination.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List

_ROOT = Path(__file__).resolve().parents[3]
CORPUS = _ROOT / "data" / "quran" / "corpus_extraction" / "classical" / "data" / "classical_corpus.json"
MAKKI = Path(__file__).resolve().parents[2] / "data" / "tafsir_app_json" / "eedah-naskh-mansukh"

_CONTRADICTIONS = (
    (re.compile(r"آياتها\s*\(?\s*[\d٠-٩]"), "verse-count sentence read as a reference"),
    (re.compile(r"لم يدخلها ناسخ"), "the chapter of sūrahs with no naskh"),
    (re.compile(r"[\d٠-٩]\s*-\s*سورة|^\s*\d*\s*-?\s*سورة"), "sūrah heading read as a reference"),
)


@lru_cache(maxsize=1)
def _records() -> List[Dict[str, Any]]:
    if not CORPUS.is_file():
        return []
    return [r for r in json.loads(CORPUS.read_text("utf-8"))["records"] if r["family"] == "naskh"]


@lru_cache(maxsize=1)
def makki_verses() -> set:
    out = set()
    for p in MAKKI.glob("*.json"):
        out |= set(json.loads(p.read_text("utf-8")).get("spans") or {})
    return out


def grade(rec: Dict[str, Any]) -> Dict[str, Any]:
    note = (rec["citations"][0].get("note") or "") if rec.get("citations") else ""
    wording = rec["payload"].get("wording") or ""
    reasons = [why for rx, why in _CONTRADICTIONS if rx.search(note)]
    if re.search(r"لم يدخلها ناسخ", wording[:120]):
        reasons.append("the chapter of sūrahs with no naskh")
    if reasons:
        g = "contradicted"
    elif re.search(r"(confirmed|corrected)_by_quotation", note):
        g = "confirmed"
    else:
        g = "number_only"
    mansukh = rec["payload"].get("mansukhVerse") or rec.get("verseKey")
    # The school travels with the record. A determination belongs to a school
    # (schema.NASKH_SCHOOLS; the adapter refuses to emit one without a school),
    # so the audit that grades it must not strip the attribution on the way out
    # — that would rebuild, at the reporting layer, the field-not-per-school
    # defect the schema was written to prevent.
    return {"recordId": rec["recordId"], "mansukh": mansukh,
            "nasikh": rec["payload"].get("nasikhVerse"),
            "school": rec["payload"].get("school") or "unattributed", "grade": g,
            "reasons": sorted(set(reasons)),
            "makkiDiscussesVerse": mansukh in makki_verses() if makki_verses() else None}


def audit() -> Dict[str, Any]:
    graded = [grade(r) for r in _records()]
    by = Counter(g["grade"] for g in graded)
    mk = makki_verses()
    return {
        "records": len(graded),
        "byGrade": dict(by),
        # Per-school, not per-field: the corpus carries Ibn Ḥazm's school plus
        # determinations he transmits from Ibn ʿAbbās and Ibn ʿUmar. A single
        # count labelled "Ibn Ḥazm" would attribute other men's determinations
        # to him, which is exactly the defect this audit exists to catch.
        "bySchool": dict(Counter(g["school"] for g in graded)),
        "supported": by.get("confirmed", 0),
        "makkiVersesFetched": len(mk),
        "corroboratedByMakki": (sum(1 for g in graded if g["makkiDiscussesVerse"]) if mk else None),
        "graded": graded,
    }

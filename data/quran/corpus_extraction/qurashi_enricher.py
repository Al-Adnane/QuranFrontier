#!/usr/bin/env python3
"""QurashiEnricher: Classical Qurashi Arabic Lexical Enrichment Layer.

Enriches all QuranFrontier corpus layers with classical lexicographic data
drawn from Lisan al-Arab (Ibn Manzur), Al-Sihah (Al-Jawhari), Al-Mukhassas
(Ibn Sidah), Taj al-Arus, and Mufradat Alfaz al-Quran (Al-Raghib al-Asfahani).

Provides:
  - Classical root meanings for every Quranic word
  - Ijaz risk flagging (where modern 'scientific miracle' claims diverge from
    classical scholarship)
  - Semantic field enrichment with Qurashi Arabic classical data
  - Per-verse Qurashi analysis reports

Usage:
    from data.quran.corpus_extraction.qurashi_enricher import QurashiEnricher

    enricher = QurashiEnricher()
    meaning = enricher.get_qurashi_meaning("ف ل ك")
    report  = enricher.export_verse_report(21, 30)
    risks   = enricher.flag_ijaz_risk(51, 47)
"""

from __future__ import annotations

import json
import os
import sys
from typing import Any, Dict, List, Optional

# ---------------------------------------------------------------------------
# Path resolution
# ---------------------------------------------------------------------------
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_LEXICON_PATH = os.path.join(
    _THIS_DIR, "data", "comprehensive", "qurashi_lexicon.json"
)

# CorpusConnector lives one level up (in /science/)
_SCIENCE_DIR = os.path.join(os.path.dirname(os.path.dirname(_THIS_DIR)), "science")
if _SCIENCE_DIR not in sys.path:
    sys.path.insert(0, _SCIENCE_DIR)

try:
    from corpus_connector import CorpusConnector  # type: ignore
    _CORPUS_AVAILABLE = True
except ImportError:
    _CORPUS_AVAILABLE = False


# ---------------------------------------------------------------------------
# Scholarly tier and risk level constants
# ---------------------------------------------------------------------------
TIER_1_CLASSICAL = "TIER_1_CLASSICAL"
TIER_2_MATHEMATICAL = "TIER_2_MATHEMATICAL"

RISK_NONE = "NONE"
RISK_LOW = "LOW"
RISK_MODERATE = "MODERATE"
RISK_HIGH = "HIGH"

_RISK_RANK = {RISK_NONE: 0, RISK_LOW: 1, RISK_MODERATE: 2, RISK_HIGH: 3}


# ---------------------------------------------------------------------------
# Main class
# ---------------------------------------------------------------------------
class QurashiEnricher:
    """Unified Qurashi Arabic lexical enrichment gateway.

    All public methods return structured dicts/lists and never raise on
    missing data — callers receive empty structures for unknown inputs.
    """

    def __init__(
        self,
        lexicon_path: Optional[str] = None,
        corpus_connector: Optional[Any] = None,
    ) -> None:
        self._lexicon_path = lexicon_path or _LEXICON_PATH
        self._lexicon_data: Optional[Dict] = None
        self._roots: Optional[Dict[str, Dict]] = None

        # CorpusConnector for verse-level lookups
        if corpus_connector is not None:
            self._corpus = corpus_connector
        elif _CORPUS_AVAILABLE:
            self._corpus: Optional[Any] = CorpusConnector()
        else:
            self._corpus = None

    # ------------------------------------------------------------------
    # Internal loaders
    # ------------------------------------------------------------------

    def _ensure_lexicon(self) -> None:
        """Lazy-load the Qurashi lexicon JSON."""
        if self._lexicon_data is not None:
            return
        try:
            with open(self._lexicon_path, "r", encoding="utf-8") as fh:
                self._lexicon_data = json.load(fh)
            self._roots = self._lexicon_data.get("roots", {})
        except (FileNotFoundError, json.JSONDecodeError, OSError) as exc:
            print(f"[QurashiEnricher] WARNING: could not load lexicon: {exc}",
                  file=sys.stderr)
            self._lexicon_data = {"metadata": {}, "roots": {}}
            self._roots = {}

    def _get_roots(self) -> Dict[str, Dict]:
        self._ensure_lexicon()
        return self._roots or {}

    # ------------------------------------------------------------------
    # Root normalisation helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _normalise_root(root: str) -> str:
        """Strip extra whitespace from a root string for consistent lookup."""
        return " ".join(root.split())

    def _find_root_entry(self, root: str) -> Optional[Dict]:
        """Look up a root entry by exact key (after normalisation)."""
        normalised = self._normalise_root(root)
        return self._get_roots().get(normalised)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def get_metadata(self) -> Dict:
        """Return lexicon metadata (sources, total roots, generated_at)."""
        self._ensure_lexicon()
        return self._lexicon_data.get("metadata", {})

    def list_roots(self) -> List[str]:
        """Return all root keys present in the lexicon."""
        return list(self._get_roots().keys())

    # --- 1. Root meaning lookup ----------------------------------------

    def get_qurashi_meaning(self, root: str) -> Dict:
        """Return the full classical lexical entry for *root*.

        Parameters
        ----------
        root:
            Arabic root string, e.g. ``"ف ل ك"`` or ``"فلك"`` (spaces
            optional — normalised internally).

        Returns
        -------
        dict
            Full lexicon entry, or an empty dict if the root is not found.
        """
        entry = self._find_root_entry(root)
        if entry is None:
            return {}
        return dict(entry)  # shallow copy — callers should not mutate

    # --- 2. Verse-level Qurashi analysis ---------------------------------

    def analyze_verse_qurashi(self, surah: int, ayah: int) -> List[Dict]:
        """Return per-word Qurashi analyses for verse *surah*:*ayah*.

        Requires CorpusConnector for word/root data.  Returns an empty list
        if the corpus is unavailable or the verse is not found.

        Each element in the returned list is::

            {
                "position":          int,        # 1-based word position
                "word_ar":           str,         # Arabic word
                "root_ar":           str | None,  # attested root
                "classical_meaning": str | None,  # primary classical meaning
                "semantic_range":    list[str],   # classical semantic field
                "lisan_al_arab":     str | None,  # Lisan al-Arab quotation
                "ijaz_risk":         str,          # NONE/LOW/MODERATE/HIGH
                "scholarly_tier":    str,
                "lexicon_found":     bool,
            }
        """
        if self._corpus is None:
            return []

        # Pull word tokens for the verse from CorpusConnector
        try:
            words: List[Dict] = self._corpus.get_words_for_verse(surah, ayah)
        except Exception:
            words = []

        if not words:
            return []

        analyses: List[Dict] = []
        for idx, word in enumerate(words, start=1):
            root = word.get("root", "") or ""
            entry = self._find_root_entry(root)

            record: Dict = {
                "position": idx,
                "word_ar": word.get("word", ""),
                "root_ar": root or None,
                "classical_meaning": None,
                "semantic_range": [],
                "lisan_al_arab": None,
                "technical_islamic": None,
                "ijaz_risk": RISK_NONE,
                "scholarly_tier": TIER_2_MATHEMATICAL,
                "classical_validated": False,
                "ijaz_notes": None,
                "lexicon_found": entry is not None,
            }

            if entry:
                record.update({
                    "classical_meaning": entry.get("primary_meaning_classical"),
                    "semantic_range": entry.get("semantic_range", []),
                    "lisan_al_arab": entry.get("lisan_al_arab"),
                    "technical_islamic": entry.get("technical_islamic"),
                    "ijaz_risk": entry.get("ijaz_risk", RISK_NONE),
                    "scholarly_tier": entry.get("scholarly_tier", TIER_2_MATHEMATICAL),
                    "classical_validated": entry.get("classical_validated", False),
                    "ijaz_notes": entry.get("ijaz_notes"),
                })

            analyses.append(record)

        return analyses

    # --- 3. Ijaz risk flagging -------------------------------------------

    def flag_ijaz_risk(
        self,
        surah: int,
        ayah: int,
        minimum_risk: str = RISK_LOW,
    ) -> List[Dict]:
        """Return only those word analyses where ijaz_risk >= *minimum_risk*.

        Parameters
        ----------
        surah, ayah:
            Verse coordinates.
        minimum_risk:
            One of ``"NONE"``, ``"LOW"``, ``"MODERATE"``, ``"HIGH"``.
            Defaults to ``"LOW"`` (returns LOW, MODERATE, and HIGH entries).

        Returns
        -------
        list[dict]
            Filtered subset of :meth:`analyze_verse_qurashi` output.
        """
        min_rank = _RISK_RANK.get(minimum_risk, 1)
        all_analyses = self.analyze_verse_qurashi(surah, ayah)
        return [
            a for a in all_analyses
            if _RISK_RANK.get(a.get("ijaz_risk", RISK_NONE), 0) >= min_rank
        ]

    def flag_ijaz_risk_by_root(
        self,
        minimum_risk: str = RISK_LOW,
    ) -> List[Dict]:
        """Return all lexicon entries whose ijaz_risk >= *minimum_risk*.

        Useful for a corpus-wide survey without needing verse coordinates.
        """
        min_rank = _RISK_RANK.get(minimum_risk, 1)
        results: List[Dict] = []
        for root_key, entry in self._get_roots().items():
            risk = entry.get("ijaz_risk", RISK_NONE)
            if _RISK_RANK.get(risk, 0) >= min_rank:
                results.append({
                    "root_ar": root_key,
                    "root_transliteration": entry.get("root_transliteration"),
                    "ijaz_risk": risk,
                    "primary_meaning_classical": entry.get("primary_meaning_classical"),
                    "ijaz_notes": entry.get("ijaz_notes"),
                    "scholarly_tier": entry.get("scholarly_tier"),
                    "quranic_examples": entry.get("quranic_examples", []),
                })
        results.sort(key=lambda r: _RISK_RANK.get(r["ijaz_risk"], 0), reverse=True)
        return results

    # --- 4. Semantic field enrichment ------------------------------------

    def get_semantic_field_enriched(self, field_name: str) -> Dict:
        """Return a semantic field from the corpus + Qurashi enrichment.

        Loads semantic field data if CorpusConnector supports it; otherwise
        falls back to an in-lexicon scan for roots whose semantic_range
        contains *field_name*.

        Returns
        -------
        dict with keys:
            ``field_name``, ``corpus_field`` (raw corpus data or None),
            ``qurashi_entries`` (list of matching lexicon entries).
        """
        corpus_field: Optional[Dict] = None

        # Try CorpusConnector first (may expose get_semantic_field)
        if self._corpus is not None:
            try:
                corpus_field = self._corpus.get_semantic_field(field_name)
            except Exception:
                corpus_field = None

        # Scan lexicon for roots in this semantic field
        field_lower = field_name.lower()
        qurashi_entries: List[Dict] = []
        for root_key, entry in self._get_roots().items():
            semantic_range: List[str] = entry.get("semantic_range", [])
            primary: str = (entry.get("primary_meaning_classical") or "").lower()
            # Match on semantic_range items or primary meaning
            if (
                field_lower in primary
                or any(field_lower in s.lower() for s in semantic_range)
            ):
                qurashi_entries.append({
                    "root_ar": root_key,
                    "root_transliteration": entry.get("root_transliteration"),
                    "primary_meaning_classical": entry.get("primary_meaning_classical"),
                    "semantic_range": semantic_range,
                    "lisan_al_arab": entry.get("lisan_al_arab"),
                    "scholarly_tier": entry.get("scholarly_tier"),
                    "ijaz_risk": entry.get("ijaz_risk", RISK_NONE),
                    "frequency": entry.get("frequency", 0),
                })

        return {
            "field_name": field_name,
            "corpus_field": corpus_field,
            "qurashi_entries": qurashi_entries,
        }

    # --- 5. Full verse report --------------------------------------------

    def export_verse_report(self, surah: int, ayah: int) -> Dict:
        """Generate a complete Qurashi analysis report for verse *surah*:*ayah*.

        Returns
        -------
        dict::

            {
                "verse_ref":        "21:30",
                "verse_ar":         str,       # Arabic text (if corpus available)
                "verse_en":         str | None,
                "word_count":       int,
                "lexicon_coverage": float,     # fraction of words found in lexicon
                "ijaz_risk_summary": {
                    "NONE": int, "LOW": int, "MODERATE": int, "HIGH": int
                },
                "has_high_risk":    bool,
                "word_analyses":    list[dict],
                "high_risk_words":  list[dict],
                "lexicon_metadata": dict,
            }
        """
        word_analyses = self.analyze_verse_qurashi(surah, ayah)

        # Try to get verse text from corpus
        verse_ar: Optional[str] = None
        verse_en: Optional[str] = None
        if self._corpus is not None:
            try:
                verse = self._corpus.get_verse(surah, ayah)
                if verse:
                    verse_ar = verse.get("text_ar") or verse.get("text_arabic")
                    verse_en = verse.get("text_en") or verse.get("text_english")
            except Exception:
                pass

        # Compute coverage and risk summary
        total = len(word_analyses)
        found = sum(1 for a in word_analyses if a.get("lexicon_found"))
        coverage = (found / total) if total else 0.0

        risk_summary: Dict[str, int] = {
            RISK_NONE: 0, RISK_LOW: 0, RISK_MODERATE: 0, RISK_HIGH: 0
        }
        for a in word_analyses:
            risk = a.get("ijaz_risk", RISK_NONE)
            risk_summary[risk] = risk_summary.get(risk, 0) + 1

        high_risk = [
            a for a in word_analyses
            if a.get("ijaz_risk") == RISK_HIGH
        ]

        return {
            "verse_ref": f"{surah}:{ayah}",
            "verse_ar": verse_ar,
            "verse_en": verse_en,
            "word_count": total,
            "lexicon_coverage": round(coverage, 3),
            "ijaz_risk_summary": risk_summary,
            "has_high_risk": bool(high_risk),
            "word_analyses": word_analyses,
            "high_risk_words": high_risk,
            "lexicon_metadata": self.get_metadata(),
        }

    # --- 6. Bulk helpers --------------------------------------------------

    def enrich_root_list(self, roots: List[str]) -> List[Dict]:
        """Look up a list of roots and return their enriched entries.

        Entries not found in the lexicon are represented as::

            {"root_ar": root, "found": False}
        """
        results: List[Dict] = []
        for root in roots:
            entry = self.get_qurashi_meaning(root)
            if entry:
                results.append({"root_ar": root, "found": True, **entry})
            else:
                results.append({"root_ar": root, "found": False})
        return results

    def corpus_wide_ijaz_audit(self) -> Dict:
        """Return a summary of Ijaz risk across the entire lexicon.

        Useful for generating a scholarly integrity report.
        """
        all_entries = self._get_roots()
        audit: Dict[str, List[Dict]] = {
            RISK_HIGH: [],
            RISK_MODERATE: [],
            RISK_LOW: [],
            RISK_NONE: [],
        }
        for root_key, entry in all_entries.items():
            risk = entry.get("ijaz_risk", RISK_NONE)
            summary = {
                "root_ar": root_key,
                "transliteration": entry.get("root_transliteration"),
                "primary_meaning_classical": entry.get("primary_meaning_classical"),
                "ijaz_notes": entry.get("ijaz_notes"),
                "quranic_examples": entry.get("quranic_examples", []),
            }
            audit.setdefault(risk, []).append(summary)

        return {
            "total_roots_audited": len(all_entries),
            "high_risk_count": len(audit[RISK_HIGH]),
            "moderate_risk_count": len(audit[RISK_MODERATE]),
            "low_risk_count": len(audit[RISK_LOW]),
            "no_risk_count": len(audit[RISK_NONE]),
            "high_risk_entries": audit[RISK_HIGH],
            "moderate_risk_entries": audit[RISK_MODERATE],
            "low_risk_entries": audit[RISK_LOW],
            "scholarly_note": (
                "HIGH risk = classical lexicographic consensus directly "
                "contradicts the modern Ijaz al-Quran scientific-miracle claim. "
                "These require careful scholarly disclaimer in any QSM output."
            ),
        }


# ---------------------------------------------------------------------------
# Command-line convenience
# ---------------------------------------------------------------------------

def _cli_demo() -> None:
    """Quick demo: print Ijaz audit and one verse report."""
    enricher = QurashiEnricher()

    print("=" * 70)
    print("QURASHI LEXICON — IJAZ RISK AUDIT")
    print("=" * 70)
    audit = enricher.corpus_wide_ijaz_audit()
    print(f"Total roots audited : {audit['total_roots_audited']}")
    print(f"HIGH risk           : {audit['high_risk_count']}")
    print(f"MODERATE risk       : {audit['moderate_risk_count']}")
    print(f"LOW risk            : {audit['low_risk_count']}")
    print(f"NONE (safe)         : {audit['no_risk_count']}")

    print("\nHIGH-risk entries:")
    for entry in audit["high_risk_entries"]:
        print(f"  [{entry['root_ar']}] {entry['primary_meaning_classical']}")
        if entry.get("ijaz_notes"):
            note_preview = entry["ijaz_notes"][:120].replace("\n", " ")
            print(f"    NOTE: {note_preview}…")

    print("\n" + "=" * 70)
    print("SAMPLE ROOT LOOKUP: ف ل ك (falak — orbit)")
    print("=" * 70)
    meaning = enricher.get_qurashi_meaning("ف ل ك")
    if meaning:
        print(json.dumps(meaning, ensure_ascii=False, indent=2))
    else:
        print("  Root not found.")

    print("\n" + "=" * 70)
    print("SEMANTIC FIELD ENRICHMENT: 'mercy'")
    print("=" * 70)
    field = enricher.get_semantic_field_enriched("mercy")
    print(f"Matching roots: {len(field['qurashi_entries'])}")
    for e in field["qurashi_entries"][:5]:
        print(f"  [{e['root_ar']}] {e['primary_meaning_classical']}")


if __name__ == "__main__":
    _cli_demo()

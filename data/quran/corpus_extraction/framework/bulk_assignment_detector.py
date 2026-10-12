"""
Bulk assignment detector for identifying and fixing over-broad concept assignments.

Problem: physics_001 (gravitation) was bulk-assigned to ~897 verses (~38% of all
mapped verses) because the domain analyzer used too-broad keyword matching on common
words like 'sky', 'water', 'light', 'motion', 'heavens'.

This module uses a multi-signal classifier to score each verse-concept pair and
demote or remove false positives.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Concept-specific keyword sets
# ---------------------------------------------------------------------------

# Gravitation / physics_001 — words that genuinely indicate gravitational content.
# These are narrow, science-specific terms; plain 'sky' or 'heavens' alone do
# NOT suffice.
PHYSICS_001_STRONG_KEYWORDS = {
    # gravitational force / celestial mechanics vocabulary
    "orbit", "orbits", "orbiting", "orbital",
    "revolve", "revolves", "revolving", "revolution",
    "gravity", "gravitation", "gravitational",
    "attraction", "attract",
    "celestial", "celestial mechanics",
    "solar system", "planetary",
    "centripetal", "inertia",
    "weight", "weightless",
    "expanding universe", "cosmic expansion",
    # Celestial-body motion verbs used in the Quran
    "float", "floats", "floating",   # celestial bodies floating in orbits
    "swim", "swims", "swimming",     # Quranic image of orbits (yasbaħūn)
    "runs", "run",                   # sun/moon "runs" in its course
    "course", "courses",             # sun/moon running its course
    "each in an orbit",
    # Expansion of the universe (Quran 51:47)
    "expander", "expanding", "expand",
    "we are its expander",
    # Rotation / spinning
    "rotating", "rotation", "spins", "spin",
    # Fastening / holding of celestial bodies
    "lest it", "lest the",          # lest the earth tilt / celestial balance
}

# Supporting keywords — present alongside strong ones raise score, alone they lower it
PHYSICS_001_SUPPORTING_KEYWORDS = {
    "sun", "moon", "star", "stars", "planet", "planets",
    "heavens", "heaven", "sky", "cosmos", "universe",
    "creation", "created", "earth", "night", "day",
    "light", "darkness", "firmament",
    "expanding", "expanse",
}

# Negative/noise keywords — verses whose main topic is clearly non-physics
PHYSICS_001_NOISE_KEYWORDS = {
    # Spiritual/ethical topics that accidentally contain 'light' or 'heavens'
    "prayer", "pray", "worship", "forgive", "forgiveness", "mercy",
    "punishment", "torment", "reward", "paradise", "hell", "fire",
    "believe", "believers", "disbelievers", "hypocrites",
    "righteous", "pious",
    "prophet", "messenger", "revelation",
    "charity", "zakat", "pilgrimage", "fasting",
    "marriage", "divorce", "inheritance", "blood money",
    "usury", "riba",
    "covenant", "treaty",
    "tongue", "speech", "hearing",   # not sensory physics
    "grateful", "gratitude", "thankful",
    "patient", "patience",
    "guide", "guidance", "straight path",
    "repent", "repentance",
    "hypocrite", "munafiq",
    "strive", "striving", "jihad",
}

# Specificity phrases — verse contains an explicit scientific claim pattern
PHYSICS_001_SPECIFICITY_PATTERNS = [
    r"\beach\b.{0,30}\borbit\b",                      # "each in an orbit"
    r"\bfloating\b.{0,30}\b(orbit|space)\b",
    r"\borbiting\b",
    r"\bexpanding\b.{0,30}\buniverse\b",
    r"\buniverse\b.{0,30}\bexpanding\b",
    r"\bgravit\w+\b",                                  # gravity / gravitation / gravitational
    r"\b(sun|moon|stars)\b.{0,50}\b(orbit|float|swim|revolv|run|course)\b",
    r"\b(orbit|float|swim|revolv|runs|run|course)\b.{0,50}\b(sun|moon|stars)\b",
    r"\bcelestial\b",
    r"\bcosmic\b.{0,20}\bexpansion\b",
    r"\bexpander\b",                                   # 51:47 "We are its expander"
    r"\b(seven\s+)?heaven\w*\b.{0,30}\blayer\w*\b",  # seven layered heavens
    # Sun/moon running a course / appointed term
    r"\b(sun|moon)\b.{0,40}\b(run|runs|course|term)\b",
    r"\b(run|runs|course|term)\b.{0,40}\b(sun|moon)\b",
    # Celestial bodies swimming / floating
    r"\b(swimming|floating|gliding)\b",
    # Stars and their physics
    r"\bstar\w*\b.{0,40}\b(burn|light|course|run|orbit)\b",
    # Cosmic / universe scale references
    r"\b(universe|cosmos|cosmic)\b",
    # Earth's rotation / day-night cycle as celestial mechanics
    r"\b(day|night)\b.{0,30}\b(merges|passes|follows|coils|wraps)\b",
    r"\b(coils|wraps|merges|folds)\b.{0,30}\b(day|night)\b",
]


def _normalise(text: str) -> str:
    """Lower-case and strip excess whitespace."""
    return re.sub(r"\s+", " ", text.lower().strip())


def _count_keyword_hits(text: str, keywords: set) -> int:
    """Return number of distinct keywords from *keywords* found in *text*."""
    count = 0
    for kw in keywords:
        if kw in text:
            count += 1
    return count


def _count_pattern_hits(text: str, patterns: List[str]) -> int:
    """Return number of regex patterns that match *text*."""
    count = 0
    for pat in patterns:
        if re.search(pat, text):
            count += 1
    return count


class BulkAssignmentDetector:
    """Detect and fix over-broad concept assignments in verse_to_concepts data."""

    # Threshold above which a concept is considered "bulk assigned"
    BULK_THRESHOLD_FRACTION = 0.10  # >10% of verses

    def __init__(
        self,
        verse_to_concepts_path: str,
        scientific_concepts_path: Optional[str] = None,
        corpus_path: Optional[str] = None,
    ) -> None:
        self.verse_to_concepts_path = verse_to_concepts_path
        self.scientific_concepts_path = scientific_concepts_path
        self.corpus_path = corpus_path

        self._vtc_data: Optional[dict] = None
        self._concepts_meta: Optional[Dict[str, dict]] = None
        self._verse_texts: Optional[Dict[str, str]] = None  # verse_key -> english text

    # ------------------------------------------------------------------
    # Data loading helpers
    # ------------------------------------------------------------------

    def _load_vtc(self) -> dict:
        if self._vtc_data is None:
            with open(self.verse_to_concepts_path, encoding="utf-8") as fh:
                self._vtc_data = json.load(fh)
        return self._vtc_data

    def _load_concepts_meta(self) -> Dict[str, dict]:
        if self._concepts_meta is None:
            if self.scientific_concepts_path and os.path.exists(self.scientific_concepts_path):
                with open(self.scientific_concepts_path, encoding="utf-8") as fh:
                    raw = json.load(fh)
                concepts_list = raw.get("concepts", [])
            else:
                concepts_list = []
            self._concepts_meta = {c["id"]: c for c in concepts_list if isinstance(c, dict) and "id" in c}
        return self._concepts_meta

    def _load_verse_texts(self) -> Dict[str, str]:
        """Build verse_key -> English translation lookup from corpus."""
        if self._verse_texts is None:
            self._verse_texts = {}
            if self.corpus_path and os.path.exists(self.corpus_path):
                with open(self.corpus_path, encoding="utf-8") as fh:
                    corpus = json.load(fh)
                verses = corpus.get("verses", [])
                for v in verses:
                    vk = v.get("verse_key", "")
                    translation = v.get("translation", "")
                    if vk and translation:
                        self._verse_texts[vk] = translation
        return self._verse_texts

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def analyze_concept_distribution(self, verse_to_concepts_path: Optional[str] = None) -> dict:
        """Find concepts assigned to suspiciously many verses (>10% of total).

        Returns a dict mapping concept_id -> {count, fraction, is_bulk}.
        """
        path = verse_to_concepts_path or self.verse_to_concepts_path
        if path != self.verse_to_concepts_path or self._vtc_data is None:
            with open(path, encoding="utf-8") as fh:
                vtc_data = json.load(fh)
        else:
            vtc_data = self._load_vtc()

        mappings: Dict[str, list] = vtc_data.get("mappings", {})
        total_verses = len(mappings)

        # Count concept occurrences
        concept_counts: Dict[str, int] = {}
        for _verse_key, concepts in mappings.items():
            seen = set()
            for c in concepts:
                cid = c.get("concept_id", "")
                if cid and cid not in seen:
                    concept_counts[cid] = concept_counts.get(cid, 0) + 1
                    seen.add(cid)

        results = {}
        for cid, count in sorted(concept_counts.items(), key=lambda x: -x[1]):
            fraction = count / total_verses if total_verses else 0.0
            results[cid] = {
                "count": count,
                "fraction": round(fraction, 4),
                "is_bulk": fraction > self.BULK_THRESHOLD_FRACTION,
            }

        return results

    def score_assignment(
        self,
        verse_text_ar: str,
        verse_text_en: str,
        concept_id: str,
        concept_definition: str,
    ) -> float:
        """Multi-signal score for whether this verse truly belongs to this concept.

        Signals used:
        1. Strong keyword overlap  — concept-specific scientific terms in verse text
        2. Specificity patterns    — verse contains an explicit scientific claim
        3. Noise penalty           — verse is clearly about unrelated topic
        4. Supporting context      — domain-adjacent vocabulary present

        Currently specialised for physics_001 (gravitation).  For other concepts
        falls back to a generic keyword-overlap heuristic.

        Returns: confidence score in [0.0, 1.0]
        """
        if concept_id == "physics_001":
            return self._score_physics_001(verse_text_en)
        else:
            return self._score_generic(verse_text_en, concept_definition)

    def _score_physics_001(self, verse_text_en: str) -> float:
        """Score a verse for physics_001 (gravitation / celestial mechanics)."""
        text = _normalise(verse_text_en)

        strong_hits = _count_keyword_hits(text, PHYSICS_001_STRONG_KEYWORDS)
        supporting_hits = _count_keyword_hits(text, PHYSICS_001_SUPPORTING_KEYWORDS)
        noise_hits = _count_keyword_hits(text, PHYSICS_001_NOISE_KEYWORDS)
        specificity_hits = _count_pattern_hits(text, PHYSICS_001_SPECIFICITY_PATTERNS)

        # --- Build score from signals ---

        # Signal 1: strong keywords (0.0 – 0.60)
        strong_score = min(strong_hits * 0.22, 0.60)

        # Signal 2: specificity patterns (0.0 – 0.40)
        # Each matching specificity pattern is strong evidence
        specificity_score = min(specificity_hits * 0.18, 0.40)

        # Signal 3: supporting context bonus
        # Supporting keywords (sun, moon, stars, heavens) help IF combined with
        # strong/specificity signal; alone they contribute very little
        if strong_hits > 0 or specificity_hits > 0:
            support_bonus = min(supporting_hits * 0.05, 0.15)
        else:
            # Supporting keywords alone (e.g. verse just says "heavens") — minimal bonus
            support_bonus = min(supporting_hits * 0.02, 0.06)

        # Signal 4: noise penalty — reduces score for clearly off-topic content
        noise_penalty = min(noise_hits * 0.05, 0.30)

        raw_score = strong_score + specificity_score + support_bonus - noise_penalty
        score = max(0.0, min(1.0, raw_score))

        # Hard ceiling for verses with zero strong keywords AND zero specificity:
        # prevents plain "heavens"/"sky" mentions from scoring above 0.28
        if strong_hits == 0 and specificity_hits == 0:
            score = min(score, 0.28)

        return round(score, 4)

    def _score_generic(self, verse_text_en: str, concept_definition: str) -> float:
        """Generic keyword-overlap scoring for non-physics_001 concepts."""
        if not verse_text_en or not concept_definition:
            return 0.1

        text = _normalise(verse_text_en)
        definition_words = set(
            w for w in re.sub(r"[^a-z\s]", " ", _normalise(concept_definition)).split()
            if len(w) >= 4
        )
        if not definition_words:
            return 0.1

        hits = sum(1 for w in definition_words if w in text)
        fraction = hits / len(definition_words)
        # Base 0.1, up to 0.7 from keyword overlap
        score = 0.1 + fraction * 0.6
        return round(min(score, 1.0), 4)

    def reclassify_bulk_assignment(
        self,
        concept_id: str,
        threshold: float = 0.3,
    ) -> dict:
        """Re-score all assignments for a bulk-assigned concept.

        Args:
            concept_id: The concept to reclassify (e.g. 'physics_001').
            threshold: Assignments scoring below this are removed; between
                threshold and 0.6 are kept with lowered confidence; above 0.6
                are kept at current confidence.

        Returns:
            {
                'kept':    [{'verse_key', 'score', 'action': 'keep_high'|'keep_low'}],
                'demoted': [{'verse_key', 'score', 'action': 'lower_confidence'}],
                'removed': [{'verse_key', 'score', 'action': 'removed'}],
            }
        """
        vtc_data = self._load_vtc()
        concepts_meta = self._load_concepts_meta()
        verse_texts = self._load_verse_texts()

        mappings: Dict[str, list] = vtc_data.get("mappings", {})

        concept_def = ""
        if concept_id in concepts_meta:
            concept_def = concepts_meta[concept_id].get("definition", "")

        kept: List[dict] = []
        demoted: List[dict] = []
        removed: List[dict] = []

        for verse_key, concepts in mappings.items():
            for concept_entry in concepts:
                if concept_entry.get("concept_id") != concept_id:
                    continue

                en_text = verse_texts.get(verse_key, "")
                score = self.score_assignment(
                    verse_text_ar="",  # not used in scoring
                    verse_text_en=en_text,
                    concept_id=concept_id,
                    concept_definition=concept_def,
                )

                record = {"verse_key": verse_key, "score": score, "text_preview": en_text[:120]}

                if score < threshold:
                    record["action"] = "removed"
                    removed.append(record)
                elif score < 0.6:
                    record["action"] = "lower_confidence"
                    demoted.append(record)
                    # Update confidence in-place
                    concept_entry["confidence"] = round(
                        concept_entry.get("confidence", 0.5) * 0.6, 4
                    )
                    concept_entry["reclassified"] = True
                    concept_entry["reclassification_score"] = score
                else:
                    record["action"] = "keep_high"
                    kept.append(record)

        # Apply removals to the mappings dict
        for record in removed:
            vk = record["verse_key"]
            mappings[vk] = [
                c for c in mappings[vk] if c.get("concept_id") != concept_id
            ]

        # Update the stored data
        self._vtc_data = vtc_data

        return {"kept": kept, "demoted": demoted, "removed": removed}

    def save_vtc(self, output_path: Optional[str] = None) -> str:
        """Save the (possibly modified) verse-to-concepts data back to disk."""
        vtc_data = self._load_vtc()
        path = output_path or self.verse_to_concepts_path
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(vtc_data, fh, ensure_ascii=False, indent=2)
        return path

    def generate_report(
        self,
        concept_id: str,
        result: dict,
        original_count: int,
        output_path: str,
    ) -> dict:
        """Generate a JSON report of the reclassification run.

        Args:
            concept_id: The concept that was reclassified.
            result: The dict returned by reclassify_bulk_assignment().
            original_count: How many verses had this concept before reclassification.
            output_path: Where to write the report JSON.

        Returns:
            The report dict.
        """
        kept = result["kept"]
        demoted = result["demoted"]
        removed = result["removed"]

        final_count = len(kept) + len(demoted)

        report = {
            "concept_id": concept_id,
            "original_count": original_count,
            "final_count": final_count,
            "removed_count": len(removed),
            "demoted_count": len(demoted),
            "kept_high_confidence_count": len(kept),
            "reduction_fraction": round(
                1 - final_count / original_count, 4
            ) if original_count else 0.0,
            "sample_kept": [
                {"verse_key": r["verse_key"], "score": r["score"], "preview": r["text_preview"]}
                for r in sorted(kept, key=lambda x: -x["score"])[:10]
            ],
            "sample_demoted": [
                {"verse_key": r["verse_key"], "score": r["score"], "preview": r["text_preview"]}
                for r in sorted(demoted, key=lambda x: -x["score"])[:10]
            ],
            "sample_removed": [
                {"verse_key": r["verse_key"], "score": r["score"], "preview": r["text_preview"]}
                for r in sorted(removed, key=lambda x: x["score"])[:10]
            ],
        }

        with open(output_path, "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=2)

        return report


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def main() -> None:
    """Run the bulk assignment fix for physics_001 and save results."""
    base = Path(__file__).resolve().parent.parent

    vtc_path = str(base / "ontology" / "verse_to_concepts_real.json")
    concepts_path = str(base / "ontology" / "scientific_concepts.json")
    corpus_path = str(base / "output" / "complete_corpus.json")
    report_path = str(Path(__file__).resolve().parent / "bulk_assignment_report.json")

    detector = BulkAssignmentDetector(
        verse_to_concepts_path=vtc_path,
        scientific_concepts_path=concepts_path,
        corpus_path=corpus_path,
    )

    # Step 1: Analyse distribution
    print("Analysing concept distribution …")
    distribution = detector.analyze_concept_distribution()
    bulk_concepts = {cid: info for cid, info in distribution.items() if info["is_bulk"]}
    print(f"Bulk-assigned concepts (>{int(detector.BULK_THRESHOLD_FRACTION*100)}% of verses):")
    for cid, info in sorted(bulk_concepts.items(), key=lambda x: -x[1]["count"]):
        print(f"  {cid}: {info['count']} verses ({info['fraction']*100:.1f}%)")

    # Step 2: Reclassify physics_001
    original_count = distribution.get("physics_001", {}).get("count", 0)
    print(f"\nReclassifying physics_001 (original: {original_count} assignments) …")

    result = detector.reclassify_bulk_assignment("physics_001", threshold=0.3)
    final_count = len(result["kept"]) + len(result["demoted"])

    print(f"  Kept (high confidence ≥0.6): {len(result['kept'])}")
    print(f"  Kept (lowered confidence 0.3–0.6): {len(result['demoted'])}")
    print(f"  Removed (<0.3): {len(result['removed'])}")
    print(f"  Final count: {final_count}")

    # Step 3: Save updated verse_to_concepts_real.json
    detector.save_vtc()
    print(f"\nSaved updated verse-to-concepts to: {vtc_path}")

    # Step 4: Generate report
    report = detector.generate_report(
        concept_id="physics_001",
        result=result,
        original_count=original_count,
        output_path=report_path,
    )
    print(f"Report written to: {report_path}")
    print(f"\nDONE: physics_001 {original_count} → {final_count} assignments "
          f"(reduced by {report['reduction_fraction']*100:.1f}%)")


if __name__ == "__main__":
    main()

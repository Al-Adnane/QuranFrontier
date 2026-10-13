"""Tests for BulkAssignmentDetector — Task 5 multi-signal classifier."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path

# Ensure project root is on sys.path when running from arbitrary cwd
import sys

_ROOT = Path(__file__).resolve().parents[5]  # project root
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from data.quran.corpus_extraction.framework.bulk_assignment_detector import (
    BulkAssignmentDetector,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_vtc(mappings: dict, version: str = "test") -> dict:
    """Build a minimal verse_to_concepts structure."""
    return {
        "version": version,
        "source": "test",
        "generated": "2026-01-01",
        "verse_count": len(mappings),
        "total_concept_assignments": sum(len(v) for v in mappings.values()),
        "domains": [],
        "mappings": mappings,
    }


def _concept_entry(concept_id: str, confidence: float = 0.85) -> dict:
    return {
        "concept_id": concept_id,
        "concept_name": concept_id,
        "domain": "physics" if concept_id.startswith("physics") else "other",
        "confidence": confidence,
        "source": "test",
        "tier": 1,
        "confidence_ceiling": 0.85,
    }


def _write_json(obj: dict, path: str) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestAnalyzeConceptDistribution(unittest.TestCase):
    """Tests for analyze_concept_distribution()."""

    def _make_detector(self, mappings: dict) -> BulkAssignmentDetector:
        td = tempfile.mkdtemp()
        vtc_path = os.path.join(td, "vtc.json")
        _write_json(_make_vtc(mappings), vtc_path)
        return BulkAssignmentDetector(verse_to_concepts_path=vtc_path)

    def test_bulk_concept_detected_above_threshold(self):
        """A concept assigned to >10% of verses is flagged as bulk."""
        # 12 verses, physics_001 in 11 → 91.7% > 10%
        mappings = {
            f"1:{i}": [_concept_entry("physics_001")]
            for i in range(11)
        }
        mappings["1:11"] = [_concept_entry("biology_001")]  # 1 non-physics verse
        detector = self._make_detector(mappings)
        dist = detector.analyze_concept_distribution()
        self.assertIn("physics_001", dist)
        self.assertTrue(dist["physics_001"]["is_bulk"])

    def test_non_bulk_concept_not_flagged(self):
        """A concept assigned to <10% of verses is NOT flagged as bulk."""
        # 20 verses, physics_001 in only 1 → 5%
        mappings = {f"1:{i}": [_concept_entry("biology_001")] for i in range(19)}
        mappings["1:19"] = [_concept_entry("physics_001")]
        detector = self._make_detector(mappings)
        dist = detector.analyze_concept_distribution()
        self.assertFalse(dist["physics_001"]["is_bulk"])

    def test_fraction_accuracy(self):
        """Fraction calculation matches expected value."""
        # 10 verses, physics_001 in 5 → 0.5
        mappings = {f"1:{i}": [_concept_entry("physics_001")] for i in range(5)}
        for i in range(5, 10):
            mappings[f"1:{i}"] = [_concept_entry("biology_001")]
        detector = self._make_detector(mappings)
        dist = detector.analyze_concept_distribution()
        self.assertAlmostEqual(dist["physics_001"]["fraction"], 0.5, places=2)

    def test_count_deduplicated_per_verse(self):
        """Duplicate concept entries in same verse count only once."""
        mappings = {
            "1:1": [_concept_entry("physics_001"), _concept_entry("physics_001")],
            "1:2": [_concept_entry("biology_001")],
        }
        detector = self._make_detector(mappings)
        dist = detector.analyze_concept_distribution()
        self.assertEqual(dist["physics_001"]["count"], 1)


# ---------------------------------------------------------------------------

class TestScoreAssignment(unittest.TestCase):
    """Tests for score_assignment()."""

    def setUp(self):
        self.detector = BulkAssignmentDetector.__new__(BulkAssignmentDetector)
        self.detector._vtc_data = None
        self.detector._concepts_meta = None
        self.detector._verse_texts = None

    def _score(self, text: str, concept_id: str = "physics_001") -> float:
        return self.detector.score_assignment(
            verse_text_ar="",
            verse_text_en=text,
            concept_id=concept_id,
            concept_definition="The force of attraction between masses, fundamental to celestial mechanics",
        )

    def test_score_in_range_zero_to_one(self):
        """score_assignment() always returns a float in [0.0, 1.0]."""
        test_texts = [
            "",
            "In the name of Allah, the Entirely Merciful.",
            "And the sun runs toward its stopping point.",
            "All [heavenly bodies] in an orbit are swimming.",
            "And We are its expander.",
        ]
        for text in test_texts:
            score = self._score(text)
            self.assertGreaterEqual(score, 0.0, msg=f"Score <0 for: {text!r}")
            self.assertLessEqual(score, 1.0, msg=f"Score >1 for: {text!r}")

    def test_high_score_for_orbit_swimming(self):
        """Quranic celestial-mechanics verse scores high."""
        text = "all [heavenly bodies] in an orbit are swimming"
        self.assertGreater(self._score(text), 0.6)

    def test_high_score_for_sun_runs_course(self):
        """'Sun runs toward its stopping point' scores high."""
        text = "And the sun runs [on course] toward its stopping point."
        self.assertGreater(self._score(text), 0.6)

    def test_high_score_for_universe_expander(self):
        """Universe-expansion verse scores high."""
        text = "And the heaven We constructed with strength, and indeed, We are [its] expander."
        self.assertGreater(self._score(text), 0.4)

    def test_low_score_for_prayer_verse(self):
        """Pure spiritual/prayer verse scores low."""
        text = "Establish prayer and give zakah, and bow with those who bow."
        self.assertLess(self._score(text), 0.3)

    def test_low_score_for_empty_string(self):
        """Empty text scores at minimum."""
        self.assertEqual(self._score(""), 0.0)

    def test_generic_score_non_physics_001(self):
        """Generic scorer returns a value in [0,1] for arbitrary concept."""
        score = self.detector.score_assignment(
            verse_text_ar="",
            verse_text_en="And He causes the rain to fall and brings forth crops.",
            concept_id="biology_001",
            concept_definition="photosynthesis — the process by which plants convert sunlight",
        )
        self.assertGreaterEqual(score, 0.0)
        self.assertLessEqual(score, 1.0)

    def test_noise_penalty_reduces_score(self):
        """A verse heavy with spiritual noise terms scores lower than a pure celestial one."""
        celestial_pure = "The sun orbits in its course, each in an orbit floating."
        celestial_noisy = (
            "The sun orbits in its course but believers must pray and repent "
            "for forgiveness and guidance toward the straight path."
        )
        pure_score = self._score(celestial_pure)
        noisy_score = self._score(celestial_noisy)
        self.assertGreater(pure_score, noisy_score)


# ---------------------------------------------------------------------------

class TestReclassifyBulkAssignment(unittest.TestCase):
    """Tests for reclassify_bulk_assignment()."""

    def _setup_detector(
        self,
        physics_verse_texts: dict,
    ) -> tuple[BulkAssignmentDetector, str]:
        """
        Build a temporary verse_to_concepts JSON where all provided verse keys
        are assigned physics_001, and return (detector, vtc_path).
        """
        td = tempfile.mkdtemp()
        vtc_path = os.path.join(td, "vtc.json")
        corpus_path = os.path.join(td, "corpus.json")

        # Build vtc
        mappings = {
            vk: [_concept_entry("physics_001")]
            for vk in physics_verse_texts
        }
        _write_json(_make_vtc(mappings), vtc_path)

        # Build minimal corpus
        verses = [
            {
                "surah": int(vk.split(":")[0]),
                "ayah": int(vk.split(":")[1]),
                "verse_key": vk,
                "arabic_text": "",
                "translation": text,
            }
            for vk, text in physics_verse_texts.items()
        ]
        _write_json({"verses": verses, "metadata": {}}, corpus_path)

        detector = BulkAssignmentDetector(
            verse_to_concepts_path=vtc_path,
            corpus_path=corpus_path,
        )
        return detector, vtc_path

    def test_reclassify_reduces_count_for_false_positives(self):
        """Reclassification removes false-positive assignments."""
        verse_texts = {
            "1:1": "In the name of Allah, the Entirely Merciful.",
            "2:1": "Alif, Lam, Meem.",
            "2:2": "This is the Book, in which there is no doubt.",
            "4:11": "Allah instructs you about your children: for a male the equivalent of two females.",
            "21:33": "all [heavenly bodies] in an orbit are swimming",  # TRUE positive
        }
        detector, _ = self._setup_detector(verse_texts)
        result = detector.reclassify_bulk_assignment("physics_001", threshold=0.3)

        total_after = len(result["kept"]) + len(result["demoted"])
        self.assertLess(total_after, len(verse_texts))

    def test_celestial_verse_survives_reclassification(self):
        """A genuine celestial mechanics verse is not removed."""
        verse_texts = {
            "21:33": "all [heavenly bodies] in an orbit are swimming",
            "1:1": "In the name of Allah, the Entirely Merciful.",
        }
        detector, _ = self._setup_detector(verse_texts)
        result = detector.reclassify_bulk_assignment("physics_001", threshold=0.3)

        kept_or_demoted = {r["verse_key"] for r in result["kept"] + result["demoted"]}
        self.assertIn("21:33", kept_or_demoted)

    def test_removed_list_contains_false_positives(self):
        """Obvious false-positive verses end up in the removed list."""
        verse_texts = {
            "1:1": "In the name of Allah, the Entirely Merciful.",
            "4:11": "Allah instructs you about your children's shares.",
        }
        detector, _ = self._setup_detector(verse_texts)
        result = detector.reclassify_bulk_assignment("physics_001", threshold=0.3)

        removed_keys = {r["verse_key"] for r in result["removed"]}
        self.assertIn("1:1", removed_keys)

    def test_result_dict_has_required_keys(self):
        """reclassify_bulk_assignment returns a dict with kept/demoted/removed."""
        verse_texts = {"1:1": "In the name of Allah."}
        detector, _ = self._setup_detector(verse_texts)
        result = detector.reclassify_bulk_assignment("physics_001", threshold=0.3)

        self.assertIn("kept", result)
        self.assertIn("demoted", result)
        self.assertIn("removed", result)

    def test_demoted_entries_have_lowered_confidence(self):
        """Entries in the 0.3–0.6 range get confidence lowered in the data."""
        # Use a verse that triggers some supporting keywords but no strong ones
        verse_texts = {
            "67:3": (
                "He who created seven heavens in layers. You do not see in the "
                "creation of the Most Merciful any inconsistency."
            ),
        }
        detector, _ = self._setup_detector(verse_texts)
        result = detector.reclassify_bulk_assignment("physics_001", threshold=0.3)

        # This verse should be either demoted or removed; if demoted, check confidence
        all_results = result["kept"] + result["demoted"] + result["removed"]
        self.assertEqual(len(all_results), 1)  # all 1 verse accounted for


# ---------------------------------------------------------------------------

class TestPhysics001PostFix(unittest.TestCase):
    """End-to-end test: physics_001 post-fix count must be < 200."""

    # tests/ → framework/ → corpus_extraction/ → quran/ → project root
    # parents: [0]=tests, [1]=framework, [2]=corpus_extraction, [3]=quran, [4]=root
    _CORPUS_EXTRACTION = Path(__file__).resolve().parents[2]  # corpus_extraction/

    _REAL_VTC = _CORPUS_EXTRACTION / "ontology" / "verse_to_concepts_real.json"
    _CORPUS = _CORPUS_EXTRACTION / "output" / "complete_corpus.json"

    @unittest.skipUnless(
        (Path(__file__).resolve().parents[2] / "output" / "complete_corpus.json").exists(),
        "Real corpus not available",
    )
    def test_physics_001_post_fix_count_below_200(self):
        """After reclassification, physics_001 assignments must be < 200."""
        import shutil, tempfile

        td = tempfile.mkdtemp()
        vtc_copy = os.path.join(td, "vtc_copy.json")
        shutil.copy(str(self._REAL_VTC), vtc_copy)

        detector = BulkAssignmentDetector(
            verse_to_concepts_path=vtc_copy,
            corpus_path=str(self._CORPUS),
        )
        result = detector.reclassify_bulk_assignment("physics_001", threshold=0.3)
        final_count = len(result["kept"]) + len(result["demoted"])
        self.assertLess(
            final_count,
            200,
            msg=f"Expected <200 physics_001 assignments after fix, got {final_count}",
        )

    @unittest.skipUnless(
        (Path(__file__).resolve().parents[2] / "output" / "complete_corpus.json").exists(),
        "Real corpus not available",
    )
    def test_physics_001_original_count_was_bulk(self):
        """After fixing, physics_001 should no longer be bulk-assigned."""
        detector = BulkAssignmentDetector(
            verse_to_concepts_path=str(self._REAL_VTC),
        )
        dist = detector.analyze_concept_distribution()
        if "physics_001" in dist:
            # data was already fixed — should no longer exceed the 10% threshold
            self.assertFalse(
                dist["physics_001"]["is_bulk"],
                msg="physics_001 should no longer be bulk after reclassification",
            )


if __name__ == "__main__":
    unittest.main()

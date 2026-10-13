"""
Tests for ContradictionDetector.

All tests use mock/fixture tafsir data injected directly — no real API calls,
no dependency on the (currently empty) tafsir_text_db.json.
"""

import json
import sys
from pathlib import Path
from typing import Dict

import pytest

# Allow imports from project root
sys.path.insert(0, str(Path(__file__).resolve().parents[5]))

from data.quran.corpus_extraction.tafsir.contradiction_detector import (
    ContradictionDetector,
    Contradiction,
    ContradictionReport,
    PERMITTED_TERMS,
    FORBIDDEN_TERMS,
    LITERAL_TERMS,
    FIGURATIVE_TERMS,
)


# ---------------------------------------------------------------------------
# Fixture helpers
# ---------------------------------------------------------------------------

def _make_detector(db: dict, tmp_path: Path) -> ContradictionDetector:
    """Write *db* to a temp file and return a ContradictionDetector for it."""
    db_path = tmp_path / "tafsir_db.json"
    db_path.write_text(json.dumps(db), encoding="utf-8")
    detector = ContradictionDetector(str(db_path))
    return detector


def _ruling_db(verse_id: str, a_text: str, b_text: str) -> dict:
    return {
        verse_id: {
            "scholar_a": {"text": a_text, "language": "en", "source_id": 1},
            "scholar_b": {"text": b_text, "language": "en", "source_id": 2},
        }
    }


# ---------------------------------------------------------------------------
# 1. Clear ruling contradiction is detected
# ---------------------------------------------------------------------------

class TestRulingContradiction:
    def test_permitted_vs_forbidden_detected(self, tmp_path):
        db = _ruling_db(
            "2:219",
            "This act is clearly permitted and allowed under Islamic law.",
            "This act is strictly forbidden and prohibited for believers.",
        )
        detector = _make_detector(db, tmp_path)
        result = detector.detect_contradictions("2:219")

        assert len(result) >= 1
        ruling = next((c for c in result if c.contradiction_type == "ruling"), None)
        assert ruling is not None
        assert ruling.verse_id == "2:219"
        assert ruling.contradiction_type == "ruling"

    def test_no_contradiction_when_both_permit(self, tmp_path):
        db = _ruling_db(
            "2:219",
            "This matter is permitted under Islamic jurisprudence.",
            "This matter is allowed and considered lawful by scholars.",
        )
        detector = _make_detector(db, tmp_path)
        result = detector.detect_contradictions("2:219")

        ruling = [c for c in result if c.contradiction_type == "ruling"]
        assert ruling == []

    def test_reversed_direction_also_detected(self, tmp_path):
        """Scholar A says forbidden, Scholar B says permitted — still a contradiction."""
        db = _ruling_db(
            "4:11",
            "This ruling is forbidden and considered haram by the majority.",
            "This ruling is permissible and valid in the opinion of the scholars.",
        )
        detector = _make_detector(db, tmp_path)
        result = detector.detect_contradictions("4:11")

        ruling = next((c for c in result if c.contradiction_type == "ruling"), None)
        assert ruling is not None, "Should detect ruling contradiction in reverse direction"
        assert ruling.contradiction_type == "ruling"


# ---------------------------------------------------------------------------
# 1b. Negation blindness fix — negated terms must not trigger a contradiction
# ---------------------------------------------------------------------------

class TestNegationGuard:
    def test_negated_terms_do_not_trigger_ruling_contradiction(self, tmp_path):
        """
        "not permitted" and "not forbidden" should both be skipped by the
        negation guard, so no ruling contradiction is produced.
        """
        db = _ruling_db(
            "2:219",
            "This is not permitted in this context.",
            "This is not forbidden by scholars.",
        )
        detector = _make_detector(db, tmp_path)
        result = detector.detect_contradictions("2:219")

        ruling = [c for c in result if c.contradiction_type == "ruling"]
        assert ruling == [], (
            "Negated terms ('not permitted', 'not forbidden') must not produce "
            "a ruling contradiction"
        )


# ---------------------------------------------------------------------------
# 2. No contradiction when texts are neutral / compatible
# ---------------------------------------------------------------------------

class TestNoContradiction:
    def test_neutral_texts_return_empty(self, tmp_path):
        db = _ruling_db(
            "1:1",
            "This verse opens with the name of Allah, the Most Gracious.",
            "The opening of the Quran begins with praising Allah and His attributes.",
        )
        detector = _make_detector(db, tmp_path)
        result = detector.detect_contradictions("1:1")
        assert result == []

    def test_single_scholar_returns_empty(self, tmp_path):
        db = {
            "1:1": {
                "ibn_kathir": {"text": "Permitted and allowed.", "language": "en", "source_id": 1},
            }
        }
        detector = _make_detector(db, tmp_path)
        result = detector.detect_contradictions("1:1")
        assert result == []


# ---------------------------------------------------------------------------
# 3. Interpretation contradiction detected
# ---------------------------------------------------------------------------

class TestInterpretationContradiction:
    def test_literal_vs_figurative_detected(self, tmp_path):
        db = _ruling_db(
            "51:47",
            "The literal and apparent meaning of this verse refers to physical expansion.",
            "This verse has a metaphorical meaning and should be read as an allegorical statement.",
        )
        detector = _make_detector(db, tmp_path)
        result = detector.detect_contradictions("51:47")

        interp = next((c for c in result if c.contradiction_type == "interpretation"), None)
        assert interp is not None
        assert interp.verse_id == "51:47"
        assert interp.contradiction_type == "interpretation"

    def test_interpretation_type_label_accurate(self, tmp_path):
        db = _ruling_db(
            "21:30",
            "The zahir of this verse is clear and explicit in its plain meaning.",
            "The spiritual meaning here is symbolic and esoteric, not to be taken at face value.",
        )
        detector = _make_detector(db, tmp_path)
        result = detector.detect_contradictions("21:30")

        interp = [c for c in result if c.contradiction_type == "interpretation"]
        assert len(interp) >= 1
        assert interp[0].contradiction_type == "interpretation"


# ---------------------------------------------------------------------------
# 4. Linguistic contradiction detected
# ---------------------------------------------------------------------------

class TestLinguisticContradiction:
    def test_conflicting_definitions_detected(self, tmp_path):
        db = _ruling_db(
            "55:19",
            "In this verse barzakh means a physical barrier preventing water from mixing.",
            "In this verse barzakh means an eternal spiritual divide between the worlds.",
        )
        detector = _make_detector(db, tmp_path)
        result = detector.detect_contradictions("55:19")

        ling = next((c for c in result if c.contradiction_type == "linguistic"), None)
        assert ling is not None
        assert ling.verse_id == "55:19"
        assert ling.contradiction_type == "linguistic"
        assert "barzakh" in ling.topic


# ---------------------------------------------------------------------------
# 5. Empty DB → graceful handling
# ---------------------------------------------------------------------------

class TestEmptyDB:
    def test_empty_db_returns_empty_list(self, tmp_path):
        db_path = tmp_path / "empty.json"
        db_path.write_text("{}", encoding="utf-8")
        detector = ContradictionDetector(str(db_path))
        result = detector.detect_contradictions("1:1")
        assert result == []

    def test_missing_db_returns_empty_list(self, tmp_path):
        detector = ContradictionDetector(str(tmp_path / "nonexistent.json"))
        result = detector.detect_contradictions("2:255")
        assert result == []

    def test_scan_all_on_empty_db_returns_zero_count(self, tmp_path):
        db_path = tmp_path / "empty.json"
        db_path.write_text("{}", encoding="utf-8")
        detector = ContradictionDetector(str(db_path))
        report = detector.scan_all()
        assert report.total_verses_scanned == 0
        assert report.total_contradictions == 0


# ---------------------------------------------------------------------------
# 6. ContradictionReport counts add up (total == sum of by_type values)
# ---------------------------------------------------------------------------

class TestReportCounts:
    def test_total_equals_sum_of_by_type(self, tmp_path):
        db = {
            "2:219": {
                "scholar_a": {"text": "This act is permitted and lawful.", "language": "en", "source_id": 1},
                "scholar_b": {"text": "This act is forbidden and haram.", "language": "en", "source_id": 2},
            },
            "51:47": {
                "scholar_c": {"text": "The literal meaning is clear.", "language": "en", "source_id": 3},
                "scholar_d": {"text": "This has a metaphorical interpretation.", "language": "en", "source_id": 4},
            },
        }
        detector = _make_detector(db, tmp_path)
        report = detector.scan_all()

        type_total = sum(report.by_type.values())
        assert report.total_contradictions == type_total

    def test_report_type_dict_has_expected_keys(self, tmp_path):
        db_path = tmp_path / "empty.json"
        db_path.write_text("{}", encoding="utf-8")
        detector = ContradictionDetector(str(db_path))
        report = detector.scan_all()
        # by_type may have zero values but should have no unexpected keys
        for key in report.by_type:
            assert key in {"ruling", "interpretation", "linguistic"}


# ---------------------------------------------------------------------------
# 7. Scholar pair aggregation is correct
# ---------------------------------------------------------------------------

class TestScholarPairAggregation:
    def test_pair_key_contains_both_scholars(self, tmp_path):
        db = {
            "2:219": {
                "ibn_kathir": {"text": "This is permitted and allowed.", "language": "en", "source_id": 1},
                "al_tabari": {"text": "This is forbidden and haram.", "language": "en", "source_id": 2},
            }
        }
        detector = _make_detector(db, tmp_path)
        report = detector.scan_all()

        assert len(report.by_scholar_pair) >= 1
        # Both scholars appear in at least one pair key
        all_scholars_in_pairs = set()
        for (a, b) in report.by_scholar_pair:
            all_scholars_in_pairs.add(a)
            all_scholars_in_pairs.add(b)
        assert "ibn_kathir" in all_scholars_in_pairs
        assert "al_tabari" in all_scholars_in_pairs

    def test_pair_values_are_contradiction_lists(self, tmp_path):
        db = {
            "2:219": {
                "scholar_x": {"text": "It is lawful and valid.", "language": "en", "source_id": 1},
                "scholar_y": {"text": "It is unlawful and prohibited.", "language": "en", "source_id": 2},
            }
        }
        detector = _make_detector(db, tmp_path)
        report = detector.scan_all()

        for pair, contras in report.by_scholar_pair.items():
            assert isinstance(pair, tuple)
            assert isinstance(contras, list)
            for c in contras:
                assert isinstance(c, Contradiction)


# ---------------------------------------------------------------------------
# 8. Confidence score is in [0, 1]
# ---------------------------------------------------------------------------

class TestConfidenceScore:
    def test_confidence_in_range(self, tmp_path):
        db = {
            "2:219": {
                "scholar_a": {"text": "This is permitted and allowed.", "language": "en", "source_id": 1},
                "scholar_b": {"text": "This is haram and forbidden.", "language": "en", "source_id": 2},
            },
            "51:47": {
                "scholar_c": {"text": "The literal zahir meaning is clear.", "language": "en", "source_id": 3},
                "scholar_d": {"text": "This is metaphorical and allegorical.", "language": "en", "source_id": 4},
            },
            "55:19": {
                "scholar_e": {"text": "The term 'ruh' means the divine spirit.", "language": "en", "source_id": 5},
                "scholar_f": {"text": "The term 'ruh' means the angel Jibreel.", "language": "en", "source_id": 6},
            },
        }
        detector = _make_detector(db, tmp_path)
        report = detector.scan_all()

        all_contras = []
        for verse_id in db:
            all_contras.extend(detector.detect_contradictions(verse_id))

        for c in all_contras:
            assert 0.0 <= c.confidence <= 1.0, (
                f"Confidence {c.confidence} out of [0,1] for {c}"
            )


# ---------------------------------------------------------------------------
# 9. scan_all with sample_size limits correctly
# ---------------------------------------------------------------------------

class TestScanAllSampleSize:
    def _multi_verse_db(self, n: int) -> dict:
        db = {}
        for i in range(n):
            verse_id = f"{i + 1}:1"
            db[verse_id] = {
                "scholar_a": {"text": "This matter is permitted and lawful.", "language": "en", "source_id": 1},
                "scholar_b": {"text": "This matter is forbidden and haram.", "language": "en", "source_id": 2},
            }
        return db

    def test_sample_size_limits_verses_scanned(self, tmp_path):
        db = self._multi_verse_db(10)
        detector = _make_detector(db, tmp_path)
        report = detector.scan_all(sample_size=3)
        assert report.total_verses_scanned == 3

    def test_sample_size_none_scans_all(self, tmp_path):
        db = self._multi_verse_db(5)
        detector = _make_detector(db, tmp_path)
        report = detector.scan_all(sample_size=None)
        assert report.total_verses_scanned == 5

    def test_sample_size_larger_than_db_scans_all(self, tmp_path):
        db = self._multi_verse_db(4)
        detector = _make_detector(db, tmp_path)
        report = detector.scan_all(sample_size=100)
        assert report.total_verses_scanned == 4


# ---------------------------------------------------------------------------
# 10. Contradiction type classification accuracy
# ---------------------------------------------------------------------------

class TestContradictionTypeClassification:
    def test_ruling_type_not_misclassified_as_interpretation(self, tmp_path):
        db = _ruling_db(
            "2:219",
            "This is clearly allowed and halal.",
            "This is strictly prohibited and haram.",
        )
        detector = _make_detector(db, tmp_path)
        result = detector.detect_contradictions("2:219")

        for c in result:
            if "permitted" in c.scholar_a_position or "permission" in c.scholar_a_position:
                assert c.contradiction_type == "ruling"

    def test_interpretation_type_not_misclassified_as_ruling(self, tmp_path):
        db = _ruling_db(
            "51:47",
            "The literal and outward reading of this verse is clear.",
            "This verse is figurative and symbolic in nature.",
        )
        detector = _make_detector(db, tmp_path)
        result = detector.detect_contradictions("51:47")

        interp = [c for c in result if c.contradiction_type == "interpretation"]
        # Should find at least one interpretation contradiction
        assert len(interp) >= 1

    def test_linguistic_type_detected_separately_from_ruling(self, tmp_path):
        """A verse with both a ruling contradiction and a linguistic one produces
        separate Contradiction objects with distinct types."""
        db = {
            "2:219": {
                "scholar_a": {
                    "text": (
                        "This matter is permitted. "
                        "In this context khamr means fermented grape juice only."
                    ),
                    "language": "en",
                    "source_id": 1,
                },
                "scholar_b": {
                    "text": (
                        "This matter is forbidden and haram. "
                        "In this context khamr means any intoxicating beverage whatsoever."
                    ),
                    "language": "en",
                    "source_id": 2,
                },
            }
        }
        detector = _make_detector(db, tmp_path)
        result = detector.detect_contradictions("2:219")

        types_found = {c.contradiction_type for c in result}
        assert "ruling" in types_found
        assert "linguistic" in types_found


# ---------------------------------------------------------------------------
# 11. high_confidence filter only includes confidence >= 0.7
# ---------------------------------------------------------------------------

class TestHighConfidenceFilter:
    def test_high_confidence_threshold(self, tmp_path):
        db = {
            "2:219": {
                "scholar_a": {"text": "This act is permitted and allowed.", "language": "en", "source_id": 1},
                "scholar_b": {"text": "This act is forbidden and prohibited.", "language": "en", "source_id": 2},
            }
        }
        detector = _make_detector(db, tmp_path)
        report = detector.scan_all()

        for c in report.high_confidence:
            assert c.confidence >= 0.7, (
                f"high_confidence list contains item with confidence {c.confidence}"
            )


# ---------------------------------------------------------------------------
# 12. to_dict / serialisation round-trip
# ---------------------------------------------------------------------------

class TestSerialization:
    def test_contradiction_to_dict_has_required_keys(self, tmp_path):
        db = _ruling_db(
            "2:219",
            "This is permitted and lawful.",
            "This is forbidden and haram.",
        )
        detector = _make_detector(db, tmp_path)
        result = detector.detect_contradictions("2:219")

        assert len(result) >= 1
        d = result[0].to_dict()
        for key in ("verse_id", "scholar_a", "scholar_b", "topic",
                    "scholar_a_position", "scholar_b_position",
                    "confidence", "contradiction_type"):
            assert key in d

    def test_report_to_dict_is_json_serialisable(self, tmp_path):
        db = {
            "2:219": {
                "scholar_a": {"text": "This is permitted and valid.", "language": "en", "source_id": 1},
                "scholar_b": {"text": "This is forbidden and haram.", "language": "en", "source_id": 2},
            }
        }
        detector = _make_detector(db, tmp_path)
        report = detector.scan_all()
        # Should not raise
        serialised = json.dumps(report.to_dict(), ensure_ascii=False)
        parsed = json.loads(serialised)
        assert parsed["total_contradictions"] == report.total_contradictions

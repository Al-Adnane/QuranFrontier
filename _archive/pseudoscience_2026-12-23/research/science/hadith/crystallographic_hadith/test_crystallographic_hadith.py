"""Test suite for crystallographic_hadith module."""

import pytest
import numpy as np

from research.science.hadith.crystallographic_hadith.crystallographic_hadith import (
    Narrator, Isnad, IsnadCrystallography, IsnadDiffractometer,
    NARRATOR_GRADES, _make_narrator
)


class TestCrystallographicHadith:
    """Test crystallographic_hadith functionality."""

    def test_narrator_instantiates(self):
        n = _make_narrator("N1", "Umar ibn al-Khattab", "thiqah", 0, "Hijaz")
        assert n is not None
        assert n.form_factor == NARRATOR_GRADES["thiqah"]

    def test_isnad_crystallography_instantiates(self):
        chain = Isnad(
            hadith_id="test_1",
            text_preview="Test hadith",
            narrators=[
                _make_narrator("N1", "Companion", "thiqah",       0, "Hijaz"),
                _make_narrator("N2", "Tabi",       "thiqah",       1, "Hijaz"),
                _make_narrator("N3", "Collector",  "thiqah_thiqah",2, "Hijaz"),
            ],
        )
        analyzer = IsnadCrystallography(chain)
        assert analyzer is not None

    def test_authenticity_score_returns_dict_with_grade(self):
        chain = Isnad(
            hadith_id="test_sahih",
            text_preview="Test",
            narrators=[
                _make_narrator("N1", "Companion",  "thiqah",        0, "Hijaz"),
                _make_narrator("N2", "Tabi'i",     "thiqah",        1, "Hijaz"),
                _make_narrator("N3", "Collector",  "thiqah_thiqah", 2, "Hijaz"),
            ],
        )
        analyzer = IsnadCrystallography(chain)
        result = analyzer.authenticity_score()
        assert isinstance(result, dict)
        assert "score" in result
        assert "grade" in result
        # Score should be between 0 and 1
        assert 0.0 <= result["score"] <= 1.0

    def test_authentic_chain_scores_higher_than_weak_chain(self):
        authentic = Isnad(
            hadith_id="strong",
            text_preview="Strong chain",
            narrators=[
                _make_narrator("A1", "Companion",  "thiqah",        0, "Hijaz"),
                _make_narrator("A2", "Tabi",       "thiqah_thiqah", 1, "Hijaz"),
                _make_narrator("A3", "Scholar",    "thiqah_thiqah", 2, "Hijaz"),
            ],
        )
        weak = Isnad(
            hadith_id="weak",
            text_preview="Weak chain",
            narrators=[
                _make_narrator("W1", "Unknown",    "majhul_hal", 0, "Sham"),
                _make_narrator("W2", "Weak",       "daif",       1, "Sham"),
                _make_narrator("W3", "Rejected",   "munkar",     2, "Egypt"),
            ],
        )
        strong_score = IsnadCrystallography(authentic).authenticity_score()["score"]
        weak_score   = IsnadCrystallography(weak).authenticity_score()["score"]
        assert strong_score > weak_score

    def test_diffractometer_tawatur_detection_returns_dict(self):
        chains = []
        for i in range(3):
            chains.append(Isnad(
                hadith_id=f"chain_{i}",
                text_preview="Test",
                narrators=[
                    _make_narrator(f"N{i}1", "Companion",  "thiqah",       0, "Hijaz"),
                    _make_narrator(f"N{i}2", "Tabi",       "thiqah",       1, "Hijaz"),
                    _make_narrator(f"N{i}3", "Collector",  "thiqah_thiqah",2, "Hijaz"),
                ],
            ))
        diffractometer = IsnadDiffractometer(chains)
        result = diffractometer.tawatur_detection()
        assert isinstance(result, dict)
        assert "tawatur_grade" in result
        assert result["tawatur_grade"] in ("Mutawatir", "Ahad")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

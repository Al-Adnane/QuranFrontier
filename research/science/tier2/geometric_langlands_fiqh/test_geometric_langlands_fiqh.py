"""Test suite for geometric_langlands_fiqh module."""

import pytest
import numpy as np

from research.science.tier2.geometric_langlands_fiqh.geometric_langlands_fiqh import (
    FiqhCurve, BunGModuli, LegalRuling, MADHABS, LEGAL_SOURCES
)


class TestGeometricLanglandsFiqh:
    """Test geometric_langlands_fiqh functionality."""

    def test_fiqh_curve_instantiates(self):
        curve = FiqhCurve()
        assert curve is not None

    def test_fiqh_curve_has_all_sources(self):
        curve = FiqhCurve()
        assert len(curve.sources) == len(LEGAL_SOURCES)

    def test_local_system_matrix_is_square(self):
        curve = FiqhCurve()
        M = curve.local_system_matrix()
        n = len(curve.sources)
        assert M.shape == (n, n)

    def test_bun_g_moduli_adds_madhab_bundle(self):
        curve = FiqhCurve()
        moduli = BunGModuli(curve)
        bundle = moduli.add_madhab_bundle("Hanafi")
        assert bundle is not None
        assert bundle.madhab == "Hanafi"

    def test_inter_madhab_distance_is_non_negative(self):
        curve = FiqhCurve()
        moduli = BunGModuli(curve)
        for madhab in MADHABS:
            moduli.add_madhab_bundle(madhab)
        d = moduli.inter_madhab_distance("Hanafi", "Maliki")
        assert d >= 0.0

    def test_fatwa_validity_map_returns_dict_with_validity_keys(self):
        curve = FiqhCurve()
        moduli = BunGModuli(curve)
        for madhab in MADHABS:
            moduli.add_madhab_bundle(madhab)
        rulings = [
            LegalRuling("F1", "prayer_timing", "quran",  "wajib", 0.95, "Hanafi"),
            LegalRuling("F2", "zakah_nisab",   "sunnah", "wajib", 0.85, "Maliki"),
        ]
        result = moduli.fatwa_validity_map(rulings)
        assert isinstance(result, dict)
        assert len(result) == 2
        for fid, data in result.items():
            assert "is_globally_valid" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

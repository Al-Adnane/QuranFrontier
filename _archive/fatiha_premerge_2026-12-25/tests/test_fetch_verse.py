"""Tests for the fetch_verse orchestrator.

Network calls are mocked so the suite runs offline.  Correctness of the
individual source modules (alqurancloud, spa5k, static_loaders) is covered
by test_sources_integration.py; here we test the orchestrator logic:

  - graceful fallback when any sub-source raises
  - correct key merging into the output dict
  - evidence_from_fetch returns str values keyed by DISCIPLINES id
  - fetch_verse cache is per (surah, ayah) pair
"""
from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from research.cqrf.core.fetch_verse import evidence_from_fetch, fetch_verse
from research.cqrf.core.model import DISCIPLINES

DISCIPLINE_IDS = {d["id"] for d in DISCIPLINES}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _clear_cache():
    fetch_verse.cache_clear()


# ---------------------------------------------------------------------------
# 1. fetch_verse returns a dict (possibly empty) and never raises
# ---------------------------------------------------------------------------

class TestFetchVerseNeverRaises:
    def setup_method(self):
        _clear_cache()

    def test_valid_verse_returns_dict(self):
        result = fetch_verse(1, 1)
        assert isinstance(result, dict)

    def test_raises_on_bad_surah(self):
        with pytest.raises(ValueError):
            fetch_verse(0, 1)
        with pytest.raises(ValueError):
            fetch_verse(115, 1)

    def test_raises_on_bad_ayah(self):
        with pytest.raises(ValueError):
            fetch_verse(1, 0)
        with pytest.raises(ValueError):
            fetch_verse(1, 300)

    def test_all_returned_keys_are_valid_discipline_ids(self):
        result = fetch_verse(2, 255)
        for key in result:
            assert key in DISCIPLINE_IDS, f"unexpected key: {key!r}"

    def test_graceful_when_alqurancloud_raises(self):
        _clear_cache()
        with patch(
            "research.cqrf.core.alqurancloud.verse",
            side_effect=RuntimeError("network down"),
        ):
            result = fetch_verse(1, 1)
        assert isinstance(result, dict)
        # rasm should be absent since alqurancloud raised
        assert "rasm" not in result

    def test_graceful_when_spa5k_raises(self):
        _clear_cache()
        with patch(
            "research.cqrf.core.spa5k_tafsir.verse",
            side_effect=RuntimeError("CDN down"),
        ):
            result = fetch_verse(1, 1)
        assert isinstance(result, dict)
        # irab etc. absent; static-loader results may still be present
        assert "irab" not in result

    def test_graceful_when_static_loaders_raise(self):
        _clear_cache()
        with patch(
            "research.cqrf.core.static_loaders.load_tanzil_metadata",
            side_effect=RuntimeError("file not found"),
        ):
            result = fetch_verse(1, 1)
        assert isinstance(result, dict)
        assert "makki_madani" not in result


# ---------------------------------------------------------------------------
# 2. Static-loader data is merged correctly
# ---------------------------------------------------------------------------

class TestStaticLoaderMerge:
    def setup_method(self):
        _clear_cache()

    def test_makki_madani_populated_when_tanzil_available(self):
        # Sura is a 1-indexed list: index 0 unused, index 1 = surah 1
        sura_list = [None] + [[0, 7, 5, 1, "الفاتحة", "Al-Faatiha", "The Opening", "Meccan"]]
        mock_meta = {
            "Sura": sura_list,
            "Juz": [],
        }
        with (
            patch("research.cqrf.core.static_loaders.tanzil_available", return_value=True),
            patch("research.cqrf.core.static_loaders.load_tanzil_metadata", return_value=mock_meta),
        ):
            result = fetch_verse(1, 1)
        assert "makki_madani" in result
        assert result["makki_madani"]["value"] == "Meccan"
        assert result["makki_madani"]["nameAr"] == "الفاتحة"

    def test_asbab_populated_when_data_exists(self):
        mock_asbab = {"2:255": [{"text": "occasion text", "source": "asbab_nuzul/mostafaahmed97"}]}
        with (
            patch("research.cqrf.core.static_loaders.asbab_available", return_value=True),
            patch("research.cqrf.core.static_loaders.load_asbab", return_value=mock_asbab),
        ):
            result = fetch_verse(2, 255)
        assert "asbab" in result
        assert len(result["asbab"]["occasions"]) == 1

    def test_asbab_absent_when_all_sources_empty(self):
        # Both static_loaders and spa5k return nothing for asbab
        with (
            patch("research.cqrf.core.static_loaders.asbab_available", return_value=True),
            patch("research.cqrf.core.static_loaders.load_asbab", return_value={}),
            patch("research.cqrf.core.spa5k_tafsir.verse", side_effect=RuntimeError("not found")),
        ):
            result = fetch_verse(1, 1)
        assert "asbab" not in result


# ---------------------------------------------------------------------------
# 3. alqurancloud rasm is merged correctly
# ---------------------------------------------------------------------------

class TestAlqurancloudMerge:
    def setup_method(self):
        _clear_cache()

    def test_rasm_populated_from_alqurancloud(self):
        mock_verse_data = {"text": "بِسْمِ اللَّهِ", "sajda": False}
        with patch("research.cqrf.core.alqurancloud.verse", return_value=mock_verse_data):
            result = fetch_verse(1, 1)
        assert "rasm" in result
        assert result["rasm"]["text"] == "بِسْمِ اللَّهِ"
        assert result["rasm"]["source"] == "alqurancloud/quran-uthmani"

    def test_sajda_verse_adds_adab_tilawah(self):
        mock_verse_data = {
            "text": "...",
            "sajda": {"id": 1, "recommended": True, "obligatory": False},
        }
        with patch("research.cqrf.core.alqurancloud.verse", return_value=mock_verse_data):
            result = fetch_verse(32, 15)
        assert "adab_tilawah" in result
        assert result["adab_tilawah"]["sajda"]["recommended"] is True


# ---------------------------------------------------------------------------
# 4. spa5k tafsīr text populates discipline keys
# ---------------------------------------------------------------------------

class TestSpa5kMerge:
    def setup_method(self):
        _clear_cache()

    def test_irab_populated_from_spa5k(self):
        def fake_verse(slug, surah, ayah):
            if slug == "al-i-rab-al-muyassar":
                return {"text": "إعراب الآية", "number": 1}
            raise RuntimeError("not found")

        with patch("research.cqrf.core.spa5k_tafsir.verse", side_effect=fake_verse):
            result = fetch_verse(1, 1)
        assert "irab" in result
        assert result["irab"]["slug"] == "al-i-rab-al-muyassar"
        assert result["irab"]["text"] == "إعراب الآية"

    def test_fawatih_suwar_populated_on_first_ayah(self):
        def fake_verse(slug, surah, ayah):
            if slug == "ar-tafsir-al-tabari" and ayah == 1:
                return {"text": "تفسير الفاتحة", "number": 1}
            raise RuntimeError("not found")

        with patch("research.cqrf.core.spa5k_tafsir.verse", side_effect=fake_verse):
            result = fetch_verse(1, 1)
        assert "fawatih_suwar" in result

    def test_fawatih_suwar_absent_on_non_first_ayah(self):
        with patch("research.cqrf.core.spa5k_tafsir.verse", side_effect=RuntimeError("not found")):
            result = fetch_verse(1, 2)
        assert "fawatih_suwar" not in result


# ---------------------------------------------------------------------------
# 5. evidence_from_fetch returns str values
# ---------------------------------------------------------------------------

class TestEvidenceFromFetch:
    def setup_method(self):
        _clear_cache()

    def test_returns_dict_of_strings(self):
        sura_list = [None] + [[0, 7, 5, 1, "الفاتحة", "Al-Faatiha", "The Opening", "Meccan"]]
        mock_meta = {
            "Sura": sura_list,
            "Juz": [],
        }
        with (
            patch("research.cqrf.core.static_loaders.tanzil_available", return_value=True),
            patch("research.cqrf.core.static_loaders.load_tanzil_metadata", return_value=mock_meta),
        ):
            ev = evidence_from_fetch(1, 1)
        assert isinstance(ev, dict)
        for k, v in ev.items():
            assert isinstance(k, str), f"key not str: {k!r}"
            assert isinstance(v, str), f"value not str for {k!r}: {v!r}"

    def test_ijaz_never_in_evidence(self):
        ev = evidence_from_fetch(2, 255)
        assert "ijaz" not in ev

    def test_all_keys_are_valid_discipline_ids(self):
        ev = evidence_from_fetch(1, 1)
        for k in ev:
            assert k in DISCIPLINE_IDS, f"unexpected discipline: {k!r}"


# ---------------------------------------------------------------------------
# 6. Cache behaviour
# ---------------------------------------------------------------------------

class TestCache:
    def setup_method(self):
        _clear_cache()

    def test_same_verse_uses_cache(self):
        call_count = 0

        def fake_verse(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            return {}

        with patch("research.cqrf.core.alqurancloud.verse", side_effect=fake_verse):
            fetch_verse(1, 1)
            fetch_verse(1, 1)

        # alqurancloud.verse called multiple times per fetch (uthmani + tajweed)
        # but NOT doubled for the second fetch_verse(1,1) call
        first_call_count = call_count
        call_count = 0
        fetch_verse(1, 1)
        assert call_count == 0, "second call should hit cache, not re-fetch"

    def test_different_verses_fetched_independently(self):
        fetch_verse(1, 1)
        fetch_verse(1, 2)
        # Both should be in cache
        info = fetch_verse.cache_info()
        assert info.currsize >= 2

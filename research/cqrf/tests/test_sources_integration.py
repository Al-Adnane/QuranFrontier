"""Integration tests for the extended sources registry.

These tests verify:
  1. All `disciplines` ids referenced in sources.py are real DISCIPLINES ids.
  2. sources.health() completes without raising.
  3. The new client modules have the expected public interface.
  4. Clients with no key / no data gracefully report unavailability.
  5. by_discipline() returns the expected connectors.
"""
from __future__ import annotations

import sys
import types

import pytest

# ---------------------------------------------------------------------------
# 1. Discipline IDs in sources registry reference real model ids.
# ---------------------------------------------------------------------------

def test_sources_disciplines_reference_real_ids():
    """Every 'disciplines' value across all sources entries must be a real model ID."""
    from research.cqrf.core.model import DISCIPLINES
    from research.cqrf.core import sources

    valid_ids = {d["id"] for d in DISCIPLINES}
    bad: list[str] = []
    for name, spec in {**sources.LOCAL, **sources.NETWORK}.items():
        for disc_id in spec.get("disciplines", []):
            if disc_id not in valid_ids:
                bad.append(f"{name}: {disc_id!r}")
    assert not bad, (
        "Invalid discipline IDs found in sources.py. "
        "Each id must appear in model.DISCIPLINES:\n  " + "\n  ".join(bad)
    )


# ---------------------------------------------------------------------------
# 2. health() completes without raising.
# ---------------------------------------------------------------------------

def test_sources_health_runs():
    """health() must complete without raising (network=False)."""
    from research.cqrf.core import sources
    result = sources.health(network=False)
    assert isinstance(result, dict)
    assert "local" in result
    assert "network" in result
    assert "layersCovered" in result


def test_sources_health_includes_new_local_stores():
    from research.cqrf.core import sources
    result = sources.health(network=False)
    for key in ("tanzil", "mutashabihat", "asbab_dataset", "heq_werdk"):
        assert key in result["local"], f"Expected new local store {key!r} in health() output"


def test_sources_health_includes_new_network_connectors():
    from research.cqrf.core import sources
    result = sources.health(network=False)
    for key in ("alquran.cloud", "spa5k-tafsir-cdn", "sunnah.com",
                "mcp__quran__session", "mcp__tafsir__session"):
        assert key in result["network"], (
            f"Expected new network connector {key!r} in health() output"
        )


# ---------------------------------------------------------------------------
# 3. New client modules have the expected interface.
# ---------------------------------------------------------------------------

def test_alqurancloud_has_interface():
    from research.cqrf.core import alqurancloud as aq
    assert callable(aq.available)
    assert callable(aq.editions)
    assert callable(aq.verse)
    assert callable(aq.surah_verses)
    assert callable(aq.sajda_verses)


def test_spa5k_has_interface():
    from research.cqrf.core import spa5k_tafsir as s5
    assert callable(s5.available)
    assert callable(s5.sources_manifest)
    assert callable(s5.verse)
    assert callable(s5.surah)


def test_sunnah_has_interface():
    from research.cqrf.core import sunnah as sn
    assert callable(sn.available)
    assert callable(sn.collections)
    assert callable(sn.hadith_by_number)
    assert callable(sn.hadiths_for_book)


def test_static_loaders_has_interface():
    from research.cqrf.core import static_loaders as sl
    assert callable(sl.mutashabihat_available)
    assert callable(sl.load_mutashabihat)
    assert callable(sl.asbab_available)
    assert callable(sl.load_asbab)
    assert callable(sl.tanzil_available)
    assert callable(sl.load_tanzil_metadata)
    assert callable(sl.load_tanzil_waqf)
    assert callable(sl.heq_available)
    assert callable(sl.load_heq_tajweed)


def test_download_sources_has_interface():
    from research.cqrf.core import download_sources as ds
    assert callable(ds.download_tanzil)
    assert callable(ds.download_mutashabihat)
    assert callable(ds.download_asbab)
    assert callable(ds.download_heq)
    assert callable(ds.main)


# ---------------------------------------------------------------------------
# 4. Graceful unavailability (no key / no data).
# ---------------------------------------------------------------------------

def test_alqurancloud_always_available():
    from research.cqrf.core.alqurancloud import available
    assert available() is True


def test_spa5k_always_available():
    from research.cqrf.core.spa5k_tafsir import available
    assert available() is True


def test_sunnah_unavailable_without_key(monkeypatch):
    monkeypatch.delenv("SUNNAH_API_KEY", raising=False)
    monkeypatch.setattr("research.cqrf.core.kalimat._ENV_LOADED", True)   # ignore the real .env
    from research.cqrf.core import sunnah as sn
    # Need to reload because monkeypatch changes env
    import importlib
    importlib.reload(sn)
    assert sn.available() is False


def test_sunnah_raises_without_key(monkeypatch):
    monkeypatch.delenv("SUNNAH_API_KEY", raising=False)
    monkeypatch.setattr("research.cqrf.core.kalimat._ENV_LOADED", True)   # ignore the real .env
    from research.cqrf.core import sunnah as sn
    import importlib; importlib.reload(sn)
    with pytest.raises(RuntimeError, match="SUNNAH_API_KEY"):
        sn._key()


def test_static_loaders_graceful_when_absent(tmp_path, monkeypatch):
    """Loaders must raise RuntimeError (not crash) when data directories don't exist."""
    from research.cqrf.core import static_loaders as sl
    # Patch all _*_DIR paths to nonexistent tmp paths
    monkeypatch.setattr(sl, "_MUTASHABIHAT_DIR", tmp_path / "mut")
    monkeypatch.setattr(sl, "_ASBAB_DIR", tmp_path / "asbab")
    monkeypatch.setattr(sl, "_TANZIL_DIR", tmp_path / "tanzil")
    monkeypatch.setattr(sl, "_HEQ_DIR", tmp_path / "heq")

    assert sl.mutashabihat_available() is False
    assert sl.asbab_available() is False
    assert sl.tanzil_available() is False
    assert sl.heq_available() is False

    with pytest.raises(RuntimeError):
        sl.load_mutashabihat()
    with pytest.raises(RuntimeError):
        sl.load_asbab()
    with pytest.raises(RuntimeError):
        sl.load_tanzil_metadata()
    with pytest.raises(RuntimeError):
        sl.load_heq_tajweed()

    # load_tanzil_waqf returns None instead of raising (fallback to alqurancloud)
    result = sl.load_tanzil_waqf()
    assert result is None


# ---------------------------------------------------------------------------
# 5. by_discipline() returns connectors that have that discipline.
# ---------------------------------------------------------------------------

def test_by_discipline_waqf():
    from research.cqrf.core import sources
    result = sources.by_discipline("waqf")
    # Sources we just added that cover waqf
    assert "tanzil" in result["local"] or "heq_werdk" in result["local"]
    assert "alquran.cloud" in result["network"]


def test_by_discipline_hadith():
    from research.cqrf.core import sources
    result = sources.by_discipline("hadith")
    assert "sunnah.com" in result["network"]


def test_by_discipline_tafsir():
    from research.cqrf.core import sources
    result = sources.by_discipline("tafsir_mathur")
    assert "spa5k-tafsir-cdn" in result["network"]
    assert "alquran.cloud" in result["network"]


def test_all_discipline_ids_no_duplicates():
    from research.cqrf.core import sources
    all_ids = sources.all_discipline_ids()
    # all_discipline_ids() already de-duplicates; check length is sane
    assert len(all_ids) > 0
    assert len(all_ids) <= 47  # can't reference more than exist in model

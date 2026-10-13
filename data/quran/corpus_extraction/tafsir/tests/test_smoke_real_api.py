"""
Smoke test: hits real quran.com v4 API.

Run manually only (not in CI):
    pytest -m network quran/corpus_extraction/tafsir/tests/test_smoke_real_api.py -v

Skip in CI by default (not marked 'network' in normal runs).
"""
import pytest
from pathlib import Path
import sys

# ensure import works
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from data.quran.corpus_extraction.tafsir.tafsir_text_fetcher import TafsirTextFetcher

pytestmark = pytest.mark.network  # only runs with: pytest -m network


def test_real_ibn_kathir_1_1():
    """Ibn Kathir commentary for Al-Fatihah (1:1) should return non-empty real text."""
    fetcher = TafsirTextFetcher(output_path="/tmp/smoke_tafsir_test.json")
    result = fetcher.fetch_tafsir(verse_id="1:1", scholar="ibn_kathir")
    assert result is not None, "fetch_tafsir returned None — API may be down"
    assert len(result.text) > 50, f"Text too short ({len(result.text)} chars), expected real content"
    # Ibn Kathir's commentary on 1:1 mentions Al-Fatihah or Bismillah
    assert any(
        keyword in result.text
        for keyword in ["Fatihah", "Bismillah", "bismillah", "fatihah", "Makkah", "revealed", "Praised"]
    ), f"Response doesn't look like real tafsir content: {result.text[:200]}"

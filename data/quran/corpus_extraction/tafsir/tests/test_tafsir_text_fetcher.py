"""
Tests for TafsirTextFetcher.
All tests mock requests.get — no real API calls are made.
"""

import json
import time
from pathlib import Path
from unittest.mock import MagicMock, patch, call

import pytest

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[5]))

from data.quran.corpus_extraction.tafsir.tafsir_text_fetcher import (
    TafsirTextFetcher,
    TafsirExcerpt,
    strip_html,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_mock_response(text: str, status: int = 200) -> MagicMock:
    """Return a mock requests.Response with the given tafsir text."""
    mock_resp = MagicMock()
    mock_resp.status_code = status
    mock_resp.json.return_value = {"tafsir": {"text": text}}
    return mock_resp


# ---------------------------------------------------------------------------
# 1. fetch_tafsir with mocked requests returns TafsirExcerpt
# ---------------------------------------------------------------------------

class TestFetchTafsir:
    def test_returns_excerpt_on_success(self, tmp_path):
        fetcher = TafsirTextFetcher(str(tmp_path / "db.json"))
        raw_text = "<p>In the name of Allah, the Most Gracious.</p>"

        with patch("requests.get", return_value=make_mock_response(raw_text)):
            result = fetcher.fetch_tafsir("1:1", "ibn_kathir")

        assert isinstance(result, TafsirExcerpt)
        assert result.verse_id == "1:1"
        assert result.scholar == "ibn_kathir"
        assert result.source_id == 169
        assert result.language == "en"

    def test_returns_none_for_unknown_scholar(self, tmp_path):
        fetcher = TafsirTextFetcher(str(tmp_path / "db.json"))
        result = fetcher.fetch_tafsir("1:1", "nonexistent_scholar")
        assert result is None

    def test_returns_none_on_http_error(self, tmp_path):
        fetcher = TafsirTextFetcher(str(tmp_path / "db.json"))
        mock_resp = MagicMock()
        mock_resp.status_code = 404

        with patch("requests.get", return_value=mock_resp):
            result = fetcher.fetch_tafsir("1:1", "ibn_kathir")

        assert result is None

    def test_returns_none_on_request_exception(self, tmp_path):
        fetcher = TafsirTextFetcher(str(tmp_path / "db.json"))
        import requests as req_module
        with patch("requests.get", side_effect=req_module.exceptions.ConnectionError("fail")):
            result = fetcher.fetch_tafsir("2:255", "ibn_kathir")
        assert result is None

    def test_returns_none_on_empty_text(self, tmp_path):
        fetcher = TafsirTextFetcher(str(tmp_path / "db.json"))
        with patch("requests.get", return_value=make_mock_response("")):
            result = fetcher.fetch_tafsir("1:1", "ibn_kathir")
        assert result is None

    def test_arabic_scholar_has_ar_language(self, tmp_path):
        fetcher = TafsirTextFetcher(str(tmp_path / "db.json"))
        raw_text = "بسم الله الرحمن الرحيم"

        with patch("requests.get", return_value=make_mock_response(raw_text)):
            result = fetcher.fetch_tafsir("1:1", "al_tabari")

        assert result is not None
        assert result.language == "ar"
        assert result.source_id == 15


# ---------------------------------------------------------------------------
# 2. HTML stripping removes tags from text
# ---------------------------------------------------------------------------

class TestHtmlStripping:
    def test_strip_p_tags(self):
        assert strip_html("<p>Hello world</p>") == "Hello world"

    def test_strip_br_tags(self):
        assert strip_html("Line one<br>Line two<br/>End") == "Line one Line two End"

    def test_strip_nested_tags(self):
        assert strip_html("<div><span>text</span></div>") == "text"

    def test_preserves_plain_text(self):
        plain = "No HTML here at all."
        assert strip_html(plain) == plain

    def test_fetch_tafsir_strips_html(self, tmp_path):
        fetcher = TafsirTextFetcher(str(tmp_path / "db.json"))
        raw = "<p>First para</p><br><p>Second para</p>"

        with patch("requests.get", return_value=make_mock_response(raw)):
            result = fetcher.fetch_tafsir("1:1", "ibn_kathir")

        assert "<p>" not in result.text
        assert "<br>" not in result.text
        assert "First para" in result.text
        assert "Second para" in result.text


# ---------------------------------------------------------------------------
# 3. fetch_batch calls rate limit between requests
# ---------------------------------------------------------------------------

class TestFetchBatch:
    def test_rate_limit_called_between_requests(self, tmp_path):
        fetcher = TafsirTextFetcher(str(tmp_path / "db.json"), rate_limit_seconds=0.05)
        raw = "<p>Some text</p>"

        sleep_calls = []

        def fake_sleep(secs):
            sleep_calls.append(secs)

        with patch("requests.get", return_value=make_mock_response(raw)), \
             patch("time.sleep", side_effect=fake_sleep):
            fetcher.fetch_batch(["1:1", "2:255"], ["ibn_kathir"])

        # 2 verses × 1 scholar = 2 sleep calls
        assert len(sleep_calls) == 2
        assert all(s == 0.05 for s in sleep_calls)

    def test_batch_returns_nested_dict(self, tmp_path):
        fetcher = TafsirTextFetcher(str(tmp_path / "db.json"), rate_limit_seconds=0)
        raw = "Tafsir text here"

        with patch("requests.get", return_value=make_mock_response(raw)), \
             patch("time.sleep"):
            result = fetcher.fetch_batch(["1:1"], ["ibn_kathir"])

        assert "1:1" in result
        assert "ibn_kathir" in result["1:1"]
        assert result["1:1"]["ibn_kathir"]["text"] == raw

    def test_batch_skips_failed_verses_gracefully(self, tmp_path):
        fetcher = TafsirTextFetcher(str(tmp_path / "db.json"), rate_limit_seconds=0)
        import requests as req_module

        with patch("requests.get", side_effect=req_module.exceptions.Timeout("timeout")), \
             patch("time.sleep"):
            result = fetcher.fetch_batch(["1:1"], ["ibn_kathir"])

        # Should return empty dict for the verse, not raise
        assert result == {"1:1": {}}


# ---------------------------------------------------------------------------
# 4. save writes valid JSON
# ---------------------------------------------------------------------------

class TestSave:
    def test_save_creates_file(self, tmp_path):
        db_path = tmp_path / "sub" / "db.json"
        fetcher = TafsirTextFetcher(str(db_path))
        data = {"1:1": {"ibn_kathir": {"text": "Bismillah", "language": "en", "source_id": 169}}}
        fetcher.save(data)

        assert db_path.exists()
        loaded = json.loads(db_path.read_text(encoding="utf-8"))
        assert loaded == data

    def test_save_is_valid_json(self, tmp_path):
        db_path = tmp_path / "db.json"
        fetcher = TafsirTextFetcher(str(db_path))
        data = {"2:255": {"al_tabari": {"text": "كرسيه", "language": "ar", "source_id": 15}}}
        fetcher.save(data)

        raw = db_path.read_text(encoding="utf-8")
        parsed = json.loads(raw)
        assert parsed["2:255"]["al_tabari"]["text"] == "كرسيه"

    def test_save_overwrites_existing(self, tmp_path):
        db_path = tmp_path / "db.json"
        fetcher = TafsirTextFetcher(str(db_path))
        fetcher.save({"old": "data"})
        fetcher.save({"new": "data"})
        assert json.loads(db_path.read_text()) == {"new": "data"}


# ---------------------------------------------------------------------------
# 5. load returns dict even if file is empty or missing
# ---------------------------------------------------------------------------

class TestLoad:
    def test_load_returns_empty_dict_if_missing(self, tmp_path):
        fetcher = TafsirTextFetcher(str(tmp_path / "nonexistent.json"))
        assert fetcher.load() == {}

    def test_load_returns_empty_dict_if_file_empty(self, tmp_path):
        db_path = tmp_path / "db.json"
        db_path.write_text("", encoding="utf-8")
        fetcher = TafsirTextFetcher(str(db_path))
        assert fetcher.load() == {}

    def test_load_returns_existing_data(self, tmp_path):
        db_path = tmp_path / "db.json"
        data = {"1:1": {"ibn_kathir": {"text": "test", "language": "en", "source_id": 169}}}
        db_path.write_text(json.dumps(data), encoding="utf-8")
        fetcher = TafsirTextFetcher(str(db_path))
        assert fetcher.load() == data

    def test_load_returns_empty_dict_on_invalid_json(self, tmp_path):
        db_path = tmp_path / "db.json"
        db_path.write_text("{ not valid json }", encoding="utf-8")
        fetcher = TafsirTextFetcher(str(db_path))
        assert fetcher.load() == {}


# ---------------------------------------------------------------------------
# 6. Resume: fetcher skips verses already in DB
# ---------------------------------------------------------------------------

class TestResume:
    def test_build_top_50_skips_existing_verses(self, tmp_path):
        db_path = tmp_path / "db.json"
        fetcher = TafsirTextFetcher(str(db_path), rate_limit_seconds=0)

        # Pre-populate all priority verses for all scholars
        all_scholars = list(TafsirTextFetcher.SCHOLAR_IDS.keys())
        existing = {
            verse: {
                scholar: {"text": "pre-fetched", "language": "en", "source_id": 0}
                for scholar in all_scholars
            }
            for verse in TafsirTextFetcher.PRIORITY_VERSES
        }
        fetcher.save(existing)

        with patch("requests.get") as mock_get, patch("time.sleep"):
            fetcher.build_top_50_db()
            # No API calls should be made since everything is already fetched
            mock_get.assert_not_called()

    def test_build_top_50_fetches_missing_scholars(self, tmp_path):
        db_path = tmp_path / "db.json"
        fetcher = TafsirTextFetcher(str(db_path), rate_limit_seconds=0)

        # Pre-populate first verse with only ONE scholar
        existing = {
            "1:1": {
                "ibn_kathir": {"text": "existing", "language": "en", "source_id": 169},
            }
        }
        fetcher.save(existing)

        with patch("requests.get", return_value=make_mock_response("new text")) as mock_get, \
             patch("time.sleep"):
            result = fetcher.build_top_50_db()

        # Should have been called for verse 1:1 (missing scholars) + all other priority verses
        assert mock_get.call_count > 0

    def test_build_top_50_does_not_refetch_cached_scholar(self, tmp_path):
        """When ibn_kathir is already cached for a verse, the API must NOT be called
        again for that (verse, ibn_kathir) pair — only missing scholars trigger calls."""
        db_path = tmp_path / "db.json"
        fetcher = TafsirTextFetcher(str(db_path), rate_limit_seconds=0)

        all_scholars = list(TafsirTextFetcher.SCHOLAR_IDS.keys())
        non_ibn_kathir = [s for s in all_scholars if s != "ibn_kathir"]

        # Pre-populate ONLY ibn_kathir for "1:1"; all other verses empty
        existing = {
            "1:1": {
                "ibn_kathir": {"text": "cached", "language": "en", "source_id": 169}
            }
        }
        fetcher.save(existing)

        ibn_kathir_tafsir_id = TafsirTextFetcher.SCHOLAR_IDS["ibn_kathir"]
        called_urls = []

        def fake_get(url, **kwargs):
            called_urls.append(url)
            return make_mock_response("fetched text")

        with patch("requests.get", side_effect=fake_get), patch("time.sleep"):
            fetcher.build_top_50_db()

        # Assert that no call was made for the ibn_kathir tafsir ID on verse "1:1"
        ibn_kathir_url_for_1_1 = (
            f"{TafsirTextFetcher.QURAN_COM_API}/tafsirs/{ibn_kathir_tafsir_id}/by_ayah/1:1"
        )
        assert ibn_kathir_url_for_1_1 not in called_urls, (
            f"ibn_kathir was re-fetched for 1:1 even though it was already cached. "
            f"Called URLs for 1:1: {[u for u in called_urls if '1:1' in u]}"
        )

        # Sanity-check: the other scholars for 1:1 WERE fetched
        for scholar in non_ibn_kathir:
            scholar_id = TafsirTextFetcher.SCHOLAR_IDS[scholar]
            expected_url = (
                f"{TafsirTextFetcher.QURAN_COM_API}/tafsirs/{scholar_id}/by_ayah/1:1"
            )
            assert expected_url in called_urls, (
                f"Expected API call for scholar '{scholar}' on verse '1:1' was not made."
            )

    def test_partial_fetch_preserves_existing(self, tmp_path):
        db_path = tmp_path / "db.json"
        fetcher = TafsirTextFetcher(str(db_path), rate_limit_seconds=0)

        existing = {"2:255": {"ibn_kathir": {"text": "Ayat al-Kursi", "language": "en", "source_id": 169}}}
        fetcher.save(existing)

        import requests as req_module

        # Simulate all subsequent requests failing
        with patch("requests.get", side_effect=req_module.exceptions.ConnectionError()), \
             patch("time.sleep"):
            result = fetcher.build_top_50_db()

        # Existing data must still be present
        assert "2:255" in result
        assert result["2:255"]["ibn_kathir"]["text"] == "Ayat al-Kursi"

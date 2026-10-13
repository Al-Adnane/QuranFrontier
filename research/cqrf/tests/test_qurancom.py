"""Tests for the quran.com data sources (REST v4 + mcp.quran.ai MCP).

All network is stubbed, so these run fully offline. The point of most of them
is the security posture: https-only, host allow-list, and rejection of
loopback / private / link-local / reserved addresses (including a
DNS-rebinding case, where an allow-listed name resolves to a private address).
"""
from __future__ import annotations

import json
import socket

import pytest

from research.cqrf.core import qurancom
from research.cqrf.core.qurancom import (
    MCPQuranClient, QuranComClient, UnsafeURLError, validate_url,
)

ALLOWED = [
    "https://api.quran.com/api/v4/chapters/2",
    "https://mcp.quran.ai/",
]

REJECTED = [
    "http://api.quran.com/api/v4/chapters/2",      # not https
    "https://evil.example.com/verses",             # not allow-listed
    "https://api.quran.com.evil.com/x",            # suffix trick
    "https://localhost/",                          # loopback name
    "https://127.0.0.1/",                          # loopback IP
    "https://10.0.0.1/",                           # private
    "https://192.168.1.10/",                       # private
    "https://169.254.169.254/latest/meta-data/",   # link-local (cloud metadata)
    "https://0.0.0.0/",                            # unspecified
    "https://api.quran.com:8080/x",                # non-443 port
    "file:///etc/passwd",                          # scheme
    "https://api.quran.com.localhost/",            # blocked suffix
]


@pytest.mark.parametrize("url", ALLOWED)
def test_validate_url_accepts_allowlisted_https(url):
    assert validate_url(url) == url


@pytest.mark.parametrize("url", REJECTED)
def test_validate_url_rejects(url):
    with pytest.raises(UnsafeURLError):
        validate_url(url)


def test_dns_rebinding_is_rejected(monkeypatch):
    """An allow-listed host that resolves to a private address must be refused."""
    def fake_getaddrinfo(host, port, **kw):
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("10.1.2.3", port))]
    monkeypatch.setattr(qurancom.socket, "getaddrinfo", fake_getaddrinfo)
    with pytest.raises(UnsafeURLError):
        validate_url("https://api.quran.com/api/v4/chapters/2", resolve=True)


def test_request_refuses_unsafe_url_before_sending(monkeypatch):
    """The guard runs before any socket is opened."""
    sent = []

    class Boom:
        def open(self, *a, **k):
            sent.append(a)
            raise AssertionError("opener must not be reached")

    monkeypatch.setattr(qurancom, "_OPENER", Boom())
    with pytest.raises(UnsafeURLError):
        qurancom._request("https://127.0.0.1/")
    assert sent == []


def test_redirects_are_refused():
    """A 3xx must not be followed (it could bounce off the allow-list)."""
    h = qurancom._RefuseRedirects()
    with pytest.raises(UnsafeURLError):
        h.redirect_request(None, None, 302, "Found", {}, "https://evil.example.com/")


def test_rest_client_caches_to_disk(tmp_path, monkeypatch):
    monkeypatch.setattr(qurancom, "_CACHE", tmp_path)
    calls = []

    def fake_request(url, *, data=None, headers=None):
        calls.append(url)
        assert url.startswith("https://api.quran.com/")
        return json.dumps({"verses": [{"verse_key": "2:1"}]}), {}

    monkeypatch.setattr(qurancom, "_request", fake_request)
    c = QuranComClient()
    first = c.verses(2)
    second = c.verses(2)                       # served from cache
    assert first == second == {"verses": [{"verse_key": "2:1"}]}
    assert len(calls) == 1
    assert (tmp_path / "verses_002.json").exists()


def test_rest_tafsir_default_is_ibn_kathir(tmp_path, monkeypatch):
    monkeypatch.setattr(qurancom, "_CACHE", tmp_path)
    seen = {}

    def fake_request(url, *, data=None, headers=None):
        seen["url"] = url
        return json.dumps({"tafsirs": []}), {}

    monkeypatch.setattr(qurancom, "_request", fake_request)
    QuranComClient().tafsir(2)
    assert "/tafsirs/169/by_chapter/2" in seen["url"]


def test_mcp_client_rejects_non_allowlisted_endpoint():
    with pytest.raises(UnsafeURLError):
        MCPQuranClient("http://mcp.quran.ai/")
    with pytest.raises(UnsafeURLError):
        MCPQuranClient("https://mcp.other.ai/")


def test_mcp_session_handshake_captures_session_id(monkeypatch):
    """initialize() must pick up mcp-session-id and reuse it on later calls."""
    captured = []

    def fake_request(url, *, data=None, headers=None):
        captured.append({"url": url, "headers": headers or {}, "body": json.loads(data)})
        # first call: server issues a session id
        hdrs = {"mcp-session-id": "sess-abc"} if len(captured) == 1 else {}
        body = ('event: message\ndata: {"jsonrpc":"2.0","id":1,'
                '"result":{"serverInfo":{"name":"quran"}}}\n\n')
        return body, hdrs

    monkeypatch.setattr(qurancom, "_request", fake_request)
    c = MCPQuranClient()
    init = c.initialize()
    assert c.session_id == "sess-abc"
    assert init["result"]["serverInfo"]["name"] == "quran"
    c.list_tools()
    assert captured[1]["headers"].get("mcp-session-id") == "sess-abc"
    assert captured[1]["body"]["method"] == "tools/list"


def test_morphology_parses_and_caches(tmp_path, monkeypatch):
    monkeypatch.setattr(qurancom, "_CACHE", tmp_path)
    payload = {"ayah_key": "2:2", "words": [
        {"position": 1, "text_simple": "ذلك", "root": None, "lemma": "ذلك"},
        {"position": 2, "text_simple": "الكتاب", "root": "كتب", "lemma": "كتاب"},
        {"position": 4, "text_simple": "ريب", "root": "ريب", "lemma": "ريب"},
        {"position": 8, "text_simple": "٢", "root": None},          # verse-end marker
    ]}
    calls = []

    def fake_call(self, tool, arguments):
        calls.append(tool)
        assert tool == "fetch_word_morphology"
        return {"result": {"structuredContent": payload, "isError": False}}

    monkeypatch.setattr(qurancom.MCPQuranClient, "call", fake_call)
    c = MCPQuranClient()
    m1 = c.morphology("2:2")
    m2 = c.morphology("2:2")                     # second call served from cache
    assert m1 == m2 == payload
    assert calls == ["fetch_word_morphology"]
    assert (tmp_path / "morph_2_2.json").exists()
    # digits excluded, order preserved, dedup applied
    assert MCPQuranClient.roots_from_morphology(payload) == ["كتب", "ريب"]


def test_morphology_reads_content_text_fallback(tmp_path, monkeypatch):
    """Some responses carry the payload as content[0].text instead of structuredContent."""
    monkeypatch.setattr(qurancom, "_CACHE", tmp_path)
    body = json.dumps({"ayah_key": "1:1", "words": [{"text_simple": "بسم", "root": "بسم"}]})

    monkeypatch.setattr(qurancom.MCPQuranClient, "call",
                        lambda s, t, a: {"result": {"content": [{"type": "text", "text": body}]}})
    m = MCPQuranClient().morphology("1:1")
    assert m["words"][0]["root"] == "بسم"

"""quran.com data sources: REST API v4 and the mcp.quran.ai MCP server.

Security posture (enforced, not optional):
  * HTTPS only; the host must be on an explicit allow-list;
  * loopback / private / link-local / reserved addresses are rejected, and the
    resolved addresses are re-checked at connect time (DNS-rebinding defence);
  * responses are cached to disk so the corpus build stays offline and reproducible.

Nothing here generates tafsir; it fetches text and citation material, cached.
"""
from __future__ import annotations

import ipaddress
import json
import re
import socket
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

_ALLOWED_HOSTS = frozenset({"api.quran.com", "mcp.quran.ai"})

_ATTR_QURANCOM = re.compile(r"/(\d+):(\d+)/tafsirs?/")        # quran.com/2:8/tafsirs/169
_ATTR_TAFSIRAPP = re.compile(r"/([a-z0-9-]+)/(\d+)/(\d+)\s*$")  # tafsir.app/kashaf/2/8


def attributed_verse(citation_url: Optional[str]) -> Optional[str]:
    """The verse the SOURCE attributes a span to, read from its own citation URL.

    Grouped-commentary works (al-Kashshāf, Ibn Kathīr) return one passage for a run
    of verses and identify it by the passage's first verse. Recording the *requested*
    verse as the locator therefore mis-attributes the span; this recovers the truth.
    Returns None when the URL names no verse.
    """
    if not citation_url:
        return None
    m = _ATTR_QURANCOM.search(citation_url)
    if m:
        return f"{m.group(1)}:{m.group(2)}"
    m = _ATTR_TAFSIRAPP.search(citation_url)
    if m:
        return f"{m.group(2)}:{m.group(3)}"
    return None

_BLOCKED_SUFFIXES = (".local", ".internal", ".localhost", ".home.arpa")
_CACHE = Path(__file__).resolve().parents[1] / "data" / "cache"
DEFAULT_TIMEOUT = 30
USER_AGENT = "cqrf/1.1 (+https://quran.com; research indexing)"


class UnsafeURLError(ValueError):
    """Raised when a URL is not https, not allow-listed, or resolves to a private address."""


def _ip_is_forbidden(ip: ipaddress._BaseAddress) -> bool:
    return (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved
            or ip.is_multicast or ip.is_unspecified)


def validate_url(url: str, *, resolve: bool = False) -> str:
    """Validate a URL against the allow-list and address rules; return it unchanged."""
    u = urlparse(url)
    if u.scheme != "https":
        raise UnsafeURLError(f"only https is permitted, got {u.scheme!r}")
    host = (u.hostname or "").lower()
    if not host:
        raise UnsafeURLError("missing host")
    if host not in _ALLOWED_HOSTS:
        raise UnsafeURLError(f"host {host!r} is not on the allow-list {sorted(_ALLOWED_HOSTS)}")
    if host in ("localhost",) or host.endswith(_BLOCKED_SUFFIXES):
        raise UnsafeURLError(f"blocked host {host!r}")
    if u.port not in (None, 443):
        raise UnsafeURLError(f"only port 443 is permitted, got {u.port}")
    try:                                     # IP-literal check (only if it IS an IP)
        ip = ipaddress.ip_address(host)
    except ValueError:
        ip = None                            # a hostname, not an IP literal
    if ip is not None and _ip_is_forbidden(ip):
        raise UnsafeURLError(f"forbidden address {host!r}")
    if resolve:                               # defence in depth at connect time
        for fam, _, _, _, sa in socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP):
            if _ip_is_forbidden(ipaddress.ip_address(sa[0])):
                raise UnsafeURLError(f"{host!r} resolves to a forbidden address {sa[0]}")
    return url


class _RefuseRedirects(urllib.request.HTTPRedirectHandler):
    """Refuse every redirect: a 3xx could bounce us off the allow-list."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D102
        raise UnsafeURLError(f"redirect to {newurl!r} refused (off allow-list)")


_OPENER = urllib.request.build_opener(_RefuseRedirects)


def _request(url: str, *, data: Optional[bytes] = None, headers: Optional[Dict[str, str]] = None
             ) -> tuple:
    """Perform one validated HTTPS request. Returns (body_text, response_headers).

    Validation happens before any socket is opened: https only, host on the
    allow-list, no loopback/private/link-local/reserved address as literal or
    as a resolved address (DNS-rebinding defence). Redirects are refused.
    """
    validate_url(url, resolve=True)
    merged = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if headers:
        merged.update(headers)          # caller headers win (MCP sets its own Accept)
    req = urllib.request.Request(url, data=data, method="POST" if data is not None else "GET",
                                 headers=merged)
    with _OPENER.open(req, timeout=DEFAULT_TIMEOUT) as resp:
        return resp.read().decode("utf-8", errors="replace"), dict(resp.headers.items())


# --------------------------------------------------------------------------
# REST API v4 (api.quran.com)
# --------------------------------------------------------------------------
API = "https://api.quran.com/api/v4"


def _cached(key: str, url: str, *, headers: Optional[Dict[str, str]] = None) -> Any:
    """Return cached JSON for ``key``, fetching and caching it if absent."""
    _CACHE.mkdir(parents=True, exist_ok=True)
    path = _CACHE / f"{key}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    body, _ = _request(url, headers=headers)
    obj = json.loads(body)
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
    return obj


class QuranComClient:
    """Thin, cached client over the public Quran.com REST API v4."""

    def chapter(self, surah: int) -> Dict[str, Any]:
        return _cached(f"chapter_{surah:03d}", f"{API}/chapters/{surah}?language=en")

    def chapters(self) -> Dict[str, Any]:
        """All 114 chapters in one call: name, revelation_place, verses_count."""
        return _cached("chapters_all", f"{API}/chapters?language=en")

    def verses(self, surah: int, *, words: bool = False) -> Dict[str, Any]:
        url = (f"{API}/verses/by_chapter/{surah}?per_page=300"
               + ("&words=true&word_fields=text_uthmani" if words else ""))
        return _cached(f"verses_{surah:03d}{'_words' if words else ''}", url)

    def verses_uthmani(self, surah: int) -> Dict[str, Any]:
        """The pinned provenance endpoint: one request per surah, Uthmani script."""
        return _cached(f"uthmani_{surah:03d}",
                       f"{API}/quran/verses/uthmani?chapter_number={surah}")

    def tafsir_ayah(self, verse_key: str, tafsir_id: int = 169) -> Dict[str, Any]:
        return _cached(f"tafsir_{tafsir_id}_{verse_key.replace(':', '_')}",
                       f"{API}/tafsirs/{tafsir_id}/by_ayah/{verse_key}")

    def tafsir(self, surah: int, tafsir_id: int = 169) -> Dict[str, Any]:
        """Ibn Kathir (Abridged) by default — cached; a citation source, not tafsir generation."""
        return _cached(f"tafsir_{tafsir_id}_{surah:03d}", f"{API}/tafsirs/{tafsir_id}/by_chapter/{surah}")


# --------------------------------------------------------------------------
# MCP server (mcp.quran.ai) — streamable HTTP with a session handshake
# --------------------------------------------------------------------------
MCP_URL = "https://mcp.quran.ai/"


class MCPQuranClient:
    """Minimal MCP client: initialize -> tools/list -> tools/call."""

    def __init__(self, url: str = MCP_URL) -> None:
        self.url = validate_url(url)
        self.session_id: Optional[str] = None

    def _post(self, body: Dict[str, Any]) -> Dict[str, Any]:
        headers = {"Content-Type": "application/json",
                   "Accept": "application/json, text/event-stream"}
        if self.session_id:
            headers["mcp-session-id"] = self.session_id
        raw, hdrs = _request(self.url, data=json.dumps(body).encode("utf-8"), headers=headers)
        for k, v in hdrs.items():
            if k.lower() == "mcp-session-id":
                self.session_id = v
        payload: Dict[str, Any] = {}
        for line in raw.splitlines():
            if line.startswith("data: "):
                payload = json.loads(line[6:])
                break
        if not payload and raw.strip().startswith("{"):
            payload = json.loads(raw)
        return payload

    def initialize(self) -> Dict[str, Any]:
        return self._post({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                           "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                                      "clientInfo": {"name": "cqrf", "version": "1.1.0"}}})

    def list_tools(self) -> Dict[str, Any]:
        if not self.session_id:
            self.initialize()
        return self._post({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})

    def call(self, tool: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        if not self.session_id:
            self.initialize()
        return self._post({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                           "params": {"name": tool, "arguments": arguments}})

    # -- morphology: available over MCP only (REST v4 does not expose root/lemma) --

    def _tool_json(self, tool: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Call a tool and return its structured payload (content[0].text as JSON)."""
        resp = self.call(tool, arguments)
        result = resp.get("result") or {}
        if result.get("structuredContent"):
            return result["structuredContent"]
        for c in result.get("content") or []:
            if c.get("type") == "text" and c.get("text", "").lstrip().startswith("{"):
                return json.loads(c["text"])
        return {}

    def morphology(self, ayah_key: str) -> Dict[str, Any]:
        """Word-level morphology for one verse — root, lemma, stem, POS. Cached.

        This is the verified morphology source: the REST v4 API carries neither
        root nor lemma, so the MCP surface is the only path to these fields.
        """
        _CACHE.mkdir(parents=True, exist_ok=True)
        path = _CACHE / f"morph_{ayah_key.replace(':', '_')}.json"
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        data = self._tool_json("fetch_word_morphology", {"ayah_key": ayah_key})
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return data

    @staticmethod
    def roots_from_morphology(morph: Dict[str, Any]) -> List[str]:
        """Distinct roots in a verse, in first-occurrence order (digits excluded)."""
        out: List[str] = []
        for w in morph.get("words", []):
            if str(w.get("text_simple", "")).strip().isdigit():
                continue                                   # verse-end marker, not a word
            r = w.get("root")
            if r and r not in out:
                out.append(r)
        return out

"""The tafsir.net MCP client: iʿrāb, gharīb, qirāʾāt and asbāb as structured data.

`mcp.tafsir.net` is a hosted MCP server exposing Islamic sciences per āyah. Verified live
(2026-10-12) and necessary because three of our largest gaps were retrieval gaps, not
absences in the tradition:

  irab         6,236 / 6,236   FULL — iʿrāb was `AppLICABLE` on every verse
  gharib_muyassar  5,084 / 6,236   gharīb was 179 of 6,236
  qiraat_abyari    2,343 / 6,236   qirāʾāt was 247 of 6,236
  wahidi_asbab       504 / 6,236   asbāb was 89

**What it corrected in our own data.** We recorded 2:2 as "no reader differs". The live
source returns variants for 2:2 (Warsh: *qaraʾa bi-l-taqlīl* …; Ḥamzah …). So our
`qiraat_variants_selected.json` was not merely sparse — it was **wrong on a verse we
reported**: absence of a record had been read as agreement. This module replaces that
reading with a retrieved one.

**Format honesty.** The qirāʾāt tool returns its own formatting: `qeraat_raw` with
`@`-delimited reader/reading pairs and `---{عند الوصل}---` context markers. We keep the raw
string *and* the parsed pairs, never the parse alone, so a consumer can check it.
"""
from __future__ import annotations

import json
import urllib.request
from typing import Any, Dict, List, Optional

URL = "https://mcp.tafsir.net/mcp"
ALLOWED_HOST = "mcp.tafsir.net"

# the science sources and their verified coverage (from list_science_sources)
SCIENCE_SOURCES = {
    "irab": {"name": "إعراب القرآن الكريم (الآيات)", "covered": 6236, "total": 6236,
             "fills": "irab"},
    "markaz_irab": {"name": "إعراب القرآن (مركز تفسير)", "covered": 6236, "total": 6236,
                    "fills": "irab"},
    "gharib_muyassar": {"name": "الميسر في غريب القرآن", "covered": 5084, "total": 6236,
                        "fills": "gharib"},
    "gharib_siraj": {"name": "السراج في بيان غريب القرآن", "covered": 3654, "total": 6236,
                     "fills": "gharib"},
    "qiraat_abyari": {"name": "الموسوعة القرآنية (القراءات)", "covered": 2343, "total": 6236,
                      "fills": "qiraat"},
    "wahidi_asbab": {"name": "أسباب النزول للواحدي", "covered": 504, "total": 6236,
                     "fills": "asbab"},
}


class TafsirNetError(RuntimeError):
    pass


def _validate(url: str) -> None:
    from urllib.parse import urlparse
    u = urlparse(url)
    if u.scheme != "https" or u.hostname != ALLOWED_HOST:
        raise TafsirNetError(f"refusing non-allowlisted URL: {url}")


class TafsirNetClient:
    """Minimal MCP client for mcp.tafsir.net (streamable HTTP, SSE-framed replies)."""

    def __init__(self, url: str = URL) -> None:
        _validate(url)
        self.url = url
        self._ready = False

    def _rpc(self, body: Dict[str, Any]) -> Dict[str, Any]:
        _validate(self.url)
        headers = {"Content-Type": "application/json",
                   "Accept": "application/json, text/event-stream"}
        req = urllib.request.Request(self.url, data=json.dumps(body).encode("utf-8"),
                                     headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=45) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
        for line in raw.splitlines():
            if line.startswith("data: "):
                return json.loads(line[6:])
        return json.loads(raw)

    def initialize(self) -> None:
        if self._ready:
            return
        self._rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                   "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                              "clientInfo": {"name": "cqrf", "version": "1.2"}}})
        self._ready = True

    def call_json(self, tool: str, args: Dict[str, Any]) -> Dict[str, Any]:
        self.initialize()
        r = self._rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                       "params": {"name": tool, "arguments": args}})
        res = r.get("result") or {}
        if res.get("isError"):
            raise TafsirNetError((res.get("content") or [{}])[0].get("text", "")[:300])
        txt = (res.get("content") or [{}])[0].get("text", "")
        try:
            return json.loads(txt)
        except (ValueError, TypeError):
            return {}

    # ---- the sciences -----------------------------------------------------
    def ayah(self, surah: int, ayah: int,
             include: Optional[List[str]] = None) -> Dict[str, Any]:
        """fetch_ayah with the requested sciences (irab, gharib, tajweed, …)."""
        return self.call_json("fetch_ayah", {"surah": surah, "ayah": ayah,
                                             "include": include or []})

    def irab(self, surah: int, ayah: int) -> Optional[str]:
        return self.ayah(surah, ayah, ["irab"]).get("irab")

    def gharib(self, surah: int, ayah: int) -> Optional[str]:
        return self.ayah(surah, ayah, ["gharib"]).get("gharib")

    def qiraat(self, surah: int, ayah: int) -> Dict[str, Any]:
        """get_qeraat_variants — raw string + parsed (reader, reading) pairs."""
        d = self.call_json("get_qeraat_variants", {"surah": surah, "ayah": ayah})
        entries = []
        for e in d.get("qeraat_entries") or []:
            pairs = [(v.get("reader"), v.get("reading"))
                     for v in (e.get("variants") or []) if v.get("reader")]
            entries.append({"wordNo": e.get("word_no"),
                            "raw": e.get("qeraat_raw"),
                            "pairs": pairs,
                            "context": e.get("context_note")})
        return {"surah": surah, "ayah": ayah, "entries": entries}

    def asbab(self, surah: int, ayah: int) -> Any:
        return self.call_json("fetch_nuzool_reason", {"surah": surah, "ayah": ayah})


# --------------------------------------------------------------------------
def readers_in(qiraat_doc: Dict[str, Any]) -> List[str]:
    """Distinct readers named in a qirāʾāt record, flattened across entries."""
    out: List[str] = []
    for e in qiraat_doc.get("entries") or []:
        for rd, _reading in e.get("pairs") or []:
            for part in str(rd).replace(" و", "|و").split("|"):
                p = part.strip()
                if p and p not in out and "باقي" not in p:
                    out.append(p)
    return out

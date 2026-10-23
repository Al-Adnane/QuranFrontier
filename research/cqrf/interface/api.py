"""A read-only HTTP API over the local stores. Standard library only; no network calls.

    python3 -m research.cqrf.tools.cqrf_cli serve --port 8765

Endpoints (JSON unless noted; `?text=0` drops commentary bodies, keeping locators):

    GET /verses/{s}:{a}                the layered record (core/layers.verse)
    GET /verses/{s}:{a}.jsonld         the same as JSON-LD (core/jsonld)
    GET /verses/{s}:{a}.html           the same as an Arabic-first, right-to-left page
    GET /surahs/{n}/verses             every record of a sūrah (text=0 by default)
    GET /surahs/{n}/fawasil            al-Dānī's counting record for the sūrah
    GET /concordance/roots/{root}      verse keys where a root occurs (Level 4, auxiliary)
    GET /state                         discipline_map.measured_state()
    GET /openapi.yaml                  the spec this server implements

It binds to 127.0.0.1 by default: it is a research tool, not a hosted service.
"""
from __future__ import annotations

import json
import re
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Tuple
from urllib.parse import parse_qs, unquote, urlparse

from research.cqrf.core import discipline_map, fawasil, jsonld, layers, render_ar

SPEC = Path(__file__).with_name("cqrf_openapi.yaml")


def roots_index(root: str) -> Any:
    con = sqlite3.connect(f"file:{layers.DB}?mode=ro", uri=True)
    try:
        rows = con.execute("SELECT DISTINCT surahNo, ayahNo FROM word_statistics WHERE root=? "
                           "ORDER BY surahNo, ayahNo", (root,)).fetchall()
    finally:
        con.close()
    return {"root": root, "verses": [f"{s}:{a}" for s, a in rows],
            "disclaimer": "Level 4 concordance: an occurrence list, not an interpretation"}


def route(path: str, query: dict) -> Tuple[int, str, Any]:
    text = query.get("text", ["1"])[0] not in ("0", "false")
    if m := re.fullmatch(r"/verses/(\d{1,3}):(\d{1,3})(\.jsonld|\.html)?", path):
        rec = layers.verse(int(m[1]), int(m[2]), include_text=text)
        if rec is None:
            return 404, "application/json", {"error": "verse not found"}
        if m[3] == ".jsonld":
            return 200, "application/ld+json", jsonld.verse_jsonld(rec)
        if m[3] == ".html":
            return 200, "text/html", render_ar.render_html(rec)
        return 200, "application/json", rec
    if m := re.fullmatch(r"/surahs/(\d{1,3})/verses", path):
        n = int(m[1])
        if not 1 <= n <= 114:
            return 404, "application/json", {"error": "surah not found"}
        text = query.get("text", ["0"])[0] not in ("0", "false")
        out, a = [], 1
        while (rec := layers.verse(n, a, include_text=text)) is not None:
            out.append(rec)
            a += 1
        return 200, "application/json", out
    if m := re.fullmatch(r"/surahs/(\d{1,3})/fawasil", path):
        n = int(m[1])
        if not 1 <= n <= 114:
            return 404, "application/json", {"error": "surah not found"}
        return 200, "application/json", {**fawasil.surah(n), "source": fawasil.SOURCE}
    if m := re.fullmatch(r"/concordance/roots/(.+)", path):
        return 200, "application/json", roots_index(m[1])
    if path == "/state":
        return 200, "application/json", discipline_map.measured_state()
    if path == "/openapi.yaml":
        return 200, "application/yaml", SPEC.read_text("utf-8")
    return 404, "application/json", {"error": "no such endpoint"}


class Handler(BaseHTTPRequestHandler):
    server_version = "CQRF/1.2"

    def do_GET(self) -> None:  # noqa: N802
        u = urlparse(self.path)
        try:
            code, ctype, body = route(unquote(u.path), parse_qs(u.query))
        except Exception as exc:  # a broken store must not take the server down
            code, ctype, body = 500, "application/json", {"error": str(exc)}
        data = body if isinstance(body, str) else json.dumps(body, ensure_ascii=False)
        raw = data.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", f"{ctype}; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, fmt: str, *args: Any) -> None:  # quiet by default
        pass


def serve(host: str = "127.0.0.1", port: int = 8765) -> None:
    httpd = ThreadingHTTPServer((host, port), Handler)
    print(f"CQRF API on http://{host}:{port}  (read-only, local stores)", flush=True)
    httpd.serve_forever()

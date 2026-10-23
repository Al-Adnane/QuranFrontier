"""The packaging layer: offline record, JSON-LD, HTTP routes, CLI."""
import json
import threading
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from research.cqrf.core import jsonld, layers
from research.cqrf.interface import api
from research.cqrf.tools import cqrf_cli

pytestmark = pytest.mark.skipif(not layers.DB.is_file(), reason="tafsircenter store absent")


def test_record_is_offline_and_ordered():
    rec = layers.verse(1, 4, include_text=False)
    assert rec["order"] == ["1_text", "2_tradition", "3_disciplines"]
    assert "NOT tafsir" in rec["disclaimer"]
    assert rec["3_disciplines"]["tawjih"]["status"] == "tawjih_present"
    assert all("text" not in e for e in rec["2_tradition"]["local"].values())


def test_unknown_verse_is_none_not_an_error():
    assert layers.verse(2, 287) is None
    assert layers.verse(115, 1) is None


def test_jsonld_has_a_context_and_null_verdicts():
    doc = jsonld.verse_jsonld(layers.verse(2, 49, include_text=False))
    assert doc["@context"]["prov"] == "http://www.w3.org/ns/prov#"
    assert doc["@id"] == "verse:2/49"
    assert all(c["cqrf:verdict"] is None for c in doc["computed"])
    muta = next(c for c in doc["computed"] if c["cqrf:layer"] == "mutashabih_lafzi")
    assert any(p["cqrf:with"]["@id"] == "verse:7/141" for p in muta["cqrf:pairs"])


def test_routes():
    assert api.route("/verses/2:999", {})[0] == 404
    code, ctype, body = api.route("/verses/1:1.jsonld", {"text": ["0"]})
    assert code == 200 and ctype == "application/ld+json" and "@context" in body
    code, _, body = api.route("/surahs/112/fawasil", {})
    assert code == 200 and body["source"]["work"] == "البيان في عد آي القرآن"
    assert api.route("/concordance/roots/صوم", {})[2]["verses"][0] == "2:183"
    assert api.route("/nope", {})[0] == 404


def test_server_answers_over_http():
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), api.Handler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    try:
        url = f"http://127.0.0.1:{httpd.server_port}/verses/112:1?text=0"
        body = json.loads(urllib.request.urlopen(url, timeout=30).read().decode())
        assert body["verseKey"] == "112:1"
    finally:
        httpd.shutdown()


def test_cli_verse(capsys):
    assert cqrf_cli.main(["verse", "112:3", "--no-text"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["3_disciplines"]["fawasil"]["verse"]["containsDisputedPosition"] is True

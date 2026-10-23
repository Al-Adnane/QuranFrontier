"""JSON-LD for a verse record: the same data as `layers.verse`, with a real @context.

`data/sample_cqrf.jsonld` used `@id`/`@type` without an `@context`, so no JSON-LD processor
could expand it. This module emits a self-contained context: CQRF terms live under a
project vocabulary; provenance uses W3C PROV (`prov:wasDerivedFrom`, `prov:wasAttributedTo`)
so each cited text says which work it came from; computed layers are typed
`cqrf:ComputedLayer` and carry `cqrf:verdict: null` explicitly.
"""
from __future__ import annotations

from typing import Any, Dict, List

VOCAB = "https://w3id.org/cqrf/vocab#"
CONTEXT: Dict[str, Any] = {
    "@vocab": VOCAB,
    "cqrf": VOCAB,
    "prov": "http://www.w3.org/ns/prov#",
    "schema": "https://schema.org/",
    "verse": "https://w3id.org/cqrf/verse/",
    "textUthmani": {"@id": "cqrf:textUthmani", "@language": "ar"},
    "text": {"@id": "schema:text", "@language": "ar"},
    "author": "schema:author",
    "work": "schema:isPartOf",
    "locator": {"@id": "schema:url", "@type": "@id"},
    "derivedFrom": {"@id": "prov:wasDerivedFrom", "@type": "@id"},
    "citations": {"@id": "cqrf:citation", "@container": "@set"},
    "computed": {"@id": "cqrf:computedLayer", "@container": "@set"},
}


def _citation(key: str, e: Dict[str, Any]) -> Dict[str, Any]:
    c: Dict[str, Any] = {"@type": ["cqrf:Citation", "prov:Entity"], "cqrf:sourceKey": key,
                         "author": e.get("author"), "work": e.get("work")}
    if e.get("locator"):
        c["locator"] = e["locator"]
    if e.get("printedPage"):
        c["cqrf:printedPage"] = e["printedPage"]
    if e.get("text"):
        c["text"] = e["text"]
    c["cqrf:chars"] = e.get("chars")
    return c


def verse_jsonld(rec: Dict[str, Any]) -> Dict[str, Any]:
    s, a = rec["verseKey"].split(":")
    trad = rec["2_tradition"]
    cites: List[Dict[str, Any]] = []
    for group in ("local", "tafsirApp"):
        for k, e in trad[group].items():
            cites.append(_citation(k, e))
    for k, e in trad["tafsirAppJson"].items():
        if e.get("status") == "present":
            cites.append(_citation(k, e))
    d = rec["3_disciplines"]
    taw = d["tawjih"]
    for n in taw["notes"]:
        cites.append({"@type": ["cqrf:Citation", "cqrf:Tawjih"], "cqrf:word": n["word"],
                      "text": n["tawjih"], "cqrf:sourceNote": n["source"]})
    computed = [
        {"@type": "cqrf:ComputedLayer", "cqrf:layer": "fawasil", "cqrf:verdict": None,
         "cqrf:fasilaWord": d["fawasil"]["verse"]["word"],
         "cqrf:fasilaLetter": d["fawasil"]["verse"]["letter"],
         "cqrf:countingSource": d["fawasil"]["source"],
         "cqrf:disputedHere": d["fawasil"]["disputedHere"]},
        {"@type": "cqrf:ComputedLayer", "cqrf:layer": "mutashabih_lafzi", "cqrf:verdict": None,
         "cqrf:pairs": [{"cqrf:with": {"@id": f"verse:{(p['b'] if p['a'] == rec['verseKey'] else p['a']).replace(':', '/')}"},
                         "cqrf:ratio": p["ratio"],
                         "cqrf:differenceTypes": sorted({x["type"] for x in p["differences"]})}
                        for p in d["mutashabihLafzi"]["pairs"]]},
        {"@type": "cqrf:ComputedLayer", "cqrf:layer": "usul_form_signals", "cqrf:verdict": None,
         "cqrf:signals": [{"cqrf:signal": x["signal"], "cqrf:category": x["category"],
                           "cqrf:word": x.get("word")} for x in d["usulFormSignals"]["signals"]]},
    ]
    return {
        "@context": CONTEXT,
        "@id": f"verse:{s}/{a}",
        "@type": "cqrf:VerseRecord",
        "cqrf:verseKey": rec["verseKey"],
        "cqrf:disclaimer": rec["disclaimer"],
        "textUthmani": rec["1_text"]["textUthmani"],
        "derivedFrom": "https://w3id.org/cqrf/source/quran_tafsircenter.db",
        "citations": cites,
        "computed": computed,
    }

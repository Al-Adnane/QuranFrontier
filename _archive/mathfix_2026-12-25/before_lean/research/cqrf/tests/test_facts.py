"""Documented headlines are claims: recomputed from an artefact, and quoted verbatim.

The failure this prevents has happened twice in this repo: a figure in prose (a tier total
summing two different units) that no code produced a second time, and a coverage map that
reported `declared_only` while the records sat on disk. `facts.check()` recomputes every
figure and asserts the quoting documents still contain it.
"""
from __future__ import annotations

import json

import pytest

from research.cqrf.core import facts as F


def test_numbers_json_is_current_and_documents_quote_it():
    r = F.check()
    assert r["ok"], r
    assert r["stale"] == []
    assert r["missingInDocs"] == []


def test_every_fact_names_its_producer_and_artefact():
    doc = json.loads(F.OUT.read_text("utf-8"))
    for fid, f in doc["facts"].items():
        assert f["producer"], fid
        assert f["artefact"], fid
        assert f["unit"], fid


def test_corpus_totals_agree_on_two_independent_paths():
    """A parse and a byte scan must give the same span count; text length and the store's
    own `chars` field must give the same character count."""
    i = F.collect()["independent"]
    assert i["agree"] is True
    assert i["spans.parse"] == i["spans.scan"]
    assert i["characters.len"] == i["characters.declared"]


def test_spans_by_scan_is_a_real_second_path():
    """Guard against the scan silently returning zero (e.g. after a store move)."""
    assert F.spans_by_scan() > 0


@pytest.mark.parametrize("fid", ["tafsir.spans", "tafsir.characters", "waqf.resolved",
                                 "classical.records", "naskh.rows"])
def test_headline_fact_is_present(fid):
    live = F.collect()["facts"][fid]
    assert live["state"] == "present", live
    assert isinstance(live["value"], int) and live["value"] > 0, live


def test_store_manifest_matches_disk():
    """Every present store is byte-identical to its recorded digest, with no added files.

    An absent store (a missing download) is listed in `absent` and does not fail the gate —
    see `tools/store_manifest.py`. That is the `sha256sum -c` stage of the verification
    protocol, applied to the corpus instead of the Lean archive.
    """
    from research.cqrf.tools import store_manifest as SM

    r = SM.verify()
    assert r["ok"], [s for s in r["stores"] if not s["ok"]]
    assert isinstance(r["absent"], list)
    for s in r["stores"]:
        assert "present" in s and "absent" in s

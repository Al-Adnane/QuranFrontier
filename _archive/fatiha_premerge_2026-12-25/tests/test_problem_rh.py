"""The number-theory map and the RH probes: controls first, claims second.

Two things are tested here. The map's *types* — every edge is one of five allowed kinds, every
`implies` edge names a source, and the three `no_known_relation` edges are present so the graph
cannot be read as more connected than it is. And the RH probes' *controls*: the Mertens and
π tables must match published values, because a probe that cannot detect a wrong table cannot
detect anything.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from research.cqrf.problems.number_theory import domain as D
from research.cqrf.problems.number_theory import rh as R

mpmath = pytest.importorskip("mpmath")


# ---- the map -----------------------------------------------------------------
def test_every_edge_uses_the_closed_vocabulary():
    for e in D.EDGES:
        assert e["kind"] in D.RELATION_KINDS, e
        assert e["source"], e
        assert e["from"] in {n["id"] for n in D.NODES}, e
        assert e["to"] in {n["id"] for n in D.NODES}, e


def test_implications_name_a_theorem():
    for e in D.EDGES:
        if e["kind"] in ("implies", "equivalent"):
            assert len(e["source"]) > 20, e
            assert e["note"], e


def test_the_unconnected_edges_are_explicit():
    """ABC, Erdős–Straus, odd perfect and Collatz share a field with RH and nothing more;
    the map says so rather than omitting them."""
    unrelated = {e["from"] for e in D.EDGES if e["kind"] == "no_known_relation"}
    assert {"ABC", "ERDOS_STRAUS", "ODD_PERFECT", "COLLATZ"} <= unrelated


def test_the_domain_covers_every_number_theory_problem_in_the_ledger():
    from research.cqrf.core.open_problem_ledger import PROBLEMS
    in_ledger = {p["id"] for p in PROBLEMS
                 if p["field"].startswith("number theory") or p["field"] == "arithmetic geometry"}
    assert in_ledger <= {n["id"] for n in D.NODES} | {"BSD"}, in_ledger


def test_readme_mentions_every_node():
    """The human page and the data must not drift apart."""
    readme = (Path(__file__).resolve().parents[1] / "problems" / "number_theory" / "README.md")
    text = readme.read_text("utf-8").casefold()
    for node in D.NODES:
        label = node["label"].split()[0].rstrip(",").casefold()
        assert node["id"].casefold() in text or label in text, node["id"]


# ---- the probes --------------------------------------------------------------
def test_zeta_identities_hold():
    r = R.zeta_identities()
    assert r["available"] and r["allOk"], r


def test_first_ten_zeros_are_on_the_line_and_match_the_tables():
    r = R.zeros(10)
    assert r["allOnLine"] is True
    assert r["maxError"] < 1e-14, "agreement should be at the published tables' precision"
    assert r["maxResidual"] < 1e-20, "the refined root should satisfy ζ = 0 to precision"


def test_mertens_matches_the_published_values():
    r = R.mertens(200_000)
    assert r["controlOk"] is True, r["atPowersOfTen"]
    assert r["atPowersOfTen"]["100000"] == -48
    assert r["atPowersOfTen"]["10000"] == -23


def test_prime_counts_match_the_published_values():
    r = R.prime_counting(200_000)
    assert r["controlOk"] is True
    assert r["atPowersOfTen"]["100000"] == 9_592


def test_li_minus_pi_has_the_pnt_sign_at_the_checked_points():
    r = R.prime_counting(10_000)
    for x, row in r["againstLi"].items():
        assert row["liMinusPi"] > 0, x


def test_every_probe_states_its_scope():
    doc = R.build(limit=10_000)
    for name, probe in doc["probes"].items():
        assert probe["establishes"], name
        assert probe["doesNotEstablish"], name
        assert probe["establishes"] != probe["doesNotEstablish"], name


def test_no_probe_claims_the_hypothesis():
    doc = R.build(limit=10_000)
    for name, probe in doc["probes"].items():
        text = (probe["establishes"] + " " + probe["doesNotEstablish"]).lower()
        assert "proves rh" not in text and "rh holds" not in text, name


def test_receipt_is_current():
    if not R.OUT.exists():
        pytest.skip("receipt not written; run --write")
    r = R.check()
    assert r["ok"], r


def test_written_receipt_keeps_the_alpoge_claim_unverified():
    """The receipt must not drift into treating the announcement as a proof."""
    import json
    doc = json.loads(R.OUT.read_text("utf-8"))
    assert doc["status"] == "CLAIMED_UNVERIFIED"
    assert doc["formalStatement"] is None
    assert "arXiv:2610.08144" in doc["formalisationGap"]
    assert not re.search(r"\b(proved|verified)\b(?!\s*:)", doc["probes"]["zeros"]["establishes"])


def test_receipt_pins_the_map():
    """The map is part of the receipt: a drifted edge would change the digest."""
    import hashlib
    import json
    doc = json.loads(R.OUT.read_text("utf-8"))
    assert doc["map"]["digest"] == D.digest()
    tampered = {"nodes": D.NODES, "edges": D.EDGES[:-1]}
    h = hashlib.sha256(json.dumps(tampered, sort_keys=True, ensure_ascii=False)
                       .encode()).hexdigest()
    assert h != D.digest(), "dropping an edge must change the map digest"

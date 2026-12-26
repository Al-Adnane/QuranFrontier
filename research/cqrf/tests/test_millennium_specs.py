"""The Millennium folder: seven dossier specs derived from the ledger and validated.

`SPEC.md` is the contract; these tests pin the set, the derivation, the validation and
the digest/receipt behaviour without duplicating the ledger's own statements.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from research.cqrf.core import open_problem_ledger as L
from research.cqrf.problems.millennium import millennium as M


def test_seven_ids_are_the_clay_problems_in_order():
    assert M.SEVEN == ("PNP", "HODGE", "RH", "BSD", "YM", "NS", "POINCARE")
    led = {p["id"] for p in L.PROBLEMS}
    for pid in M.SEVEN:
        assert pid in led, pid
    # the smooth 4-dimensional Poincaré is a separate OPEN ledger row, not one of the seven
    assert "SMOOTH_POINCARE4" in led and "SMOOTH_POINCARE4" not in M.SEVEN


def test_every_dossier_is_derived_from_the_ledger():
    led = {p["id"]: p for p in L.PROBLEMS}
    for pid in M.SEVEN:
        d = M.dossier(pid)
        p = led[pid]
        assert d["id"] == pid
        assert d["statement"] == p["statement"]
        assert d["status"] == p["status"]
        assert d["statusBasis"] == p["statusBasis"]
        assert d["sources"] == p["sources"]
        assert d["specPresent"] is True
        assert (M.ROOT / d["specFile"]).is_file()


def test_domain_folders_and_maps_are_recorded_honestly():
    pnp = M.dossier("PNP")
    assert pnp["domainFolder"] == "research/cqrf/problems/complexity/"
    assert pnp["domainMap"]["nodeInMap"] is True
    assert pnp["domainMap"]["nodes"] == 12 and pnp["domainMap"]["edges"] == 14
    assert len(pnp["probes"]) == 6
    for pid in ("NS", "HODGE", "POINCARE"):
        d = M.dossier(pid)
        assert d["domainFolder"] is None, pid
        assert d["receipt"] is None and d["probes"] == []
    # NS and HODGE exist as nodes of another folder's map; POINCARE does not
    from research.cqrf.problems.mathematical_physics import domain as mp
    ids = {n["id"] for n in mp.NODES}
    assert {"NS_REGULARITY", "HODGE"} <= ids and "POINCARE" not in ids


def test_validation_is_clean():
    assert M.validate() == []


def test_every_spec_has_the_required_headings_and_statement():
    led = {p["id"]: p for p in L.PROBLEMS}
    for pid in M.SEVEN:
        text = (M.SPECS / f"{pid}.md").read_text("utf-8")
        for h in M.REQUIRED_HEADINGS:
            assert h in text, f"{pid}: {h}"
        assert led[pid]["statement"].rstrip(".") in text, pid


def test_digest_is_stable_and_detects_drift():
    a, b = M.build(), M.build()
    assert a["digest"] == b["digest"]
    hashed = {k: v for k, v in a.items() if k not in ("digest", "generatedAt")}
    assert hashlib.sha256(json.dumps(hashed, sort_keys=True, ensure_ascii=False)
                          .encode()).hexdigest() == a["digest"]
    changed = json.loads(json.dumps(hashed))
    changed["problems"][0]["status"] = "OPEN" if changed["problems"][0]["status"] != "OPEN" else "X"
    assert hashlib.sha256(json.dumps(changed, sort_keys=True, ensure_ascii=False)
                          .encode()).hexdigest() != a["digest"]


def test_receipt_is_current_or_absent():
    if not M.OUT.exists():
        pytest.skip("millennium receipt not written; run --write")
    r = M.check()
    assert r["ok"] is True and r["drift"] == [] and r["errors"] == []


def test_unknown_id_is_not_a_dossier():
    with pytest.raises(KeyError):
        M.dossier("NOT_A_PROBLEM")

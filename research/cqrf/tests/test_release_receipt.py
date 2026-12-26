"""The release receipt: three gates, one artefact, and a digest over the body.

The composition is tested with stubs so a red receipt can be attributed to the gate that
failed. One slow test runs the real thing end to end.
"""
from __future__ import annotations

import json

import pytest

from research.cqrf.tools import release_receipt as R


def _stub(monkeypatch, *, stores_ok=True, absent=(), figures_ok=True, lean_ok=True,
          independent=True, problems_ok=True, rh_ok=True, pnp_ok=True):
    monkeypatch.setattr(R.store_manifest, "verify", lambda: {
        "ok": stores_ok, "absent": list(absent),
        "stores": [{"id": "tafsir_app", "ok": stores_ok, "present": True, "files": 912,
                    "landed": 912, "missing": 0, "changed": 0, "added": 0}]})
    monkeypatch.setattr(R.facts, "check", lambda: {
        "ok": figures_ok, "stale": [] if figures_ok else [{"id": "tafsir.spans"}],
        "missingInDocs": [], "independentPathsAgree": independent})
    monkeypatch.setattr(R.open_problem_ledger, "check", lambda: {
        "ok": problems_ok, "changedProblems": [], "staleProbes": [],
        "digest": "0" * 64})
    monkeypatch.setattr(R.problem_rh, "check", lambda: {
        "ok": rh_ok, "drift": [] if rh_ok else ["mertens"], "digest": "1" * 64})
    monkeypatch.setattr(R.problem_pnp, "check", lambda: {
        "ok": pnp_ok, "drift": [] if pnp_ok else ["map"], "digest": "2" * 64})
    monkeypatch.setattr(R, "_lean", lambda fresh: {"available": True, "ok": lean_ok,
                                                   "declarations": 53})


def test_ok_requires_all_three_gates(monkeypatch):
    _stub(monkeypatch)
    assert R.build()["ok"] is True

    _stub(monkeypatch, stores_ok=False)
    assert R.build()["ok"] is False

    _stub(monkeypatch, figures_ok=False)
    assert R.build()["ok"] is False

    _stub(monkeypatch, lean_ok=False)
    assert R.build()["ok"] is False

    _stub(monkeypatch, problems_ok=False)
    assert R.build()["ok"] is False

    _stub(monkeypatch, rh_ok=False)
    assert R.build()["ok"] is False

    _stub(monkeypatch, pnp_ok=False)
    assert R.build()["ok"] is False


def test_absent_store_does_not_fail_the_receipt(monkeypatch):
    """A missing download is recorded, not failed: it is not a property of the code."""
    _stub(monkeypatch, stores_ok=True, absent=["tafsircenter_db"])
    doc = R.build()
    assert doc["ok"] is True
    assert doc["stores"]["absent"] == ["tafsircenter_db"]


def test_digest_is_stable_and_excludes_the_timestamp(monkeypatch):
    _stub(monkeypatch)
    a, b = R.build(), R.build()
    assert a["digest"] == b["digest"], "generatedAt must not enter the digest"
    assert len(a["digest"]) == 64


def test_receipt_names_the_commit_and_toolchain(monkeypatch):
    _stub(monkeypatch)
    doc = R.build()
    assert "commit" in doc["git"] and "dirty" in doc["git"]
    assert doc["lean"]["declarations"] == 53


@pytest.mark.slow
def test_real_receipt_passes():
    doc = R.build()
    assert doc["ok"], json.dumps({"stores": doc["stores"]["ok"],
                                  "figures": doc["figures"], "lean": doc["lean"]},
                                 ensure_ascii=False)[:2000]

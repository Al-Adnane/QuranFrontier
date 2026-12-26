"""The autonomous runner: one call produces a receipted, guarded verse record.

`online=False` is the deterministic path (no network); `online=True` is the full agentic
fetch. The tests pin the shape, the coverage arithmetic, the determinism and the guardrail
check — they do not depend on the network.
"""
from __future__ import annotations

import pytest

from research.cqrf.agent import autonomy as A
from research.cqrf.core.model import DISCIPLINES


def test_offline_run_is_complete_and_guarded():
    r = A.run(2, 60, online=False)
    assert r["generated"] is False
    assert r["stages"] and len(r["stages"]) == 7
    assert r["guardrailsOk"] is True and r["guardrailViolations"] == []
    assert r["coverage"]["total"] == len(DISCIPLINES) == 47
    assert r["coverage"]["coveredCount"] >= 1
    assert (r["coverage"]["coveredCount"] + r["coverage"]["missingCount"]
            == r["coverage"]["total"])
    assert "fawasil" in r["layersKeys"] and "ext" in r["layersKeys"]
    assert len(r["receipt"]["digest"]) == 64 and r["receipt"]["algorithm"] == "sha256"


def test_offline_run_is_deterministic():
    a = A.run(2, 60, online=False)
    b = A.run(2, 60, online=False)
    assert a["receipt"]["digest"] == b["receipt"]["digest"]


def test_network_fetch_is_not_invoked_offline(monkeypatch):
    """Evidence must not call the network when online=False."""
    import research.cqrf.core.record_layers as RL

    calls = {"n": 0}

    def boom(*a, **k):
        calls["n"] += 1
        raise AssertionError("network path reached while offline")

    monkeypatch.setattr(RL, "evidence_from_fetch", boom)
    monkeypatch.setattr(RL, "fetch_verse", boom)
    r = A.run(2, 60, online=False)
    assert r["guardrailsOk"] is True and calls["n"] == 0


def test_cli_usage_without_args_returns_2():
    assert A.main([]) == 2

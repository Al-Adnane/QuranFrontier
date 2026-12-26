"""The open-problem ledger: statements are not proofs, and bounded search is refutation-only.

These tests exist to keep the three grades apart. A status may say "claimed, unverified"; a
probe may say "no counterexample ≤ N"; neither may drift into "solved". The negative controls
matter as much as the positive ones — a probe that cannot fail is a rubber stamp.
"""
from __future__ import annotations

import json
import re

import pytest

from research.cqrf.core import open_problem_ledger as L


def test_every_problem_has_a_known_status():
    for p in L.PROBLEMS:
        assert p["status"] in L.STATUSES, p["id"]
        assert p["statement"] and p["statusBasis"], p["id"]


def test_no_problem_claims_a_solution_except_the_literature_cases():
    solved = {p["id"] for p in L.PROBLEMS if p["status"] == L.RESOLVED}
    assert solved == {"POINCARE", "WEAK_GOLDBACH"}, solved
    for p in L.PROBLEMS:
        if p["status"] != L.RESOLVED:
            assert "solved" not in p["statement"].lower()


def test_unverified_claims_are_labelled_as_claims():
    by = {p["id"]: p for p in L.PROBLEMS}
    assert by["RH"]["status"] == L.CLAIMED_UNVERIFIED
    assert "receipt" in by["RH"]["statusBasis"].lower()
    assert by["NS"]["status"] == L.ACTIVE_AT_CLAY
    assert "arxiv" in by["NS"]["statusBasis"].lower()


def test_a_problem_without_a_statement_says_why():
    """The autoformalisation failure mode: never a proxy standing in for the real statement."""
    for p in L.PROBLEMS:
        if p["formalStatement"] is None:
            assert p["formalisationGap"], p["id"]
    rh = next(p for p in L.PROBLEMS if p["id"] == "RH")
    assert "zeta" in rh["formalisationGap"]


def test_probes_state_their_own_scope():
    doc = L.build(limit=20_000)
    markers = ("universal", "infinitude", "asymptotic", "theorem", "proved", "conjecture")
    for name, probe in doc["probes"].items():
        assert probe["establishes"], name
        assert probe["doesNotEstablish"], name
        assert probe["establishes"] != probe["doesNotEstablish"], name
        assert any(m in probe["doesNotEstablish"].lower() for m in markers), (name, probe)


def test_collatz_known_trajectory():
    assert L.collatz_steps(27) == 111
    assert L.collatz_steps(1) == 0


def test_collatz_probe_reaches_the_known_record_below_200k():
    r = L.collatz(200_000)
    assert r["allReachOne"] is True
    assert r["longestTrajectory"] == {"n": 156_159, "steps": 382}


def test_goldbach_witnesses():
    assert L.goldbach_witness(4) == (2, 2)
    assert L.goldbach_witness(6) == (3, 3)
    assert L.goldbach_witness(100) == (3, 97)


def test_a_finite_probe_can_refute_a_universal_claim():
    """The asymmetry, demonstrated: a false universal statement dies on finite data while a
    true one survives finite data and is still unproved by it."""
    false_claim = all(L.collatz_steps(n) <= 100 for n in range(1, 200))
    assert false_claim is False, "27 needs 111 steps; a <=100 claim must be refuted"
    surviving = all(L.collatz_steps(n) < 10_000 for n in range(1, 2_000))
    assert surviving is True


def test_twins_probe_counts_and_bounds():
    r = L.twins(100_000)
    assert r["pairsFound"] > 1_000
    assert r["lastPair"][1] < 100_000


def test_erdos_straus_solves_every_small_case():
    r = L.erdos_straus(500)
    assert r["allSolved"] is True and r["firstFailure"] is None
    a, b, c = r["example"]["abc"]
    n = r["example"]["n"]
    assert abs(1 / a + 1 / b + 1 / c - 4 / n) < 1e-12


def test_odd_perfect_positive_control_fires():
    """An empty odd list means nothing unless even perfect numbers appear — the control that
    caught the first sieve, which added each number to itself."""
    r = L.odd_perfect(10_000)
    assert r["evenControl"] == [6, 28, 496]
    assert r["controlOk"] is True
    assert r["oddFound"] == []


def test_abc_records_are_quality_measurements_not_claims():
    r = L.abc_records(100)
    assert r["checked"] > 0 and r["best"] and r["best"]["q"] > 1
    assert "asymptotic" in r["doesNotEstablish"]


def test_weak_goldbach_confirms_instances_of_a_proved_theorem():
    r = L.weak_goldbach(500)
    assert r["allThree"] is True
    assert "proved" in r["doesNotEstablish"].lower()


def test_matrix_covers_every_problem_and_mode():
    doc = L.build(limit=2_000)
    for p in doc["problems"]:
        row = doc["matrix"][p["id"]]
        assert set(row) == set(L.MODES), p["id"]
        for mode, cell in row.items():
            assert cell["state"] in ("done", "refused"), (p["id"], mode)
            if cell["state"] == "done":
                assert cell["result"], (p["id"], mode)
            else:
                assert cell["reason"], (p["id"], mode)
                assert len(cell["reason"]) > 20, (p["id"], mode)


def test_matrix_marks_claims_as_missing_a_receipt():
    m = L.matrix()
    assert m["RH"]["claim_audit"]["state"] == "done"
    assert "receipt" in m["RH"]["claim_audit"]["result"]
    assert m["NS"]["claim_audit"]["state"] == "done"
    # no claim on record elsewhere, so the audit is refused, not silently "passed"
    assert m["PNP"]["claim_audit"]["state"] == "refused"


def test_matrix_refuses_refutation_without_an_enumerable_counterexample():
    m = L.matrix()
    for pid in ("RH", "PNP", "HODGE", "NS", "CH", "SMOOTH_POINCARE4"):
        assert m[pid]["refute_bounded"]["state"] == "refused", pid
        assert "counterexample" in m[pid]["refute_bounded"]["reason"].lower(), pid


def test_matrix_done_cells_are_only_where_the_framework_really_has_something():
    m = L.matrix()
    assert m["COLLATZ"]["refute_bounded"] == {"state": "done", "result": "probe:collatz"}
    assert m["WEAK_GOLDBACH"]["confirm_bounded"] == {
        "state": "done", "result": "probe:weak_goldbach"}
    assert m["POINCARE"]["confirm_bounded"]["state"] == "refused"


def test_lean_statements_file_is_statements_only():
    src = L.LEAN.read_text("utf-8")
    body = re.sub(r"/-.*?-/", "", src, flags=re.S)
    body = re.sub(r"--[^\n]*", "", body)
    for name in ("Collatz", "Goldbach", "TwinPrimes"):
        assert f"def {name} : Prop" in body, name
    assert "sorry" not in body
    assert not re.search(r"^\s*(theorem|axiom)\s", body, re.M), "statements, not claims"


def test_ledger_on_disk_is_current():
    if not L.OUT.exists():
        pytest.skip("ledger not written; run python3 -m research.cqrf.core.open_problem_ledger --write")
    r = L.check()
    assert r["ok"], r

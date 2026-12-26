"""The complexity map and the P-vs-NP probes: controls first, claims second.

The probes check *proved ingredients* — solver correctness, a reduction, a witness relation,
the classical half of Shor — and the tests are written so each ingredient can fail: the DPLL
solver is compared against exhaustive search, the corrupted graph witness must be rejected,
and every claimed factor must divide its n.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from research.cqrf.problems.complexity import domain as D
from research.cqrf.problems.complexity import pnp as P


# ---- the map -----------------------------------------------------------------
def test_every_edge_uses_the_closed_vocabulary():
    ids = {n["id"] for n in D.NODES}
    for e in D.EDGES:
        assert e["kind"] in D.RELATION_KINDS, e
        assert e["source"] and e["note"], e
        assert e["from"] in ids and e["to"] in ids, e


def test_implications_name_a_theorem():
    for e in D.EDGES:
        if e["kind"] in ("implies", "equivalent"):
            assert len(e["source"]) > 20, e


def test_hypotheses_point_at_pnp_not_away():
    """ETH and UGC imply P≠NP; the map must not reverse the arrows."""
    edges = {(e["from"], e["to"]): e["kind"] for e in D.EDGES}
    assert edges[("ETH", "PNP")] == "implies"
    assert edges[("UGC", "PNP")] == "implies"
    assert ("PNP", "ETH") not in edges


def test_the_over_read_results_are_explicitly_unconnected():
    unrelated = {e["from"] for e in D.EDGES if e["kind"] == "no_known_relation"}
    assert {"BQP_BPP", "PARITY_AC0"} <= unrelated


def test_the_domain_covers_the_ledger_entry():
    from research.cqrf.core.open_problem_ledger import PROBLEMS
    in_ledger = {p["id"] for p in PROBLEMS if p["field"] == "complexity theory"}
    assert in_ledger <= {n["id"] for n in D.NODES}, in_ledger


def test_readme_mentions_every_node():
    readme = Path(__file__).resolve().parents[1] / "problems" / "complexity" / "README.md"
    text = readme.read_text("utf-8").casefold()
    for node in D.NODES:
        label = node["label"].split()[0].rstrip(",").casefold()
        assert node["id"].casefold() in text or label in text, node["id"]


# ---- the probes --------------------------------------------------------------
def test_dpll_agrees_on_fixed_instances():
    sat = [(1, 2, 3), (-1, -2)]
    unsat = [(1,), (-1,)]
    assert P.dpll(sat) is True and P.sat_bruteforce(sat, 3) is True
    assert P.dpll(unsat) is False and P.sat_bruteforce(unsat, 1) is False


def test_dpll_and_bruteforce_agree_on_random_instances():
    r = P.sat_vs_bruteforce(trials=60)
    assert r["agree"] == r["trials"], r


def test_cook_levin_reduction_preserves_satisfiability():
    r = P.cook_levin(trials=25)
    assert r["agree"] == r["trials"], r
    cnf = [(1, 2, 3), (-1, -2)]
    g = P.to_clique(cnf)
    assert P.has_clique(g["vertices"], g["edges"], g["k"]) is True


def test_gi_witness_is_accepted_and_corruption_is_rejected():
    import random
    rng = random.Random(5)
    n = 8
    g = P._random_graph(rng, n, 0.45)
    perm = list(range(n))
    rng.shuffle(perm)
    h = P._relabel(n, g, perm)
    assert P._is_valid_witness(n, g, h, perm) is True
    bad = perm[:]
    bad[0], bad[1] = bad[1], bad[0]
    # a swapped permutation is only invalid if the graphs actually distinguish the two
    if P._relabel(n, g, bad) != h:
        assert P._is_valid_witness(n, g, h, bad) is False


def test_shor_reduction_factors_every_target():
    r = P.shor_reduction()
    assert r["factored"] == len(P.SHOR_TARGETS), r["rows"]
    for row in r["rows"]:
        assert row["factor"] and row["n"] % row["factor"] == 0, row


def test_shor_reduction_knows_its_scope():
    r = P.shor_reduction()
    assert "BQP" in r["doesNotEstablish"] and "P vs NP" in r["doesNotEstablish"]


def test_every_probe_states_its_scope():
    doc = P.build()
    for name, probe in doc["probes"].items():
        assert probe["establishes"] and probe["doesNotEstablish"], name
        assert probe["establishes"] != probe["doesNotEstablish"], name


def test_no_probe_claims_to_settle_the_question():
    doc = P.build()
    for name, probe in doc["probes"].items():
        text = (probe["establishes"] + " " + probe["doesNotEstablish"]).lower()
        assert "p = np" not in text and "p ≠ np" not in text and "settles" not in text, name


def test_receipt_is_current():
    if not P.OUT.exists():
        pytest.skip("receipt not written; run --write")
    r = P.check()
    assert r["ok"], r


def test_receipt_pins_the_map():
    """The map is part of the receipt: a drifted edge would change the digest."""
    import hashlib
    import json
    doc = json.loads(P.OUT.read_text("utf-8"))
    assert doc["map"]["digest"] == D.digest()
    tampered = {"nodes": D.NODES, "edges": D.EDGES[:-1]}
    h = hashlib.sha256(json.dumps(tampered, sort_keys=True, ensure_ascii=False)
                       .encode()).hexdigest()
    assert h != D.digest(), "dropping an edge must change the map digest"


def test_proof_strategy_dispute_grounded():
    """With the barrier theorems admitted, no proof-strategy node survives; with them
    unmodeled (not admitted), both strategies reappear in the grounded extension."""
    r = P.proof_strategy_dispute()
    assert r["techniquesInGrounded"] == []
    assert r["grounded"] == ["AW", "BGS", "CL", "PARITY", "RR"]
    assert r["techniquesInGroundedWhenUnmodeled"] == ["CIRCUIT", "DIAG"]
    assert r["preferredCount"] == 1 and r["stableCount"] == 1


def test_ars_confluence_is_by_construction():
    """Static saturation is order-independent on every 3-element fixture (72 systems),
    and the model's own state-dependent counterexample shows the only route to
    order-dependence."""
    r = P.ars_confluence()
    assert r["systemsChecked"] == 72
    assert r["nonconfluent"] == 0
    assert r["dynamicNormalForms"] == 2
    assert r["dynamicStatus"].startswith("STATE_DEPENDENT_NOT_CONFLUENT")

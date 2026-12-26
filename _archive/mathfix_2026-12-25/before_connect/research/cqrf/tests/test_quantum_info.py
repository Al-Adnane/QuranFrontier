"""The quantum-information layer: real mathematics, no physical claim.

The tests that matter here are (a) that the layer is NON-TRIVIAL — its von Neumann
entropy must differ from the Shannon letter entropy, or it adds nothing — and (b) that
its checks can fail, so they are not rubber stamps.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from research.cqrf.core import quantum_info as qi

DATA = Path(__file__).resolve().parents[1] / "data"
V = "ذَٰلِكَ ٱلْكِتَـٰبُ لَا رَيْبَ ۛ فِيهِ ۛ هُدًى لِّلْمُتَّقِينَ"


def test_density_matrix_is_a_valid_state():
    rho = qi.density_matrix(V)
    assert rho.shape == (28, 28)
    assert abs(float(np.trace(rho)) - 1.0) < 1e-9            # unit trace
    ev = np.linalg.eigvalsh(rho)
    assert ev.min() > -1e-10, "must be positive semidefinite"
    assert abs(rho - rho.T).max() < 1e-12, "must be Hermitian"


def test_von_neumann_equals_shannon_for_a_diagonal_state():
    """The generalisation must reduce correctly: for diagonal ρ they coincide."""
    p = np.array([0.5, 0.3, 0.2])
    rho = np.diag(p)
    shannon = -sum(x * np.log2(x) for x in p)
    assert abs(qi.von_neumann_entropy(rho) - shannon) < 1e-12


def test_von_neumann_differs_from_shannon_on_real_text():
    """The whole point of building ρ from TRANSITIONS: it must carry more than the
    letter frequencies. If this ever became 0 the layer would be decoration."""
    q = qi.quantum_profile(V)
    assert q["defined"]
    assert abs(q["vonNeumannMinusShannon"]) > 0.05, "layer is trivial"


def test_purity_bounds():
    rho = qi.density_matrix(V)
    p = qi.purity(rho)
    assert 1.0 / 28 - 1e-9 <= p <= 1.0 + 1e-9


def test_fidelity_is_one_on_the_diagonal_and_symmetric():
    a, b = qi.density_matrix(V), qi.density_matrix("بسم الله الرحمن الرحيم")
    assert abs(qi.fidelity(a, a) - 1.0) < 1e-6
    assert abs(qi.fidelity(a, b) - qi.fidelity(b, a)) < 1e-6
    assert qi.fidelity(a, b) < 1.0


def test_chsh_check_can_detect_a_violation():
    """A bound check that cannot fail is a rubber stamp.

    S = E(A,B) − E(A,B') + E(A',B) + E(A',B'), so (1,−1,1,1) → 4 (a violation) while
    (1,1,1,1) → exactly 2, which is the bound itself and NOT a violation.
    """
    assert qi.chsh_from_correlators(1, -1, 1, 1)["S"] == 4.0
    assert qi.chsh_from_correlators(1, -1, 1, 1)["violatesClassicalBound"] is True
    assert qi.chsh_from_correlators(1, 1, 1, 1)["S"] == 2.0
    assert qi.chsh_from_correlators(1, 1, 1, 1)["violatesClassicalBound"] is False
    assert qi.chsh_from_correlators(0, 0, 0, 0)["violatesClassicalBound"] is False


def test_text_is_classical_under_the_chsh_control():
    """The negative control: text must NOT violate the classical bound."""
    doc = json.loads((DATA / "surah_002_1_286_cqrf.json").read_text(encoding="utf-8"))
    tested = 0
    for r in doc["records"]:
        c = qi.chsh(r["level1_textualFoundation"]["textUthmani"])
        if not c.get("defined"):
            continue
        tested += 1
        assert c["violatesClassicalBound"] is False, r["verseKey"]
        assert c["absS"] <= 2.0 + 1e-9
    assert tested > 250


def test_profile_refuses_to_claim_physics():
    q = qi.quantum_profile(V)
    assert "MATHEMATICS" in q["kind"]
    assert "No verse is a quantum system" in q["noPhysicalClaim"]


def test_record_carries_the_quantum_layer():
    doc = json.loads((DATA / "surah_002_1_286_cqrf.json").read_text(encoding="utf-8"))
    assert doc["records"][1]["level4_auxiliaryMetrics"]["quantumProfile"]["defined"] is True
    s = doc["manifest"]["quantumSummary"]
    assert s["chsh"]["violations"] == 0
    assert "PASSED" in s["chsh"]["negativeControl"]

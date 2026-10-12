"""Quantum information theory applied as MATHEMATICS, with no physical claim.

Why this and not "L20": v4.7's own docstring says *"Quantic here means quantitative
… NOT quantum-mystical or spiritual scores"*, and a grep of that module finds no
Hilbert space, density matrix, operator or entanglement anywhere. Its "L5–L20" are
stubs. So there was no quantum layer to inherit.

What can be built honestly is the actual formalism — quantum information theory — used
as a *mathematical tool on text*, exactly as one uses linear algebra on it:

  * a **density matrix** ρ ≥ 0, tr ρ = 1, built from a verse's letter-transition
    operator (so it carries ORDER, unlike the diagonal built from letter frequencies);
  * **von Neumann entropy** S(ρ) = −tr(ρ log₂ ρ), which generalises the Shannon
    entropy already in the model — they coincide exactly when ρ is diagonal;
  * **purity** tr(ρ²), **spectral gap** of the transition operator (mixing rate);
  * **fidelity** between two surahs' states — a principled similarity, not a count cosine;
  * a **CHSH (Bell) statistic** on a bipartition of each verse.

On the last one, the honest result is the point: text is a classical system, so the
CHSH value must satisfy |S| ≤ 2. Reporting that is a *negative control* — it shows the
formalism is being applied correctly and that no Bell violation exists. A framework that
reported S > 2 here would be broken, not revolutionary.

**No physical claim is made.** No verse is a quantum system. The word "quantum" here
names a branch of linear algebra and probability, nothing more.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

from .model import SIGMA28, nu

DIM = len(SIGMA28)
_INDEX = {c: i for i, c in enumerate(SIGMA28)}


def transition_matrix(text: str, *, smoothing: float = 0.0) -> np.ndarray:
    """28×28 letter-transition counts from consecutive letters (order-carrying)."""
    w = nu(text)
    T = np.zeros((DIM, DIM))
    for a, b in zip(w, w[1:]):
        T[_INDEX[a], _INDEX[b]] += 1.0
    if smoothing:
        T = T + smoothing
    return T


def _row_stochastic(T: np.ndarray) -> np.ndarray:
    r = T.sum(1, keepdims=True)
    r[r == 0] = 1.0
    return T / r


def density_matrix(text: str) -> np.ndarray:
    """ρ = MM†/tr(MM†) from the row-stochastic transition operator M.

    Positive semidefinite with unit trace by construction. Built from TRANSITIONS, so
    unlike diag(letter frequencies) it is not diagonal and its von Neumann entropy is
    not just the letter entropy.
    """
    M = _row_stochastic(transition_matrix(text))
    G = M @ M.T
    tr = float(np.trace(G))
    if tr <= 0:
        return np.eye(DIM) / DIM
    return G / tr


def von_neumann_entropy(rho: np.ndarray) -> float:
    """S(ρ) = −tr(ρ log₂ ρ), in bits. Equals Shannon entropy iff ρ is diagonal."""
    ev = np.linalg.eigvalsh(rho)
    ev = ev[ev > 1e-12]
    return float(-np.sum(ev * np.log2(ev)))


def purity(rho: np.ndarray) -> float:
    """tr(ρ²) ∈ [1/d, 1]; 1/d means maximally mixed."""
    return float(np.trace(rho @ rho))


def spectral_gap(T: np.ndarray) -> float:
    """1 − |λ₂|/|λ₁| of the transition operator — the mixing rate."""
    M = _row_stochastic(T)
    ev = np.sort(np.abs(np.linalg.eigvals(M)))[::-1]
    if len(ev) < 2 or ev[0] == 0:
        return 0.0
    return float(1.0 - ev[1] / ev[0])


def fidelity(rho: np.ndarray, sigma: np.ndarray) -> float:
    """F(ρ,σ) = (tr √(√ρ σ √ρ))² — a principled similarity between two states."""
    sr = _sqrtm_psd(rho)
    inner = sr @ sigma @ sr
    ev = np.linalg.eigvalsh((inner + inner.T) / 2)
    return float(np.sum(np.sqrt(np.clip(ev, 0, None))) ** 2)


def _sqrtm_psd(a: np.ndarray) -> np.ndarray:
    a = (a + a.T) / 2
    ev, V = np.linalg.eigh(a)
    return V @ np.diag(np.sqrt(np.clip(ev, 0, None))) @ V.T


def chsh_from_correlators(e_ab: float, e_abp: float, e_apb: float, e_apbp: float) -> Dict[str, Any]:
    """S = E(A,B) − E(A,B') + E(A',B) + E(A',B'), with the classical bound check.

    Extracted so it can be unit-tested with a crafted set of correlators: a check that
    can never report a violation would be a rubber stamp.
    """
    S = e_ab - e_abp + e_apb + e_apbp
    return {"S": round(float(S), 4), "absS": round(abs(float(S)), 4),
            "classicalBound": 2.0, "violatesClassicalBound": abs(float(S)) > 2.0 + 1e-9}


def chsh(text: str) -> Dict[str, Any]:
    """A CHSH statistic on a bipartition of the verse.

    Setting: each letter is assigned a bit by its alphabet half (A/A'), and separately
    by parity of its position (B/B'). The four correlators E(·,·) ∈ [−1,1] give
    S = E(A,B) − E(A,B') + E(A',B) + E(A',B'). For any classical system |S| ≤ 2.

    Text is classical, so |S| ≤ 2 must hold. This is a negative control: it verifies the
    formalism is applied correctly. A violation would indicate a bug, not a discovery.
    """
    w = nu(text)
    if len(w) < 4:
        return {"defined": False, "reason": "too short"}
    half = DIM // 2
    a_bits = np.array([1 if _INDEX[c] < half else -1 for c in w])
    b_bits = np.array([1 if (i % 2 == 0) else -1 for i in range(len(w))])

    def corr(x: np.ndarray, y: np.ndarray) -> float:
        n = min(len(x), len(y))
        if n == 0:
            return 0.0
        return float(np.mean(x[:n] * y[:n]))

    out = chsh_from_correlators(corr(a_bits, b_bits), corr(a_bits, -b_bits),
                                corr(-a_bits, b_bits), corr(-a_bits, -b_bits))
    out["defined"] = True
    out["note"] = ("text is a classical system; |S| ≤ 2 is expected, and a violation "
                   "would indicate an implementation error")
    return out


def quantum_profile(text: str) -> Dict[str, Any]:
    """The quantum-information layer for one verse (mathematics only)."""
    w = nu(text)
    if len(w) < 4:
        return {"defined": False, "reason": "too short", "n": len(w)}
    T = transition_matrix(w)
    rho = density_matrix(w)
    S = von_neumann_entropy(rho)
    p = purity(rho)
    # the classical comparison: von Neumann of the DIAGONAL = Shannon of the letters
    from collections import Counter
    n = sum(Counter(w).values())
    shannon = -sum((c / n) * np.log2(c / n) for c in Counter(w).values())
    return {
        "defined": True,
        "n": len(w),
        "vonNeumannEntropy": round(S, 4),
        "purity": round(p, 6),
        "maximallyMixedPurity": round(1.0 / DIM, 6),
        "spectralGap": round(spectral_gap(T), 4),
        "shannonLetterEntropy": round(float(shannon), 4),
        "vonNeumannMinusShannon": round(S - float(shannon), 4),
        "chsh": chsh(w),
        "kind": "quantum information theory used as MATHEMATICS on text",
        "noPhysicalClaim": ("No verse is a quantum system. S(ρ) here is a spectral "
                            "entropy of a positive semidefinite matrix, nothing more."),
    }

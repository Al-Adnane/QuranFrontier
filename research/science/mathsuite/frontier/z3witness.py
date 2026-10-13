"""Z3 verification of Parikh preimage witnesses (linear integer arithmetic).
A claimed witness is a letter-count vector v over Sigma-28. Z3 checks
  sum(v) = ell  AND  sum(A_i * v_i) = alpha  AND  all v_i >= 0
over the Ints. This is a genuine CSP (LIA) use: it certifies that a concrete
vector realizes a claimed (ell, alpha) pair, independent of the Python DP.
Status: INSTRUMENT (solver-checked, not proved). Refusals are PROVED (unsat).
"""
from __future__ import annotations
from typing import Any, Dict, List

from research.cqrf.core.normalizer import ARABIC_ALPHABET_28
from research.cqrf.core.abjad import ABJAD_MASHRIQI

AVALS = [ABJAD_MASHRIQI[c] for c in ARABIC_ALPHABET_28]


def verify_witness_z3(counts: List[int], ell: int, alpha: int) -> Dict[str, Any]:
    """Check a concrete count vector against (ell, alpha) with Z3. Exact."""
    import z3

    assert len(counts) == 28 and all(isinstance(c, int) and c >= 0 for c in counts)
    v = [z3.Int(f"v{i}") for i in range(28)]
    s = z3.Solver()
    for i, c in enumerate(counts):
        s.add(v[i] == c)
    s.add(z3.Sum(v) == ell)
    s.add(z3.Sum([AVALS[i] * v[i] for i in range(28)]) == alpha)
    result = s.check()
    if result == z3.sat:
        return {"sat": True, "status": "INSTRUMENT",
                "note": "Witness vector realizes (ell, alpha)."}
    if result == z3.unsat:
        return {"sat": False, "status": "PROVED",
                "note": "Vector provably does NOT realize (ell, alpha)."}
    return {"sat": None, "status": "UNKNOWN", "note": str(result)}


def witness_exists_z3(ell: int, alpha: int, timeout_ms: int = 30000) -> Dict[str, Any]:
    """Ask Z3 whether ANY count vector realizes (ell, alpha). Returns model if sat."""
    import z3

    v = [z3.Int(f"v{i}") for i in range(28)]
    s = z3.Solver()
    s.set("timeout", timeout_ms)
    for x in v:
        s.add(x >= 0)
    s.add(z3.Sum(v) == ell)
    s.add(z3.Sum([AVALS[i] * v[i] for i in range(28)]) == alpha)
    result = s.check()
    if result == z3.sat:
        m = s.model()
        return {"sat": True, "status": "INSTRUMENT",
                "model": [m[x].as_long() for x in v]}
    if result == z3.unsat:
        return {"sat": False, "status": "PROVED",
                "note": f"No preimage of ({ell}, {alpha}) exists."}
    return {"sat": None, "status": "UNKNOWN", "note": str(result)}

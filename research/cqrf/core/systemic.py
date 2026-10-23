"""A[i] — the systemic object: one expression per verse, all levels, machine-verifiable.

The framework had fourteen components per verse and **no object binding them**. Each level
was a field in a record; nothing tied L1 to L4 in a single expression. This module defines
that object, and every term in it is either a value we hold, or explicitly `∅`.

    A[i]  =  ( ν(a) ,  ω ,  v ,  r ,  (ℓ, α) ,  Φ ,  ρ ,  W ,  E ,  Q ,  σ ,  Ω ,  κ ,  δ )

    ν(a)  ∈ Σ₂₈*        the bounded text                      [L1]
    ω     ∈ {makka, madina} × ℕ   place and revelation order  [L1]
    v     ∈ ℕ²⁸         the Parikh vector, v = π(ν(a))        [L4]
    r     ∈ R*          the ordered root sequence             [L4, from morphology]
    (ℓ,α) ∈ ℕ²          ℓ = 𝟙·v, α = A·v                       [L4]
    Φ     ∈ W₂          the bigram lift, (head, counts, tail) [L4, order-sensitive]
    ρ     ∈ P(ℂ²⁸)      the density matrix, PSD, tr ρ = 1     [L4]
    W     ∈ ℕ⁵          word combinatorics                    [L4]
    E     ⊆ 𝒱×𝒱         the verse's citation edges            [L2, mined]
    Q     ⊆ Readers×Types  the qirāʾāt divergence relation    [L2]
    σ     ∈ {0,1}       a specific sabab exists               [L2]
    Ω     ∈ {positions}  the catalogued registers             [L3, categorical]
    κ     ∈ {reader states}                              [L9/L10 — always ∅]
    δ     ∈ {0,1}¹⁸     the dimension incidence vector        [multiplex]

**The systemic formula.** A verse's position in the corpus is a weighted point of the
product space, whose measure is built from the levels that are measurable:

    μ_i  =  w_i · δ_{a_i}                 the verse's mass
    ‖A[i]‖²  =  w_i² + ℓ_i² + α_i² + S(ρ_i)² + |r_i| + |W_i| + |E_i| + |Q_i| + σ_i

**Two invariants, checkable on every verse** (this is what makes it systemic rather than a
list of fields):

    (I1)  𝟙·v = ℓ           the Parikh vector and the letter functional agree
    (I2)  tr ρ = 1          the density matrix is a state

    (I3)  κ = ∅             always — the reader is never modelled
    (I4)  α = A·v           Abjad is a functional of v, never a separate count

A record that violates I1–I4 is not a systemic object; it is inconsistent. `verify_A`
returns the violations, and the build refuses to ship a verse whose A fails.

**What κ encodes.** L9 (psychological reflection) and L10 (praxis) are in the taxonomy and
are **always ∅** here: they describe the reader, and this framework reads the text. The
surface is present so that its emptiness is a stated property, not a silent omission.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from .model import A as ABJAD_WEIGHTS, DIM, SIGMA28, nu, pi

DIMENSIONS = ("letters", "roots", "revelation_place", "revelation_order", "asbab_specific",
              "theme", "qiraat_divergence", "qiraat_types", "tafsir_works", "citations_out",
              "citations_in", "balagha_covered", "naskh", "hadith", "tajwid", "wujuh_nazair",
              "ijaz", "qisas_amthal_aqsam")


def _letter_functionals(v: Tuple[int, ...]) -> Tuple[int, int]:
    ell = sum(v)
    alpha = sum(a * b for a, b in zip(ABJAD_WEIGHTS, v))
    return ell, alpha


def _density_stats(text: str) -> Dict[str, Any]:
    from .quantum_info import density_matrix, von_neumann_entropy
    try:
        rho = density_matrix(text)
    except Exception:                                   # noqa: BLE001
        return {"defined": False}
    tr = float(np.trace(rho))
    return {"defined": True, "S": round(von_neumann_entropy(rho), 6),
            "trace": round(tr, 9), "dim": int(rho.shape[0])}


def build_A(record: Dict[str, Any]) -> Dict[str, Any]:
    """The systemic object for one verse record."""
    l1 = record.get("level1_textualFoundation") or {}
    l2 = record.get("level2_classicalScholarship") or {}
    l3 = record.get("level3_methodology") or {}
    l4 = record.get("level4_auxiliaryMetrics") or {}
    text = l1.get("textUthmani", "")

    v = pi(text) if text else tuple([0] * DIM)
    ell, alpha = _letter_functionals(v)
    rp = l4.get("rootProfile") or {}
    ng = l4.get("ngramProfile") or {}
    wp = l4.get("wordProfile") or {}
    # a verse shorter than 4 letters has no meaningful letter-transition operator
    rho = _density_stats(text) if len(nu(text)) >= 4 else {"defined": False,
                                                           "reason": "too short"}
    rec = l2.get("reception") or {}
    qs = l1.get("qiraatSummary") or {}
    omega = (l3.get("residualOmega") or {})
    reg = (l3.get("hermeneuticRegister") or {})

    terms = {
        "text": text,                                    # connected form, for display
        "nu": list(nu(text)) if text else [],
        "omega_place": l1.get("revelationType"),
        # revelation order is a corpus-level field; carried through when the record has it
        "omega_order": l1.get("revelationOrder"),
        "v": list(v),
        "r": list(rp.get("sequence") or []),
        "ell": ell,
        "alpha": alpha,
        "Phi": {"n": ng.get("n"), "grams": ng.get("distinctGrams"),
                "digest": ng.get("digest")},
        "rho": rho,
        "W": [wp.get("distinctSquares"), wp.get("runs"), wp.get("maxExponent"),
              wp.get("distinctPalindromes"), wp.get("abelianSquares")],
        "E": {"out": None, "in": None},                 # filled by the corpus-level build
        "Q": {"differs": qs.get("differs"), "unverified": qs.get("unverified")},
        "sigma": 1 if rec.get("asbab") else 0,
        "Omega": {"positions": omega.get("positionsRecorded") or [],
                  "normativeStance": omega.get("normativeStance"),
                  "register": reg.get("readingIn")},
        "kappa": None,                                   # ALWAYS ∅: the reader is not modelled
        "delta": None,                                   # filled by the corpus-level build
    }
    return terms


def norm_squared(t: Dict[str, Any]) -> float:
    """‖A[i]‖² — the systemic magnitude, over the levels that are defined."""
    def g(x) -> float:
        return 0.0 if x is None else float(x)
    s = 0.0
    s += g(t.get("ell")) ** 2
    s += g(t.get("alpha")) ** 2
    s += g((t.get("rho") or {}).get("S")) ** 2
    s += float(len(t.get("r") or []))
    s += float(sum(1 for x in (t.get("W") or []) if x is not None))
    s += float((t.get("Q") or {}).get("differs") or 0)
    s += float(t.get("sigma") or 0)
    return round(s, 6)


def verify_A(t: Dict[str, Any]) -> Dict[str, Any]:
    """Check the four systemic invariants. Returns the violations, not a bool."""
    viol: List[str] = []
    v = t.get("v") or []
    # I1: 𝟙·v = ℓ
    if sum(v) != t.get("ell"):
        viol.append(f"I1: 1.v = {sum(v)} but ell = {t.get('ell')}")
    # I2: tr rho = 1
    r = t.get("rho") or {}
    if r.get("defined") and abs(float(r.get("trace", 0)) - 1.0) > 1e-6:
        viol.append(f"I2: tr rho = {r.get('trace')} != 1")
    # I3: kappa is always empty
    if t.get("kappa") is not None:
        viol.append("I3: kappa must be empty (the reader is never modelled)")
    # I4: alpha = A.v
    if sum(a * b for a, b in zip(ABJAD_WEIGHTS, v)) != t.get("alpha"):
        viol.append("I4: alpha is not A.v")
    return {"ok": not viol, "violations": viol}


def annotate_corpus(terms_by_verse: Dict[str, Dict[str, Any]],
                    edges: Optional[Dict[str, Dict[str, int]]] = None,
                    dimrows: Optional[Dict[str, Dict[str, Any]]] = None
                    ) -> Dict[str, Any]:
    """Fill the corpus-level terms (E, δ) and verify every verse's A."""
    bad = {}
    for vk, t in terms_by_verse.items():
        e = (edges or {}).get(vk) or {}
        t["E"] = {"out": e.get("out"), "in": e.get("in")}
        row = (dimrows or {}).get(vk) or {}
        t["delta"] = [1 if row.get(d) not in (None, False) else 0 for d in DIMENSIONS]
        t["normSquared"] = norm_squared(t)
        res = verify_A(t)
        if not res["ok"]:
            bad[vk] = res["violations"]
    return {"verified": not bad, "violations": bad,
            "verses": len(terms_by_verse),
            "integrity": ("I1 1.v = ell; I2 tr rho = 1; I3 kappa = empty; I4 alpha = A.v")}

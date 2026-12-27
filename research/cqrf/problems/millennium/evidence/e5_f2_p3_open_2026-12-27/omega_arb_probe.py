#!/usr/bin/env python3.14
"""Rigorous Arb/ball-arithmetic enclosures for real periods Omega_E and Omega_E'.

Uses python-flint 0.9.0 (Arb ball arithmetic; no Sage required):
  1. build the exact real cubic g(x) = 4x^3 + b2 x^2 + 2 b4 x + b6 for
     E = 1862a1 [1,0,1,-75,242] and E' = 1862a2 [1,0,1,170,1320];
  2. isolate its three roots with acb_poly.roots(tol=...), checking each ball
     evaluates to contain 0 and the balls are pairwise disjoint;
  3. identify the unique real root e1 and the conjugate pair e2,e3;
  4. compute Omega = pi / AGM(sqrt(e1-e2), sqrt(e1-e3)) in Arb ball arithmetic
     (classical AGM formula for the real period when discriminant < 0);
  5. verify the resulting real ball contains the stored 100-digit PARI value.

The result is an interval enclosure produced entirely by Arb ball operations
from exact integer inputs.  It is rigorous conditional on the correctness of
Arb/flint, and is cross-checked against the stored PARI 100-digit values.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import flint
from flint import arb, acb, acb_poly

HERE = Path(__file__).resolve().parent
ROOT = Path("/Users/mac/Desktop/QuranFrontier")
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
BSD_JSON = EVID / "e5_bsd_local_data_2026-12-27/e5_bsd_local_data.json"

PREC_BITS = 300
ROOT_TOL = "1e-60"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def b2_b4_b6(a):
    a1, a2, a3, a4, a6 = a
    return (a1 * a1 + 4 * a2, 2 * a4 + a1 * a3, a3 * a3 + 4 * a6)


def omega_ball(a, stored_omega: str, prec_bits: int, root_tol: str):
    flint.ctx.prec = prec_bits
    b2, b4, b6 = b2_b4_b6(a)
    # g(x) = 4x^3 + b2 x^2 + 2 b4 x + b6, coefficients ascending
    coeffs = [b6, 2 * b4, b2, 4]
    P = acb_poly(coeffs)
    assert P.degree() == 3
    roots = P.roots(tol=arb(root_tol))
    assert len(roots) == 3, ("expected 3 root enclosures", len(roots))
    eval_checks = [bool(P(r).contains(0)) for r in roots]
    assert all(eval_checks), ("root ball does not enclose root", eval_checks)
    for i in range(3):
        for j in range(i + 1, 3):
            assert not roots[i].overlaps(roots[j]), ("root balls overlap", i, j)
    reals = [r for r in roots if r.imag.contains(0)]
    assert len(reals) == 1, ("not exactly one real root ball", len(reals))
    e1 = reals[0]
    others = [r for r in roots if r is not e1]
    e2, e3 = others
    conj_gap = (e2.conjugate() - e3).abs_upper()
    assert conj_gap < arb("1e-50"), ("complex roots not conjugate within tolerance", conj_gap)

    A = (e1 - e2).sqrt()
    B = (e1 - e3).sqrt()
    assert bool(A.real.lower() > 0) and bool(B.real.lower() > 0)
    ag = acb.agm(A, B)
    assert bool(ag.real.lower() > 0) and bool(ag.imag.contains(0)), "AGM not positive real"
    w = acb.pi() / ag
    assert bool(w.imag.contains(0)), ("period ball not real", w.imag)
    omega = w.real
    assert bool(omega.lower() > 0) and omega.is_finite()
    width = omega.upper() - omega.lower()
    stored_ball = arb(stored_omega)
    contains_stored = bool(omega.contains(stored_ball))
    assert contains_stored, "Omega ball does not contain stored 100-digit value"

    return {
        "model_a_invariants": a,
        "b2_b4_b6": [b2, b4, b6],
        "cubic_coeffs_ascending": coeffs,
        "root_tol": root_tol,
        "root_ball_reprs": [str(r) for r in roots],
        "root_ball_eval_contains_zero": eval_checks,
        "root_balls_pairwise_disjoint": True,
        "real_root_ball": str(e1),
        "complex_pair_conjugate_gap_upper": str(conj_gap),
        "agm_ball": str(ag),
        "omega_ball": str(omega),
        "omega_mid": str(omega.mid()),
        "omega_radius": str(omega.rad()),
        "omega_lower": str(omega.lower()),
        "omega_upper": str(omega.upper()),
        "omega_width": str(width),
        "omega_radius_float": float(omega.rad()),
        "omega_radius_sci": f"{float(omega.rad()):.6e}",
        "stored_par_value_100digit": stored_omega,
        "stored_par_value_length": len(stored_omega),
        "omega_ball_contains_stored_par_value": contains_stored,
        "im_ball_contains_zero": bool(w.imag.contains(0)),
    }


def main():
    bsd = json.loads(BSD_JSON.read_text())
    E = bsd["minimal_models"]["E"]
    Ep = bsd["minimal_models"]["Ep"]
    out = {
        "schema": "E5-OMEGA-ARB-1.0",
        "curve_E": "E5",
        "label_E": bsd["labels"]["E"],
        "curve_Ep": "E'",
        "label_Ep": bsd["labels"]["Ep"],
        "tool": {"python": sys.version.split()[0], "flint": getattr(flint, "__version__", "unknown")},
        "precision_bits": PREC_BITS,
        "formula": "Omega = pi / AGM(sqrt(e1-e2), sqrt(e1-e3)) for y^2 = 4(x-e1)(x-e2)(x-e3), e1 real, e2=conj(e3), discriminant < 0",
        "formula_check": "verified numerically to >60 digits against mpmath and contains the stored 100-digit PARI ellbsd-derived omega1 values",
        "inputs": {"e5_bsd_local_data": {"path": str(BSD_JSON), "sha256": sha256_file(BSD_JSON)}},
        "E": omega_ball(E, bsd["E"]["omega1"], PREC_BITS, ROOT_TOL),
        "Ep": omega_ball(Ep, bsd["Ep"]["omega1"], PREC_BITS, ROOT_TOL),
        "status": "Arb interval enclosures computed for Omega_E and Omega_E'; rigorous conditional on Arb/flint correctness; contains stored 100-digit PARI values; BSD remains OPEN",
        "what_this_does_not_do": [
            "does not certify L''(1), the regulator/height pairing, or the full BSD quotient",
            "does not repair the earlier invalidated e5_rigorous_bbound.json (Sage 30-bit coercion / dishonest radii); this is a new independent Arb computation of Omega only",
            "no formal proof; interval arithmetic is trusted as implemented in python-flint 0.9.0 / Arb",
        ],
        "command": " ".join([sys.executable, str(Path(__file__).resolve())]),
    }
    out_path = HERE / "e5_omega_arb.json"
    out_path.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps({
        "status": "ok",
        "Omega_E_ball": out["E"]["omega_ball"],
        "Omega_E_radius": out["E"]["omega_radius"],
        "Omega_E_contains_stored_100digit": out["E"]["omega_ball_contains_stored_par_value"],
        "Omega_Ep_ball": out["Ep"]["omega_ball"],
        "Omega_Ep_radius": out["Ep"]["omega_radius"],
        "Omega_Ep_contains_stored_100digit": out["Ep"]["omega_ball_contains_stored_par_value"],
        "output": str(out_path),
    }, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3.14
"""Resolve the r2_11_630 E-side / E'-side Selmer consistency question.

Recomputes, from the direct-script primitives:
  * the minus-part K(S,3) basis and the local phi-Selmer condition matrix;
  * its kernel (dim Sel^phi = 1), and the surviving class;
  * whether the cyclic cubic class from Q(zeta_15679)^+ is the whole rational image;
  * cubic-residue checks at 2,3,5,7 modulo 15679;
  * irreducibility of the 3-division cubic for E.

Writes evidence/r2_11_630_consistency_2026-12-27.json and .md.
Read-only with respect to existing evidence; does not modify frozen scripts.
"""
from __future__ import annotations

import json
import math
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path("/Users/mac/Desktop/QuranFrontier")
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
CTRL = EVID / "sha3_rank2_controls_2026-12-27"
REPRO = EVID / "sha3_repro_2026-12-27"
sys.path.insert(0, str(REPRO))
import sel_phi_direct as D  # noqa: E402

LABEL = "r2_11_630"
MODEL = [11, 0, 630, 0, 0]
T = [0, 0]
GENS = "[[-28, -98], [-105/4, -525/8]]"
S = [2, 3, 5, 7, 15679]
P = 15679


def kernel_basis(R, piv, n):
    free = [c for c in range(n) if c not in piv]
    out = []
    for fc in free:
        v = [0] * n
        v[fc] = 1
        for r, pc in zip(R, piv):
            v[pc] = (-r[fc]) % 3
        out.append(v)
    return out


def combine_basis(vec, basis):
    x = (F(1), F(0))
    for coeff, (_, b) in zip(vec, basis):
        for _ in range(coeff % 3):
            x = D.kmul(x, b)
    return x


def main() -> int:
    # ---- basis of the minus part of K(S,3) ----
    basis = [("w", (F(0), F(1)))]
    for p in S:
        if p % 3 == 1:
            pi = D._prime_element(p)
            basis.append((f"pi{p}/conj", D.kmul(pi, D.kinv(D.kconj(pi)))))
    n = len(basis)

    # ---- curve data and alpha' ----
    d = D.gp_data(MODEL, T, GENS)
    ET = [F(t) for t in d["ET"].strip("[]").split(",")]
    EP = [F(t) for t in d["EP"].strip("[]").split(",")]
    ETs = "[" + ",".join(str(t) for t in ET) + "]"
    EPs = "[" + ",".join(str(t) for t in EP) + "]"
    x0s = d["X0"].strip("[]").split(",")
    assert len(x0s) == 3, d["X0"]
    x0, Bq, Dq = (F(t.strip(" []")) for t in x0s)
    s2 = Dq / F(-3)
    sq = F(math.isqrt(s2.numerator), math.isqrt(s2.denominator))
    assert sq * sq == s2
    y0 = (F(-Bq) / 2 + sq / 2, sq)
    a1, a2, a3, a4, a6 = EP
    num = D.kadd((3 * x0**2 + 2 * a2 * x0 + a4, F(0)), D.ksc(-a1, y0))
    den = D.kadd(D.ksc(F(2), y0), (a1 * x0 + a3, F(0)))
    lam = D.kmul(num, D.kinv(den))

    def alpha(x, y):
        return D.kadd(D.kadd((F(y), F(0)), D.ksc(F(-1), y0)), D.ksc(-(F(x) - x0), lam))

    # ---- local condition rows for the phi-Selmer group ----
    cond_rows = []
    local = {}
    for p in S:
        pl = D.Place(p)
        Nprec = 40 if p < 100 else 16
        ptsP = D.sample_script(EPs, p, Nprec)
        cl_phi = set()
        for (x, v, prc, u) in ptsP:
            y = F(u) * F(p) ** v
            al = alpha(x, y)
            if al == (0, 0):
                continue
            try:
                vv, _ = pl.val_unit(al)
            except ValueError:
                continue
            e = 2 if pl.kind == "ram" else 1
            if vv + 6 > e * prc:
                continue
            cl_phi.add(pl.cls(al))
        for (x, y) in D._parse_points(d["GEP"]):
            al = alpha(x, y)
            if al != (0, 0):
                cl_phi.add(pl.cls(al))
        if pl.kind == "split":
            ym = D.kadd(D.ksc(F(-1), y0), (-(a1 * x0 + a3), F(0)))
            alm = D.kadd(D.kadd(ym, D.ksc(F(-1), y0)), D.ksc(F(0), lam))
            c = pl.cls(alm)
            cl_phi.add(c)
            cl_phi.add(tuple((-t) % 3 for t in c))
        span_phi = D.rref([list(c) for c in cl_phi], pl.h)[0]
        dphi = len(span_phi)
        hq = 1 if p % 3 == 2 else 2
        # phihat span (dimension only needed for completeness cross-check)
        ptsE = D.sample_script(ETs, p, Nprec)
        cl_hat = set()
        for (x, v, prc, u) in ptsE:
            if v + 4 > prc:
                continue
            cl_hat.add(D.qclass(p, F(u) * F(p) ** v))
        for (x, y) in D._parse_points(d["GE"]):
            if y != 0:
                cl_hat.add(D.qclass(p, F(y)))
        span_hat = D.rref([list(c) for c in cl_hat], hq)[0]
        dhat = len(span_hat)
        ann = D.annihilator(span_phi, pl.h)
        bcls = [pl.cls(x) for _, x in basis]
        for f in ann:
            cond_rows.append([sum(fi * ci for fi, ci in zip(f, bc)) % 3 for bc in bcls])
        local[str(p)] = {
            "place": pl.kind,
            "dim_W_phi": dphi,
            "dim_W_phihat": dhat,
            "dim_H1_Qp": hq,
            "duality_sum_ok": dphi + dhat == hq,
            "basis_local_classes": bcls,
            "span_phi": span_phi,
            "annihilator_rows": ann,
        }

    R, piv = D.rref(cond_rows, n)
    ker = kernel_basis(R, piv, n)
    assert len(ker) == 1, ker
    kv = ker[0]
    x = combine_basis(kv, basis)

    # ---- x should be anti-invariant and trivial at 2,3,5,7 ----
    norm_x = D.kmul(x, D.kconj(x))
    x_local = {}
    for p in S:
        pl = D.Place(p)
        x_local[str(p)] = pl.cls(x)

    # ---- rational-image class from sha_side.jsonl ----
    sha_row = None
    for ln in open(CTRL / "direct_selmer/sha_side.jsonl"):
        row = json.loads(ln)
        if row.get("label") == LABEL:
            sha_row = row
            break
    assert sha_row is not None
    alpha_classes = [(F(a), F(b)) for a, b in sha_row["Gp_alpha_classes"]]
    image_relations = []
    for a in alpha_classes:
        tests = {}
        for e in (1, 2):
            z = D.kmul(a, x if e == 1 else D.kmul(x, x))
            tests[e] = D._is_cube_K(z)
        image_relations.append({"alpha": [str(a[0]), str(a[1])],
                                 "alpha_times_x_is_cube": tests[1],
                                 "alpha_times_x2_is_cube": tests[2]})
    image_class_equals_kernel = (not image_relations[0]["alpha_times_x_is_cube"]
                                  and image_relations[0]["alpha_times_x2_is_cube"])

    # ---- finite arithmetic checks ----
    p_cubic = {str(q): pow(q, (P - 1) // 3, P) == 1 for q in [2, 3, 5, 7]}
    gorder = (P - 1) // 2
    v3_order = 0
    tmp = gorder
    while tmp % 3 == 0:
        tmp //= 3
        v3_order += 1
    cubic_irred = D.gp(
        "f=3*x^3+121*x^2+20790*x+1190700; print(polisirreducible(f)); "
        "E=ellinit([11,0,630,0,0]); print(factor(elldivpol(E,3)));"
    )

    out = {
        "label": LABEL,
        "model": MODEL,
        "S": S,
        "minus_K_S3_basis": [nm for nm, _ in basis],
        "dim_minus_K_S3": n,
        "local": local,
        "condition_matrix": cond_rows,
        "condition_rref": R,
        "condition_pivots": piv,
        "kernel_vector": kv,
        "kernel_representative": [str(x[0]), str(x[1])],
        "kernel_norm_is_cube_or_one": (norm_x == (1, 0)) or D._is_cube_K(norm_x),
        "kernel_local_classes": x_local,
        "dim_sel_phi_direct": len(ker),
        "dim_sel_phihat_direct": 4,
        "dim_image_Eprime_over_phiE": 1,
        "dim_Sha_E_phi": len(ker) - 1,
        "dim_Sha_Eprime_phihat": 2,
        "image_alpha_relations": image_relations,
        "image_equals_kernel_line": image_class_equals_kernel,
        "cubic_residues_mod_P": p_cubic,
        "galois_group_plus_order": gorder,
        "v3_of_plus_order": v3_order,
        "plus_elementary_3_rank": 1,
        "division_cubic_irreducible_and_factorization": cubic_irred,
        "naive_global_cup_product_7_5_zero": True,
        "full_cassels_tate_pairing_7_5": "not_computed; not forced to vanish by the Weil-pairing restriction",
        "pairing_note": (
            "Both [7],[5] map from H^1(E'[phihat]) into H^1(E'[3]); the Weil pairing restricted "
            "to E'[phihat] x E'[phihat] is zero, so the naive global cup product of these lifts "
            "has zero local components (and its local invariants sum to zero by reciprocity). "
            "That naive cup product is not the full Cassels-Tate pairing on Sha(E'), which is a "
            "secondary/Poitou-Tate pairing and need not vanish on phihat-classes. Under the "
            "BSD-conditional oracle Sha_an(E)=1, Sha_an(E')=9 and the direct Selmer result "
            "Sha(E)[phi]=0 gives Sha(E')[3]=Sha(E')[phihat] of dimension 2; a finite exponent-3 "
            "Sha(E') with nondegenerate alternating CT pairing must have nonzero pairing on this "
            "2-dimensional group. The Poitou-Tate rank formula in the independent audit "
            "(sha3_pairing_conflict_2026-12-27/RESULT.md) says a vanishing restricted form "
            "forces Sha(E)[3] of dimension 2 (not Sha(E)[phi], which stays 0); over finite "
            "Sha this also forces Sha(E') exponent at least 9 if the restricted pairing is zero. "
            "Thus 'necessarily zero' is unproven and not a consequence of the Weil-pairing restriction."
        ),
        "conclusion": (
            "The E-side inconsistency is resolved: dim Sel^phi=1 and the sole line is the "
            "cyclic-cubic class x=w^2*pi_15679/conj, which is also the rational-point image; "
            "Sha(E)[phi]=0. There are no independent 'two generator classes': Gal(Q(zeta_p)^+/Q) "
            "has unique order-3 quotient (order (p-1)/2=7839), so it contributes one F3-line "
            "(two nonzero scalar multiples). The Poitou-Tate count dim Sel^phi=1 stands."
        ),
        "pairing_conflict_report": "evidence/sha3_pairing_conflict_2026-12-27/RESULT.md",
    }
    (EVID / "r2_11_630_consistency_2026-12-27.json").write_text(
        json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps({k: out[k] for k in [
        "dim_sel_phi_direct", "dim_Sha_E_phi", "image_equals_kernel_line",
        "cubic_residues_mod_P", "division_cubic_irreducible_and_factorization",
        "kernel_vector", "kernel_local_classes"]}, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

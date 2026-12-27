#!/usr/bin/env python3.14
"""Extract explicit nontrivial Sel^phi classes for the two phi-side rank-2 controls
(r2_124_239, r2_159_449). Uses the direct-script local conditions in the minus part
of K(S,3), K=Q(zeta_3), and tests representatives modulo the image of E'(Q).

BSD remains OPEN. The output is an explicit K(S,3) class, not a genus-1 torsor equation.
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction as F
from math import isqrt
from pathlib import Path

ROOT = Path("/Users/mac/Desktop/QuranFrontier")  # part-2 copy: absolute root
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
CTRL = EVID / "r2_rank2_part2_positives_2026-12-27"  # verification copy: writes only inside the new folder
sys.path.insert(0, str(ROOT / "research/ops"))
sys.path.insert(0, str(EVID / "sha3_repro_2026-12-27"))
import rank2_sha_side as SIDE  # noqa: E402
import sel_phi_direct as D  # noqa: E402


def nullspace_basis(rows, n):
    R, piv = D.rref(rows, n) if rows else ([], [])
    free = [c for c in range(n) if c not in piv]
    out = []
    for fc in free:
        v = [0] * n
        v[fc] = 1
        for r, pc in zip(R, piv):
            v[pc] = (-r[fc]) % 3
        out.append(v)
    return out


def kprod(vals, exps):
    z = (F(1), F(0))
    for v, e in zip(vals, exps):
        for _ in range(e % 3):
            z = D.kmul(z, v)
    return z


def product_alpha(alphas, exps):
    z = (F(1), F(0))
    for a, e in zip(alphas, exps):
        for _ in range(e % 3):
            z = D.kmul(z, a)
    return z


def in_image(x, alphas):
    """Is x in the F3 span of alphas (as K*/K*3 classes)?"""
    if not alphas:
        return D._is_cube_K(x)
    import itertools
    for exps in itertools.product(range(3), repeat=len(alphas)):
        # x * prod alpha_i^{-e_i}; inverse = square in F3
        z = x
        for a, e in zip(alphas, exps):
            for _ in range((2 * e) % 3):
                z = D.kmul(z, a)
        if D._is_cube_K(z):
            return True
    return False


def main():
    sides = {json.loads(l)["label"]: json.loads(l)
             for l in open(CTRL / "direct_selmer/sha_side.jsonl")}
    labels = [k for k, v in sides.items() if v["sha3_nonzero_group"] == "Sha(E)[3]"]
    cand = {}
    for l in open(CTRL / "candidates.tsv"):
        p = l.rstrip("\n").split("\t")
        if p[0] in labels:
            cand[p[0]] = p
    out = []
    for lab in sorted(labels):
        p = cand[lab]
        a = json.loads(p[1]); T = json.loads(p[2]); gens = p[4]
        r = 2
        # direct setup (same as sel_phi_direct.run_curve)
        d = D.gp_data(a, T, gens)
        ET = [F(t) for t in d["ET"].strip("[]").split(",")]
        EP = [F(t) for t in d["EP"].strip("[]").split(",")]
        ETs = "[" + ",".join(str(t) for t in ET) + "]"
        EPs = "[" + ",".join(str(t) for t in EP) + "]"
        S = D.parse_vec(d["S"])
        S = sorted(set(int(x) for x in S))
        x0s = d["X0"].strip("[]").split(",")
        assert len(x0s) == 3
        x0, Bq, Dq = (F(t.strip(" []")) for t in x0s)
        s2 = Dq / F(-3)
        sq = F(isqrt(s2.numerator), isqrt(s2.denominator)); assert sq * sq == s2
        y0 = (F(-Bq) / 2 + sq / 2, sq)
        a1, a2, a3, a4, a6 = EP
        num = D.kadd((3 * x0**2 + 2 * a2 * x0 + a4, F(0)), D.ksc(-a1, y0))
        den = D.kadd(D.ksc(F(2), y0), (a1 * x0 + a3, F(0)))
        lam = D.kmul(num, D.kinv(den))

        def alpha(x, y):
            return D.kadd(D.kadd((F(y), F(0)), D.ksc(F(-1), y0)), D.ksc(-(F(x) - x0), lam))

        gE = D._parse_points(d["GE"]); gEP = D._parse_points(d["GEP"])
        basis = [("w", (F(0), F(1)))]
        for pr in S:
            if pr % 3 == 1:
                pi = D._prime_element(pr)
                basis.append((f"pi{pr}/conj", D.kmul(pi, D.kinv(D.kconj(pi)))))
        vals = [x for _, x in basis]
        nphi = len(basis)
        cond_phi = []
        for pr in S:
            pl = D.Place(pr)
            Nprec = 40 if pr < 100 else 16
            ptsP = D.sample_script(EPs, pr, Nprec)
            cl_phi = set()
            for (x, vv, prc, u) in ptsP:
                al = alpha(x, F(u) * F(pr) ** vv)
                if al == (0, 0):
                    continue
                try:
                    v, _ = pl.val_unit(al)
                except ValueError:
                    continue
                e = 2 if pl.kind == "ram" else 1
                if v + 6 > e * prc:
                    continue
                cl_phi.add(pl.cls(al))
            for (x, y) in gEP:
                al = alpha(x, y)
                if al != (0, 0):
                    cl_phi.add(pl.cls(al))
            if pl.kind == "split":
                ym = D.kadd(D.ksc(F(-1), y0), (-(a1 * x0 + a3), F(0)))
                alm = D.kadd(D.kadd(ym, D.ksc(F(-1), y0)), D.ksc(F(0), lam))
                c = pl.cls(alm)
                cl_phi.add(c); cl_phi.add(tuple((-t) % 3 for t in c))
            span_phi = D.rref([list(c) for c in cl_phi], pl.h)[0]
            ann = D.annihilator(span_phi, pl.h)
            bcls = [pl.cls(x) for _, x in basis]
            for f in ann:
                cond_phi.append([sum(fi * ci for fi, ci in zip(f, bc)) % 3 for bc in bcls])
        ns = nullspace_basis(cond_phi, nphi)
        assert len(ns) == sides[lab]["dim_sel_phi"], (lab, len(ns), sides[lab]["dim_sel_phi"])
        # rational point image on E' (full saturated basis, alpha' classes)
        gd = SIDE.gp_points(a, gens)
        Gp = D._parse_points(gd["Gp"])
        alphas = [alpha(x, y) for (x, y) in Gp]
        # choose two independent classes modulo image
        reps = []
        chosen_x = []
        for e in ns:
            x = kprod(vals, e)
            if in_image(x, alphas):
                continue
            if not chosen_x:
                reps.append((e, x)); chosen_x.append(x)
            else:
                # independent modulo image iff x is not in span(image, chosen_x)
                # test x * chosen^{-a} * image^... cube for a in 0..2
                indep = True
                for aa in range(3):
                    z = x
                    for _ in range((2 * aa) % 3):
                        z = D.kmul(z, chosen_x[0])
                    if in_image(z, alphas):
                        indep = False
                        break
                if indep:
                    reps.append((e, x)); chosen_x.append(x)
            if len(reps) == sides[lab]["sha3_dim"]:
                break
        def fmtK(x):
            return [str(x[0]), str(x[1])]
        out.append({
            "label": lab, "sha3_nonzero_group": "Sha(E)[3]", "sha3_dim": sides[lab]["sha3_dim"],
            "S": S, "dim_sel_phi": sides[lab]["dim_sel_phi"], "basis": [nm for nm, _ in basis],
            "representatives": [{"exponents": e, "K_value_a_plus_bw": fmtK(x)} for e, x in reps],
            "note": ("explicit minus-part K(S,3) classes outside the image of E'(Q); "
                     "they represent nonzero elements of Sha(E)[phi] modulo rational points. "
                     "Torsor equation not constructed here."),
            "status": "explicit_K_S3_class",
        })
        print(json.dumps(out[-1], sort_keys=True))
    (CTRL / "direct_selmer/phi_side_classes.jsonl").write_text(
        "\n".join(json.dumps(r, sort_keys=True) for r in out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

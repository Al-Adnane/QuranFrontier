#!/usr/bin/env python3.14
"""Verify the explicit minus-part K(S,3) classes for the two E-side (phi) part-2
rank-2 positives.

Method copied from research/ops/extract_rank2_phi_classes.py (the part-2 copy in
sha3_rank2_part2_direct_2026-12-27/scripts differs only in paths).  Differences here:
  * reads the recorded representatives and re-checks them instead of selecting them;
  * includes the E'(Q)[3] torsion generator in the rational point image, matching the
    part-2 deviation in rank2_sha_side.py (needed when E'(Q) has a rational 3-torsion
    point, e.g. r2_155_1331);
  * records image dimensions from the full basis and from the free basis alone, and the
    independence / span checks explicitly.

Writes verify/phi_side_classes_verified.jsonl inside this folder only.
BSD remains OPEN; no claim beyond these finite F3-span checks.
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction as F
from math import isqrt
from pathlib import Path

ROOT = Path("/Users/mac/Desktop/QuranFrontier")
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
MINE = EVID / "r2_rank2_part2_positives_2026-12-27"
SRC = EVID / "sha3_rank2_part2_direct_2026-12-27"
sys.path.insert(0, str(EVID / "sha3_repro_2026-12-27"))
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


def span_contains(x, gens):
    """x in F3-span of gens in K*/K*3 (cube tests)."""
    import itertools
    if not gens:
        return D._is_cube_K(x)
    for exps in itertools.product(range(3), repeat=len(gens)):
        z = x
        for a, e in zip(gens, exps):
            for _ in range((2 * e) % 3):
                z = D.kmul(z, a)
        if D._is_cube_K(z):
            return True
    return False


def in_f3_span(vec, rows):
    """Is vec in the F3 row span of rows (coordinate linear algebra, no cube tests)?"""
    n = len(vec)
    R, piv = D.rref([list(r) for r in rows], n) if rows else ([], [])
    v = [x % 3 for x in vec]
    for r, pc in zip(R, piv):
        if v[pc]:
            fac = v[pc]
            v = [(x - fac * y) % 3 for x, y in zip(v, r)]
    return not any(v)


def class_rank(alphas):
    """Rank in K*/K*3 and cube relations; supports up to three generators."""
    import itertools
    vals = [a for a in alphas if a != (0, 0)]
    n = len(vals)
    if n == 0:
        return 0, []
    if n > 3:
        raise RuntimeError(("too many generators", n))
    rel = []
    for exps in itertools.product(range(3), repeat=n):
        if not any(exps):
            continue
        z = kprod(vals, exps)
        if D._is_cube_K(z):
            rel.append(list(exps))
    kernel_size = 1 + len(rel)
    rank = n
    k = kernel_size
    while k > 1:
        if k % 3:
            raise RuntimeError(("unexpected kernel size", kernel_size, rel))
        k //= 3
        rank -= 1
    return rank, rel


def gp_points_full(a, gens):
    """Same PART-2 patched gp_points: saturated bases plus E'(Q) torsion generator."""
    s = f"""
E0=ellinit({a});
G0=ellsaturation(E0,{gens},10000);
print("G0\\t",G0);
iso=ellisogeny(E0,[0,0]); Ep=ellinit(iso[1]);
r=ellrank(Ep,12); print("RP\\t",[r[1],r[2]]); print("Gp\\t",ellsaturation(Ep,r[4],10000));
print("TOR\\t",[elltors(E0)[1],elltors(Ep)[1]]);
TPp=elltors(Ep)[3]; print("TP\\t",if(#TPp==0,"[]",TPp));
"""
    d = {}
    for ln in D.gp(s):
        if "\t" in ln:
            k, v = ln.split("\t", 1)
            d[k.strip()] = v.strip()
    return d


def build_alpha(a, T, gens):
    d = D.gp_data(a, T, gens)
    ET = [F(t) for t in d["ET"].strip("[]").split(",")]
    EP = [F(t) for t in d["EP"].strip("[]").split(",")]
    ETs = "[" + ",".join(str(t) for t in ET) + "]"
    EPs = "[" + ",".join(str(t) for t in EP) + "]"
    S = sorted(set(int(x) for x in D.parse_vec(d["S"])))
    x0s = d["X0"].strip("[]").split(",")
    assert len(x0s) == 3
    x0, Bq, Dq = (F(t.strip(" []")) for t in x0s)
    s2 = Dq / F(-3)
    sq = F(isqrt(s2.numerator), isqrt(s2.denominator))
    assert sq * sq == s2
    y0 = (F(-Bq) / 2 + sq / 2, sq)
    a1, a2, a3, a4, a6 = EP
    num = D.kadd((3 * x0**2 + 2 * a2 * x0 + a4, F(0)), D.ksc(-a1, y0))
    den = D.kadd(D.ksc(F(2), y0), (a1 * x0 + a3, F(0)))
    lam = D.kmul(num, D.kinv(den))

    def alpha(x, y):
        return D.kadd(D.kadd((F(y), F(0)), D.ksc(F(-1), y0)), D.ksc(-(F(x) - x0), lam))

    ctx = {"y0": y0, "a1": a1, "a3": a3, "x0": x0, "lam": lam}
    return d, S, EPs, alpha, ctx


def local_conditions(S, EPs, alpha, d, ctx):
    gEP = D._parse_points(d["GEP"])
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
            ym = D.kadd(D.ksc(F(-1), ctx["y0"]), (-(ctx["a1"] * ctx["x0"] + ctx["a3"]), F(0)))
            al = D.kadd(D.kadd(ym, D.ksc(F(-1), ctx["y0"])), D.ksc(F(0), ctx["lam"]))
            c = pl.cls(al)
            cl_phi.add(c)
            cl_phi.add(tuple((-t) % 3 for t in c))
        span_phi = D.rref([list(c) for c in cl_phi], pl.h)[0]
        ann = D.annihilator(span_phi, pl.h)
        bcls = [pl.cls(x) for _, x in basis]
        for f in ann:
            cond_phi.append([sum(fi * ci for fi, ci in zip(f, bc)) % 3 for bc in bcls])
    return basis, vals, cond_phi


def main() -> int:
    records = {json.loads(l)["label"]: json.loads(l)
               for l in open(MINE / "direct_selmer/phi_side_classes.jsonl") if l.strip()}
    existing = {json.loads(l)["label"]: json.loads(l)
                for l in open(SRC / "direct_selmer/phi_side_classes.jsonl") if l.strip()}
    sides = {json.loads(l)["label"]: json.loads(l)
             for l in open(MINE / "direct_selmer/sha_side.jsonl") if l.strip()}
    cand = {}
    for l in open(MINE / "inputs/part2_7.tsv"):
        p = l.rstrip("\n").split("\t")
        cand[p[0]] = p
    out = []
    for lab in sorted(records):
        rec = records[lab]
        p = cand[lab]
        a = json.loads(p[1]); T = json.loads(p[2]); gens = p[4]
        d, S, EPs, alpha, ctx = build_alpha(a, T, gens)
        basis, vals, cond_phi = local_conditions(S, EPs, alpha, d, ctx)
        ns = nullspace_basis(cond_phi, len(basis))
        dim_sel = len(ns)
        # rational image on E', full (free + torsion) and free-only
        gd = gp_points_full(a, gens)
        Gp = D._parse_points(gd["Gp"])
        TPp = D._parse_points(gd["TP"]) if "TP" in gd else []
        als_free = [alpha(x, y) for (x, y) in Gp]
        als_full = als_free + [alpha(x, y) for (x, y) in TPp]
        dim_img_free, rel_free = class_rank(als_free)
        dim_img_full, rel_full = class_rank(als_full)
        shapes = {
            "label": lab,
            "S": S,
            "basis_matches": [nm for nm, _ in basis] == rec["basis"],
            "matches_existing_phi_side_classes_record": rec == existing.get(lab),
            "basis": [nm for nm, _ in basis],
            "dim_sel_phi_computed": dim_sel,
            "dim_sel_phi_recorded": rec["dim_sel_phi"],
            "dim_sel_matches_sha_side": dim_sel == sides[lab]["dim_sel_phi"],
            "torsion_orders": gd["TOR"],
            "Eprime_torsion_generators": [[str(x), str(y)] for x, y in TPp],
            "dim_image_free_only": dim_img_free,
            "dim_image_full": dim_img_full,
            "image_full_matches_sha_side": dim_img_full == sides[lab]["dim_image_Eprime_over_phiE"],
            "cube_relations_full": rel_full,
            "dim_sha_E_phi": dim_sel - dim_img_full,
            "reps": [],
        }
        xs = []
        for r in rec["representatives"]:
            e = [int(x) for x in r["exponents"]]
            x = (F(r["K_value_a_plus_bw"][0]), F(r["K_value_a_plus_bw"][1]))
            x_from_e = kprod(vals, e)
            local_ok = all(sum(ri * ei for ri, ei in zip(row, e)) % 3 == 0 for row in cond_phi)
            in_selmer_span = in_f3_span(e, ns)
            is_cube = D._is_cube_K(x)
            in_img = span_contains(x, als_full)
            xs.append(x)
            shapes["reps"].append({
                "exponents": e,
                "K_value": [str(x[0]), str(x[1])],
                "value_matches_exponents": x == x_from_e,
                "satisfies_all_local_conditions": local_ok,
                "in_selmer_basis_span": in_selmer_span,
                "is_trivial_mod_cubes": is_cube,
                "in_rational_image_full": in_img,
                "outside_rational_image": (not in_img) and (not is_cube),
            })
        # independence of rep 2 modulo span(image, rep 1)
        indep = None
        span_ok = None
        if len(xs) == 2:
            x1, x2 = xs
            indep = True
            for aa in range(3):
                z = x2
                for _ in range((2 * aa) % 3):
                    z = D.kmul(z, x1)
                if span_contains(z, als_full):
                    indep = False
                    break
            span_ok = (dim_img_full + 2 == dim_sel) and indep and all(
                rr["outside_rational_image"] and rr["value_matches_exponents"]
                and rr["satisfies_all_local_conditions"] for rr in shapes["reps"])
        shapes["independent_mod_rational_image"] = indep
        shapes["two_reps_span_full_sha_E_phi_quotient"] = span_ok
        shapes["ok"] = bool(
            shapes["basis_matches"] and shapes["dim_sel_matches_sha_side"]
            and shapes["image_full_matches_sha_side"]
            and shapes["dim_sha_E_phi"] == 2
            and indep is True and span_ok is True
        )
        out.append(shapes)
        print(json.dumps(shapes, sort_keys=True))
    (MINE / "verify/phi_side_classes_verified.jsonl").write_text(
        "\n".join(json.dumps(r, sort_keys=True) for r in out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

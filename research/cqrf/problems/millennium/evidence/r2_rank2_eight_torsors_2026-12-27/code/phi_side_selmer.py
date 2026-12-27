#!/usr/bin/env python3
"""Phi-side (Sha(E)[phi]) Selmer bookkeeping + explicit minus-part K(S,3) class
representatives for the three phi-side rank-2 controls:
  r2_159_449   (part-1 queue; stored phi_side_classes.jsonl record cross-checked here)
  r2_155_1331, r2_174_1009  (part-2 queue; direct Selmer in out/phi_side_direct_results.jsonl)

Adapted from research/ops/extract_rank2_phi_classes.py (which produced
phi_side_classes.jsonl for r2_124_239 / r2_159_449), re-pointed at this evidence
directory.  The K-value of each class is authoritative; exponent vectors are in the
basis (w, pi_p/conj(p)) for p = 1 mod 3 in S.

Additive, machine-bounded; BSD remains OPEN; no Sha finiteness / #Sha claims.
"""
from __future__ import annotations

import itertools
import json
import sys
from fractions import Fraction as F
from math import isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
LOGS = HERE.parent / "logs"
ROOT = Path("/Users/mac/Desktop/QuranFrontier")
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
CTRL1 = EVID / "sha3_rank2_controls_2026-12-27"
CTRL2 = EVID / "sha3_rank2_controls_part2_2026-12-27"
sys.path.insert(0, str(ROOT / "research/ops"))
sys.path.insert(0, str(EVID / "sha3_repro_2026-12-27"))
import rank2_sha_side as SIDE  # noqa: E402
import sel_phi_direct as D  # noqa: E402

PHI_LABELS = ["r2_159_449", "r2_155_1331", "r2_174_1009"]
EXPECTED = {  # direct-Selmer dims, source noted per label
    "r2_159_449": ("sha3_rank2_controls_2026-12-27/direct_selmer/results.jsonl", 4, 1, 2),
    "r2_155_1331": ("out/phi_side_direct_results.jsonl", 4, 1, 2),
    "r2_174_1009": ("out/phi_side_direct_results.jsonl", 4, 1, 2),
}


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


def in_image(x, alphas):
    if not alphas:
        return D._is_cube_K(x)
    for exps in itertools.product(range(3), repeat=len(alphas)):
        z = x
        for a, e in zip(alphas, exps):
            for _ in range((2 * e) % 3):
                z = D.kmul(z, a)
        if D._is_cube_K(z):
            return True
    return False


def classify(x, vals):
    """Unique exponent vector e with kprod(vals,e) == x mod K*^3 (vals = full basis)."""
    for e in itertools.product(range(3), repeat=len(vals)):
        q = D.kmul(x, D.kinv(kprod(vals, e)))
        if D._is_cube_K(q):
            return list(e)
    raise RuntimeError(("not classified", x))


def span3(rows, n):
    basis = []
    for r in rows:
        r = [x % 3 for x in r]
        for b in basis:
            piv = next(i for i, x in enumerate(b) if x)
            if r[piv]:
                f = r[piv]
                r = [(x - f * y) % 3 for x, y in zip(r, b)]
        if any(r):
            piv = next(i for i, x in enumerate(r) if x)
            r = [(x * {1: 1, 2: 2}[r[piv]]) % 3 for x in r]
            basis.append(r)
    span = {tuple([0] * n)}
    for b in basis:
        span |= {tuple((x + m * y) % 3 for x, y in zip(v, b)) for v in list(span) for m in (1, 2)}
    return span


def load_candidates():
    cands = {}
    for path in (CTRL1 / "candidates.tsv", CTRL2 / "candidates.tsv"):
        for ln in open(path):
            p = ln.rstrip("\n").split("\t")
            if p[0] in PHI_LABELS:
                cands[p[0]] = p
    return cands


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    LOGS.mkdir(parents=True, exist_ok=True)
    cands = load_candidates()
    assert set(cands) == set(PHI_LABELS)

    # part-1 stored record for r2_159_449 (cross-check target)
    stored = None
    for ln in open(CTRL1 / "direct_selmer/phi_side_classes.jsonl"):
        r = json.loads(ln)
        if r["label"] == "r2_159_449":
            stored = r
    assert stored is not None and stored["status"] == "explicit_K_S3_class"

    # direct-Selmer dims
    direct = {}
    for lab, (src, dphi, dhat, exc) in EXPECTED.items():
        path = (OUT / Path(src).name) if src.startswith("out/") else (
            ROOT / "research/cqrf/problems/millennium/evidence" / src)
        for ln in open(path):
            r = json.loads(ln)
            if r.get("label") == lab:
                assert r.get("dim_sel_phi_direct") == dphi, (lab, r)
                assert r.get("dim_sel_phihat_direct") == dhat, (lab, r)
                assert r.get("excess_direct") == exc, (lab, r)
                assert r.get("complete") is True, (lab, r)
                direct[lab] = {"source": src, "dim_sel_phi": dphi,
                               "dim_sel_phihat": dhat, "excess": exc,
                               "dim_minus_K_S3": r.get("dim_minus_K_S3")}
    assert set(direct) == set(PHI_LABELS)

    out_records = []
    for lab in PHI_LABELS:
        p = cands[lab]
        a = json.loads(p[1])
        T = json.loads(p[2])
        rank = int(p[3])
        gens = p[4]
        a3 = int(a[2])
        print(f"=== {lab} a={a} rank={rank}")

        d = D.gp_data(a, T, gens)
        ET = [F(t) for t in d["ET"].strip("[]").split(",")]
        EP = [F(t) for t in d["EP"].strip("[]").split(",")]
        EPs = "[" + ",".join(str(t) for t in EP) + "]"
        S = D.parse_vec(d["S"])
        S = sorted(set(int(x) for x in S))
        x0s = d["X0"].strip("[]").split(",")
        assert len(x0s) == 3
        x0, Bq, Dq = (F(t.strip(" []")) for t in x0s)
        s2 = Dq / F(-3)
        sq = F(isqrt(s2.numerator), isqrt(s2.denominator))
        assert sq * sq == s2
        y0 = (F(-Bq) / 2 + sq / 2, sq)
        a1, a2, a3_, a4, a6 = EP
        num = D.kadd((3 * x0 ** 2 + 2 * a2 * x0 + a4, F(0)), D.ksc(-a1, y0))
        den = D.kadd(D.ksc(F(2), y0), (a1 * x0 + a3_, F(0)))
        lam = D.kmul(num, D.kinv(den))

        def alpha(x, y):
            return D.kadd(D.kadd((F(y), F(0)), D.ksc(F(-1), y0)),
                          D.ksc(-(F(x) - x0), lam))

        gE = D._parse_points(d["GE"])
        gEP = D._parse_points(d["GEP"])
        basis = [("w", (F(0), F(1)))]
        for pr in S:
            if pr % 3 == 1:
                pi = D._prime_element(pr)
                basis.append((f"pi{pr}/conj", D.kmul(pi, D.kinv(D.kconj(pi)))))
        vals = [x for _, x in basis]
        nphi = len(basis)
        cond_phi = []
        place_log = {}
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
                ym = D.kadd(D.ksc(F(-1), y0), (-(a1 * x0 + a3_), F(0)))
                alm = D.kadd(D.kadd(ym, D.ksc(F(-1), y0)), D.ksc(F(0), lam))
                c = pl.cls(alm)
                cl_phi.add(c)
                cl_phi.add(tuple((-t) % 3 for t in c))
            span_phi = D.rref([list(c) for c in cl_phi], pl.h)[0]
            ann = D.annihilator(span_phi, pl.h)
            bcls = [pl.cls(x) for _, x in basis]
            for f in ann:
                cond_phi.append([sum(fi * ci for fi, ci in zip(f, bc)) % 3 for bc in bcls])
            place_log[str(pr)] = {"kind": pl.kind, "span_size": 3 ** len(span_phi),
                                 "annihilator_rows": len(ann)}
        ns = nullspace_basis(cond_phi, nphi)
        assert len(ns) == direct[lab]["dim_sel_phi"], (lab, len(ns))
        ns_span = span3(ns, nphi)
        assert len(ns_span) == 3 ** len(ns)
        print("  S", S, "basis", [nm for nm, _ in basis], "Selmer dim", len(ns),
              "places", place_log)

        # image of E'(Q): alpha' Kummer classes of the saturated basis
        gd = SIDE.gp_points(a, gens)
        G0 = D._parse_points(gd["G0"])
        Gp = D._parse_points(gd["Gp"])
        als = [alpha(x, y) for (x, y) in Gp]
        dim_img_phi, rel = SIDE.class_rank_K(als)
        img_vecs = [classify(x, vals) for x in als if x != (0, 0)]
        img_span = span3(img_vecs, nphi)
        assert len(img_span) == 3 ** dim_img_phi, (lab, len(img_span), dim_img_phi)
        assert img_span <= ns_span, (lab, "image of E'(Q) not inside Sel^phi")
        # phihat-side image for the bookkeeping identity dim img_phi + dim img_hat = r+1
        def vp(n, pr):
            if n == 0:
                return 10 ** 9
            v = 0
            while n % pr == 0:
                n //= pr
                v += 1
            return v
        y_rows = []
        for (x, y) in G0:
            if y != 0:
                y_rows.append([(vp(y.numerator, pr) - vp(y.denominator, pr)) % 3
                               for pr in S])
        y_rows.append([(vp(F(1, a3).numerator, pr) - vp(F(1, a3).denominator, pr)) % 3
                       for pr in S])
        hat_span = span3(y_rows, len(S))
        import math
        dim_img_hat = round(math.log(len(hat_span), 3))
        print("  image dims: phi", dim_img_phi, rel, "phihat", dim_img_hat)
        assert dim_img_phi + dim_img_hat == rank + 1, (lab, dim_img_phi, dim_img_hat)
        shae = direct[lab]["dim_sel_phi"] - dim_img_phi
        shaep = direct[lab]["dim_sel_phihat"] - dim_img_hat
        print("  Sha dims: Sha(E)[phi]", shae, "Sha(E')[phihat]", shaep)
        assert shae == 2 and shaep == 0, (lab, shae, shaep)

        # two representatives outside the image, independent mod image, spanning Sel/image
        reps = []
        chosen = set(img_span)
        for e in ns:
            et = tuple(e)
            if et not in chosen:
                reps.append(list(e))
                chosen = span3(img_vecs + reps, nphi)
                if chosen == ns_span:
                    break
        assert len(reps) >= 2 and span3(img_vecs + reps, nphi) == ns_span, (lab, reps)
        reps = reps[:2]

        rec = {
            "label": lab,
            "model": a,
            "rank": rank,
            "S": S,
            "basis": [nm for nm, _ in basis],
            "torsion": gd.get("TOR"),
            "ep_rank_bounds": gd.get("RP"),
            "G0_saturated": [[str(x), str(y)] for x, y in G0],
            "Gp_saturated": [[str(x), str(y)] for x, y in Gp],
            "dim_sel_phi": direct[lab]["dim_sel_phi"],
            "dim_sel_phihat": direct[lab]["dim_sel_phihat"],
            "dim_minus_K_S3": nphi,
            "dim_image_Eprime_over_phiE": dim_img_phi,
            "dim_image_E_over_phihatEprime": dim_img_hat,
            "dim_Sha_E_phi": shae,
            "dim_Sha_Eprime_phihat": shaep,
            "excess": direct[lab]["excess"],
            "direct_selmer_source": direct[lab]["source"],
            "image_K_values": [[str(x), str(y)] for x, y in als],
            "image_class_vectors": img_vecs,
            "cube_relations": rel,
            "admissible_count": 3 ** len(ns),
            "image_count": 3 ** len(img_vecs),
            "representatives": [
                {"exponents": e, "K_value_a_plus_bw": [str(x), str(x2)]}
                for e, x, x2 in
                [(e, kprod(vals, e)[0], kprod(vals, e)[1]) for e in reps]],
            "status": "explicit_K_S3_class",
            "note": ("explicit minus-part K(S,3) classes outside the image of E'(Q); "
                     "nonzero elements of Sha(E)[phi] modulo rational points under the "
                     "direct Selmer computation. Torsor equation built in "
                     "phi_side_torsors pipeline."),
        }

        # cross-check against the part-1 stored record for r2_159_449
        if lab == "r2_159_449":
            assert stored["S"] == S and stored["basis"] == rec["basis"], (stored["S"], S)
            stored_ex = []
            for srep in stored["representatives"]:
                kv = (F(srep["K_value_a_plus_bw"][0]), F(srep["K_value_a_plus_bw"][1]))
                e = classify(kv, vals)
                assert in_image(kv, als) is False, (lab, "stored rep in image")
                assert tuple(e) in ns_span, (lab, "stored rep not Selmer", e)
                stored_ex.append({"exponents": e,
                                  "stored_exponents": srep["exponents"],
                                  "K_value_a_plus_bw": srep["K_value_a_plus_bw"]})
            assert span3(img_vecs + [s["exponents"] for s in stored_ex], nphi) == ns_span, \
                (lab, "stored reps do not span Sel/image")
            # mine and stored generate the same quotient
            assert span3(img_vecs + reps, nphi) == ns_span
            rec["stored_part1_crosscheck"] = {
                "stored_file": "sha3_rank2_controls_2026-12-27/direct_selmer/phi_side_classes.jsonl",
                "stored_reps_admissible_and_span_quotient": True,
                "recomputed_from_K_values": stored_ex,
                "my_reps_equal_stored_as_classes": sorted(
                    tuple(s["exponents"]) for s in stored_ex) == sorted(tuple(e) for e in reps),
            }
            print("  part-1 stored cross-check OK;",
                  rec["stored_part1_crosscheck"]["my_reps_equal_stored_as_classes"])
        if lab in ("r2_155_1331", "r2_174_1009"):
            # cross-check dims against the part-2 blind descent record
            for ln in open(CTRL2 / "results.jsonl"):
                r2 = json.loads(ln)
                if r2.get("label") == lab:
                    assert r2["dim_sel_phi"] == 4 and r2["dim_sel_phihat"] == 1
                    assert r2["excess"] == 2
                    rec["part2_blind_crosscheck"] = {"dim_sel_phi": 4,
                                                     "dim_sel_phihat": 1, "excess": 2,
                                                     "match": True}
        print(json.dumps(rec, sort_keys=True))
        out_records.append(rec)

    body = {"schema_version": "R2_EIGHT_TORSORS-PHISIDE-SEL-1.0",
            "labels": PHI_LABELS, "records": out_records}
    body["digest"] = __import__("hashlib").sha256(
        json.dumps(body, sort_keys=True).encode()).hexdigest()
    (OUT / "phi_side_selmer.jsonl").write_text(json.dumps(body, indent=1, sort_keys=True) + "\n")
    print("WROTE", OUT / "phi_side_selmer.jsonl")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

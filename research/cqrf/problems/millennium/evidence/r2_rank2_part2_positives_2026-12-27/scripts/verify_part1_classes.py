#!/usr/bin/env python3.14
"""Verification of the part-1 (10 controls) explicit Selmer classes, using the same
methods and checks as the part-2 verification scripts.  Read-only on part-1 evidence;
writes verify/part1_*_classes_verified.jsonl inside this folder only.

This is an independent re-check of the existing part-1 records, not a new computation:
  * E'-side (8 curves): Q(S,3) admissibility recomputed with sha3_isogeny_descent.OLD.run,
    image span from saturated E generators and alpha(T)=1/a3, reps checked outside image
    and independent, span(image, reps) = full admissible set.
  * E-side (2 curves): minus-part K(S,3) local conditions recomputed as in
    extract_rank2_phi_classes.py; reps checked against full rational image on E'
    (including any E'(Q)[3] generator) and independent.
BSD remains OPEN; finite F3-span checks conditional on local completeness.
"""
from __future__ import annotations

import importlib.util
import itertools
import json
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path("/Users/mac/Desktop/QuranFrontier")
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
MINE = EVID / "r2_rank2_part2_positives_2026-12-27"
P1 = EVID / "sha3_rank2_controls_2026-12-27/direct_selmer"
sys.path.insert(0, str(EVID / "sha3_repro_2026-12-27"))
sys.path.insert(0, str(ROOT / "research/cqrf/problems/millennium/tooling"))
import sel_phi_direct as D  # noqa: E402
import sha3_isogeny_descent as OLD  # noqa: E402


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


VSC = load_module("verify_selmer_classes", MINE / "scripts/verify_selmer_classes.py")
VPC = load_module("verify_phi_classes", MINE / "scripts/verify_phi_classes.py")
SIDE = VSC.SIDE


def main():
    sides = {json.loads(l)["label"]: json.loads(l)
             for l in open(P1 / "sha_side.jsonl") if l.strip()}
    cand = {}
    for l in open(P1 / "controls.tsv"):
        p = l.rstrip("\n").split("\t")
        cand[p[0]] = p

    # ---------- E'-side (phihat) ----------
    sha_classes = {json.loads(l)["label"]: json.loads(l)
                   for l in open(P1 / "sha_classes.jsonl") if l.strip()}
    out_hat = []
    for lab in sorted(sha_classes):
        rec = sha_classes[lab]
        if rec.get("status") != "explicit_Q_S3_class":
            continue
        side = sides[lab]
        p = cand[lab]
        a = json.loads(p[1]); T = json.loads(p[2]); gens = p[4]
        gd = SIDE.gp_points(a, gens)
        G0 = D._parse_points(gd["G0"])
        res = OLD.run(lab, a, T, {"rank": 2, "gens": VSC.gp_pts(G0)})
        S = list(res["S"])
        images = {pr: set(map(tuple, res["local"][str(pr)]["image_classes"])) for pr in S}
        cols = {pr: [OLD.rational_class(pr, F(q)) for q in S] for pr in S}
        admissible = []
        for e in itertools.product(range(3), repeat=len(S)):
            ok = True
            for pr in S:
                h = OLD.hdim(pr)
                vec = tuple(sum(e[j] * cols[pr][j][i] for j in range(len(S))) % 3
                            for i in range(h))
                if vec not in images[pr]:
                    ok = False
                    break
            if ok:
                admissible.append(list(e))
        gys = OLD.global_alpha_classes(a, VSC.gp_pts(G0), a, T)
        img_rows = [VSC.rat_vec(y, S) for y in gys if y != 0]
        img_rows.append(VSC.rat_vec(F(1, int(a[2])), S))
        img_span, _ = VSC.vec_span3(img_rows, len(S))
        admissible_set = set(map(tuple, admissible))
        reps = []
        all_ok = True
        for r in rec["representatives"]:
            e = tuple(r["exponents"])
            xnum = 1
            for pr, ex in zip(S, e):
                if ex:
                    xnum *= pr ** ex
            in_adm = e in admissible_set
            in_img = e in img_span
            reps.append({
                "exponents": list(e),
                "x_numerator": r["x_numerator"],
                "x_matches_exponents": r["x_numerator"] == xnum,
                "in_admissible_set": in_adm,
                "in_rational_image": in_img,
                "outside_rational_image": in_adm and not in_img,
            })
            if not (in_adm and not in_img and r["x_numerator"] == xnum):
                all_ok = False
        indep = True
        span_prev = set(img_span)
        for idx, r in enumerate(reps):
            e = tuple(r["exponents"])
            if e in span_prev:
                indep = False
            span_prev = VSC.row_space(img_rows + [[x for x in t["exponents"]]
                                                  for t in reps[:idx + 1]], len(S))
        spans_all = span_prev == admissible_set
        dims_ok = (len(admissible) == 3 ** side["dim_sel_phihat"]
                   and len(img_span) == 3 ** side["dim_image_E_over_phihatEprime"]
                   and S == side["S"])
        out = {
            "label": lab, "S": S, "dim_admissible": side["dim_sel_phihat"],
            "admissible_count": len(admissible), "dim_image": side["dim_image_E_over_phihatEprime"],
            "image_span_size": len(img_span), "dim_quotient": side["sha3_dim"],
            "image_y_classes": [str(y) for y in gys], "image_vectors": img_rows,
            "reps": reps, "all_reps_admissible_and_outside_image": all_ok,
            "independent_mod_rational_image": indep,
            "span_image_plus_reps_equals_admissible": spans_all,
            "dims_ok": dims_ok, "ok": bool(all_ok and indep and spans_all and dims_ok),
        }
        out_hat.append(out)
        print("HAT", json.dumps(out, sort_keys=True))
    (MINE / "verify/part1_selmer_classes_verified.jsonl").write_text(
        "\n".join(json.dumps(r, sort_keys=True) for r in out_hat) + "\n")

    # ---------- E-side (phi) ----------
    phi_recs = {json.loads(l)["label"]: json.loads(l)
                for l in open(P1 / "phi_side_classes.jsonl") if l.strip()}
    out_phi = []
    for lab in sorted(phi_recs):
        rec = phi_recs[lab]
        p = cand[lab]
        a = json.loads(p[1]); T = json.loads(p[2]); gens = p[4]
        d, S, EPs, alpha, ctx = VPC.build_alpha(a, T, gens)
        basis, vals, cond_phi = VPC.local_conditions(S, EPs, alpha, d, ctx)
        ns = VPC.nullspace_basis(cond_phi, len(basis))
        dim_sel = len(ns)
        gd = VPC.gp_points_full(a, gens)
        Gp = D._parse_points(gd["Gp"])
        TPp = D._parse_points(gd["TP"]) if "TP" in gd else []
        als_free = [alpha(x, y) for (x, y) in Gp]
        als_full = als_free + [alpha(x, y) for (x, y) in TPp]
        dim_img_free, _ = VPC.class_rank(als_free)
        dim_img_full, rel_full = VPC.class_rank(als_full)
        out = {
            "label": lab, "S": S,
            "basis_matches": [nm for nm, _ in basis] == rec["basis"],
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
            x_from_e = VPC.kprod(vals, e)
            local_ok = all(sum(ri * ei for ri, ei in zip(row, e)) % 3 == 0 for row in cond_phi)
            in_selmer_span = VPC.in_f3_span(e, ns)
            is_cube = D._is_cube_K(x)
            in_img = VPC.span_contains(x, als_full)
            xs.append(x)
            out["reps"].append({
                "exponents": e, "K_value": [str(x[0]), str(x[1])],
                "value_matches_exponents": x == x_from_e,
                "satisfies_all_local_conditions": local_ok,
                "in_selmer_basis_span": in_selmer_span,
                "is_trivial_mod_cubes": is_cube,
                "in_rational_image_full": in_img,
                "outside_rational_image": (not in_img) and (not is_cube),
            })
        indep = None
        span_ok = None
        if len(xs) == 2:
            x1, x2 = xs
            indep = True
            for aa in range(3):
                z = x2
                for _ in range((2 * aa) % 3):
                    z = D.kmul(z, x1)
                if VPC.span_contains(z, als_full):
                    indep = False
                    break
            span_ok = (dim_img_full + 2 == dim_sel) and indep and all(
                rr["outside_rational_image"] and rr["value_matches_exponents"]
                and rr["satisfies_all_local_conditions"] for rr in out["reps"])
        out["independent_mod_rational_image"] = indep
        out["two_reps_span_full_sha_E_phi_quotient"] = span_ok
        out["ok"] = bool(
            out["basis_matches"] and out["dim_sel_matches_sha_side"]
            and out["image_full_matches_sha_side"] and out["dim_sha_E_phi"] == 2
            and indep is True and span_ok is True)
        out_phi.append(out)
        print("PHI", json.dumps(out, sort_keys=True))
    (MINE / "verify/part1_phi_side_classes_verified.jsonl").write_text(
        "\n".join(json.dumps(r, sort_keys=True) for r in out_phi) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

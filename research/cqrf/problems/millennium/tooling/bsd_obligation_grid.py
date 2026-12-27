"""BSD obligation grid: strata x obligations, with status, source and blocker kept apart.

Every cell is one of:

    PROVED        unconditional theorem (source names it) — or, for a specific curve,
                  a machine-bounded certificate (provenance = "machine_bounded")
    DERIVED       follows from another PROVED cell (derived_from)
    CONDITIONAL   proved under explicit hypotheses (blocked_by lists them)
    NUMERICAL     finite/precision-bounded computation, not a proof
    OPEN          theoretical open boundary (blocked_by names it; not a compute ticket)
    UNMODELED     discharged by a missing computation/implementation (blocked_by names it)

Rule for each cycle: a cell may move only with a source; a curve-specific machine-bounded
cell never lifts a general cell. BSD remains OPEN.

    python3.14 -m research.cqrf.problems.millennium.tooling.bsd_obligation_grid --write
    python3.14 -m research.cqrf.problems.millennium.tooling.bsd_obligation_grid --check
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

OUT = Path(__file__).resolve().parents[1] / "evidence" / "bsd_obligation_grid.json"
SCHEMA_VERSION = "BSD-GRID-1.0"

STATUSES = ("PROVED", "DERIVED", "CONDITIONAL", "NUMERICAL", "OPEN", "UNMODELED")
PROVENANCES = ("theoretical", "machine_bounded", "numerical")

#: The four rank-3 curves of cycle 1 (R = 20 box), with their local data.
#: c_p values come from PARI `elllocalred`: every odd bad prime has Kodaira type I1
#: (c_p = 1), so for this batch product(c_p) == c_2 (batch-local collapse; re-split on
#: the next batch).
CURVES: Dict[str, Dict[str, Any]] = {
    "(-16,1)": {"a": -16, "b": 1, "N": 65428, "c2": 3, "c_product": 3, "tors": 1,
                "odd": [[11, 1], [1487, 1]]},
    "(-13,4)": {"a": -13, "b": 4, "N": 66848, "c2": 2, "c_product": 2, "tors": 1,
                "odd": [[2089, 1]]},
    "(14,1)": {"a": 14, "b": 1, "N": 88024, "c2": 2, "c_product": 2, "tors": 1,
               "odd": [[11003, 1]]},
    "(19,16)": {"a": 19, "b": 16, "N": 274784, "c2": 2, "c_product": 2, "tors": 1,
                "odd": [[31, 1], [277, 1]]},
}

#: G4 independent reproduction receipts (owner-approved CERTIFIED_NONVANISHING 2026-12-27).
#: Keyed by curve key; file_sha256 is the receipt's own digest, script_sha256 is the
#: digest of research/cqrf/problems/millennium/tooling/certified_lderiv_g4.py.
G4_RECEIPTS = {
    "(-16,1)": ("receipt_curve0_N65428.json",
                "f74093de9d5b0c8b911c5d121b0124d7b9ef52e6ce704e74ed4de05e33e2c344"),
    "(-13,4)": ("receipt_curve1_N66848.json",
                "155a6e4c1baea57e35a2e987703c3a62c22c94fddcb0521dcebd1746de421287"),
    "(14,1)": ("receipt_curve2_N88024.json",
               "93009e5db91bb07cc7a287797de1100da6aa2a5f07ad497097028065c01acee9"),
    "(19,16)": ("receipt_curve3_N274784.json",
                "322af49100f0aa790f4d7c3014b6964791e3952913f7fcbede02e5cee47a75b9"),
}
G4_SCRIPT_SHA256 = "46f55029a04f5f48e7a759b02988bd40468b0548eff2dea5e0a3d9e2ca73eef9"

#: a_p from PARI ellap (2026-12-27); p=5 and p=7 are good ordinary for all four
#: curves, so the earlier "first good ordinary prime p=47" claim in the grid was wrong.
ORDINARY_AP = {
    "(-16,1)": {"5": -2, "7": -4},
    "(-13,4)": {"5": -1, "7": -2},
    "(14,1)": {"5": -2, "7": -4},
    "(19,16)": {"5": -2, "7": -1},
}

#: Six caveats attached to every CERTIFIED_NONVANISHING / rank_equality cell.
G4_CAVEATS = (
    "Caveats (6): (1) the G4 run's |Gamma| lower bound takes the minimum of float "
    "cell endpoints times 0.99 — a judgement, not a pure Arb ball bound; this is "
    "SUPERSEDED by the independent H1 rigorous Arb bound "
    "(evidence/certified_lderiv/h1/curve*/receipt.json, agent 7, 2026-12-27), which "
    "encloses |1/Gamma| with acb.rgamma and has no float factor — all four H1 balls "
    "exclude zero and overlap G4; the curve-274784 rgamma rerun (M=15076, "
    "sup|1/Gamma|≈2.068, min|Gamma| >= 0.4836) supersedes the old looser "
    "Gamma-division bound (0.0045), still rigorous; "
    "(2) the root number eps=-1 comes from PARI ellrootno, not derived here; "
    "(3) the tail bound is checked by hand and numerically, not machine-proved; "
    "(4) |a_n| <= d(n)sqrt(n) is a theorem (Hecke multiplicativity + Deligne) but "
    "checked computationally only up to M (7314-15106); "
    "(5) a_p at bad primes come from PARI (good-prime a_p cross-checked against ellan "
    "and by point counts); "
    "(6) G1-G3 and G4 share the PARI/Arb toolchain and the AFE method; G4's general-r "
    "aliasing bound and |Gamma| cover were re-derived by hand, not in Lean."
)


def _cells() -> List[Dict[str, Any]]:
    c: List[Dict[str, Any]] = []

    def add(cid: str, stratum: str, obligation: str, status: str, claim: str,
            source: str, *, provenance: str = "theoretical", blocked_by: Optional[List[str]] = None,
            derived_from: Optional[str] = None, note: str = "") -> None:
        c.append({"id": cid, "stratum": stratum, "obligation": obligation, "status": status,
                  "claim": claim, "source": source, "provenance": provenance,
                  "blocked_by": blocked_by or [], "derivedFrom": derived_from, "note": note})

    # ---- general cells (Track T; no curve-specific computation lifts them) -------------
    add("general.analytic_continuation", "all E/Q", "L(E,s) entire; functional equation",
        "PROVED", "L(E,s) is entire and satisfies s <-> 2-s.",
        "modularity: Wiles 1995; Taylor-Wiles 1995; Breuil-Conrad-Diamond-Taylor 2001")
    add("general.rank_eq_an0", "analytic rank 0", "rank E(Q) = ord_{s=1} L",
        "PROVED", "L(E,1) != 0 => rank 0 and Sha finite.",
        "Gross-Zagier 1986; Kolyvagin 1988")
    add("general.rank_eq_an1", "analytic rank 1", "rank E(Q) = ord_{s=1} L",
        "PROVED", "L'(E,1) != 0 => rank 1 and Sha finite.",
        "Gross-Zagier 1986; Kolyvagin 1988")
    add("general.rank_eq_an_ge2", "analytic rank >= 2", "rank E(Q) = ord_{s=1} L",
        "OPEN", "rank equality for analytic rank >= 2 is open.",
        "Track T ledger (BSD_PROOF_PROGRAM.md)",
        blocked_by=["theoretical boundary: no general analogue of Gross-Zagier/Kolyvagin; "
                    "not a compute ticket"])
    add("general.sha_finite_an_le1", "analytic rank <= 1", "Sha(E/Q) finite",
        "PROVED", "Sha finite for analytic rank <= 1.", "Kolyvagin 1988")
    add("general.sha_finite_ge2", "analytic rank >= 2", "Sha(E/Q) finite",
        "OPEN", "Sha finiteness in general is open.", "Track T ledger",
        blocked_by=["theoretical boundary: no general finiteness proof for rank >= 2"])
    add("general.p_part_an_le1", "analytic rank <= 1", "p-part of BSD formula",
        "CONDITIONAL", "p-part of the BSD order formula under explicit conditions on p.",
        "Kato 2004; Kolyvagin systems",
        blocked_by=["conditions on p (good ordinary / residual representation) and on E"])
    add("general.full_leading_coefficient", "all E/Q", "full leading coefficient",
        "OPEN", "The full BSD order formula in general is open.", "Track T ledger",
        blocked_by=["theoretical boundary: rank >= 2, all-prime Sha order, exceptional zeros"])
    add("general.parity", "all E/Q", "root number = (-1)^rank",
        "CONDITIONAL", "p-parity theorems under hypotheses; full parity separate.",
        "Dokchitser-Dokchitser; Nekovar",
        blocked_by=["hypotheses of the p-parity theorems; not a proof of BSD"])

    # ---- four rank-3 curves: cycle 1 cells --------------------------------------------
    for key, q in CURVES.items():
        a, b, N = q["a"], q["b"], q["N"]
        cid = f"curve{key}"
        pts = "three independent points from ellrank(E,4)=[3,3,0,L]"
        add(cid + ".rank", "rank-3 curve (cycle 1)", "rank E(Q)",
            "PROVED", f"rank E(Q) = 3 for y^2 = x^3 + ({a})x + ({b}), N={N}.",
            f"PARI/GP 2.19.1 ellrank(E,4)=[3,3,0,L]: r1=r2=3, {pts}, torsion 1",
            provenance="machine_bounded",
            note="no BSD assumption; relies on PARI's ellrank implementation (not an "
                 "independent Lean/second-descent cross-check)")
        add(cid + ".selmer2", "rank-3 curve (cycle 1)", "dim_F2 Sel_2(E)",
            "PROVED", f"dim_F2 Sel_2 = 3 and Sha(E)[2] = 0 for N={N}.",
            "ellrank unconditional quantities: C (2-Selmer rank)=3, T (2-torsion rank)=0, "
            "s=rank Sha[2]/2Sha[4]=0; r2=C-T-s=3; R=3; S=C-T-R=0",
            provenance="machine_bounded",
            note="0 -> E(Q)/2E(Q) -> Sel_2 -> Sha[2] -> 0; machine-bounded, PARI 2-descent")
        add(cid + ".sha_2inf", "rank-3 curve (cycle 1)", "Sha(E)[2^inf]",
            "DERIVED", f"Sha(E)[2^inf] = 0 for N={N}.",
            "derived: any nontrivial 2-primary torsion group has a nonzero 2-torsion "
            "subgroup; Sha[2]=0 => Sha[2^inf]=0",
            derived_from=cid + ".selmer2",
            note="derived zero cell; removed from blocked_by")
        add(cid + ".sha_3", "rank-3 curve (cycle 1)", "Sha(E)[3]",
            "UNMODELED", f"Sha(E)[3] = 0 is the next dischargeable cell for N={N}.",
            "not computed",
            blocked_by=["missing 3-descent / Cassels-Tate implementation (PARI ellrank "
                        "is 2-descent only; Sage/Magma absent) — dischargeable",
                        "PARI/GP 2.19.1 ellisomat(E,3,1) returns 1 isogeny class "
                        "(degree matrix [1]) for this curve, and ellisomat(E,0,1) "
                        "also returns 1 class: no rational 3-isogeny exists, so the "
                        "phi / dual-phi 3-isogeny descent shortcut is unavailable; "
                        "general 3-descent via cubic etale algebras / 3-coverings required",
                        "hard obstruction (agent 8, research_notes/bsd_10_agents/"
                        "08_cycle1_sha3_routes.md, verified 2026-12-27): psi_3 irreducible "
                        "for all four => no 3-isogeny over any field of degree < 4; "
                        "polgalois = S_4 = full PGL(2,3) projective image => H^1 does not "
                        "decompose; all four supersingular at 3 (#E(F_3) = 7,7,7,4) => "
                        "Kato/Perrin-Riou ordinary route excluded; rank 3 is beyond "
                        "Kolyvagin (<=1) and Rubin (CM); parity theorems only see dim mod 2 "
                        "(cannot separate Sha[3]=0 from (Z/3)^2). The ONLY route to a "
                        "theorem is a general 3-descent proving dim_F3 Sel_3(E) = 3 "
                        "(=> Sha[3]=0 since rank=3 and E(Q)[3]=0), which needs Magma/Sage "
                        "SelmerGroup(E,3) or manual Galois-cohomology enumeration + "
                        "thue/nf per covering — none available in this environment."],
            note="negative 3-isogeny check + agent 8 hard-obstruction analysis recorded "
                 "2026-12-27; do not fake a 3-descent; no Sha[3] claim. "
                 "CONDITIONAL parity constraint (agent 10, Cassels 1962; Stein 2007 Thm 2.15; "
                 "Poonen-Stoll Ann.Math 150; Stein-Watin Thm 1.2): IF Sha(E/Q)[3] is finite — "
                 "which is OPEN at analytic rank 3 (Kolyvagin finiteness needs rank <= 1) — "
                 "then the alternating Cassels-Tate pairing forces dim_F3 Sha[3] EVEN and "
                 "#Sha[3] a perfect square, so Sha[3] = Z/3 is impossible; the smallest "
                 "nontrivial 3-part is (Z/3)^2 (order 9). This is a constraint, not a "
                 "discharge: the cell stays UNMODELED.")
        add(cid + ".root_number", "rank-3 curve (cycle 1)", "root number W(E) = epsilon(E)",
            "PROVED", f"W(E) = -1 for y^2 = x^3 + ({a})x + ({b}), N={N}.",
            f"PARI/GP 2.19.1 ellrootno(E) = -1 for y^2 = x^3 + ({a})x + ({b}) "
            "(gp script in scratchpad, 2026-12-27)",
            provenance="machine_bounded",
            note="PARI computation, not a derivation: the sign is taken from PARI's "
                 "ellrootno implementation, not from a local-root-number calculation done "
                 "here. Feeds " + cid + ".analytic_rank (odd order).")
        add(cid + ".analytic_rank", "rank-3 curve (cycle 1)", "ord_{s=1} L(E,s)",
            "PROVED", f"ord_(s=1) L(E,s) = 3 for N={N}: L'''(E,1) != 0 certified; "
                      "root number -1 (cell " + cid + ".root_number) gives odd order; "
                      "algebraic rank 3 (cell .rank) with Gross-Zagier-Kolyvagin excludes "
                      "order 1.",
            "Certified L'''(E,1) != 0: research/cqrf/problems/millennium/evidence/"
            "certified_lderiv/receipt_curve*.json (G1-G3, builder) and "
            "evidence/certified_lderiv/g4/receipt_curve*.json (G4, independent reproduction, "
            "G4_CONFIRMED). Root number -1 from cell " + cid + ".root_number (PARI "
            "ellrootno). GZK: Gross-Zagier + Kolyvagin "
            "(order 1 implies algebraic rank 1).",
            provenance="machine_bounded",
            note="Arb ball for raw L'''(E,1) excludes zero (radius ~1e-64 and ~1e-73, "
                 "overlapping). Caveats: the tail bound is a hand derivation (checked by "
                 "hand and numerically, not machine-proved); |a_n| <= d(n)sqrt(n) checked "
                 "for n <= M (~7k-15k) and rests on Hecke/Deligne beyond; bad-prime a_p "
                 "come from PARI; root number from PARI; the builder changed its radius "
                 "after a smoke run (disclosed); one |Gamma| lower bound uses a 0.99 factor "
                 "on float endpoints. Not Lean. This is nonvanishing of the third derivative; "
                 "it does not give the BSD order formula or Sha. See " + cid +
                 ".rank_equality for the owner-approved CERTIFIED_NONVANISHING record and "
                 "the six attached caveats.")
        g4_file, g4_sha = G4_RECEIPTS[key]
        add(cid + ".rank_equality", "rank-3 curve (cycle 1)",
            "analytic rank = algebraic rank = 3 (CERTIFIED_NONVANISHING)",
            "PROVED", f"CERTIFIED_NONVANISHING (owner-approved 2026-12-27): "
                      f"ord_(s=1) L(E,s) = 3 = rank E(Q) for y^2 = x^3 + ({a})x + ({b}), N={N}.",
            "Chain: (G0) PARI ellrootno(E) = -1 => analytic order odd; (certified L''') "
            "G1-G3 builder receipt evidence/certified_lderiv/" +
            f"receipt_curve{list(CURVES).index(key)}_N{N}.json and independent G4 receipt "
            f"evidence/certified_lderiv/g4/{g4_file} (file sha256 {g4_sha}; "
            f"G4 script sha256 {G4_SCRIPT_SHA256}; outcome G4_CONFIRMED) give an Arb "
            "ball for the RAW third derivative L'''(E,1) excluding zero (not divided by 3!); "
            "certified order therefore <= 3 and odd => in {1,3}; (rank cell) PARI "
            "ellrank(E,4) 2-Selmer rank 3 with three independent points; "
            "(Gross-Zagier 1986 + Kolyvagin 1988) order 1 implies algebraic rank 1, "
            "so order 3. BSD itself remains OPEN; no #Sha claim.",
            provenance="machine_bounded",
            note="Bound to this curve and to the named receipts/tools. Convention: the "
                 "certified ball is for RAW L'''(E,1), matching PARI ellanalyticrank's "
                 "second output; division by 3! happens only in the BSD leading-coefficient "
                 "formula (bsd_leading_coefficient.py:395,397,594). " + G4_CAVEATS +
                 " Does not establish BSD, #Sha, Sha finiteness for rank >= 2, or "
                 "anything for curves outside the four-curve list.")
        sat_bound = 100000 if key in ("(-16,1)", "(-13,4)") else 10000
        add(cid + ".saturation", "rank-3 curve (cycle 1)", "index of returned points",
            "PROVED", f"[E(Q):L] has no prime factor < {sat_bound} ({pts}).",
            f"ellsaturation(E,L,{sat_bound}) leaves the regulator unchanged: "
            f"matdet(ellheightmatrix(E,s))/matdet(ellheightmatrix(E,L)) = 1.000... to "
            f"38 digits (index^2 = 1), PARI/GP 2.19.1, gp script 2026-12-27. All four "
            "curves confirmed to B=10000; (-16,1) and (-13,4) also confirmed to B=100000 "
            "(~150 s each).",
            provenance="machine_bounded",
            note="what this buys: the regulator used in #Sha_pred is not off by a p-power "
                 "on L; it is NOT a proof of global saturation against arbitrary-height "
                 "points. Method note: ellsaturation returns a reordered/re-signed basis, "
                 "so list equality (s==L) is the wrong invariant; the index is read off "
                 "the regulator ratio, which is 1.000... here. An earlier 'saturated=0' "
                 "flag for (-16,1),(-13,4) was this reordering artifact, not a hidden index.")
        ap = ORDINARY_AP[key]
        add(cid + ".padic_L", "rank-3 curve (cycle 1)", "p-adic L diagnostic at good ordinary p",
            "UNMODELED", f"ord_(s=0) L_p(E,s) for N={N} at p=5 (smallest good ordinary "
                         f"prime; a_5={ap['5']}) and p=7 (a_7={ap['7']}). Earlier 'first "
                         "good ordinary prime p=47' claim is corrected: p=5,7 are good "
                         "ordinary and p=47 is not first.",
            "not computed: PARI/GP 2.19.1 ellpadicL(E,5,n,0,0) stack-overflows on "
            "curve (-16,1) (N=65428) already at n=1 with parisizemax = 1000000000 "
            "(953.7 MB), 2000000000 (1907.4 MB) and 4000000144 (3814.7 MB); control "
            "ellpadicL(ellinit([0,-1,1,-10,-20]),5,5,0,0) returns "
            "5 + 4*5^2 + 4*5^3 + O(5^5) in 6 ms, so the boundary is conductor / "
            "modular-symbol driven, not a broken function. Diagnostic only, never PROVED.",
            blocked_by=["resource/implementation: PARI ellpadicL needs modular-symbol "
                        "precomputation or more than 4 GB stack even at p=5, n=1 for "
                        "these conductors; exact stack boundary recorded; diagnostic only, "
                        "never PROVED",
                        "non-obvious alternative route also blocked: the overconvergent "
                        "modular-symbols path (msinit -> mspadicinit -> mspadicmoments -> "
                        "mspadicL) fails earlier, at msinit(65428,2) itself, which "
                        "stack-overflows at parisizemax = 1 GB, 2 GB, 4 GB and 6 GB "
                        "(machine has 8.6 GB). So neither ellpadicL nor the modular-symbols "
                        "route reaches p=5 on these conductors in this environment "
                        "(PARI/GP 2.19.1, gp scripts 2026-12-27)"])
        add(cid + ".sha_pred", "rank-3 curve (cycle 1)", "#Sha_pred",
            "NUMERICAL", f"L'''(E,1)/3! * tors^2 / (Omega*Reg*prod c_p) = 1 "
                         f"(enclosure ~1e-51; rel dev ~2.5e-57) for N={N}.",
            "PARI ellanalyticrank 80-digit L-derivative + Arb real-period enclosure; "
            "c_product=" + str(q["c_product"]) + " (c_2=" + str(q["c2"]) +
            "; odd bad primes: " + ", ".join(f"{p}:I1" for p, _ in q["odd"]) + ")",
            provenance="numerical",
            blocked_by=["conjecture-level reading: under BSD, #Sha in {1} U {n^2 : n odd, "
                        "n coprime to 2, no prime factor <= 100}; 1 is a consistency "
                        "reading, not a pinned cardinality"],
            note="batch-local collapse: prod_p c_p = c_2 for these 4 curves (all odd bad "
                 "primes have Kodaira I1, c_p=1); re-split product vs c_2 on next batch. "
                 "c_2 values from PARI elllocalred local data.")
    # ---- E5 (Tate normal form y² − 7xy + 7y = x³, rational 3-isogeny φ: E → E') ----------
    cid_e5 = "curveE5"
    add(cid_e5 + ".rank", "E5 (cycle 1)", "rank E(Q)",
        "PROVED",
        "E5(Q) ≅ Z² × Z/3, rank 2 from PARI ellrank; torsion Z/3 generated by T=(0,0).",
        "PARI/GP 2.19.1 ellrank(E,10)=[2,2,0,L]: r1=r2=2, points (-14,-49), (-7,-7), T=(0,0).",
        provenance="machine_bounded",
        note="PARI/GP 2.19.1 ellrank(E,10)=[2,2,0,...]; no BSD assumption.")
    add(cid_e5 + ".selmer_phi", "E5", "Sel^φ(E5/Q) ≅ (Z/3)² (dim 2), via the isogeny Selmer ratio 3.",
        "CONDITIONAL",
        "Sel^φ(E5/Q) ≅ (Z/3)² (dim 2): local φ-image dims d_φ=h−d_α=1,1,1,2 at p=2,3,7,19 "
        "(h=dim Q_p*/Q_p*³=1,2,2,2), c_v=3^{d_φ−1}=1,1,1,3, c_∞=1/3, torsion ratio "
        "|E(Q)[φ]|/|E'(Q)[φ̂]|=3/1 ⇒ dim Sel^φ=dim Sel^{φ̂}+1=2; cross-checked against the "
        "rational index [E'(Q):φE(Q)]=9 (dim 2): φ(P₁)=−3S₁, φ(P₂)=3S₂ with saturated "
        "E'-basis S₁=(9,104), S₂=(28,−105) (ellsaturation B=100; original ellrank generators "
        "have index 3).",
        "evidence/sha3_e5_selmer.json (digest 38b6cfe02fe9b1e2a51f37dd70849ec54083769022e4ea08449a3620d30302de); "
        "evidence/sha3_e5_selmer_2026-12-27.md (its digest citation afd1b121… is stale); "
        "independent review research_notes/bsd_10_agents/11_sha3_e5_review.md (fresh PARI/GP 2.19.1 runs, "
        "logs in research_notes/bsd_10_agents/_scratch_e5_review/): φ-images, saturation, E'≅E₂ "
        "(j=228215687/438976), local reductions and class tables all reproduced",
        provenance="machine_bounded",
        blocked_by=["local-image-completeness lemma (see curveE5.sha_3): the local φ/α images "
                    "α(E(Q_p)) at p=2,3,7,19 rest on a hand reduction/formal-group argument "
                    "plus finite p-adic sampling, not a machine-verified certificate"],
        derived_from=cid_e5 + ".selmer_phihat",
        note="Caveat: local image completeness is argued from reduction/formal-group structure plus deterministic point sampling; the point-sampling table is not a standalone proof.")
    add(cid_e5 + ".selmer_phihat", "E5'", "Sel^{φ̂}(E5/Q) ≅ Z/3 = ⟨7⟩ (dim 1) via dual descent α: E(Q)→Q*/Q*³, α(P)=y(P), α(T)=1/7=7².",
        "CONDITIONAL",
        "Sel^{φ̂}(E5/Q) ≅ Z/3, generated by the class of 7 (dim 1): global Q_S*/Q_S*³ "
        "(S={2,3,7,19}, basis primes (2,3,7,19)) with local images α(E(Q_p)) of dims 0,1,1,0 "
        "at p=2,3,7,19 leaves e₂=e₃=e₁₉=0, e₇ free; cross-checked against dim E(Q)/φ̂E'(Q)=1 "
        "(α(E(Q))=⟨7⟩: α(P₁)=−7=7(−1)³, α(P₂)=−56=7(−2)³, α(T)=1/7=7²·(1/7³); P₁,P₂,T generate "
        "E(Q) saturated; ker α=φ̂E'(Q), E'(Q)[φ̂]=0 since E'(Q)_tors=1).",
        "evidence/sha3_e5_selmer.json (digest 38b6cfe02fe9b1e2a51f37dd70849ec54083769022e4ea08449a3620d30302de); "
        "evidence/sha3_e5_selmer_2026-12-27.md; sha3_probe.json (quotient E' a-invs [-7,0,7,245,2058]); "
        "independent review research_notes/bsd_10_agents/11_sha3_e5_review.md: fresh O(p^12) sampling "
        "(57/103/155/355 y-values) reproduces all class tables and the global enumeration (admissible=3, "
        "basis (0,0,1,0)); finite-field cube checks at p=7,19 (all y-values cubes) support the structural argument",
        provenance="machine_bounded",
        blocked_by=["local-image-completeness lemma (see curveE5.sha_3): dims of α(E(Q_p)) at "
                    "p=2,3,7,19 rest on a hand reduction/formal-group argument plus finite "
                    "p-adic sampling, not a machine-verified certificate"],
        note="Caveat: local image completeness is argued from reduction/formal-group structure plus deterministic point sampling; the point-sampling table is not a standalone proof.")
    add(cid_e5 + ".dim_Sel3_lower_bound", "E5", "dim_F3 Sel_3(E5) ≥ 3 (= rank 2 + torsion 1).",
        "CONDITIONAL",
        "dim E(Q)/3E(Q)=3, so dim Sel_3 ≥ 3; equality iff Sha(E5)[3]=0; the computed split is "
        "dim Sel^{φ̂}=1, dim Sel^φ=2 (cells .selmer_phihat, .selmer_phi), so dim Sel_3=3=dim E/3E "
        "iff Sha(E5)[3]=0 (cell .sha_3).",
        "sha3_probe.json (dim_E_over_3E=3, sel3_dim_lower_bound=3); "
        "evidence/sha3_e5_selmer.json; independent review 11_sha3_e5_review.md (rank/torsion "
        "re-verified: ellrank=[2,2,0,·], elltors=[3,[3],[[0,0]]])",
        blocked_by=["local-image-completeness lemma (curveE5.sha_3): local Kummer images are "
                    "computed (fresh sampling reproduces dims 0,1,1,0), but deciding the excess "
                    "over 3 still rests on the hand completeness argument"],
        derived_from=cid_e5 + ".selmer_phi",
        note="E5(Q)/3E5(Q) has dimension 3 (generated by P₁,P₂,T, saturated); dim Sel_3 ≥ 3; any extra comes from Sha(E5)[3].")
    add(cid_e5 + ".sha_3", "E5", "Sha(E5/Q)[3]",
        "CONDITIONAL",
        "Sha(E5/Q)[3] = 0 for E5: y²−7xy+7y=x³ (a=[−7,0,7,0,0]), N=1862, E(Q)≅Z²×Z/3, T=(0,0). "
        "Chain: dim Sel^{φ̂}(E/Q)=1=dim E(Q)/φ̂E'(Q) and dim Sel^φ(E/Q)=2=dim E'(Q)/φE(Q) "
        "(isogeny Selmer ratio 3: c₂=c₃=c₇=1, c₁₉=3, c_∞=1/3, torsion ratio 3); exact sequence "
        "0→Sel^φ→Sel_3→Sel^{φ̂}→0 (or the graded-piece sequence filtering Sha[3] by Sha[φ] and "
        "Sha(E')[φ̂]) gives dim Sel_3=3=dim E(Q)/3E(Q) (rank 2 + torsion Z/3), hence Sha[3]=0. "
        "Equivalently the dimension squeeze 3 ≤ dim Sel_3 ≤ 2+1 forces it.",
        "evidence/sha3_e5_selmer.json (digest 38b6cfe02fe9b1e2a51f37dd70849ec54083769022e4ea08449a3620d30302de) "
        "+ evidence/sha3_e5_selmer_2026-12-27.md (memo digest citation afd1b121… stale); "
        "independent review research_notes/bsd_10_agents/11_sha3_e5_review.md (2026-12-27, fresh "
        "PARI/GP 2.19.1 runs, logs research_notes/bsd_10_agents/_scratch_e5_review/): E'≅E₂ via "
        "ellisogeny(E5,[0,0]) + j=228215687/438976; φ(P₁)=−3S₁, φ(P₂)=3S₂ exact; E5 saturation "
        "index 1, E' original generators index 3; local reductions p=2 I₂ nonsplit c₂=2, p=3 good "
        "ordinary a₃=−2 #E(F₃)=6, p=7 IV c₇=3, p=19 split I₁ c₁₉=1; fresh O(p^12) sampling "
        "reproduces local class tables (dims 0,1,1,0) and the global Selmer ⟨7⟩; α(E(Q))=⟨7⟩; "
        "E(R) connected (D has one real root), W(E)=+1",
        provenance="machine_bounded",
        blocked_by=["local-image-completeness lemma: α(E(Q_p)) at p=2,3,7,19 is argued from "
                    "reduction/formal-group structure plus deterministic p-adic point sampling; "
                    "the sampling table is finite and not a standalone proof, and the structural "
                    "argument is a hand sketch (memo Caveats; one line per prime), not "
                    "machine-verified nor fully written out. The 2026-12-27 independent review "
                    "supports it (finite-field cube checks at p=7,19: all y-values cubes, node "
                    "y=7 a cube at 19; formal-group valuations v_p(y)=−3v_p(t)≡0 mod 3 at good "
                    "p; T-branch v₁₉(y)=3v₁₉(x)≡0 and node-branch y≡7 at p=19; reduction "
                    "surjectivity with E(F₂)≅Z/3=⟨T̄⟩ at p=2) but the lemma remains a hand "
                    "argument — hence CONDITIONAL, not PROVED+machine_bounded"],
        note="Caveat: local image completeness is argued from reduction/formal-group structure plus deterministic point sampling; the point-sampling table is not a standalone proof. "
             "Machine-bounded computation, not a Lean proof; BSD remains OPEN; no #Sha cardinality claim beyond Sha[3]=0 (Sha at other primes, finiteness, and the BSD order formula are not addressed). "
             "Defects recorded by the review: memo digest citation stale; p=7 one-line justification incomplete (claim supported by finite check + cusp-branch analysis).")
    add(cid_e5 + ".saturation", "E5", "index of returned points [E(Q):L] has no prime factor < 10000.",
        "PROVED",
        "checked via ellsaturation (B=10000); regulator unchanged to 38 digits.",
        "PARI/GP 2.19.1 ellsaturation(E,L,10000)",
        provenance="machine_bounded",
        note="same method as cycle-1 curves; confirms regulator accuracy for #Sha_pred.")
    return c


def validate(cells: Optional[List[Dict[str, Any]]] = None) -> List[str]:
    cells = _cells() if cells is None else cells
    errs: List[str] = []
    ids = [c["id"] for c in cells]
    if len(ids) != len(set(ids)):
        errs.append("duplicate cell id")
    by_id = {c["id"]: c for c in cells}
    for c in cells:
        if c["status"] not in STATUSES:
            errs.append(f"{c['id']}: bad status {c['status']!r}")
        if c["provenance"] not in PROVENANCES:
            errs.append(f"{c['id']}: bad provenance {c['provenance']!r}")
        if not c.get("source"):
            errs.append(f"{c['id']}: empty source")
        if c["status"] in ("OPEN", "UNMODELED", "CONDITIONAL", "NUMERICAL") and not c["blocked_by"]:
            errs.append(f"{c['id']}: {c['status']} cell needs a blocker")
        if c["status"] == "DERIVED":
            src = by_id.get(c.get("derivedFrom") or "")
            if src is None or src["status"] != "PROVED":
                errs.append(f"{c['id']}: DERIVED requires derivedFrom a PROVED cell")
        if c["status"] in ("PROVED",) and c["provenance"] == "machine_bounded" and not c.get("note"):
            errs.append(f"{c['id']}: machine_bounded PROVED needs a note")
    # no curve-specific machine cell may back a general cell
    for c in cells:
        if c["stratum"] == "all E/Q" and c["provenance"] == "machine_bounded":
            errs.append(f"{c['id']}: machine_bounded cell cannot sit in a general stratum")
    return errs


def build() -> Dict[str, Any]:
    cells = _cells()
    body: Dict[str, Any] = {
        "schemaVersion": SCHEMA_VERSION,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "statuses": list(STATUSES),
        "counts": dict(Counter(c["status"] for c in cells)),
        "curves": CURVES,
        "cells": cells,
        "validation": validate(cells),
        "note": ("BSD obligation grid. A PROVED machine_bounded cell is bound to the named "
                 "tool and curve; it never lifts a general cell. BSD remains OPEN."),
    }
    hashed = {k: v for k, v in body.items() if k not in ("digest", "generatedAt")}
    body["digest"] = hashlib.sha256(
        json.dumps(hashed, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    return body


def write() -> Dict[str, Any]:
    doc = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), "utf-8")
    return doc


def check() -> Dict[str, Any]:
    if not OUT.exists():
        return {"ok": False, "reason": "receipt missing; run --write"}
    stored = json.loads(OUT.read_text("utf-8"))
    live = build()
    drift = []
    if stored.get("digest") != live["digest"]:
        drift.append("digest")
    if stored.get("schemaVersion") != live["schemaVersion"]:
        drift.append("schemaVersion")
    return {"ok": not drift and not live["validation"], "drift": drift,
            "errors": live["validation"], "digest": live["digest"]}


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    if a.check:
        r = check()
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0 if r["ok"] else 1
    doc = write() if a.write else build()
    print(json.dumps({"schemaVersion": doc["schemaVersion"], "counts": doc["counts"],
                      "errors": doc["validation"], "digest": doc["digest"][:16]},
                     ensure_ascii=False, indent=1))
    return 0 if not doc["validation"] else 1


if __name__ == "__main__":
    sys.exit(main())

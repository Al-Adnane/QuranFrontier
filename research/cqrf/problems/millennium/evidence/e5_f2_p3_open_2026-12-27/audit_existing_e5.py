#!/usr/bin/env python3.14
"""Read-only audit of existing E5/F2/Lean artifacts and exact remaining-open list.

Writes e5_existing_audit.json in this folder. Does not modify any existing file.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path("/Users/mac/Desktop/QuranFrontier")
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
LEAN = ROOT / "research/cqrf/problems/millennium/lean"
LEAN_ML = ROOT / "research/cqrf/problems/millennium/lean_mathlib"


def h(p: Path):
    x = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            x.update(c)
    return x.hexdigest()


def entry(p: Path):
    return {"path": str(p), "sha256": h(p)}


def main():
    tate = json.loads((EVID / "e5_local_tate_certificate_2026-12-27.json").read_text())
    tame = json.loads((EVID / "e5_f2_tame_pairing_2026-12-27.json").read_text())
    sat = json.loads((EVID / "e5_saturation_2026-12-27/e5_exact_2sat.json").read_text())
    mp = json.loads((EVID / "e5_saturation_2026-12-27/e5_mp_diagnostic.json").read_text())
    bsd = json.loads((EVID / "e5_bsd_local_data_2026-12-27/e5_bsd_local_data.json").read_text())
    record = None
    with open(EVID / "sha3_direct_selmer_full_2026-12-27/results.jsonl") as f:
        for ln in f:
            if '"label": "1862a1"' in ln:
                record = json.loads(ln)
                break

    lean_files = [
        LEAN / "E5LocalData.lean", LEAN / "E5LocalTheorems.lean", LEAN / "E5Unit3.lean",
        LEAN / "E5FiniteCertificate.lean", LEAN / "E5Certificate.lean",
        LEAN / "E5AxiomsCheck.lean", LEAN_ML / "E5MathlibLinAlg.lean",
        LEAN_ML / "E5SocleParity.lean", LEAN_ML / "E5MathlibAxiomsCheck.lean",
        LEAN_ML / "E5SocleParityAxiomsCheck.lean",
    ]
    existing = [
        EVID / "e5_local_tate_certificate_2026-12-27.json",
        EVID / "e5_f2_tame_pairing_2026-12-27.json",
        EVID / "e5_local_tate_f2_status_2026-12-27.md",
        EVID / "e5_direct_local_certificate_2026-12-27.md",
        EVID / "e5_cassels_tate_residual_ledger_2026-12-27.md",
        EVID / "e5_saturation_2026-12-27/e5_exact_2sat.json",
        EVID / "e5_saturation_2026-12-27/e5_mp_diagnostic.json",
        EVID / "e5_bsd_local_data_2026-12-27/e5_bsd_local_data.json",
        EVID / "e5_bsd_local_data_2026-12-27/RESULT.md",
        EVID / "e5_rigorous_bbound.json",
        EVID / "e5_rigorous_bbound_CORRECTION_2026-12-27.md",
        EVID / "e5_saturation_rerun_2026-12-27.md",
        EVID / "PENDING_ELEMENTS_UPDATE_2026-12-27.md",
        EVID / "BLOCKED_AND_DEFERRED_2026-12-27.md",
        EVID / "sha3_e5_selmer_2026-12-27.md",
        EVID / "e5_selmer_review_2026-12-27.md",
    ] + lean_files

    out = {
        "schema": "E5-EXISTING-AUDIT-1.0",
        "date": "2026-12-27",
        "read_only": True,
        "existing_artifact_hashes": {str(p): h(p) for p in existing},
        "direct_selmer_record_1862a1": {
            "source": str(EVID / "sha3_direct_selmer_full_2026-12-27/results.jsonl"),
            "dim_sel_phi_direct": record["dim_sel_phi_direct"],
            "dim_sel_phihat_direct": record["dim_sel_phihat_direct"],
            "excess_direct": record["excess_direct"],
            "complete": record["complete"],
            "local": record["local"],
        },
        "e5_local_tate_certificate": {
            "source": str(EVID / "e5_local_tate_certificate_2026-12-27.json"),
            "all_duality_sum_ok": tate["all_duality_sum_ok"],
            "all_orthogonal_dot": tate["all_orthogonal_dot"],
            "all_span_hat_equals_ann_phi": tate["all_span_hat_equals_ann_phi"],
            "note": tate["note"],
            "per_prime": {
                p: {
                    "place": v["place"], "h_phi_space": v["h_phi_space"],
                    "h_phihat_space": v["h_phihat_space"],
                    "dim_W_phi": v["dim_W_phi"], "dim_W_phihat": v["dim_W_phihat"],
                    "duality_sum_ok": v["duality_sum_ok"],
                    "standard_dot_applicable": v["standard_dot_applicable"],
                    "orthogonal_under_standard_dot": v["orthogonal_under_standard_dot"],
                    "span_phi_basis": v["span_phi_basis"],
                    "span_hat_basis": v["span_hat_basis"],
                    "span_hat_equals_ann_phi": v["span_hat_equals_ann_phi"],
                } for p, v in tate["local"].items()
            },
            "gap": "standard dot not local Tate pairing; p=2,3 live in different coordinate lengths/spaces; exact annihilator basis conversion needed at p=2,3 (p=7,19 supplied by tame JSON).",
        },
        "e5_f2_tame_pairing": {
            "source": str(EVID / "e5_f2_tame_pairing_2026-12-27.json"),
            "all_tame_checks_pass": tame["all_tame_checks_pass"],
            "primes": {
                p: {k: v[k] for k in ("dimensions_sum_h", "orthogonal",
                                      "span_hat_equals_annihilator", "span_phi", "span_hat")}
                for p, v in tame["primes"].items()
            },
            "gap": "only tame split primes p=7,19; no p=2 or p=3.",
        },
        "e5_saturation": {
            "exact_2sat": {
                "source": str(EVID / "e5_saturation_2026-12-27/e5_exact_2sat.json"),
                "rank": sat["rank"], "generators": sat["generators"],
                "minimal_model": sat["minimal_model"],
                "scaled_short_model": sat["scaled_short_model"],
                "all_nonzero_combos_not_in_2E": sat["all_nonzero_combos_not_in_2E"],
                "conclusion": sat["conclusion"], "not_claimed": sat["not_claimed"],
            },
            "mp_diagnostic": {
                "source": str(EVID / "e5_saturation_2026-12-27/e5_mp_diagnostic.json"),
                "Mp": mp["Mp"],
                "details": mp["details"],
                "note": mp["note"],
            },
            "gap": "exact 2-saturation only gives odd index; exact index 1 needs odd-prime saturation or CPS/Arb height bound B_rig; M_p and height bound on scaled model open.",
        },
        "e5_bsd_local_data": {
            "source": str(EVID / "e5_bsd_local_data_2026-12-27/e5_bsd_local_data.json"),
            "labels": bsd["labels"],
            "E": {k: bsd["E"][k] for k in ("disc", "omega1", "ellbsd", "tamagawa_product",
                                           "torsion_order", "ellbsd_equals_omega_prod_tors")},
            "Ep": {k: bsd["Ep"][k] for k in ("disc", "omega1", "ellbsd", "tamagawa_product",
                                             "torsion_order", "ellbsd_equals_omega_prod_tors")},
            "minimal_models": bsd["minimal_models"],
            "period_note": bsd["period_note"],
            "gap": "exact integer data done; Omega stored as 100-digit decimal, not interval-certified (addressed for Omega only by this run's e5_omega_arb.json).",
        },
        "e5_rigorous_bbound_status": {
            "source": str(EVID / "e5_rigorous_bbound_CORRECTION_2026-12-27.md"),
            "status": "stored e5_rigorous_bbound.json is NOT a rigorous enclosure record; Defect A (precision-collapse ball_contains) and Defect B (dishonest input radii; Sage routines carry 53-bit internal error) invalidate one_in_ball/all_ok.",
            "still_missing": "certified-error recomputation of Omega, R, L''(1) and BSD quotient (Omega now separately addressed by Arb in this run; R and L''(1) not).",
        },
        "lean_files": {
            str(p): h(p) for p in lean_files
        },
        "lean_scope": {
            "formalized": "finite facts about stored lists / explicit F_3 vectors and subspaces / ring Z[w]/9; socle and alternating-form lemmas in Mathlib file",
            "not_formalized": [
                "elliptic curves, Q_p, Kummer maps, Galois cohomology, Selmer groups as cohomological objects",
                "descent exact sequences over Q",
                "local Tate duality and Hilbert symbol table (9)",
                "bridge from finite certificate to Sha(E5)[3]=0 (DescentInterface is a hypothesis in E5LocalTheorems.lean:137-149)",
                "p=3 annihilator claim: E5Unit3.lean:10-11 explicitly says not proved / not established in stored data",
            ],
            "build_logs": str(EVID / "sha3_lean_certificate_2026-12-27"),
        },
        "remaining_open_items": [
            {
                "id": "F2-p3",
                "area": "F2 local Tate pairing",
                "before_this_run": "open: wild p=3 principal-unit pairing/basis conversion not computed; f2_p3_* scripts only printed dimension-level text; E5Unit3.lean:10-11 says annihilator at p=3 not established.",
                "after_this_run": "finite exact F3-linear-algebra certificate computed in e5_f2_p3_certificate.json: exact basis change P between direct basis (lambda,1+pi,1+pi^2,1+pi^3) and vBF basis (lambda,1-lambda,1-lambda^2,1-lambda^3), transported table (9), Galois eigensplit V_plus/V_minus, exact annihilator W_phihat=Ann_{V_plus}(W_phi), dims 1+1=2.",
                "still_missing": [
                    "the certificate is conditional on vBF Lemma 1.3 / table (9) and on the direct script's point-sampled local images; not formalized in Lean",
                    "existing Lean E5Unit3.lean boundary statement was not edited (new folder only); no Lean proof of the local Tate pairing",
                    "independent external referee check of the basis conversion/table transcription not performed",
                ],
            },
            {
                "id": "F2-p2",
                "area": "F2 local Tate pairing",
                "before_this_run": "partial: reduced to 1-dimensional case, zero dual span, coordinate basis conversion noted (e5_local_tate_f2_status; PENDING_ELEMENTS_UPDATE lines 9).",
                "after_this_run": "finite exact tame-symbol certificate computed in e5_f2_p3_certificate.json: V_plus=span class(2), V_minus=span class(w), W_phi=span(0,1), W_phihat=0=Ann_{V_plus}(W_phi), dims 1+0=1.",
                "still_missing": [
                    "same conditional/local-sampling caveats as p=3; not formalized",
                ],
            },
            {
                "id": "F2-p7-p19",
                "area": "F2 local Tate pairing",
                "before_this_run": "done in e5_f2_tame_pairing_2026-12-27.json: skew tame pairing, annihilator equalities at split p=7,19.",
                "after_this_run": "rechecked in consolidated table; all pass.",
                "still_missing": [
                    "same standard-formula caveat; not formalized",
                ],
            },
            {
                "id": "F2-real-place",
                "area": "F2 real place",
                "before_this_run": "documented trivial: E(R) connected, 3-divisible local image 0; vBF Ex.4.1 notes no infinite contribution for odd p.",
                "after_this_run": "statement recorded, not recomputed.",
                "still_missing": ["no explicit real-place pairing matrix needed; trivial by order/connectedness"],
            },
            {
                "id": "F2-full-formal",
                "area": "F2/F3 Lean formalization",
                "before_this_run": "open: Lean only finite arithmetic/data facts; DescentInterface hypothesis; E5Unit3 p=3 claim not proved.",
                "after_this_run": "still open; our new certificate is Python exact arithmetic, not Lean.",
                "still_missing": [
                    "formalize elliptic curves / Q_p / Kummer / Galois cohomology / Selmer / descent exact sequence / local Tate duality",
                    "replace DescentInterface hypothesis by proved interface",
                    "formalize basis conversion and table (9) annihilator certificate in Lean",
                ],
            },
            {
                "id": "BSD-omega",
                "area": "BSD local data / period",
                "before_this_run": "missing rigorous interval for Omega_E (100-digit decimal only); e5_rigorous_bbound invalid (Defects A/B).",
                "after_this_run": "Arb ball-arithmetic enclosures computed in e5_omega_arb.json at 300 bits: Omega_E = [3.2151943597437570430718039097739793149702904361264574349286855559137877511 +/- 1.74e-74], Omega_E' similarly [1.071731... +/- 6.30e-76]; both contain stored 100-digit PARI values; no Sage needed.",
                "still_missing": [
                    "rigorous interval for L''(1), regulator/height determinant, and full BSD quotient (Omega alone is not BSD)",
                    "independent verification outside Arb/python-flint and written derivation of the AGM branch formula"
                ],
            },
            {
                "id": "BSD-saturation",
                "area": "E5 saturation / rank certificate",
                "before_this_run": "exact 2-saturation verified (odd index); index 1 NOT proved; B_rig/CPS-Arch bound NOT computed; M_p for p=2,3,7 on scaled model open; ellsaturation B=10000 numerical only.",
                "after_this_run": "not addressed in this run.",
                "still_missing": [
                    "exact odd-prime saturation (e.g. verify free generators not in 3E modulo torsion, and higher) or rigorous height bound B_rig < 3",
                    "CPS/Arb height bound B_rig for E5 scaled model",
                    "M_p for p=2,3,7 on scaled model / high p-adic resultants",
                    "independent verification of saturation"
                ],
            },
            {
                "id": "BSD-Sha",
                "area": "E5 Sha / BSD",
                "before_this_run": "audited bound B=3 only: Sha[2]=0 via PARI ellrank conditional; Sha[3]=0 via direct descent machine-bounded conditional on local completeness (now strengthened locally at p=2,3); no p>=5 audit; Sha finiteness open; exact #Sha open; conditional residual #Sha in {1} U {n^2:gcd(n,6)=1}, min 25.",
                "after_this_run": "local completeness evidence strengthened at p=2,3 (F2 finite exact algebra); global/BSD status unchanged.",
                "still_missing": [
                    "Sha[p] audits for p>=5",
                    "proof of Sha finiteness / exact #Sha",
                    "unconditional rank/generator/saturation and local completeness certificates",
                    "full formal BSD leading-term proof"
                ],
            },
            {
                "id": "global-CT-E5",
                "area": "Global Cassels-Tate pairing for E5",
                "before_this_run": "not computed; note Sel^phihat(E5) is 1-dimensional, so any alternating global CT form on it is zero (dimension 1 forces vanishing).",
                "after_this_run": "not changed; F2 local certificate is not a global CT value (PENDING_ELEMENTS_UPDATE correction preserved).",
                "still_missing": ["no global CT computation needed for E5 Sel^phihat dimension 1, but general CT implementation remains separate"],
            },
        ],
    }
    out_path = HERE / "e5_existing_audit.json"
    out_path.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"status": "ok", "output": str(out_path),
                      "remaining_open_item_ids": [x["id"] for x in out["remaining_open_items"]]},
                     indent=1, sort_keys=True))


if __name__ == "__main__":
    main()

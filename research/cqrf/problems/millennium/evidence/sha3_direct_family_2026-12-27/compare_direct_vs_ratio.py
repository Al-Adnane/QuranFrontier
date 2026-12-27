#!/usr/bin/env python3.14
"""Certificate-gap comparison: direct Sel^phi descent (sel_phi_direct.py) vs the
Cassels-ratio family pipeline (tooling/sha3_isogeny_descent.py family mode).

Reads the full-family direct outputs (chunk_*_out.jsonl) and the family ratio
results (../sha3_family_2026-12-27/results.jsonl), joins on label, and writes:
  - gap_comparison.json   (per-curve join + tallies + certificate metrics)
  - GAP_SUMMARY.md        (human summary incl. the trust-inventory delta)
  - SHA256SUMS            (of all files in this directory)

The trust inventory below is a DATA summary of what each method cites/assumes,
with pointers to the audit memos; it is not itself a computation.
BSD remains OPEN; no #Sha claim.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAM_RESULTS = HERE.parent / "sha3_family_2026-12-27" / "results.jsonl"

TRUST_RATIO = [
    {"component": "Cassels Selmer ratio formula",
     "status": "CITED — original J. reine angew. Math. 217 (1965) paywalled/NOT REACHED; bridged via Miller–Stoll arXiv:1010.3334 §6 (reached)",
     "source": "memo 23 §3"},
    {"component": "Schaefer local-image lemma (equality)",
     "status": "CITED — J. Number Theory 56 (1996) 79–114 Lemma 3.8; arXiv:1507.08324 reached",
     "source": "memo 23 §1; memo 26 item 4"},
    {"component": "Tamagawa numbers + u-scaling at p=3",
     "status": "CITED+MACHINE — elllocalred/ellglobalred; u-identity verified algebraically and numerically",
     "source": "memo 23 §2"},
    {"component": "sampling completeness",
     "status": "ARGUED+AUDAITED — span ⊆ image + Schaefer equality + meets ⟹ image = span; abort/INCOMPLETE fail-safe",
     "source": "memo 26 item 3(c)"},
    {"component": "rank + generators",
     "status": "MACHINE-BOUNDED — Cremona tables (mwrank) + PARI ellrank recheck (rank_check 3827/3827)",
     "source": "FAMILY_RESULT.md rank provenance"},
]

TRUST_DIRECT = [
    {"component": "local Tate duality: phi/phi-hat Kummer images are exact annihilators; dim sum = dim H^1(Q_p, Z/3)",
     "status": "CITED — one standard theorem (source to be pinned in the data note: e.g. Milne, Arithmetic Elliptic Curves / Tate); replaces the ratio+Schaefer+Tamagawa completeness chain with a machine-checked dimension sum",
     "source": "sel_phi_direct.py docstring step 5; REPRO_RESULT.md Task 2 item 5"},
    {"component": "K=Q(w) minus-part arithmetic + Kummer map (flex tangent T')",
     "status": "MACHINE-CHECKED — T' on E' and tangent multiplicity 3 asserted in code; global_alpha_norms_are_cubes check per curve",
     "source": "sel_phi_direct.py docstring steps 1–2; task2 records"},
    {"component": "local class maps at split/inert/ramified places and p=3",
     "status": "MACHINE — deterministic, exact rational arithmetic (no Tamagawa, no scaling bookkeeping)",
     "source": "sel_phi_direct.py step 4"},
    {"component": "completeness of sampled images",
     "status": "MACHINE-CHECKED PER PRIME — duality_sum_ok: dim W_phi + dim W_phihat == dim H^1(Q_p, Z/3) forces both spans = images (lower bounds + equal dimension sum)",
     "source": "sel_phi_direct.py step 5; task2 duality_sum_ok fields"},
    {"component": "rank + generators",
     "status": "MACHINE-BOUNDED — SAME input as the ratio method (not eliminated by the direct method)",
     "source": "direct_family_input.tsv = family_list.tsv cols 1–5"},
]

GAP_DELTA = {
    "eliminated_by_direct": [
        "Cassels ratio (paywalled original; bridged citation)",
        "Schaefer lemma (cited)",
        "Tamagawa numbers + u-scaling bookkeeping at p=3",
    ],
    "added_by_direct": [
        "local Tate duality annihilator theorem (one cited standard theorem)",
    ],
    "unchanged": [
        "rank + generators from tables (machine-bounded)",
        "PARI/GP for elliptic-curve arithmetic (ellisogeny, ellordinate, elldivpol)",
        "Velu model construction",
    ],
}


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> None:
    direct: dict[str, dict] = {}
    for chunk in sorted(HERE.glob("chunk_*_out.jsonl")):
        for line in chunk.open():
            if line.strip():
                rec = json.loads(line)
                direct[rec["label"]] = rec
    ratio: dict[str, dict] = {}
    for line in FAM_RESULTS.open():
        if line.strip():
            rec = json.loads(line)
            ratio[rec["label"]] = rec

    joined, mismatches, errors, incomplete = [], [], [], []
    size_direct = size_ratio = 0
    duality_ok_all = True
    for label, drec in sorted(direct.items()):
        rrec = ratio.get(label)
        if rrec is None:
            errors.append({"label": label, "issue": "no ratio record"})
            continue
        if drec.get("error"):
            errors.append({"label": label, "issue": drec["error"][:200]})
            continue
        if not drec.get("complete", False):
            incomplete.append(label)
        per_prime_ok = all(v.get("duality_sum_ok") for v in (drec.get("local") or {}).values())
        if not per_prime_ok:
            duality_ok_all = False
        match = (drec.get("dim_sel_phi_direct") == rrec.get("dim_sel_phi")
                 and drec.get("dim_sel_phihat_direct") == rrec.get("dim_sel_phihat")
                 and drec.get("excess_direct") == rrec.get("excess"))
        row = {"label": label, "match": match,
               "direct": {"phi": drec.get("dim_sel_phi_direct"), "phihat": drec.get("dim_sel_phihat_direct"),
                          "excess": drec.get("excess_direct"), "complete": drec.get("complete"),
                          "duality_ok_all_primes": per_prime_ok,
                          "dim_minus_K_S3": drec.get("dim_minus_K_S3"), "seconds": drec.get("seconds")},
               "ratio": {"phi": rrec.get("dim_sel_phi"), "phihat": rrec.get("dim_sel_phihat"),
                         "excess": rrec.get("excess"), "cassels_ratio_exp": rrec.get("cassels_ratio_exp"),
                         "rank": rrec.get("rank")}}
        joined.append(row)
        if not match:
            mismatches.append(row)
        size_direct += len(json.dumps(drec, sort_keys=True))
        size_ratio += len(json.dumps(rrec, sort_keys=True))

    n = len(joined)
    out = {
        "schema": "DIRECT-VS-RATIO-GAP-1.0",
        "n_joined": n, "n_mismatches": len(mismatches), "n_errors": len(errors),
        "n_incomplete": len(incomplete), "duality_ok_all_curves_all_primes": duality_ok_all,
        "excess_direct_all_zero": all(r["direct"]["excess"] == 0 for r in joined),
        "certificate_size_bytes": {"direct_total": size_direct, "ratio_total": size_ratio,
                                    "direct_median_per_curve": None, "ratio_median_per_curve": None},
        "trust_inventory_ratio_method": TRUST_RATIO,
        "trust_inventory_direct_method": TRUST_DIRECT,
        "gap_delta": GAP_DELTA,
        "mismatches": mismatches[:50],
        "errors": errors[:50],
        "incomplete_labels": incomplete[:50],
    }
    ds = sorted(r["direct"]["seconds"] for r in joined if r["direct"].get("seconds") is not None)
    if ds:
        out["certificate_size_bytes"]["direct_median_per_curve"] = None  # seconds, not size; keep honest
        out["direct_seconds"] = {"total": round(sum(ds), 1), "median": ds[len(ds) // 2], "max": ds[-1]}
    (HERE / "gap_comparison.json").write_text(json.dumps(out, indent=1, sort_keys=True))

    md = ["# Certificate gap: direct Sel^phi descent vs Cassels-ratio pipeline", "",
          f"Joined curves: **{n}** | mismatches: **{len(mismatches)}** | errors: **{len(errors)}** |",
          f"incomplete: **{len(incomplete)}** | duality-complete at every prime of every curve: **{duality_ok_all}** |",
          f"excess_direct = 0 everywhere: **{out['excess_direct_all_zero']}**", ""]
    if ds:
        md += [f"Direct-method wall time: total {out['direct_seconds']['total']} s, median {out['direct_seconds']['median']} s/curve, max {out['direct_seconds']['max']} s.", ""]
    md += ["## Trust-inventory delta (the actual gap)", "",
           "**Eliminated by the direct method:** " + "; ".join(GAP_DELTA["eliminated_by_direct"]) + ".",
           "**Added by the direct method:** " + "; ".join(GAP_DELTA["added_by_direct"]) + ".",
           "**Unchanged:** " + "; ".join(GAP_DELTA["unchanged"]) + ".", "",
           "The ratio method's completeness chain cites Cassels (paywalled original) + Schaefer + Tamagawa scaling;",
           "the direct method replaces all three with ONE cited theorem (local Tate duality annihilators) plus a",
           "machine-checked per-prime dimension sum (duality_sum_ok). Rank+generators remain machine-bounded in both.", ""]
    if mismatches:
        md += [f"## Mismatches ({len(mismatches)})", ""]
        for m in mismatches[:20]:
            md.append(f"- {m['label']}: direct {m['direct']} vs ratio {m['ratio']}")
        md.append("")
    if errors:
        md += [f"## Errors ({len(errors)})", ""] + [f"- {e['label']}: {e['issue']}" for e in errors[:20]] + [""]
    (HERE / "GAP_SUMMARY.md").write_text("\n".join(md))

    sums = []
    for p in sorted(HERE.iterdir()):
        if p.is_file() and p.name != "SHA256SUMS":
            sums.append(f"{sha256(p)}  {p.name}")
    (HERE / "SHA256SUMS").write_text("\n".join(sums) + "\n")
    print(json.dumps({k: out[k] for k in ("n_joined", "n_mismatches", "n_errors", "n_incomplete",
                                           "duality_ok_all_curves_all_primes", "excess_direct_all_zero")},
                     indent=1))


if __name__ == "__main__":
    main()
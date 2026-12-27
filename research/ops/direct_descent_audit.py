#!/usr/bin/env python3.14
"""Build the sealed direct-descent audit ledger with three-hash provenance.

Reads the verified 3,827-curve direct results and family input; writes:
  direct_descent_audit.jsonl          one row per curve, with H1/H2/H3 and status
  direct_descent_audit_summary.json   aggregate counts and hash conventions

H1: SHA-256 of canonical Weierstrass coefficient vector [a1,a2,a3,a4,a6].
H2: SHA-256 of (PARI/GP binary bytes || protocol flag string || direct script hash).
H3: SHA-256 of the canonical raw direct-result record (contains both direct dimension
    outputs, local span data, completeness and excess; direct script does not emit a
    separate matrix M file, so H3 is the raw execution digest of the result record).
BSD remains OPEN; certification is internal/machine-bounded, not external proof.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/Users/mac/Desktop/QuranFrontier")
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
FAM = EVID / "sha3_family_2026-12-27"
DIRECT = EVID / "sha3_direct_selmer_full_2026-12-27"
SCRIPT = EVID / "sha3_repro_2026-12-27/sel_phi_direct.py"
GP = Path("/opt/homebrew/bin/gp")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main():
    h1_by = {}
    model_by = {}
    for line in open(FAM / "family_list.tsv"):
        if not line.strip():
            continue
        p = line.rstrip("\n").split("\t")
        lab, a, T, r, gens, w, tors = p
        model = json.loads(a)
        h1_by[lab] = sha(json.dumps(model, separators=(",", ":")).encode())
        model_by[lab] = model
    stored = {}
    for line in open(FAM / "results.jsonl"):
        if line.strip():
            r = json.loads(line)
            stored[r["label"]] = r
    direct = {}
    for line in open(DIRECT / "results.jsonl"):
        if line.strip():
            r = json.loads(line)
            direct[r["label"]] = r
    script_sha = sha(SCRIPT.read_bytes())
    gp_sha = sha(GP.read_bytes())
    gp_real = str(GP.resolve())
    h2_payload = GP.read_bytes() + b"|flags=proof=1|script_version=" + script_sha.encode()
    h2 = sha(h2_payload)
    rows = []
    mismatches = []
    missing = []
    incomplete = []
    for lab in sorted(stored):
        s = stored[lab]
        d = direct.get(lab)
        if d is None:
            missing.append(lab)
            continue
        if "error" in d:
            mismatches.append([lab, "error", d.get("error")])
            continue
        if not d.get("complete"):
            incomplete.append(lab)
        match = (
            d.get("dim_sel_phi_direct") == s.get("dim_sel_phi")
            and d.get("dim_sel_phihat_direct") == s.get("dim_sel_phihat")
            and d.get("excess_direct") == s.get("excess")
        )
        if not match:
            mismatches.append([lab, d.get("dim_sel_phi_direct"), d.get("dim_sel_phihat_direct"),
                               d.get("excess_direct"), s.get("dim_sel_phi"), s.get("dim_sel_phihat"),
                               s.get("excess")])
        h3 = sha(json.dumps(d, sort_keys=True, separators=(",", ":")).encode())
        rows.append({
            "label": lab,
            "model": model_by[lab],
            "H1_input_model": h1_by[lab],
            "H2_engine_environment": h2,
            "H3_raw_execution_record": h3,
            "dim_sel_phi_direct": d.get("dim_sel_phi_direct"),
            "dim_sel_phihat_direct": d.get("dim_sel_phihat_direct"),
            "excess_direct": d.get("excess_direct"),
            "complete": bool(d.get("complete")),
            "stored_dim_sel_phi": s.get("dim_sel_phi"),
            "stored_dim_sel_phihat": s.get("dim_sel_phihat"),
            "stored_excess": s.get("excess"),
            "match": bool(match),
            "ledger_status": "CERTIFIED_DIRECT_DUAL_DESCENT" if match and d.get("complete") else "REVIEW",
        })
    with open(DIRECT / "direct_descent_audit.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    summary = {
        "schema": "DIRECT-DESCENT-AUDIT-1.0",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "curves": len(stored),
        "rows_written": len(rows),
        "matches": sum(1 for r in rows if r["match"]),
        "mismatches": mismatches[:50],
        "n_mismatches": len(mismatches),
        "missing": missing,
        "incomplete": incomplete,
        "all_agree": not mismatches and not missing and not incomplete and len(rows) == len(stored),
        "dataset_status": ("CERTIFIED (Direct Dual Descent), internal machine-bounded"
                           if not mismatches and not missing and not incomplete and len(rows) == len(stored)
                           else "REVIEW REQUIRED"),
        "H1_convention": "sha256(canonical compact JSON of [a1,a2,a3,a4,a6])",
        "H2_convention": "sha256(PARI/GP binary bytes || '|flags=proof=1|script_version=' || sha256(sel_phi_direct.py))",
        "H3_convention": "sha256(canonical compact JSON of the raw direct result record; includes direct dims/local data/completeness/excess; no separate matrix M file exists)",
        "H2_engine_environment": h2,
        "pari_binary": gp_real,
        "pari_binary_sha256": gp_sha,
        "script_sha256": script_sha,
        "scope": "Internal machine-bounded direct-dual-descent certification; not external mathematical review; only 3-torsion is claimed; no Sha finiteness or BSD claim.",
    }
    (DIRECT / "direct_descent_audit_summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()

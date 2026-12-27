#!/usr/bin/env python3.14
"""Write per-curve three-hash provenance for the full direct Selmer run.

For each label:
  H_script  = SHA-256 of sel_phi_direct.py
  H_input   = SHA-256 of the exact family_list.tsv row
  H_output  = SHA-256 of the canonical JSON of the direct result record
Writes provenance_3hash.jsonl and summary into the direct evidence directory.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path("/Users/mac/Desktop/QuranFrontier")
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
FAM = EVID / "sha3_family_2026-12-27"
DIRECT = EVID / "sha3_direct_selmer_full_2026-12-27"
SCRIPT = EVID / "sha3_repro_2026-12-27/sel_phi_direct.py"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main():
    h_script = sha(SCRIPT.read_bytes())
    inputs = {}
    for line in open(FAM / "family_list.tsv"):
        if line.strip():
            lab = line.split("\t")[0]
            inputs[lab] = sha(line.encode())
    outs = {}
    for line in open(DIRECT / "results.jsonl"):
        if line.strip():
            r = json.loads(line)
            outs[r["label"]] = sha(json.dumps(r, sort_keys=True, separators=(",", ":")).encode())
    recs = []
    for lab in sorted(inputs):
        recs.append({"label": lab, "H_script": h_script, "H_input_row": inputs[lab],
                     "H_output_record": outs.get(lab)})
    outp = DIRECT / "provenance_3hash.jsonl"
    outp.write_text("\n".join(json.dumps(r, sort_keys=True) for r in recs) + "\n")
    summary = {
        "schema": "PROVENANCE-3HASH-1.0",
        "curves": len(recs),
        "H_script_sha256": h_script,
        "input_rows_hashed": len(inputs),
        "output_records_hashed": len(outs),
        "missing_output": [r["label"] for r in recs if r["H_output_record"] is None],
        "all_output_present": all(r["H_output_record"] for r in recs),
        "note": "3-hash provenance per curve; H_input is the exact TSV row, H_output the canonical JSON record. Not a proof of software correctness.",
    }
    (DIRECT / "provenance_3hash_summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()

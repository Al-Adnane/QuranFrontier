# 3-isogeny family evidence — file map

This folder is the current main computational evidence for the 3-isogeny
descent on rank >= 2 curves with a rational 3-torsion point below conductor
500,000. **BSD remains OPEN**; the result is machine-bounded and conditional
on cited local formulas, ranks, and software correctness.

## Read first

1. `FAMILY_RESULT.md` — statement, caveats, local picture at 3, novelty/Miller
   note, rank provenance.
2. `results.jsonl` — one JSON row per curve (3,827 rows).
3. `summary.txt` — counts, excess distribution, Selmer splits, 41 local-at-3
   types.
4. `n2_audit.md` / `n2_audit.json` — independent Qwen4 audit; all six required
   checks PASS (one informational stale narrative checksum).
5. `CHECKS_SHA256SUMS` — note: one narrative entry was stale after a
   post-checksum update; computed data files match their hashes.

## Inputs and selection

- `family_list.gp` — PARI `elldata` extraction script.
- `family_list.tsv` — 3,827 curves: label, a-invariants, rational 3-torsion
  point, rank, generators, root number, torsion structure.
- `family_list.err` — empty error log.

## Descent outputs

- `results.jsonl` — per-curve result: rank, local data, Selmer dimensions,
  excess, parity flags, digests, timings.
- `run.log` — 6-worker run log ending `FINISHED` / `EXIT=0`.
- `summary.txt` — generated summary.
- `INPUT_SHA256SUMS`, `OUTPUT_SHA256SUMS` — hashes of inputs and outputs.

## Independent checks

- `rank_check/` — six PARI `ellrank` chunk scripts/logs and
  `rank_check_result.json`: 3,827 returned, 0 conflicts, lower = upper = table
  rank on every curve, Sha[2] indicator s = 0 everywhere.
- `p3_check/` — Sage 10.9 `p3_check.sage`, `p3_check.log`, `sage_p3.json`, and
  `p3_comparison.json`: all 3,827 p=3 inputs match between PARI and Sage.
- `P3_FORMULA_CHECK.md` — written explanation of the p=3 formula check.
- `allbigsha_SHA256SUMS` — hashes of the 50 Cremona `allbigsha` source files
  (raw public files not stored here).
- `allbigsha_comparison.json` — derived comparison: 243,527 entries; 42 rank
  >= 2 entries all Sha = 4; none in family classes; no rank >= 2 entry with
  3 | analytic Sha.

## What is not closed

- External review is pending.
- Local formula is cited (Schaefer) plus checked inputs/sampling, not a new
  proof of Schaefer's lemma.
- The family has no rank >= 2 curve with 3-divisible analytic Sha, so detection
  of nonzero Sha[3] at rank >= 2 remains untested (rank-1 positive-rank controls
  live in `../sha3_positive_rank_controls_2026-12-27/`).
- The result does not prove Sha finiteness, #Sha = 1, or BSD.

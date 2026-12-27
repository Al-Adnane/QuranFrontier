# Full direct Selmer check over Q(zeta_3) for the 3,827-curve family (2026-12-27)

Status: machine-bounded internal evidence; BSD remains OPEN. This is an independent
Selmer-group reconstruction, not a new Sha or BSD theorem.

## Result

For every one of the 3,827 curves in `../sha3_family_2026-12-27/family_list.tsv`,
`sel_phi_direct.py` rebuilt both Selmer groups directly over K = Q(zeta_3) and matched
the stored 3-isogeny descent results:

| check | outcome |
|---|---|
| curves compared | 3,827 / 3,827 |
| records written | 3,827 |
| errors | 0 |
| incomplete (local Tate-duality completeness failed) | 0 |
| dimension/excess mismatches | 0 |
| excess distribution (direct) | 0 for all 3,827 |
| excess distribution (stored) | 0 for all 3,827 |
| `all_match` | true |

Source: `comparison.json` (SHA-256 `5634d16d...`), `results.jsonl` (SHA-256 `da6eee87...`).
Per-curve timings: sum 12,998.1 s, mean 3.396 s, median 3.04 s, max 16.34 s.

## Method and boundary

- `sel_phi_direct.py` (SHA-256 `b936ae91c3514d7c49724ea8e3e6282260401f6ca4f38b15138499bedb2736ae`)
  computes the minus part of K(S,3) and rebuilds Sel^phi and Sel^phihat using sampled local
  images and completeness by local Tate duality. It does not use Cassels' ratio, Schaefer's
  lemma, Tamagawa numbers or minimal-model scaling.
- The run still assumes PARI/GP 2.19.1 and the ranks/generators recorded in the family input
  (tabulated ranks; checked with PARI `ellrank` in `../sha3_family_2026-12-27/rank_check/`).
- It is a cross-check of the main computation, not an external proof of the main theorem.
  Comparison logic: `research/ops/run_direct_full.py` and the resume helper
  `research/ops/resume_direct_full.py` (the run was resumed from the stored completed chunk
  records after an interruption; 91 remaining curves were completed by `rem_*.jsonl`).
- Inputs: `../sha3_family_2026-12-27/family_list.tsv` (SHA-256 `541fc387...`).
- Logs: `chunk_*.log`, `rem_*.log`, `resume.log`. The four chunk exits after the final resume
  are recorded in `resume.log` (all 0).

## Files

- `results.jsonl` — 3,827 direct result records.
- `comparison.json` — join against stored family results; the authoritative summary.
- `chunk_{0..3}.tsv` / `chunk_{0..3}.jsonl` — original parallel chunks (3,736 records).
- `rem_{0..3}.tsv` / `rem_{0..3}.jsonl` — resumed remaining 91 records.
- `SHA256SUMS` — hashes for the result files, scripts and input list.

# Rank-2 detection controls: file map

See `RESULT.md` for the outcome and caveats (BSD OPEN; oracle BSD-conditional; paper note
unchanged under spec decision 7).

- `PREREGISTRATION.md` — fixed arms, stopping rule, acceptance tests (sha256 in `logs/preregistration_sha256.txt`).
- `work/filter_counts.json` — 402,000 pairs, filters, 16,472 certified rank-2 unique curves, queue.
- `work/queue.tsv`, `work/gen/out_*.tsv`, `work/certified.tsv` — generation and rank certificates.
- `work/oracle/raw_*.tsv` — 5,400 PARI oracle rows (9 batches of 600).
- `work/sage/verify.jsonl` — combined Sage/mwrank/rank verification for the 10 positives.
  Sources: `work/sage/verify_{0..7}.jsonl` (chunks; 5/6/7 are fast fallback records).
- `oracle.jsonl`, `ORACLE_SHA256`, `candidates.tsv` — frozen oracle and blind candidate list.
- `results.jsonl` — frozen blind descent on the 5,400 candidates.
- `comparison.json`, `logs/compare.out` — join and classification; detection 10/10, true negatives 5,384, unresolved 6, misses/false positives 0.
- `logs/oracle.log`, `logs/blind_run.log`, `logs/sage_verify*.log` — run logs.
- `frozen_code/` — byte-identical pre-hardening family-run scripts used for the blind descent.
- `scripts/` — generation, oracle, Sage verification, oracle packing, comparison.
- `SHA256SUMS` — hashes for the main artifacts.

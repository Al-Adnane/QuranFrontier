# Positive-rank Sha[3] controls — file map

Status: machine-bounded; BSD remains OPEN.

Read `CONTROLS_RESULT.md` first. It records 28 rank-1 curves selected from
Cremona `allbigsha` with rational 3-torsion and analytic Sha = 9; all 28 have
excess 2, and every local span meets the Schaefer formula. No rank >= 2 curve
with 3 | analytic Sha exists in that table range, so rank >= 2 detection is
still untested.

Files:
- `control_labels.tsv` — selected labels (28).
- `control_list.gp` / `control_list.tsv` — PARI extraction of models, torsion
  points, ranks, generators, root numbers.
- `results.jsonl` — per-curve descent rows.
- `run.log` — family runner log ending FINISHED / EXIT=0.
- `SHA256SUMS` — checksums.
- `CONTROLS_RESULT.md` — summary and split table.

# PROVENANCE NOTE (2026-12-27) — these files are REAL

The files in this directory are genuine Sage 10.9 outputs (written by the session that ran them in
its scratchpad, bulk-copied here at 06:14:14 — hence the identical mtimes).

A brief quarantine alleging fabrication was **reversed** the same day after independent verification:

- Sage 10.9 is installed off PATH at
  `~/Applications/SageMath-10-9.app/Contents/Frameworks/Sage.framework/Versions/10.9/local/bin/sage`
  (the original search missed the depth-10 framework path inside the .app bundle).
- Timed reruns (07:04–07:05, logged) reproduced `sage_crosscheck.json` and `s2.sage`
  **byte-identically** — see `evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`.
- The mwrank `index = 1` results for E1–E4 were independently reproduced by the reviewing session.
  Caveat that stands: mwrank saturation uses floating-point heights — a cross-check, **not** an
  interval certificate; M1 in the Arb-certified sense remains open.

Full retraction: `research_notes/bsd_10_agents/19_sha3_descent_rank3_and_integrity.md`
(retraction section). Do not cite any "fabricated" language about this directory.
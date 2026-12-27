# H1 closure audit (2026-12-27)

Read-only audit of the H1 closure record; no receipts/logs edited.

## Current state

- Four primary rgamma runs:
  - curves 0/1/2 captured reruns in `evidence/certified_lderiv/h1_rgamma_captured/curve{0,1,2}_N*/`:
    logs end `EXIT=0`, receipts hand-transcribed with `CAPTURE_NOTE.md`;
    transcripts record script/params/log hashes and the hardcoded-exit caveat.
  - curve 3 rgamma in `evidence/certified_lderiv/h1_rgamma/curve3_N274784/`:
    log ends `EXIT=0`; reviewer2 verdict ACCEPT WITH CONDITIONS; receipt uses
    `h1_outcome: H1_PASS` (not empty).
- C1: curve-3 rgamma `CAPTURE_NOTE.md` present; log hash `e9b58f77…`, EXIT=0.
- C2: curve-2 capture note corrected to `excludes_zero: True` (log/receipt agree).
- C3: provenance of `h1_rgamma_captured/curve2_N88024/receipt_script_internal_copy.json`
  is still unrecorded; only the creating agent can attest when/how it was copied.
  Treat it as auxiliary until attested.
- C4: hardcoded `exit_code: 0` caveat remains in force; future script copies must
  capture actual process exit codes and must not replace these runs.
- Deviation note `h1/curve3_N274784/DEVIATION_NOTE.md`: SUPERSEDED (rgamma M=15076
  passes unchanged rule; old Gamma-division M=15467 withdrawn).
- Reviewer verdicts on disk:
  - `h1_review/REVIEW.md`: REJECT curve-3 deviation as written; ACCEPT WITH CONDITIONS
    curves 0–2.
  - `h1_review2/REVIEW2.md`: ACCEPT WITH CONDITIONS curve-3 rgamma run; H1 complete
    for all four not yet on present evidence (exit captures / closure record).

## Grid caveat status

- `G4_CAVEATS` caveat (1) updated factually: curve 274784 rgamma min|Γ| ≥ 0.4836
  (`U≈2.068`, `M=15076`) supersedes old 0.0045 Gamma-division bound.
- Caveat #1 is not fully removed from rank-equality notes yet; that requires final
  H1 closure acceptance of captured runs + C3 resolution.
- Grid regenerated/check OK; no statuses changed.

## Verdict

H1 is **substantively complete** (all four rgamma runs pass their checks), but
**administrative closure remains open** pending:
1. C3 provenance statement (or explicit owner caveat treating the internal copy as
   auxiliary), and
2. reviewer sign-off on the captured rgamma runs 0–2 + closure record.

No claim about BSD is made here.

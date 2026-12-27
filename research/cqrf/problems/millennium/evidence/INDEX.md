# Millennium / BSD evidence index

Status: navigation document. **BSD remains OPEN.** Current claims are
machine-bounded/conditional unless explicitly noted. Paths are relative to this
directory.

## 1. Current main line: 3-isogeny descent

### Family result (current main computational claim)
- `sha3_family_2026-12-27/FAMILY_RESULT.md` — main family statement and caveats.
- `sha3_family_2026-12-27/results.jsonl` — 3,827 rows (one per curve).
- `sha3_family_2026-12-27/summary.txt` — counts and local-at-3 table.
- `sha3_family_2026-12-27/rank_check/rank_check_result.json` — PARI
  `ellrank` cross-check against Cremona table ranks for all 3,827 curves.
- `sha3_family_2026-12-27/P3_FORMULA_CHECK.md` — p=3 formula inputs checked by
  PARI + Sage on all 3,827 curves.
- `sha3_family_2026-12-27/p3_check/` — Sage p=3 script and JSON.
- `sha3_family_2026-12-27/rank_check/` — six chunked PARI logs and result.
- `sha3_family_2026-12-27/allbigsha_comparison.json` — analytic-Sha consistency
  check; raw public table not stored, source hashes recorded.
- `sha3_family_2026-12-27/n2_audit.json` / `n2_audit.md` — independent
  Qwen4 audit of the family payload (all six required checks PASS).
- `sha3_family_2026-12-27/INDEX.md` — file map for that folder.
- `sha3_direct_selmer_full_2026-12-27/RESULT.md` — full direct Selmer rebuild
  over Q(zeta_3) for all 3,827 family curves: 3,827/3,827 matched, 0 errors,
  0 incomplete, 0 mismatches, excess 0 throughout (`comparison.json`, `all_match: true`).

### Positive-rank controls
- `sha3_positive_rank_controls_2026-12-27/CONTROLS_RESULT.md` — 28 rank-1
  curves with rational 3-torsion and analytic Sha = 9: all 28 have excess 2.
- `sha3_positive_rank_controls_2026-12-27/results.jsonl` — per-curve rows.
- `sha3_rank2_controls_2026-12-27/RESULT.md` — preregistered out-of-family
  rank-2 controls: 10/10 oracle positives detected (excess 2), 5,384 true
  negatives, 6 oracle-unresolved (excess 0), 0 misses, 0 false positives;
  oracle BSD-conditional; the family itself still has no rank >= 2 curve with
  3 | analytic Sha below 500,000. Follow-up `direct_selmer/RESULT.md`: all 10
  direct-Selmer verified; 8 `Sha(E')[3]` dim 2, 2 `Sha(E)[3]` dim 2; explicit
  Selmer classes extracted (`sha_classes.jsonl`, `phi_side_classes.jsonl`).

### I-2 / I-3 / pilots / review
- `e5_direct_local_certificate_2026-12-27.md` — E5 direct local-image and
  Tate-duality completeness certificate at p=2,3,7,19.
- `e5_cassels_tate_residual_ledger_2026-12-27.md` — conditional B=3 residual
  (`#Sha in {1} U {n^2: n>1, gcd(n,6)=1}`), assuming finiteness and nondegenerate
  Cassels–Tate pairing.
- `weiss_zou_pilot_2026-12-27/RESULT.md` — T=10^3 and T=10^4 `E_t` rank/root-number
  pilot; no `delta_3` (full Sel_3 requires unavailable Magma/3-descent).
- `EXTERNAL_REVIEW_PACK_2026-12-27.md`, `CHAT_ACHIEVEMENTS_FOR_EXTERNAL_REVIEW_2026-12-27.md`, `AUDIT_FIXES_2026-12-27.md`, and `BLOCKED_AND_DEFERRED_2026-12-27.md`.
- `positive_control_681b1_audit_2026-12-27.md`; `e5_local_tate_f2_status_2026-12-27.md` and JSON certificate; `lean/E5Certificate.lean`; `q4_boundary_falsification_2026-12-27/`.

### Named curves, E5, and descent method
- `sha3_isogeny_descent_2026-12-27.md` — method and three named results.
- `sha3_isogeny_descent_1862a1_E5.json`
- `sha3_isogeny_descent_201042o1.json`
- `sha3_isogeny_descent_308691b1.json`
- `sha3_isogeny_descent_ctrl_*.json` — six rank-0 controls plus the two audit
  additions `2709b3`, `5859e1` in `../paper/audit/ctrl0_extra_results.jsonl`
  (seven rank-0 controls total).
- `sha3_isogeny_descent_verification_2026-12-27.md` — rerun and verification
  addendum (ignore its historical struck Sage section; see Sage correction).
- `sha3_e5_selmer.json`, `sha3_e5_selmer_2026-12-27.md`,
  `e5_selmer_review.json`, `e5_selmer_review_2026-12-27.md` — E5 Selmer.
- `sha3_3isogeny_probe_2026-12-27.md`, `sha3_probe.json` — E5 invariants.

## 2. Rank / L-value / saturation line

- `certified_lderiv/` — G4/H1 Arb receipts, G4 summary, H1 closure materials.
- `closed_formula_check_2026-12-27.md` — secondary closed-form L''' check.
- `mw_saturation/` — exact 2-saturation scripts/certificate (`m1_certificate.json`,
  `m1_arb_cert.py`, logs).
- `mw_saturation_candidate_2026-12-27.md` — current M1 status and B bounds.
- `mw_saturation_exact_2saturated.json` — exact rational-root 2-saturation record.
- `mw_saturation_mwrank_crosscheck_2026-12-27.md` — numerical mwrank cross-check
  (not an interval certificate).
- `certified_lderiv/H1_CLOSURE.md`, `h1_closure_audit_2026-12-27.md` — H1 audit.
- `bsd_obligation_grid.json` — obligation/status grid (see repo tooling for
  regeneration).
- `mw_inputs/`, `bsd_saturation_r10.json`, `saturation_scan.json`,
  `regulator_precision.json` — supporting inputs.

## 3. Novelty / framing

- `bsd_novelty_assessment_update_2026-12-27.md` — current novelty assessment
  (includes post-family update and Sage provenance correction; check its
  sections for the final verdict).
- `m0_novelty_check_2026-12-27.md` — original M0 memo; pointer at top says it is
  superseded in part by the update.
- `../specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md` — draft note, not for
  circulation before external review.
- `../../../../research_notes/bsd_10_agents/17_m0_novelty.md` — long M0 study.
- `../../../../research_notes/bsd_10_agents/19_sha3_descent_rank3_and_integrity.md`
  — rank-3 descent + historical integrity incident; the Sage fabrication claim
  in Part II was later refuted and corrected at the end. Prefer
  `sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`.

## 4. Provenance and integrity

- `sage_crosscheck_2026-12-27/` — original Sage 10.9 cross-check; **genuine**
  (Sage is installed off PATH at `~/Applications/SageMath-10-9.app`).
- `sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md` — timed reruns and correction
  of the false fabrication claim; read this before citing caution text from memo 19.
- `sage_rerun_2026-12-27/` — fresh rerun logs/JSON, ENVIRONMENT.txt, hashes.
- `QUARANTINE_fabricated_sage_crosscheck_2026-12-27/` — if still present, treat
  as a **retracted** historical folder name; its contents are genuine and were
  restored/duplicated under `sage_crosscheck_2026-12-27/`.
- `manifest_bsd_2026-12-27.json` / `.md` — historical manifest; check whether it
  predates the family run.

## 5. Historical / superseded / do not cite as current

- `00_direct_session_progress.md` (in `research_notes/bsd_10_agents/`) —
  historical, contains old wrong E5 partner/torsion claims.
- `mw_saturation_two_old_invalid.log` and `two.gp` path references — old invalid
  2-saturation test; use `two_exact.gp` / `m1_two_exact.log`.
- `sha3_n308691_descent.py` — abandoned draft with incorrect `h(37)=h(103)=3`;
  use `tooling/sha3_isogeny_descent.py`.
- `e5_local_kummer_enum.json` — early scaffold; prefer `sha3_e5_selmer.json`.
- `padic_bsd_diagnostic_2026-12-27.md`, `padic_resource_boundary.json` —
  blocked diagnostic, not a proof.
- `receipt_m16.md`, `receipt_u2.md`, `bsd_twin_injection.json`,
  `bsd_minimality_audit.json` — older Phase-1/twin material; not part of the
  current 3-isogeny main line.
- `bsd_evidence.json` — bounded surveys; not evidence for BSD.

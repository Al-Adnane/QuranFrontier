# In-flight local subagent workstreams (2026-12-27)

Status: RUNNING. Ten disjoint workstreams; all local-only, additive/new-folder scoped,
no external dependencies, no commits, protected files untouched.

| # | Workstream | Output scope | Status |
|---|---|---|---|
| 1 | Part-2 positives: direct Selmer, Sha side, explicit classes, unified 17/17 table | `evidence/r2_rank2_part2_positives_2026-12-27/` | DONE: 17/17 complete, side split 13 E' + 4 E, 34 explicit class reps, 32/32 SHA verify |
| 2 | E-side minus-part torsors for r2_159_449, r2_155_1331, r2_174_1009 | new `sha3_torsor_*` folders | DONE: all 3 PASS; Selmer scans 81/81 or 81/243, quotient 9=(Z/3)^2; 17/17 now torsor-covered |
| 3 | Torsor inventory/reconciliation (7 vs 8 vs 5, duplicates) | `evidence/TORSOR_CONSOLIDATION_2026-12-27.md` | DONE: 15/17 equations, 14/17 complete; stale conflicts identified; missing equations r2_155_1331/r2_174_1009 |
| 4 | Diagnose 17 oracle-unresolved rank-2 rows | `evidence/sha3_oracle_unresolved_audit_2026-12-27/` | DONE: all 17 single-generator/regulator artifact; corrected Sha 15x 1/1 + 2x 4/4; all true_negative, s=0 |
| 5 | Finish forced controls: rank-0 arm + retry rank-2 e_DOMAIN oracle | forced-control folders | DONE: rank0 75/75 resolved C1-C3 pass; rank2 43/43 corrected-input oracle resolved, C2 passes post hoc (`sha3_forced_controls_rank2_oracle_2026-12-27/`) |
| 6 | Inconsistent phi/phihat swap mutation on 239 controls | `evidence/sha3_mutation_inconsistent_2026-12-27/` | DONE: M5 caught 239/239; M6/M7 caught 212/239, remaining27 identical to baseline/M1; deterministic |
| 7 | Make `verify_r2_11_630_theorem.py` self-contained | verifier + verification json/log | DONE: recomputes direct Selmer + image/independence; per-torsor Hensel/local checks; 13/13 PASS, `--check` exit 0 |
| 8 | Paper/current-evidence consistency audit | `evidence/paper_consistency_audit_2026-12-27.md` | DONE: high/medium issues identified (stale PDF/torsor counts/oracle wording/manifest gaps) |
| 9 | vBF 2.2 mu3-nonsplit pairing prototype (field/basis/plan; Example4.1 if feasible) | `evidence/sha3_ct_mu3_prototype_2026-12-27/` | DONE: Example4.1 reproduced; r2_124_239 prototype matrix alternating rank 2, radical = image(E'(Q)), Sha reps pair nontrivially |
| 10 | F2 p=3 / E5 open-items audit and feasible partial computation | `evidence/e5_f2_p3_open_2026-12-27/` | DONE: p=3 basis conversion/Tate table + V_plus/minus annihilator verified; Arb Ω_E5/Ω_E' intervals computed (Omega-only) |

Existing concurrent runs observed before launch:
- `evidence/r2_rank2_eight_torsors_2026-12-27/` (5 part-2 E'-side torsors + 2 part-2 E-side direct Selmer rows) already present;
- `evidence/sha3_forced_controls_rank0_2026-12-27/` oracle/work files already present (workstream 5 will inspect first, not duplicate);
- `paper/sha3_family_note.tex` has an uncommitted rank-2/CT section (workstream 8 audits it read-only).

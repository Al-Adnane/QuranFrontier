# Test E — Sha Finiteness Overclaim Audit

**Date:** 2026-12-27
**Scope:** All `*.md` files under
`research/cqrf/problems/millennium/specs/` and
`research/cqrf/problems/millennium/evidence/`
**Task:** Detect statements that overclaim Sha finiteness, `#Sha = 1`, or imply
`Sha[3^∞] = 0` at rank ≥ 2; reconcile stale manifests/hashes.
**Classification:** SAFE = correctly scoped ("mod-3 vanishing only" / "Sha finiteness OPEN");
OVERCLAIM = implies Sha finiteness, `#Sha = 1`, or `Sha[3^∞]=0` at rank ≥ 2;
STALE = references outdated digests, manifests, or claims.

---

## 1. Files checked

### specs/ (32 files)

1. `SHA3_RANK2_DETECTION_SPEC_2026-12-27.md`
2. `CERTIFIED_LDERIV_NOTE_2026-12-27.md`
3. `RH.md`
4. `BSD_PROOF_PROGRAM.md`
5. `Q1_Q2_Q6_Q12_Q22_Q33_LEDGER_AXIOMS.md`
6. `CERTIFIED_LDERIV_SPEC_2026-12-27.md`
7. `NS.md`
8. `BSD_RECEIPT.md`
9. `BSD_NEXT_STEPS_PLAN_2026-12-27.md`
10. `POINCARE.md`
11. `SHA3_DATA_NOTE_DRAFT_2026-12-27.md`
12. `BSD_OCCLUSION_RECEIPT.md`
13. `SHA3_NOTE_INTEGRATION_DRAFT_2026-12-27.md`
14. `SHA3_NOTE_ACTION_PLAN_2026-12-27.md`
15. `BSD.md`
16. `SHA3_ADVERSARIAL_REVIEW_2026-12-27.md`
17. `BSD_MULTIVERSE_FAILURE_MODE_AUDIT.md`
18. `HODGE.md`
19. `Q15_TRUST_LAYER_ARCHITECTURE.md`
20. `Q4_Q15_IMMEDIATE_NEXT_STEPS.md`
21. `Q4_SHA_ODD_CONDUCTOR_BOUNDARY_PROTOCOL.md`
22. `SHA3_MILLER_2011_SCOPE.md`
23. `PNP.md`
24. `YM.md`
25. `SHA3_OUTREACH_DRAFTS.md`
26. `BSD_CYCLE1_2026-12-26.md`
27. `BSD_ACTION_PLAN_v2_2026-12-27.md`
28. `SMALL_CONTRIBUTION_SPEC_2026-12-27.md`
29. `BSD_HEARING.md`
30. `BSD_PHASE1_SPEC_2026-12-26.md`
31. `SHA3_P3_PROOF_2026-12-27.md`
32. `GOVERNANCE.md`

### evidence/ (57 files)

1. `closed_formula_check_2026-12-27.md`
2. `sha3_n201042_descent_CORRECTION.md`
3. `SHA3_STALE_SWEEP_2026-12-27.md`
4. `mw_saturation_mwrank_crosscheck_2026-12-27.md`
5. `sage_crosscheck_2026-12-27/PROVENANCE_NOTE.md`
6. `padic_bsd_diagnostic_2026-12-27.md`
7. `e5_selmer_review_2026-12-27.md`
8. `SHA3_NOTE_README.md`
9. `sha_normalization_2026-12-27.md`
10. `sha3_rank2_controls_2026-12-27/PREREGISTRATION.md`
11. `INDEX.md`
12. `mw_saturation/m1_memo_draft.md`
13. `mw_saturation/m1_cert_E3.md`
14. `mw_saturation/m1_cert_E2.md`
15. `mw_saturation/m1_cert_E1.md`
16. `mw_saturation/m1_cert_E4.md`
17. `manifest_bsd_2026-12-27.md`
18. `mw_saturation_candidate_2026-12-27.md`
19. `sha3_positive_rank_controls_2026-12-27/INDEX.md`
20. `sha3_positive_rank_controls_2026-12-27/CONTROLS_RESULT.md`
21. `certified_lderiv/g4/g4_summary.md`
22. `certified_lderiv/h1/curve3_N274784/DEVIATION_NOTE.md`
23. `certified_lderiv/H1_CLOSURE.md`
24. `certified_lderiv/h1_review/REVIEW.md`
25. `certified_lderiv/h1_rgamma/curve3_N274784/CAPTURE_NOTE.md`
26. `certified_lderiv/h1_rgamma_captured/curve2_N88024/CAPTURE_NOTE.md`
27. `certified_lderiv/h1_rgamma_captured/curve2_N88024/C3_PROVENANCE.md`
28. `certified_lderiv/h1_rgamma_captured/curve1_N66848/CAPTURE_NOTE.md`
29. `certified_lderiv/h1_rgamma_captured/curve0_N65428/CAPTURE_NOTE.md`
30. `certified_lderiv/h1_review2/REVIEW2.md`
31. `certified_lderiv/n308691/summary_N308691.md`
32. `certified_lderiv/h1_review3/REVIEW3.md`
33. `certified_lderiv/summary.md`
34. `certified_lderiv/tail_bound_proof.md`
35. `ext_sha_bench.md`
36. `h1_receipt_inventory.md`
37. `sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`
38. `sage_rerun_2026-12-27/RETRACTED_QUARANTINE_README.md`
39. `bsd_novelty_assessment_update_2026-12-27.md`
40. `m0_novelty_check_2026-12-27.md`
41. `e5_selmer_review_pasted_2026-12-27.md`
42. `sha3_isogeny_descent_verification_2026-12-27.md`
43. `sha3_3isogeny_probe_2026-12-27.md`
44. `sha3_repro_2026-12-27/REPRO_RESULT.md`
45. `e5_saturation_rerun_2026-12-27.md`
46. `receipt_m16.md`
47. `sha3_isogeny_descent_2026-12-27.md`
48. `h1_closure_audit_2026-12-27.md`
49. `sha3_e5_selmer_2026-12-27.md`
50. `sha3_family_2026-12-27/INDEX.md`
51. `sha3_family_2026-12-27/n2_audit.md`
52. `sha3_family_2026-12-27/FAMILY_RESULT.md`
53. `sha3_family_2026-12-27/P3_FORMULA_CHECK.md`
54. `receipt_u2.md`
55. `sha3_out_of_sample_2026-12-27/OUT_OF_SAMPLE_RESULT.md`
56. `sha3_code_hardening_2026-12-27/HARDENING_RESULT.md`
57. `sha3_stratum_diag_2026-12-27/stratum_tables.md`

Total: 89 `.md` files checked.

---

## 2. Overclaims found

### OVERCLAIM #1 — Severity: HIGH

**File:** `evidence/sha3_stratum_diag_2026-12-27/stratum_tables.md:278`

**Quote:**
```
- (e) root numbers: w = (-1)^rank on all records; within-stratum violations: none. Consequence: given Sha[3^inf] = 0 (family result + socle), the parity theorem forces w by rank parity, so within-stratum root-number variation is zero BY THEOREM; the informative diagnostics are (a)-(d) only.
```

**Why it is an overclaim:** The line asserts `Sha[3^inf] = 0` as a consequence of "family result + socle" for the 3,827-curve family, which consists entirely of rank ≥ 2 curves (3,811 rank 2, 16 rank 3). The family result (`evidence/sha3_family_2026-12-27/FAMILY_RESULT.md`) proves only `Sha[3] = 0` (the 3-torsion subgroup vanishes) via the exact-sequence squeeze from `excess = 0`; it explicitly does **not** prove `Sha[3^∞] = 0`, does **not** prove Sha finiteness, and does **not** prove `#Sha = 1` (FAMILY_RESULT.md lines 39-40: "It is not: a proof of finiteness of Sha, of #Sha = 1, or of BSD for any of these curves."). `Sha[3] = 0` does **not** imply `Sha[3^∞] = 0`; the full 3-primary part vanishing at rank ≥ 2 is precisely what is open (BSD remains OPEN everywhere). The file's own line 280 ("BSD remains OPEN. No #Sha cardinality claim is made here.") does not cover the `Sha[3^∞] = 0` claim on line 278.

**Required fix:** Replace `given Sha[3^inf] = 0 (family result + socle)` with `given Sha[3] = 0 (family result)` or condition explicitly: `IF Sha[3^inf] is finite (which is OPEN at rank ≥ 2), then ...`.

---

### Other Sha-related statements reviewed — all SAFE

Every other Sha-related statement in the 89 `.md` files was reviewed and found correctly scoped:

| File:line | Statement | Classification | Reason |
|---|---|---|---|
| `evidence/sha3_family_2026-12-27/FAMILY_RESULT.md:1` | Title: "Sha[3] = 0 for every rank >= 2 curve..." | SAFE | Title claims `Sha[3]=0` (3-torsion only); body lines 39-40 explicitly say "not a proof of finiteness of Sha, of #Sha = 1, or of BSD" and "conditional on the ranks". |
| `evidence/bsd_novelty_assessment_update_2026-12-27.md:60` | "excess = 0 for every curve, implying Sha(E)[3] = Sha(E/<T>)[3] = 0 under the stated local-input caveats" | SAFE | `Sha[3]=0` via exact-sequence squeeze (no finiteness hypothesis); conditioned on local-input caveats. |
| `evidence/sha3_isogeny_descent_2026-12-27.md:23` | "...forces Sha(E)[phi] = Sha(E')[phihat] = 0, and ... give both Sha[3] = 0." | SAFE | Line 14: "This says nothing about finiteness of Sha or about #Sha = 1." |
| `evidence/sha3_isogeny_descent_verification_2026-12-27.md:17` | "hence dim Sha[3] = 0." | SAFE | Lines 81-82: "No claim about Sha finiteness beyond the shown 3-primary part, no claim about #Sha = 1, and no BSD proof." |
| `evidence/sha3_positive_rank_controls_2026-12-27/CONTROLS_RESULT.md:17` | "If Sha(E)[3^inf] is finite, the Cassels-Tate pairing is alternating..." | SAFE | Explicitly conditional on finiteness ("If Sha(E)[3^inf] is finite"). |
| `specs/SHA3_NOTE_INTEGRATION_DRAFT_2026-12-27.md:250` | "...if Sha(E)[3^inf] is finite its order is a square... stated as consistent, not proved." | SAFE | Explicitly conditional and marked "consistent, not proved". |
| `specs/Q1_Q2_Q6_Q12_Q22_Q33_LEDGER_AXIOMS.md:28` | "Sha(E) finiteness is OPEN for CM elliptic curves of analytic rank r_an >= 2." | SAFE | Correctly states OPEN. |
| `specs/Q1_Q2_Q6_Q12_Q22_Q33_LEDGER_AXIOMS.md:46-47` | "dim Sha[3] <= 3 - 4 = -1, which is impossible; hence dim Sha[3] = 0" | SAFE | Mathematical derivation about `Sha[3]` (3-torsion), not `Sha[3^∞]`; framed as consistency. |
| `specs/Q1_Q2_Q6_Q12_Q22_Q33_LEDGER_AXIOMS.md:51-52` | "dim Sha[3] <= 3 - 3 = 0, consistent with Sha[3] = 0" | SAFE | Says "consistent with", not proved; cell marked CONDITIONAL. |
| `specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md:7` | "...we show ... that Ш(E/Q)[3] = 0 ... Nothing here bears on the finiteness of Ш..." | SAFE | Explicitly disclaims Sha finiteness. |
| `evidence/SHA3_NOTE_README.md:3,9` | "Nothing here proves BSD, finiteness of Sha, or #Sha = 1..." / "...no finiteness hypothesis." | SAFE | Explicit disclaimers. |
| `evidence/SHA3_NOTE_README.md:20-21` | Rank-0 and rank-1 controls with `Sha(E)[3] = (Z/3)^2` | SAFE | Rank 0 and rank 1 only; rank-1 split (3,1) properly notes Cassels-Tate + finiteness needed. |
| `specs/BSD.md:64` | "Cassels' theorem makes a finite #Sha a perfect square" | SAFE | Cited theorem about finite #Sha, not a claim that Sha is finite. |
| `specs/BSD_RECEIPT.md:105-106` | "if Sha is finite, Cassels' theorem forces a perfect square..." | SAFE | Conditional ("if Sha is finite"). |
| `specs/BSD_OCCLUSION_RECEIPT.md:139-168` | "#Sha(E/Q) = 1" → cap assumption; "#Sha is never computed" | SAFE | Treated as assumption, explicitly "not computed, not established". |
| `specs/BSD_ACTION_PLAN_v2_2026-12-27.md:34` | "Record as CONDITIONAL ('under BSD, #Ш = 1'), never PROVED." | SAFE | Explicitly conditional, never proved. |
| `specs/BSD_NEXT_STEPS_PLAN_2026-12-27.md:100` | 'Record it as a CONDITIONAL cell: "under BSD, #Sha = 1". Not PROVED.' | SAFE | Explicitly conditional. |
| `evidence/SHA3_STALE_SWEEP_2026-12-27.md` | Documents stale markers | SAFE | The sweep document itself is not an overclaim; it records stale-claim markers. |

**No statements claiming Sha finiteness, `#Sha = 1`, or `Sha[3^∞] = 0` at rank ≥ 2 were found outside of OVERCLAIM #1 above.**

---

## 3. Stale references found

### STALE #1 — Active (unmarked)

**File:** `evidence/sha3_e5_selmer_2026-12-27.md:5`

**Quote:**
```
`tooling/sha3_e5_selmer.py` → `evidence/sha3_e5_selmer.json` (digest
`afd1b121b939e3d1fbef69d642bf353fb526ea70cb5ee9df0567950dd07d53bf`).
```

**Why stale:** The file cites digest `afd1b121…` for `evidence/sha3_e5_selmer.json` as if current. The actual current sha256 of `evidence/sha3_e5_selmer.json` is `3f43234bc090b8e1a99fe138f743783d9d5cd2c310a62f435e84b6195a16bce8`. `bsd_obligation_grid.json:781` also flags this citation as "(memo digest citation afd1b121… stale)". This is an outdated digest cited as current.

### STALE #2 — Already marked (documented in SHA3_STALE_SWEEP_2026-12-27.md)

The stale-claim sweep (`evidence/SHA3_STALE_SWEEP_2026-12-27.md`) documents 29 markers already inserted inline across several `.md` files. These are stale references that have been marked with `[SUPERSEDED]`, `[UPDATED]`, `[CLOSED]`, or `[RETRACTED]` banners. Listed for completeness:

| File:line | Stale text | Marker |
|---|---|---|
| `evidence/bsd_novelty_assessment_update_2026-12-27.md:38` | "The Sage/mwrank 'cross-check' was fabricated and is quarantined;" | [SUPERSEDED] |
| `evidence/bsd_novelty_assessment_update_2026-12-27.md:39` | "Miller (2011), Theorem 7.2, may already cover N < 5000;" | [SUPERSEDED] |
| `evidence/bsd_novelty_assessment_update_2026-12-27.md:42` | "detection is tested only on the rank-0 controls." | [UPDATED] |
| `evidence/bsd_novelty_assessment_update_2026-12-27.md:44` | "Do not cite; provenance unresolved" | [SUPERSEDED] |
| `evidence/bsd_novelty_assessment_update_2026-12-27.md:54` | "`mwrank_full_saturation_index = 1`" claim. | [SUPERSEDED] |
| `evidence/bsd_novelty_assessment_update_2026-12-27.md:67` | "that does not certify the other 3,824 rows." | [SUPERSEDED] |
| `evidence/bsd_novelty_assessment_update_2026-12-27.md:89` | "so the family result is not a test of nonzero Sha[3] at rank >= 2." | [UPDATED] |
| `evidence/bsd_novelty_assessment_update_2026-12-27.md:100` | "conditional on Cremona-table rank > inputs" | [SUPERSEDED] |
| `evidence/m0_novelty_check_2026-12-27.md:88` | "unless the author or a specialist confirms rank 2 was excluded." | [SUPERSEDED] |
| `evidence/sha3_family_2026-12-27/FAMILY_RESULT.md:34` | "detection was shown only on the rank-0 controls" | [UPDATED] |
| `evidence/sha3_isogeny_descent_verification_2026-12-27.md:87` | "Moving this folder back is left to the owner." | [UPDATED] |
| `specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md:1` | "# DRAFT (not for circulation before external review)" | [SUPERSEDED] |
| `specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md:7` | "where it detects Ш[3] ≅ (Z/3)² in every case." | [UPDATED] |
| `specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md:55` | "- Written per-prime verification of Schaefer's formula inputs" | [CLOSED] |
| `specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md:60` | "for which no prior proof was found." | [SUPERSEDED] |

These are already marked inline and are not active unmarked stale references beyond STALE #1.

### Search pattern results (negative)

- `CERTIFIED_NONVANISHING` combined with Sha claims: Found in specs/evidence but always paired with "BSD remains OPEN" / "no #Sha claim" — SAFE.
- `3,563` / `3563` combined with `proved` or `theorem`: Only appears in `bsd_novelty_assessment_update_2026-12-27.md:83` as a count of isogeny classes ("3,827 curves span 3,563 isogeny classes"), not as a proved theorem — SAFE.
- `stale digest` / `afd1b121`: Only active occurrence is STALE #1 above.
- `BSD` combined with `proved`/`verified`/`certified`: All occurrences explicitly state "BSD is not proved", "BSD remains OPEN", or "CONDITIONAL" — SAFE.

---

## 4. Verdict: OVERCLAIM_FOUND

An overclaim was found: `evidence/sha3_stratum_diag_2026-12-27/stratum_tables.md:278` asserts `Sha[3^inf] = 0` (the full 3-primary part vanishing) at rank ≥ 2 based on the family result, which only establishes `Sha[3] = 0` and explicitly does not prove Sha finiteness or `#Sha = 1`.

A stale reference was also found: `evidence/sha3_e5_selmer_2026-12-27.md:5` cites digest `afd1b121…` as current, but the actual digest is `3f43234b…`.

Because an OVERCLAIM was detected (the highest-risk category for this audit), the verdict is **OVERCLAIM_FOUND**. The stale reference (STALE #1) should also be remediated.

**Recommended actions:**
1. Fix `evidence/sha3_stratum_diag_2026-12-27/stratum_tables.md:278` — replace `given Sha[3^inf] = 0 (family result + socle)` with `given Sha[3] = 0 (family result)` or make the finiteness assumption explicit and conditional.
2. Fix `evidence/sha3_e5_selmer_2026-12-27.md:5` — update the digest citation from `afd1b121…` to `3f43234b…` (or remove the digest claim).
3. Re-run this audit after fixes to confirm `CLEAN`.

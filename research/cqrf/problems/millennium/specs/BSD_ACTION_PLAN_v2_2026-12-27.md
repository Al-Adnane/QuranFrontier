# BSD action plan v2 (DRAFT FOR OWNER APPROVAL)

Date: 2026-12-27. Supersedes the next-steps draft `BSD_NEXT_STEPS_PLAN_2026-12-27.md` for the items below. That draft is kept as history.
Status: plan only. Nothing here is run, committed, or changed in the grid. BSD remains OPEN in every document.

## 1. Where we are (checked on disk, 2026-12-27)

| Track | State | Evidence |
|---|---|---|
| Analytic rank 3, four curves (65428, 66848, 88024, 274784) | Certified nonvanishing of L'''(1). H1 rgamma reruns pass on all four, with captured logs, under the precommitted M rule (M = 7300, 7379, 8481, 15076). Reviewed in REVIEW, REVIEW2, REVIEW3. | `certified_lderiv/h1_rgamma_captured/`, `h1_rgamma/curve3_N274784/`, `H1_CLOSURE.md` |
| H1 bookkeeping | C1, C2, C4 closed. C3 (provenance of curve 2's internal-copy receipt) is UNVERIFIED and auxiliary only. Reviewer closure of the captured runs is recorded in REVIEW3. | `h1_closure_audit_2026-12-27.md` |
| Caveat 1 (0.99 float factor) | Superseded in the CERT note. The grid's `G4_CAVEATS` text still says the curve-274784 bound is "cruder (min|Gamma| >= 0.0045)". That is stale after the rgamma rerun (0.4836). | grid tool, `G4_CAVEATS` |
| Saturation, E1–E4 | CANDIDATE only. Generators from ellrank, exact 2-saturation by `two_exact.gp`, Reg and B (B = 1.96 to 2.76). Height constants are float; the Müller–Stumpe constants are not verified. | `mw_saturation_candidate_2026-12-27.md` |
| E5 (rank 2, 3-isogeny test curve) | Saturation rerun at B = 10000 with a 2 GB stack: same basis, regulator ratio 1. Second-pass Selmer review gives dim Sel_3 = 3 = dim E(Q)/3E(Q), which would give Ш[3] = 0 if the local images and exact sequence are accepted. Grid cells `selmer_phi` and `selmer_phihat` are still UNMODELED. The grid's `saturation` cell cites B = 10000 with a claim that now has evidence. | `e5_saturation_rerun_2026-12-27.md`, `e5_selmer_review_2026-12-27.md` |
| Quotient normalisation | Anchors pass: 11a1 gives 1, 571a1 gives 4. The rank-3 curves 5077a1, 201042 and 308691 give 1 numerically. Not a #Ш claim. | `sha_normalization_2026-12-27.md` |
| p-adic at p = 5 | p = 5 is the first good ordinary prime for all four rank-3 curves; the old grid claim (p = 47) is wrong and corrected. `ellpadicL` hits a resource limit. | `padic_bsd_diagnostic_2026-12-27.md` |
| Ш[3] for E1–E4 | UNMODELED. No 3-isogeny; PARI has only 2-descent here. | grid |

## 2. Major milestones, in order

**M1. Reviewed saturation certificate for E1–E4 (the regulator).**
- Replace the float height constants with certified Arb enclosures, or document exactly which constants are float.
- Verify the Müller–Stumpe citation and the constants, or prove the archimedean and p-adic bounds ourselves.
- Gate: an independent reviewer accepts B < 3 for each curve, and the index is 1 (the basis is E(Q)).
- Output: exact regulators for E1–E4.

**M2. Rank-3 chain write-up for E1–E4.**
- Analytic rank 3 from the certified L'''(1) and root number −1, with GZK excluding order 1.
- Algebraic rank 3 from Sel_2 rank 3 and three independent points.
- Gate: H1 closure accepted, and the statement cites only the captured receipts and reviews.

**M3. Conditional leading-coefficient cell for E1–E4.**
- Compute the BSD quotient Q from the certified L'''(1), the exact regulator from M1, Ω, and the local data.
- Record as CONDITIONAL ("under BSD, #Ш = 1"), never PROVED.
- Depends on M1 and on Ш[3] (M5 or M6).

**M4. E5 Selmer review and grid update.**
- Reviewer audit of the local Kummer images at p = 2, 3, 7, 19 (not the Cassels–Tate question), and of the direction of the Selmer ratio and exact sequence.
- If accepted, update `selmer_phi`, `selmer_phihat` and `dim_Sel3` cells to cite the review, and record Ш[3] = 0 for E5 as PROVED machine-bounded, with its caveats.
- Gate: reviewer verdict on disk.

**M5. Second batch: 201042 and 308691 (rank 3, torsion 3).**
- Derive each true isogeny quotient with `ellisogeny`, not by choosing among `ellisomat` outputs. Confirm by invariants.
- Record local data, torsion kernel, rank, and run the same φ/φ̂ Selmer box.
- Gate: a Selmer result with a review, as in M4. Their Ш[3] would then be decided in the same way as E5.

**M6. Ш[3] for E1–E4 (blocked).**
- Needs a 3-descent: Magma or Sage access, or a new implementation. PARI 2.19 has none here.
- Until then, keep UNMODELED and say so plainly. Do not claim Ш[3] = 0 for these curves.

**M7. p-adic diagnostic at p = 5 (diagnostic only).**
- Requires memory or modular-symbols support beyond this machine's current setup.
- Output would be NUMERICAL or CONDITIONAL at most. Never a proof step.

**M8. Ledger and publication readiness.**
- Track T ledger: list each proved step with its hypotheses and its evidence file.
- Every claim stays labelled `machine_bounded` or `numerical` until independently reviewed.
- BSD stays OPEN. Formalisation is a separate decision.

## 3. What BSD progress means here

With M1–M4 done, the claim we could make is: for E1–E4 (and E5), rank, regulator and certified nonvanishing are established, and the BSD quotient is 1 under the conjecture. Ш is not computed for E1–E4 until M6. This does not prove BSD, and it does not compute Ш in general.

What the work does NOT prove, stated plainly:
- It does not prove rank equality for analytic rank ≥ 4, or for families of curves.
- It does not prove Ш finite at rank ≥ 2 in general.
- It does not prove the BSD order formula in general, nor at rank 3 even with an exact regulator. "Under BSD, #Ш = 1" is conditional.
- It does not unblock the general 3-descent for E1–E4 (M6 still needs Sage/Magma or a degree-8 descent), nor the p-adic leading term (M7, blocked by resources).
- The H1 receipts, grid digests, caveat fixes, the closed-form cross-check, the 37a1 test and the audit hygiene are quality control. They are needed for credibility, but they are not mathematical progress toward BSD.

## 4. The Quran ML (QMT-1.0) and BSD

- QMT-1.0 (`ml/QURAN_MATH_TRANSLATOR_MODEL_CARD.md`) is a logistic-regression verse classifier. Its own limitations say its labels are auto-generated and not scholarly reviewed.
- It cannot compute any BSD quantity, and it has no number-theory hypotheses to offer. Its only use here would be as a ranking aid for candidate curves, and that would be a new decision.
- `ml/baqarah_model.py` (around lines 624–632) contains a BSD ledger entry that states "none establishes BSD". That entry belongs to the Quran model's ledger, not to the BSD track. It is not evidence for BSD.
- Under GOVERNANCE.md, the Quran lenses carry no evidentiary weight in any claim. So the ML does not enter any BSD milestone.
- Action: nothing for BSD. Owner decision whether to move or remove that ledger entry (not done here; deletion needs approval).

## 5. Owner decisions needed

1. D1: the Quran-stack framing for this track (still open). The ML is excluded from BSD milestones either way.
2. Approve the grid updates: stale `G4_CAVEATS` text (curve 274784 bound), the E5 Selmer cells after M4, and the `saturation` cell's source (now the rerun file).
3. Approve starting M1 (certified height constants) and M4 (E5 reviewer).
4. Decide on Magma or Sage access for M6.
5. Commit policy: nothing is committed. Approve the commit of the evidence tree when ready.

## 6. Rules

- Parameters fixed before any run, with captured logs and EXIT lines.
- Hardcoded exit codes in script output are not evidence (C4 stays in force).
- Subagent reports are model output, not approvals.
- No claim that BSD is proved, that Ш is finite, or that #Ш = 1 without a qualifier.

## Supersession note, 2026-12-27 (appended; earlier text unchanged)
Statements above that the Cassels-Tate pairing for r2_11_630 is "not computed", "unproven" or "NOT DONE" describe the state before the van Beek-Fisher implementation. The pairing has since been computed: see cqrf/problems/millennium/evidence/sha3_cassels_tate_pairing_2026-12-27/RESULT.md (matrix alternating of rank 2, point classes in the kernel, non-zero on the classes 7 and 5, giving Sha(E)[3] = 0 and Sha(E')[3] = (Z/3)^2; 3-torsion only, BSD stays OPEN; one published example reproduced, the second not). The claim that the pairing is necessarily zero is refuted by that computation.

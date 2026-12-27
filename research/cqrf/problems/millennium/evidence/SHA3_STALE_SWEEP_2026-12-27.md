# Stale-claim sweep for the Sha[3] family note (2026-12-27)

Agent A (freeze and clean). Scope: active docs in `research/cqrf/problems/millennium/evidence`, `.../specs`, and `research_notes/bsd_10_agents`. Rule: nothing removed; each stale statement got an inline marker at the end of the stale sentence or inside its table cell, so line numbers and tables are unchanged. Every edited file was backed up first, and stripping the inserted markers was checked to give back the backup byte for byte. BSD remains OPEN.

Current sources the markers point to: frozen claim `specs/SHA3_NOTE_ACTION_PLAN_2026-12-27.md`; Sage provenance `evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`; ranks `evidence/sha3_family_2026-12-27/rank_check/rank_check_result.json`; rank-1 detection `evidence/sha3_positive_rank_controls_2026-12-27/CONTROLS_RESULT.md`; Miller reading `evidence/bsd_novelty_assessment_update_2026-12-27.md` (fact-check item 4) and `evidence/SHA3_NOTE_README.md`.

## Markers added (29)

Line numbers were read after the edits (2026-12-27, about 07:53 UTC). Another session was editing some of these files at the same time (see below), so lines may move.

| file:line | stale text (anchor, short) | marker added |
|---|---|---|
| `research/cqrf/problems/millennium/evidence/bsd_novelty_assessment_update_2026-12-27.md`:38 | The Sage/mwrank "cross-check" was fabricated and is quarantined; | [SUPERSEDED 2026-12-27: not fabricated; Sage 10.9 reruns reproduced it exactly, see evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md. It is a floating-point cross-check, so M1 stays open.] |
| `research/cqrf/problems/millennium/evidence/bsd_novelty_assessment_update_2026-12-27.md`:39 | Miller (2011), Theorem 7.2, may already cover N < 5000; | [SUPERSEDED 2026-12-27: read with Definition 1.1, Theorem 7.2 as stated cannot cover rank 2; whether its computations below 5000 included rank-2 curves is open. See fact-check item 4 below and evidence/SHA3_NOTE_README.md.] |
| `research/cqrf/problems/millennium/evidence/bsd_novelty_assessment_update_2026-12-27.md`:42 | detection is tested only on the rank-0 controls. | [UPDATED 2026-12-27: also tested at rank 1, excess 2 on 28 of 28 curves with analytic Sha = 9, see evidence/sha3_positive_rank_controls_2026-12-27/CONTROLS_RESULT.md. Detection at rank >= 2 is still untested.] |
| `research/cqrf/problems/millennium/evidence/bsd_novelty_assessment_update_2026-12-27.md`:44 | **Do not cite; provenance unresolved** | [SUPERSEDED 2026-12-27: Sage 10.9 is installed off PATH; p3_check was rerun and sage_p3.json reproduced exactly (evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md). It may be cited as a Sage cross-check of the p = 3 inputs.] |
| `research/cqrf/problems/millennium/evidence/bsd_novelty_assessment_update_2026-12-27.md`:54 | `mwrank_full_saturation_index = 1`" claim. | [SUPERSEDED 2026-12-27: item 1 is false. The Sage runs were real and the folder is restored at evidence/sage_crosscheck_2026-12-27/; the saturation index is floating-point mwrank output, not an interval certificate. See evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md.] |
| `research/cqrf/problems/millennium/evidence/bsd_novelty_assessment_update_2026-12-27.md`:67 | Do not cite them as the written p=3 verification. | [SUPERSEDED 2026-12-27: false; reruns reproduced the p3_check output exactly. See evidence/sha3_family_2026-12-27/P3_FORMULA_CHECK.md and evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md.] |
| `research/cqrf/problems/millennium/evidence/bsd_novelty_assessment_update_2026-12-27.md`:76 | that does not certify the other 3,824 rows. | [SUPERSEDED 2026-12-27: PARI ellrank was run on all 3,827 curves; lower = upper = table rank everywhere (evidence/sha3_family_2026-12-27/rank_check/rank_check_result.json).] |
| `research/cqrf/problems/millennium/evidence/bsd_novelty_assessment_update_2026-12-27.md`:89 | so the family result is not a test of nonzero `Sha[3]` at rank >= 2. | [UPDATED 2026-12-27: detection is now also shown at rank 1, excess 2 on all 28 rank-1 curves with analytic Sha = 9 (evidence/sha3_positive_rank_controls_2026-12-27/CONTROLS_RESULT.md). The rank >= 2 gap stands.] |
| `research/cqrf/problems/millennium/evidence/bsd_novelty_assessment_update_2026-12-27.md`:100 | conditional on Cremona-table rank > inputs | [SUPERSEDED 2026-12-27: ranks now rest on two 2-descents, mwrank and PARI; see the revised bottom line below] |
| `research/cqrf/problems/millennium/evidence/m0_novelty_check_2026-12-27.md`:88 | unless the author or a specialist confirms rank 2 was excluded. | [SUPERSEDED 2026-12-27: by Definition 1.1, Theorem 7.2 as stated cannot cover rank 2 (BSD(E,3) requires #Sha_an rational); whether the 3-descents were run on rank-2 curves below 5000 is open. See bsd_novelty_assessment_update_2026-12-27.md, fact-check item 4, and SHA3_NOTE_README.md.] |
| `research/cqrf/problems/millennium/evidence/sha3_family_2026-12-27/FAMILY_RESULT.md`:34 | detection was shown only on the rank-0 controls (`../sha3_isogeny_descent_ctrl_*.json`). | [UPDATED 2026-12-27: also shown at rank 1, 28 of 28; see the Update section below and ../sha3_positive_rank_controls_2026-12-27/CONTROLS_RESULT.md.] |
| `research/cqrf/problems/millennium/evidence/sha3_isogeny_descent_verification_2026-12-27.md`:87 | Moving this folder back is left to the owner. | [UPDATED 2026-12-27: done; the folder is restored at evidence/sage_crosscheck_2026-12-27/.] |
| `research/cqrf/problems/millennium/specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md`:1 | # DRAFT (not for circulation before external review) | [SUPERSEDED 2026-12-27 as the main statement: the frozen claim is the 3,827-curve family (specs/SHA3_NOTE_ACTION_PLAN_2026-12-27.md, evidence/SHA3_NOTE_README.md); the note is being written in paper/. This draft is kept as a record.] |
| `research/cqrf/problems/millennium/specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md`:7 | where it detects Ш[3] ≅ (Z/3)² in every case. | [UPDATED 2026-12-27: detection is now also shown on 28 rank-1 curves with analytic Sha = 9; see section 10.] |
| `research/cqrf/problems/millennium/specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md`:55 | - Written per-prime verification of Schaefer's formula inputs (Néron differentials at 3). | [CLOSED 2026-12-27: see section 9 and evidence/sha3_family_2026-12-27/P3_FORMULA_CHECK.md.] |
| `research/cqrf/problems/millennium/specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md`:60 | for which no prior proof was found. | [SUPERSEDED 2026-12-27: the contribution is the family result (section 8); and read with Definition 1.1, Theorem 7.2 as stated cannot cover rank 2 (section 9).] |
| `research_notes/bsd_10_agents/14_saturation_e1e4.md`:302 | (`which sage` → not found); | [SUPERSEDED 2026-12-27: Sage 10.9 was installed on 2026-12-27 at ~/Applications/SageMath-10-9.app, off PATH; see research/cqrf/problems/millennium/evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md] |
| `research_notes/bsd_10_agents/17_m0_novelty.md`:25 | (c) is the only item plausibly not on record | [SUPERSEDED 2026-12-27: the main candidate is now the 3,827-curve family; see the post-family update above] |
| `research_notes/bsd_10_agents/17_m0_novelty.md`:212 | — the only candidate for something not on record | [SUPERSEDED 2026-12-27: subsumed by the family result, research/cqrf/problems/millennium/evidence/sha3_family_2026-12-27/FAMILY_RESULT.md] |
| `research_notes/bsd_10_agents/17_m0_novelty.md`:281 | **Only candidate not on record** | [SUPERSEDED 2026-12-27: subsumed by the 3,827-curve family result] |
| `research_notes/bsd_10_agents/17_m0_novelty.md`:289 | the only item with potential novelty is the conditional Ш(E5/Q)[3] = 0, | [SUPERSEDED 2026-12-27: the candidate is now the family result, research/cqrf/problems/millennium/evidence/sha3_family_2026-12-27/FAMILY_RESULT.md] |
| `research_notes/bsd_10_agents/19_sha3_descent_rank3_and_integrity.md`:31 | quotient at 3 (u = 3), exercising the scaling factor. | [UPDATED 2026-12-27: 28 rank-1 controls with analytic Sha = 9 also give excess 2, see research/cqrf/problems/millennium/evidence/sha3_positive_rank_controls_2026-12-27/CONTROLS_RESULT.md.] |
| `research_notes/bsd_10_agents/19_sha3_descent_rank3_and_integrity.md`:68 | Sage is not installed on this machine: | [RETRACTED 2026-12-27: false, see the retraction section below] |
| `research_notes/bsd_10_agents/19_sha3_descent_rank3_and_integrity.md`:96 | Sage is not available, | [SUPERSEDED 2026-12-27: Sage 10.9 is installed off PATH; see the retraction section below] |
| `research_notes/bsd_10_agents/19_sha3_descent_rank3_and_integrity.md`:100 | Quarantined: `evidence/QUARANTINE_fabricated_sage_crosscheck_2026-12-27/` | [REVERSED 2026-12-27: restored as evidence/sage_crosscheck_2026-12-27/] |
| `research_notes/bsd_10_agents/19_sha3_descent_rank3_and_integrity.md`:123 | the fabricated "mwrank index 1" | [RETRACTED 2026-12-27: genuine floating-point mwrank output, not an interval certificate] |
| `research_notes/bsd_10_agents/19_sha3_descent_rank3_and_integrity.md`:127 | **Family sweep:** running to completion | [UPDATED 2026-12-27: completed, 3827 of 3827, excess 0; see research/cqrf/problems/millennium/evidence/sha3_family_2026-12-27/FAMILY_RESULT.md] |
| `research_notes/bsd_10_agents/20_review_rank3_descent.md`:6 | Sage/Magma are NOT installed | [SUPERSEDED 2026-12-27 for Sage: Sage 10.9 is installed off PATH; see the Provenance correction at the end] |
| `research_notes/bsd_10_agents/20_review_rank3_descent.md`:154 | The fabricated Sage cross-check remains quarantined | [SUPERSEDED 2026-12-27: not fabricated, restored; see the Provenance correction below] |

## Found stale, already corrected by another session at the same time (not re-marked)
Between my read (about 07:25) and my edit (07:52) another session corrected these in place, so my anchors no longer matched:
- `evidence/bsd_novelty_assessment_update_2026-12-27.md`, Bottom line, "the p3 check and the quarantined Sage artifacts must not be cited": now struck with ~~ ~~ plus a "[Corrected post-retraction ...]" note. That session also wrapped my marker on row "Exact MW bases" (line 38) inside its ~~ ~~ strike; my marker text is still present and readable.
- `evidence/m0_novelty_check_2026-12-27.md`, post-family pointer, "including the quarantined Sage cross-check and the unverified p3_check": replaced by a corrected note.
- `research_notes/bsd_10_agents/17_m0_novelty.md`, lines 9-14, "cross-check was fabricated and quarantined; no Sage run occurred": replaced by a "[Corrected post-retraction ...]" note.
- `evidence/sha3_isogeny_descent_verification_2026-12-27.md` line 76, "quarantined/unverified because Sage is not installed": replaced (07:25:47) by a retraction note. The original wording is no longer in the file; it appears to have been replaced rather than marked. Recorded here for the owner; I did not restore it.

## Reviewed and left unmarked
- `evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md` line 3, "The quarantine decision should be reversed; the owner decides": out of date (the folder is restored at `evidence/sage_crosscheck_2026-12-27/`), but the file is covered by `sage_rerun_2026-12-27/SHA256SUMS`, which still passes. Left unedited to keep that checksum valid; the current state is in `SHA3_NOTE_README.md`.
- `evidence/sage_rerun_2026-12-27/RETRACTED_QUARANTINE_README.md`: the whole notice is under a RETRACTED header; kept as the record.
- Text inside existing retraction banners and correction sections (memos 17, 19, 20; `sha3_isogeny_descent_2026-12-27.md`; `sage_crosscheck_2026-12-27/PROVENANCE_NOTE.md`).
- "unconditional" applied to PARI `ellrank` outputs (`ext_sha_bench.md` lines 129-134, 222), to standard theorems (memos 06, 06_v1, 08, 10, 14, 15), or criticised as a word (memo 18): correct in context.
- Memo 06 line 359, "UNCONDITIONAL given (H1)": a conditional statement about a different curve; not the family claim.
- Memo 17 line 225, "if unconditionally proved after review": hypothetical.
- "Magma (not installed)" (`sha3_isogeny_descent_2026-12-27.md` line 95, memo 14 line 297): true.
- `evidence/m0_novelty_check_2026-12-27.md` row 71 (Miller): says "Ambiguous; not resolved", which matches the current position (open question); the verdict line 84 was marked.
- `specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md` section 6 item "External review of the local images and the exact-sequence argument": still open; not stale.
- `FINAL_ACCOUNTING.md`, `ADDENDUM_2026-12-27.md`, `15_open_problems_ideas.md`: "needs Sage/Magma" for other routes (general 3-descent on E1-E4, p-adic L); historical, not about the note.
- `tooling/bsd_auto.py` and its copy in `agent09_v1/`: "fabricated" occurs only as "nothing is fabricated".

## Not edited by rule
- `specs/BSD.md` lines 141-146 (Miller, Creutz-Miller references) and `specs/BSD_CYCLE1_2026-12-26.md` ("unconditional" for ellrank outputs): files outside this agent's permission. No stale claim found in them in any case.
- `paper/`, `evidence/sha3_repro_2026-12-27/`, review and outreach files: owned by other agents.

## Checksum note
`evidence/sha3_family_2026-12-27/CHECKS_SHA256SUMS` lists `FAMILY_RESULT.md` with sha256 f1ba8be1...; that is the committed version (HEAD 3d4280cd). The file was then legitimately appended (Update section on positive-rank controls, 07:19) and now carries my marker on line 34, so that one line of the sums file no longer passes. The sums file was not changed. The current hash is in `SHA3_NOTE_MANIFEST.json`.

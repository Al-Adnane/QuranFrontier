# 24 — Novelty audit (Q3): stale-line cleanup + "claims we can submit" (2026-12-27)

Agent: Q3. Task: audit the novelty paragraphs after the Sage correction (memo 19
retraction), fix stale statements in the three audit-target files, verify every
remaining novelty claim against files on disk, and deliver a submit-safe claims
paragraph. Binding integrity rules (memo 19) honored: every number below is
quoted from a file I read this session (path + field named); no tool declared
absent from PATH-only checks (Sage 10.9 is installed off PATH at
`~/Applications/SageMath-10-9.app/Contents/Frameworks/Sage.framework/Versions/10.9/local/bin/sage`,
confirmed via `evidence/sage_rerun_2026-12-27/ENVIRONMENT.txt`).

Path shorthand: `evidence/` = `research/cqrf/problems/millennium/evidence/`.
Edits were confined to the three permitted files; family evidence files,
descent tooling, the grid, `certified_lderiv/`, `.certified_nonvanishing`, and
memos 18–23 were NOT modified.

## 1. Claims we can submit (paragraph)

> We report a reproducible, machine-bounded verification that
> Ш(E)[3] = Ш(E/⟨T⟩)[3] = 0 for all 3,827 curves in Cremona's tables with
> conductor < 500,000, rank ≥ 2 and a rational 3-torsion point (3,811 of rank 2,
> 16 of rank 3, spanning 3,563 isogeny classes), computed by φ/φ̂ 3-isogeny
> descent, with excess = 0 on all 3,827 curves, parity checks passing everywhere,
> detection calibrated on rank-0 controls (excess 2 on five curves with
> Ш_an = 9), an independent PARI `ellrank` rank recheck on all 3,827 curves
> (lower = upper = table rank; s = 0 everywhere), full checksums, and consistency
> with Cremona's analytic-Ш tables (no rank ≥ 2 curve in the range has
> 3 | Ш_an). The p = 3 local inputs are cross-checked by two independent
> implementations (PARI and Sage). The result is machine-bounded and internal:
> conditional on the cited local formulas (Schaefer's lemma, Cassels' formula), on
> two 2-descent rank implementations (mwrank, PARI), and on software correctness;
> external review is pending (memo 20 verdict: ACCEPT-WITH-CAVEATS, with the two
> crux links pending a dedicated audit, memo 23/Q2), and its relation to Miller
> (2011) is pending resolution (memo 22/Q1). It is not a proof of BSD — BSD
> remains OPEN for every one of these curves — and we make no claim about the
> cardinality, finiteness, or value #Ш = 1 of Ш; the method is standard. The
> certified analytic-rank-3 items (E1–E4) and the exact MW bases/regulators item
> (M1) are replication plus independent certification: the values are on record
> (LMFDB/Cremona; LMFDB describes analytic rank as rigorous for r_an ≤ 3,
> N ≤ 500,000; 5077a1 has a published proof since 1985), our Arb contour
> certificates are a second, independent certification, and M1 remains
> floating-point cross-checked (a candidate Arb bound certificate exists but is
> unreviewed and is not an exact-regulator certificate). The only
> novelty-potential item is the family-wide Ш[3] = 0 record — including
> Ш(1862a1)[3] = 0 and the rank-3 curves 201042o1 and 308691b1, for which the
> literature search found no prior statement — and whether it is genuinely new
> depends on the pending Miller-scope resolution (memo 22/Q1) and the crux-link
> audit (memo 23/Q2); until those land, present it as a family-verification /
> data-note candidate, not a theorem.

## 2. Stale statements removed/fixed and markers added (file + line + before/after)

Eight stale statements fixed; pending markers added at four sites (memo 22 ×3,
memo 23 ×1). Line numbers are pre-edit. Stale text is struck with `~~…~~` in the
files, followed by a bracketed correction consistent with the line-103 withdrawal
in the assessment file and the memo 19 retraction.

### `evidence/bsd_novelty_assessment_update_2026-12-27.md`

1. **L38 (M1 table row) — FIXED.**
   Before: "The Sage/mwrank \"cross-check\" was fabricated and is quarantined;
   M1 remains pending."
   After: struck; correction note added — the cross-check is genuine (Sage 10.9
   off PATH; byte-identical reruns, `sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`)
   but floating-point, not an interval certificate; a separate candidate Arb
   bound certificate (`mw_saturation/m1_certificate.json`) exists but is
   unreviewed and is not an exact-regulator certificate; M1 remains pending.
2. **L39 (E5 row) — MARKER.** Added "(Miller-scope resolution: PENDING memo 22,
   Q1)" after the Thm 7.2 / rank-scope clause.
3. **L41 (family row) — MARKERS.** Added "(Miller-scope framing: PENDING memo
   22, Q1)" after the conductor-5000 clause, and "(the two crux links, memo 20
   §7 items 3–4: PENDING memo 23, Q2)" after "external review is pending".
4. **L44 (p3 check row) — FIXED.**
   Before: "**Do not cite; provenance unresolved** | Sage is not installed
   (`which sage` empty; `import sage` fails) … must not be used to close the
   Schaefer-formula verification."
   After: struck; verdict replaced with "WITHDRAWN (retraction 2026-12-27):
   genuine; citable as a software cross-check"; correction note cites the
   byte-identical rerun of all 3827 `sage_p3.json` entries and
   `P3_FORMULA_CHECK.md` (0 mismatches), with the standing caveat that it is
   not a proof and external review is pending.
5. **L50–54 (integrity constraint 1) — FIXED.**
   Before: "**Fabricated Sage artifacts:** … Do not cite
   `sage_crosscheck_2026-12-27/` or the \"mwrank_full_saturation_index = 1\"
   claim."
   After: struck; WITHDRAWN note added (false positive; Sage installed off PATH;
   timed reruns 07:04–07:05 reproduced `sage_crosscheck.json`, `s2.sage`,
   `sage_p3.json` byte-identically; refusals genuine; files restored; quarantine
   folder gone; floating-point caveat stands).
6. **L55–57 (integrity constraint 2) — FIXED.**
   Before: "**p3_check:** … same problem class (Sage execution claimed when
   Sage is absent). Do not cite them as the written p=3 verification."
   After: struck; WITHDRAWN note added (genuine Sage run, rerun-verified;
   citable as software cross-check; still not a proof of the local-formula
   inputs; external review pending).
7. **L58–62 (integrity constraint 3) — FIXED.**
   Before: "… The standalone three-curve results used PARI `ellrank`, but that
   does not certify the other 3,824 rows."
   After: struck; correction note added per the file's own correction 2 (L104):
   PARI `ellrank` was run on all 3827 curves
   (`rank_check/rank_check_result.json`: lower = upper = table rank for all
   3827, 0 conflicts, s = 0 everywhere ⇒ Ш[2] = 0, machine-bounded); result is
   conditional on the two 2-descents, the cited local formulas and software
   correctness.
8. **L86–88 (bottom line) — FIXED + MARKER.**
   Before: "… the p3 check and the quarantined Sage artifacts must not be
   cited."
   After: struck; correction note added (p3 check citable as software
   cross-check; Sage artifacts restored; floating-point caveat stands);
   "(Miller-scope resolution: PENDING memo 22, Q1)" added to the Miller
   sentence; crux links marked "PENDING memo 23, Q2".

### `evidence/m0_novelty_check_2026-12-27.md`

9. **L8–9 (post-family pointer) — FIXED.**
   Before: "… provenance limits (including the quarantined Sage cross-check and
   the unverified `p3_check`)."
   After: parenthetical replaced with a post-retraction correction note
   (allegation retracted; files restored; reruns byte-identical; cross-check
   remains floating-point; `p3_check` is a genuine, rerun-verified software
   cross-check). The L3 retraction banner and the L87 correction pointer were
   already correct and were left untouched.
10. **L84 (verdict, 1862a1) — MARKER.** Added "(Miller-scope resolution:
    PENDING memo 22, Q1)" to the "possibly covered by Miller 2011, Theorem
    7.2" verdict. (L75–77 literature table rows already carry the retracted
    provenance note at L76; left as is.)

### `research_notes/bsd_10_agents/17_m0_novelty.md`

11. **L9–10 (post-family block) — FIXED.**
    Before: "Also note the Sage/mwrank cross-check was fabricated and
    quarantined; no Sage run occurred."
    After: replaced with a post-retraction correction note (allegation was a
    false positive, retracted; Sage installed off PATH; byte-identical reruns;
    remains a floating-point cross-check, not an interval certificate). The L7
    retraction banner and the L293 correction were already correct; the memo's
    LMFDB/Cremona/Waterloo claims (written pre-Sage-question) stand and were
    not touched. No Miller-scope claim appears in memo 17 (grep: zero hits).

## 3. Verification table (claim → file → field → verdict)

All counts recomputed this session from the files named (python/shasum over the
actual files, not quoted from memos).

| # | claim | file | field / method | verdict |
|---|---|---|---|---|
| 1 | 8 family curves with N < 5000, exactly {1862a1, 2366e1, 2666e1, 4123c1, 4123c2, 4355c1, 4396c1, 4655c1}; 3,819 with N ≥ 5000 | `evidence/sha3_family_2026-12-27/family_list.tsv` (3827 lines) + `results.jsonl` (3827 rows) | label column, conductor = numeric prefix of label; recount | **confirmed** (8 / 3819; exact set match) |
| 2 | rank distribution 3,811 rank 2 + 16 rank 3 | `results.jsonl` | `rank` field; `summary.txt` line 2 `{2: 3811, 3: 16}` | **confirmed** |
| 3 | 16 rank-3 curves, conductors 201042 to 490945 | `results.jsonl` | `rank`+`label`; sorted conductor list: 201042, 216634, 240426, 250604, 282286, 287014, 290594, 307622, 308691, 310868, 356590, 413231, 447764, 474734, 479446, 490945; min 201042 (201042o1), max 490945 | **confirmed** |
| 4 | excess = 0 for all 3827; `parity_ok`, `rank_parity_ok`, `spans_ok` true everywhere | `results.jsonl` + `summary.txt` | `excess` (0 nonzero of 3827); `parity_ok` 3827/3827; `rank_parity_ok` 3827/3827; `spans_ok` 3827/3827; `summary.txt` lines 3, 5–7, 54 | **confirmed** |
| 5 | 3827 unique labels matching the input list | `family_list.tsv` vs `results.jsonl` | set comparison; uniqueness check | **confirmed** (exact match, 3827 unique) |
| 6 | run completed cleanly | `evidence/sha3_family_2026-12-27/run.log` | tail: `FINISHED`, `EXIT=0` | **confirmed** |
| 7 | results sha256 `37fa86bf678775de85813a9db2178e24e610c73e05e0d34636027de66d1e36d2` | `results.jsonl`; `OUTPUT_SHA256SUMS` | recomputed `shasum -a 256` | **confirmed** (match) |
| 8 | family spans 3,563 isogeny classes | `evidence/sha3_family_2026-12-27/allbigsha_comparison.json` | `family_classes` = 3563 | **confirmed** |
| 9 | allbigsha: 243,527 entries; 42 rank ≥ 2, all Ш_an = 4; `rank_ge2_with_3_dividing_sha` = []; none in a family isogeny class | same file | `entries` = 243527; `rank_ge2_entries` len 42; `rank_ge2_sha_values` = {'4': 42}; `rank_ge2_with_3_dividing_sha` = []; `entries_in_family_classes_any_rank` = []; `entries_in_family_classes_rank_ge2` = [] | **confirmed** |
| 10 | PARI `ellrank` rank check: 3827/3827, 0 conflicts, lower = upper = table rank, s = 0 everywhere (⇒ Ш[2] = 0, machine-bounded) | `evidence/sha3_family_2026-12-27/rank_check/rank_check_result.json` | `curves` = 3827; `returned` = 3827; `n_conflicts` = 0; `lower_eq_upper_eq_table` = 3827; `sha2_indicator_s` = {0: 3827}; 6 chunk logs in `rank_check/` | **confirmed** |
| 11 | Sage 10.9 installed off PATH; reruns reproduced outputs byte-identically; Stein–Wuthrich `p_primary_bound(3)` refusals genuine | `evidence/sage_rerun_2026-12-27/ENVIRONMENT.txt`, `sha_bound/run.log`, `PROVENANCE_CORRECTION.md` | binary path + `SageMath version 10.9, Release Date: 2026-05-04`; logged `ValueError` refusals ("p (=3) must be at least 5"; "has to have semi-stable reduction at p"); §2 rerun table (exit 0, 36–50 s) | **confirmed** (as established; logs present) |
| 12 | M1 only numerically/float-cross-checked; no file claims an Arb-certified regulator | `evidence/mw_saturation_mwrank_crosscheck_2026-12-27.md`; `evidence/mw_saturation/m1_certificate.json`; `evidence/mw_saturation_candidate_2026-12-27.md`; `evidence/regulator_precision.json` | restored memo L1 caveat banner + L14 "not an interval certificate"; `m1_certificate.json` `Reg` fields are Arb ball *enclosures* (radii ~1e-89), `B_lt_3` true, `two_sat` true — a saturation-bound candidate, explicitly "CANDIDATE, not yet a reviewed theorem" (candidate md L3) and "Still needed before calling the bases exact" (L45); `regulator_precision.json` = 80/120/160-digit floats, no certification field | **confirmed, with refinement**: no exact Arb-certified regulator is claimed anywhere; a candidate Arb *bound/enclosure* certificate exists (parallel M1 work, mtimes 07:19–07:25, after the 07:09 assessment) but is unreviewed, so "M1 remains open / not interval-certified as a theorem" stands — the blanket "only float" phrasing should mention the unreviewed candidate |
| 13 | Miller (2011) scope for the 8 curves < 5000 / 1862a1 | — | `research_notes/bsd_10_agents/22_miller_2011_resolution.md` does not exist yet (ls check); Q1 writing it in parallel | **pending Q1 (memo 22)** |
| 14 | written excess-0 ⇒ Ш[3]=0 argument: two crux links (upper bound dim Sel₃ ≤ dim Sel^φ + dim Sel^φ̂; identity dim E'(Q)/φE(Q) + dim E(Q)/φ̂E'(Q) = r+1) | `research_notes/bsd_10_agents/20_review_rank3_descent.md`; `specs/SHA3_P3_PROOF_2026-12-27.md` (exists) | memo 20 §7 items 3–4 (stated, not proved); verdict ACCEPT-WITH-CAVEATS at memo 20 L145; Q2 auditing in parallel; memo 23 does not exist yet | **pending Q2 (memo 23)**; review verdict itself **confirmed** |
| 15 | family result status: machine-bounded, internal, external review pending; BSD OPEN | `evidence/sha3_family_2026-12-27/FAMILY_RESULT.md` | header: "Status: machine-bounded, internal. External review pending. BSD remains OPEN."; "What this is and is not" section | **confirmed** |
| 16 | p = 3 formula check citable as software cross-check | `evidence/sha3_family_2026-12-27/P3_FORMULA_CHECK.md`; `p3_check/` (p3_check.sage, sage_p3.json, p3_comparison.json, logs) | scope line "machine-bounded; two independent implementations agree on every input"; rerun identity per PROVENANCE_CORRECTION.md §2 | **confirmed** |

## 4. Notes

- The three `**[RETRACTED …]**` banners in the assessment file (pre-edit L33,
  L46, L71) and the corresponding banners in the two M0 memos are correct as
  written and were left in place; the stale text they sat above has now been
  struck/corrected so the files are internally consistent with the line-103
  withdrawal and the memo 19 retraction.
- Nothing in this audit resolves the Miller scope or the crux links; both are
  marked PENDING (memo 22/Q1, memo 23/Q2) wherever the corresponding claim
  appears in the audited files and in §1 above.
- The submit paragraph in §1 makes no #Sha cardinality claim, keeps BSD OPEN,
  and presents the family result as machine-bounded/internal/review-pending,
  per the binding constraints.
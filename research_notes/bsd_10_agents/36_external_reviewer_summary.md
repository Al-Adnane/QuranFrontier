# 36 — External reviewer summary: what this lane built and what it claims (2026-12-27)

Audience: an external reviewer of the BSD sprint (repo: QuranFrontier,
`research/cqrf/problems/millennium/`). This memo is a map and an honesty ledger, not a result:
every claim below points to an artifact a reviewer can open, re-run, or falsify.

**Standing disclaimers (repeated everywhere in the artifacts):** BSD remains **OPEN**. **No #Sha
cardinality claim is made anywhere** (unconditional or conditional). No Ш-finiteness claim. The
family result is machine-bounded, internal, and pending external review — this memo is written FOR
that review.

---

## 1. The claims, and their exact status

| # | Claim | Status | Primary artifact |
|---|---|---|---|
| C1 | Certified analytic rank 3 (ord L = 3) for E1–E4 | CERTIFIED (Arb interval arithmetic; G4/H1 closed — do not reopen) | `evidence/certified_lderiv/receipt_curve{0..3}_*.json`, `g4/`, `h1/` |
| C2 | Certified L''' ≠ 0 for N=201042 | CERTIFIED (two independent runs agree ≥70 digits; ball excludes zero) | `evidence/certified_lderiv/n201042/` (summary.log: CERTIFIED_NONVANISHING_BALLS_AGREE) |
| C3 | Certified L''' ≠ 0 for N=308691 | CERTIFIED (machine_bounded grade; primary + repro balls exclude zero) | `evidence/certified_lderiv/n308691/` (receipt + run_repro.log) |
| C4 | Exact MW bases + index [E(Q):G] = 1 + rigorous regulator enclosures, E1–E4 | **PROVED** (Arb-rigorized CPS/David: E2 via B_rig<2; E1/E3/E4 via B_rig<3 + exact 2-saturation) | `evidence/mw_saturation/m1_cert_E{1,2,3,4}.md`, `m1_certificate.json`, memo 16 |
| C5 | Ш[2^∞] = 0 for E1–E4 | Established (2-descent; index-1 now proved in C4) | grid cells `curve*.*selmer2*`; memo 16 |
| C6 | Family: Ш(E)[3] = Ш(E/<T>)[3] = 0 for all 3,827 curves (3,563 isogeny classes; conductor < 500,000; rank ≥ 2; rational 3-torsion) with excess 0 | MACHINE-BOUNDED, dual-method (ratio + direct, exact agreement) **+ TWO full-family direct runs in exact agreement (3,827/3,827; reproducibility artifact, memo 30 §7)**, internal, review-pending | `evidence/sha3_family_2026-12-27/` (results.jsonl 3827, rank_check, P3_FORMULA_CHECK, allbigsha_comparison, stratum_diag) + `evidence/sha3_direct_selmer_full_2026-12-27/` (RESULT.md, cited by tex L295) + `evidence/sha3_direct_family_2026-12-27/` (rerun, gap_comparison.json, memo 30) |
| C7 | Ш[3] = 0 for E5 (1862a1), 201042o1, 308691b1 individually | CONDITIONAL→AUDITED: squeeze proved (memo 23); computations reproduced (memo 20); reconciliation corrected 201042o1 lattices (memo 27); direct-chain duality certificates now exist family-wide (memo 30) | `evidence/sha3_isogeny_descent_*.json`, `sha3_e5_selmer.json`, memos 20/23/26/27/30 |
| C8 | BSD quotients Q = 1.000… numerically for E1–E5 + second batch | NUMERICAL only (no #Sha claim) | `evidence/sha_normalization.json`, memo 18 |
| C9 | Novelty framing | Replication + independent certification; conditional Ш(E5)[3]=0 is the only item plausibly not on record (Miller 2011 does NOT cover rank 2 — published LMS Thm 8.2, p. 342) | memos 17, 22, 24 |

**Not claimed:** rank equality is NOT proved at rank ≥ 2 in the analytic sense for the family
(ranks are machine-bounded inputs from two 2-descent implementations of the SAME method + tables);
detection of nonzero Ш[3] at rank ≥ 2 is UNTESTED (see §4).

## 2. What this lane built (tooling + process artifacts)

1. **Status type-checker** — `tooling/status_typechecker.py` + `tests/test_status_typechecker.py`
   (11 tests). Two-sorted validator (content status × provenance register) enforcing bridge rules
   B1–B7 + STALE-history + docket B5 over `evidence/bsd_obligation_grid.json` (55 cells: PROVED 30,
   DERIVED 4, CONDITIONAL 6, NUMERICAL 4, UNMODELED 8, OPEN 3). **Hard-fail authority** (exit 1 on
   any violation). Embedded fixtures = the three real 2026-12-27 incidents (conflation; status
   without decisive test; stale status) — the self-test caught two checker bugs during development
   (memo 29 §2), which is the design working as intended. Scope: checks BSD-lane reporting only,
   not external-framework claims. Current grid: 0 violations, 5 informational soft markers.
2. **Full-family direct-descent pipeline** — input build (3,827 rows from family_list.tsv,
   checksummed), 5-chunk launch, `compare_direct_vs_ratio.py`, and memo 30 (the measured
   certificate gap): 3,827/3,827 agreement with the ratio method, 0 errors, 0 incomplete,
   duality_sum_ok at every prime of every curve, task-2 consistency 202/202, certificate records
   ~9% smaller, cost ≈3× the ratio run.
3. **Record repairs and corrections** (all logged): fabrication-allegation false positive detected,
   quarantined, then RETRACTED with full verification chain (memo 19 + retraction section);
   `ellcard` gp bug logged (memo 18 §4 — no certified output depends on it); c_p-divisibility
   objection retracted (memo 18 §3); socle-argument correction (memo 18 §5i: Ш[3]=0 ⇒ Ш[3^∞]=0
   unconditionally); memo 25's CFKS conclusion corrected by memo 31; tex L141 citation misattribution
   fixed + L178 precision + FAMILY_RESULT labeling + PDF rebuilt (memo 31 §6); 3827→3563
   isogeny-class framing applied at 6 claim locations; stale under-claim fixed in DATA_NOTE_DRAFT
   §10; stale PENDING markers resolved (novelty assessment).
4. **Integration draft** — `specs/SHA3_NOTE_INTEGRATION_DRAFT_2026-12-27.md`: 7 verbatim blocks
   (prior-work, residual gaps, effective-N, sync-fixes, trust-inventory placeholder,
   claims-we-can-submit, consistency sweep) + addenda A1–A3, each with target location, source
   memo, and pending markers.
5. **Verification spot-checks performed personally by the coordinator lane** (not delegated):
   E1 certified-value chain (L''' receipt, periods, Tamagawa via elllocalred[4] vs LMFDB);
   M1 enclosure containment arithmetic; the 3-agent flow/α/matching counterexample (script);
   T3's ratio distribution (recomputed from results.jsonl); T1's citations (abstracts fetched);
   direct-run comparison + task-2 consistency (ran); type-checker (ran).

## 3. Verification structure (how a reviewer can check us)

- **Dual-method design (the core strength):** the family Ш[3]=0 rests on two independent
  computations in exact agreement — (a) the ratio method (`sha3_isogeny_descent.py`: tuples +
  local conditions + Cassels ratio; cited chain: Cassels 1965 paywalled-but-bridged via
  Miller–Stoll §6, Schaefer Lemma 3.8 arXiv-reached, Tamagawa/u-scaling machine-verified) and
  (b) the direct method (`sel_phi_direct.py`, agent E: K=Q(ω) minus-part arithmetic, Kummer map
  via flex tangent, local class maps, **completeness via per-prime Tate-duality dimension sums** —
  no Cassels, no Schaefer, no Tamagawa). Memo 30 §3 measures the trust delta: direct eliminates
  3 cited dependencies, adds 1 (Tate duality annihilators — source pinning pending memo 32) plus
  machine-checked dimension sums.
- **Audit chain:** memo 20 (independent reviewer: ACCEPT-WITH-CAVEATS, reproduced dims fresh,
  p=37 local chain independently confirmed); memo 23 (proof audit: the squeeze's crux — Arg A's
  four-term exact sequence — PROVED by re-derivation, citations fetched and verified); memo 26
  (parallel proof-file audit: README claims true; completeness argument span⊆image + Schaefer
  equality + meets ⟹ image = span; one stale under-claim found and since fixed); memo 27
  (reconciliation: 201042o1 lattices corrected to (2,2) in a saturated basis; side-2's bounds
  withdrawn; Ш[3]=0 survives).
- **Controls calibrate the statistic:** rank-0 (5 controls + 53 adversarial-review excess-2
  curves, Ш_an=9 → excess 2; Ш_an=1 → excess 0), rank-1 (28/28 excess-2; all proved by descent
  alone after the alpha_T_check correction). Detection at rank ≥ 2 is UNTESTED (see §4).
- **Stratum diagnostic (memo 33, distribution independently recomputed):** ratio exponent takes
  6 values {−3:981, −1:1980, 0:12, 1:817, 2:4, 3:33}, varying within 27/30 strata — the method is
  not blind; parity flags theorem-forced (w=(−1)^rank given rank + Ш[3^∞]=0); zero count
  mismatches against P3_FORMULA_CHECK/FAMILY_RESULT/audit.
- **Type-checker as process guard:** any grid edit must pass `status_typechecker.py --grid …`
   (hard fail); the checker's fixtures are real incidents, not hypotheticals.

## 4. Honest residual gaps (reviewer checklist)

1. **Cited originals not reached:** Cassels 1965 (paywalled; bridged via Miller–Stoll §6, reached);
   Silverman AEC Ch. 10 (book); DD2011 published PDF (De Gruyter 405; statements verified via
   arXiv HTML + Crossref + Česnavičius cross-citations); Schaefer 2014 corrigendum (paywalled;
   lemma verified in the corrected arXiv version). **The Tate-duality annihilator source is now
   PINNED (memo 32):** Miller–Stoll, *Explicit isogeny descent on elliptic curves*, Math. Comp. 82
   (2013) 513–529, §3 — verbatim: perfect pairing H_p × H′_p → (1/ℓZ)/Z ≅ F_ℓ (cup product +
   Weil), images "exact annihilators of each other", dim H_p = dim H′_p = dim im F_p + dim im F′_p
   (arXiv:1010.3334v2 accessed; published AMS full text NOT REACHED); underlying duality both
   reached verbatim: Milne *Arithmetic Duality Theorems* 2nd ed. Cor. I.2.3 + I.3.4 and NSW
   *Cohomology of Number Fields* 2nd ed. (7.2.6) + Ch. VII §1. Caveat scoped: Miller–Stoll's §2
   ℓ=3/no-IV-IV* remark covers their explicit kernel machinery (Thm 7.1), NOT the duality fact;
   code-vs-theorem verdict CONSISTENT (the script uses only the dimension-sum consequence; the
   Tate pairing is never computed — the annihilator check is pure linear algebra).
2. **Rank inputs machine-bounded in BOTH methods:** tables (mwrank) + `ellrank` — same method,
   not mathematically independent. Exact independence certificates exist only for E1–E4 (C4) and
   the two named rank-3 curves (memo 27 lattices). The squeeze "needs only the rank r" — a rank
   input that is too high could hide Ш; the controls bound this risk empirically at ranks 0–1 only.
3. **Rank ≥ 2 detection untested:** allbigsha (243,527 entries) shows no rank≥2 curve with
   3 | Ш_an below 500k; the only literature rank-2 Ш[3]≠0 construction found (Wu–Zhu,
   arXiv 2611.29541) is out of box (no 3-torsion, 78-digit parameter, preprint). The rank-2
   detection spec is owner-approved (§10) with a sibling run mid-execution (generation + oracle
   done, 10/10 unforced positives; blind descent not started). Memo 34: an UNCONDITIONAL
   Ш[3]≠0 certification at rank ≥ 2 is not reachable with installed tools (no Magma; Sage's
   three_selmer_rank is a Magma wrapper) — the running oracle is BSD-conditional, the maximum
   available.
4. **Memo 35 flags (T6, cycle-1 odd Ш[3]):** "v₃(disc)=3" for E1 contradicts Δ=2⁴·11·1487
   (v₃=0; verified by the coordinator) — different invariant meant or an error; verdicts
   unaffected. T6's cited scratch dir was absent (stray t6.gp only). Net verdict stands: no
   installed-tool route to dim Sel₃ without a rational 3-isogeny; Magma is the minimal addition.
5. **gp build quirks** (logged): `ellcard` wrong at p=11/1487 for E1 (memo 18 §4 — no certified
   output depends on it); `qfminim` broken on symmetric matrices; no ellshafall/ellregulator/
   ell2descent; `ellsaturation` takes a LIST.
6. **Pending integrations:** grid cells for M1 + family/rank-3 Ш[3] (owner go; type-checker
   guarded); paper direct-method/trust section (parallel session's files; numbers ready in memo 30
   + T5 draft); T5 block applications (4b to SHA3_P3_PROOF §6, stragglers, counts); commit
   decision (this lane's edits are uncommitted on top of `3d4280cd`).

## 5. Reproduction (one command per key artifact)

```
# type-checker (hard fail; fixtures self-test)
python3.14 research/cqrf/problems/millennium/tooling/status_typechecker.py \
  --grid research/cqrf/problems/millennium/evidence/bsd_obligation_grid.json
python3.14 .../status_typechecker.py --fixtures
# tests
python3.14 -m pytest -q research/cqrf/tests/test_status_typechecker.py   # 11 passed
python3.14 -m pytest -q research/cqrf/tests/test_sha3_isogeny_descent.py # 6 passed
# family direct run comparison (gap artifact)
python3.14 .../evidence/sha3_direct_family_2026-12-27/compare_direct_vs_ratio.py
# grid regeneration/check
python3.14 .../tooling/bsd_obligation_grid.py --check
# paper rebuild
cd .../paper && tectonic sha3_family_note.tex
```
Tools: PARI/GP 2.19.1 (`/opt/homebrew/bin/gp`), python3.14 + python-flint 0.9.0 (Arb),
SageMath 10.9 **off PATH** at `~/Applications/SageMath-10-9.app/Contents/Frameworks/Sage.framework/Versions/10.9/local/bin/sage`.
Magma: NOT installed (verified by exhaustive search — memo 34).

## 6. Incident log (governance transparency)

- **The fabrication false-positive (memo 19):** a "Sage fabricated" allegation was made, artifacts
  quarantined, then the allegation was RETRACTED after independent verification (Sage installed
  off-PATH; byte-identical timed reruns; mwrank index-1 reproduced). Process rules adopted:
  verify tool existence beyond PATH; require byte-level reproduction before alleging fabrication.
  All downstream documents amended; the incident remains logged here as required.
- **Checker self-catches (memo 29 §2):** the type-checker's own fixtures caught two of its bugs
  (B6 strip-then-match; B7 over-firing on correctly-typed CONDITIONAL chains) before first use.
- **Citation-chain corrections:** memo 25 → memo 31 (CFKS redundant; DD2011 Thm 5.2 is the
  unconditional product formula); tex L141 misattribution fixed; memo 18 socle correction.
- **Data corrections:** 201042o1 lattices (memo 27: (1,3)→(2,2), saturated basis); 3827→3563
  framing; stale under-claims (controls; novelty markers).

## 7. Where to start

1. Frozen claim: `specs/SHA3_NOTE_ACTION_PLAN_2026-12-27.md` L6 + `evidence/SHA3_NOTE_README.md`.
2. Headline numbers: `evidence/sha3_family_2026-12-27/FAMILY_RESULT.md`;
   `evidence/sha3_direct_family_2026-12-27/gap_comparison.json`; `evidence/mw_saturation/m1_cert_E2.md`.
3. The crux audit trail: memos 20 → 23 → 26 → 27 → 30 (numbered, in `research_notes/bsd_10_agents/`).
4. What remains OPEN: memo 15 (Ш finiteness at rank ≥ 2; order formula at rank 3) — untouched by
   everything above; the two open problems need new theory, not more computation.

— Coordinator lane, 2026-12-27. Nothing committed by this lane on top of `3d4280cd`.
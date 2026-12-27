# 29 — Status type-checker: built, tested, live-grid clean + the 3827→3563 correction applied

Date: 2026-12-27 (later). Owner directive (verbatim): "Build the status
type-checker. Apply the 3827 → 3563 correction now. Defer the DAG." Authority
decision (owner): **REJECT — hard fail**; "invalid typing is a bug, not a style
choice." Scope statement (owner, adopted verbatim into the tool docstring): the
type-checker checks the **BSD lane's reporting**, not the framework's own claims
— framework claims (T₉/Ω_core/effective-n) are proposed, not proved, and are
out of scope.

## 1. What was built

- `tooling/status_typechecker.py` — two-sorted validator for obligation-grid
  cells and optional docket entries against the memo-28 §1.3 schema:
  - **registers**: status ∈ grid vocabulary; provenance ∈ {theoretical,
    machine_bounded, numerical}; a negative/provenance judgment typed as a
    content status (e.g. "FABRICATED") is a register violation.
  - **B1**: PROVED requires a receipt (non-empty source); machine_bounded
    provenance requires documented bounds (note for PROVED; note or blocked_by
    for weaker statuses).
  - **B2/B3/B4**: CONDITIONAL names its link (blocked_by); UNMODELED and OPEN
    carry an explanation.
  - **B5** (T₉ quarantine hook): docket QUARANTINED_REMEDIATION requires
    non-empty `remediation_required` AND `re_admission_predicate`.
  - **B6** (no-#Sha rule as a check): numeric ORDER-of-Ш claims
    (`Sha(E5) = 1`, `#Ш = 4`, `|Ш(E/Q)| = 9`, `order of Ш = 25`) with status
    PROVED/DERIVED are violations unless qualified ("predicted by BSD",
    "conditional on", …). **Structural subscripted mentions do NOT trigger**
    (`Ш[3] = 0`, `Ш(E/Q)[3^∞] = 0`, `#Ш[3] = 0` — the sprint's own proved/
    conditional statements); this distinction was the fixture-1 bug (below).
  - **B7** (refined): PROVED/DERIVED cells deriving from a non-PROVED source
    are violations; CONDITIONAL-from-CONDITIONAL with blocked_by is correctly
    typed (the grid's own rule constrains DERIVED cells; the refinement was
    forced by the first live run — see §2).
  - **STALE**: strong retraction markers (RETRACTED/withdrawn) in a positive-status
    cell without `status_history` = violation (silent-overwrite pattern);
    optional `status_history: [{from,to,at,why}, …]` convention validated for
    completeness/order; soft markers (superseded/stale) are informational only.
  - **Output**: JSON `{violations, informational, hard_fail, scope}` on stdout;
    typed summary on stderr; **exit 1 on any violation** (hard fail).
- `research/cqrf/tests/test_status_typechecker.py` — 11 tests: the three
  2026-12-27 incident fixtures + B5 docket + clean control (via `run_fixtures()`),
  the live-grid CI gate (zero violations asserted), B6 structural-vs-cardinality
  and qualifier-suppression cases, B7 refinement, B1 documentation rule,
  registers, stale rules. **11/11 pass.**
- Fixtures self-test: **5/5 PASS** — incident-1 conflation (caught:
  invalid-provenance + B1-proved-without-receipt + B6-unproved-cardinality),
  incident-2 status-without-decisive-test (caught: status-not-in-register +
  B1-machine-bounded-undocumented), incident-3 stale status (caught:
  stale-status-without-history), B5 quarantine-incomplete, clean control.

## 2. Development log — the self-test caught the checker's own incompleteness

First run: fixtures 3/5 FAIL, live grid 2 violations. Diagnosis:
1. **B6 strip-then-match bug**: the structural-stripper erased "Sha(E5)" from
   "Sha(E5) = 1" before the cardinality test — the exact incident-1 pattern
   slipped through. Fixed by subscript-aware matching: `= N` with a subscript
   bracket is structural; without, it is a cardinality claim.
2. **B1 note rule too narrow**: fired only for PROVED; generalized so any
   machine_bounded cell must document its bounds (fixture-2 pattern).
3. **B7 over-firing on the live grid**: it flagged `curveE5.selmer_phi` and
   `curveE5.dim_Sel3_lower_bound` — both CONDITIONAL cells deriving from
   CONDITIONAL sources with detailed blocked_by. These are **correctly typed**
   (the dependency chain is honestly conditional end-to-end); the grid's own
   rule constrains DERIVED cells only. B7 refined to forbid only
   PROVED/DERIVED-from-weaker-than-PROVED. The two "findings" were checker
   bugs, not grid defects — recorded here because a hard-fail tool's false
   positives are as corrosive as its misses.

Post-fix: fixtures 5/5, live grid **0 violations / 5 informational** (the five
soft-stale markers are cross-references inside long notes — the four
rank_equality convention notes and curveE5.sha_3's review-defects note — not
retractions of the cells' own status), tests 11/11, full BSD suite 30/30 green.

## 3. The 3827 → 3563 correction (applied, one sentence per location)

Wording added: *"The 3,827 curves span 3,563 isogeny classes: the 264
same-class curves are dependent (duplicate) verifications, so the effective
independent content is counted by classes — isogenies of degree prime to 3
induce isomorphisms on the 3-primary part of Ш, and each descent proves both
sides of its 3-isogeny pair."* (shortened variant in some files).

Locations: `evidence/SHA3_NOTE_README.md` (frozen claim, L6);
`specs/SHA3_NOTE_ACTION_PLAN_2026-12-27.md` (frozen claim, L6);
`evidence/sha3_family_2026-12-27/FAMILY_RESULT.md` (new "Effective N"
paragraph after the Selmer-splits line); `paper/sha3_family_note.tex`
(§statement, after the isogeny-invariance consequence sentence) — **PDF rebuilt
with tectonic** (174,477 bytes; pre-existing underfull-hbox warnings only);
`specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md` §8; and
`evidence/bsd_novelty_assessment_update_2026-12-27.md` family row — which also
had its stale "PENDING memo 23, Q2" marker closed (the crux links are CLOSED
by memo 23/Q2 + memo 26).

Note: the class COUNTS (3,563) were already present in all six locations from
the parallel session's write-up; what was missing — and what this correction
adds — is the dependency framing (264 duplicates; effective N = classes).

## 4. Deferred (owner decision)

The verification-DAG criticality ranking (memo 28 §4 item 2): deferred to the
next batch that needs review (e.g., the E1–E4 certificates or the grid
integration itself). Rationale recorded by the owner: bookkeeping, requires
manual annotation, same insight as effective-N; the 3827→3563 correction
captures the key insight for current work.

## 5. Still pending elsewhere

- Grid integration of the M1 cells (index 1 proved + rigorous regulator
  enclosures) and the rank-3 `sha_3` cells (audited provenance) — awaiting
  owner go; **the type-checker now guards that integration**: run
  `status_typechecker.py --grid …` after any grid edit (hard fail).
- Owner-sync items in parallel-session files (memo 26 §6): SHA3_NOTE_README.md
  line 21 + proof §6 stale under-claim (11 split-(1,3) controls now proved).
- n308691 certification: COMPLETE (A-308691 final report:
  CERTIFIED_NONVANISHING_MACHINE_BOUNDED; repro ball 86.2213…±3.47e-73).

BSD remains OPEN. No #Sha claim. Nothing committed by this session; the working
tree holds all edits on top of `3d4280cd`.
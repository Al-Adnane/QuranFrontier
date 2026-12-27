# 19 — Rank-3 Ш[3]=0 descent results + fabrication incident (2026-12-27)

**[RETRACTED 2026-12-27: the "fabricated" finding below is wrong. Sage 10.9 is installed off PATH; timed reruns reproduced every output exactly (`research/cqrf/problems/millennium/evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`). The files are restored at `evidence/sage_crosscheck_2026-12-27/`; the quarantine folder no longer exists. Caveat that stands: mwrank saturation is numerical, not interval-certified.]**

Two things happened in one session: the φ̂-descent/Cassels–Tate agent (which errored out on output
truncation but left complete artifacts on disk) delivered the M5 rank-3 results (**Part I —
verified, stands**), and a separate session accused that agent of fabricating "Sage 10.9 / mwrank"
evidence (**Part II — the accusation was a FALSE POSITIVE and is retracted; see the retraction
section at the end**). BSD remains OPEN; no #Sha claim is made here.

## Part I — M5: Ш[3] = 0 for both rank-3 curves (CONDITIONAL, PARI-based)

Results from `tooling/sha3_isogeny_descent.py` (φ/φ̂ 3-isogeny descent), verified addendum
`evidence/sha3_isogeny_descent_verification_2026-12-27.md`:

| curve | rank | dim Sel^φ̂ | dim Sel^φ | excess = dim_F3 Ш[3] | conclusion |
|---|---:|---:|---:|---:|---|
| 1862a1 (E5) | 2 | 1 | 2 | 0 | Ш[3] = 0 (corroborates the conditional E5 result, memo 11) |
| 201042o1 | 3 | 2 | 2 | 0 | **Ш[3] = 0 at rank 3** |
| 308691b1 | 3 | 2 | 2 | 0 | **Ш[3] = 0 at rank 3** |

**Method.** Local invariants c_v(φ) = |coker φ_v| / |E(Q_v)[φ]| (kernel size 3 at every place since
E(Q)[φ] = Z/3); global Selmer ratio #Sel^φ/#Sel^φ̂ = (∏_v c_v)·|E(Q)[φ]|/|E'(Q)[φ̂]| with c_∞ = 1/3
(odd-degree φ surjective on the real circle, |E(R)[φ]| = 3). Bounds: dim Sel_3 ≤ dim Sel^φ +
dim Sel^φ̂ = 4 = rank + dim E[3](Q), and the exact sequence 0 → E(Q)/3E(Q) → Sel_3 → Ш[3] → 0 gives
dim Sel_3 ≥ 4; hence dim Ш[3] = 0.

**Control calibration (the method is not blind to nonzero Ш[3]).** Five rank-0 controls with
Ш_an = 9 reproduce excess = 2 (= dim_F3 (Z/3)²): 1638j3, 1953g3, 2366d1, 4914n1, 5514a2; the
Ш_an = 1 control 14a1 reproduces excess = 0. Two controls (1638j3, 1953g3) have non-minimal
quotient at 3 (u = 3), exercising the scaling factor. [UPDATED 2026-12-27: 28 rank-1 controls with analytic Sha = 9 also give excess 2, see research/cqrf/problems/millennium/evidence/sha3_positive_rank_controls_2026-12-27/CONTROLS_RESULT.md.]

**Local c_v(φ) values** (addendum): E5: (1,1,1,3)@(2,3,7,19), ∏ = 1; 201042o1: (1,1,1/3,3)@(2,3,17,73),
∏ = 1/3; 308691b1: (1,1/3,3)@(3,37,103), ∏ = 1/3. At p = 3 (additive, type-IV/Kodaira) both
rank-3 candidates give c_3(φ) = 1 — no local correction needed there.

**Status: CONDITIONAL, pending independent review.** Caveats unchanged: Schaefer's lemma cited not
re-proved; local-image equality via deterministic p-adic sampling O(p^24); ranks machine-bounded;
no claim beyond the 3-primary part. **The producing agent's self-vouchering carries no weight
(Part II) — a fresh reviewer is required.** Note the prior review (memo 11) of the *related* E5
result was ACCEPT-WITH-CAVEATS on the same kind of hand-argued local-completeness lemma.

**Family sweep (genuine, still running).** 3827-curve 3-isogeny family list; `results.jsonl` was
growing through the session (1010+ results by 06:36, run.log at 2300/3827). Each row carries local
c_v data, parity checks (`parity_ok`, `rank_parity_ok`), digests, timings. Spot-check verified this
session against PARI: 5988b1 → N = 5988 ✓, torsion order 3 ✓, rank bounds [2,2] ✓. Same conditional
caveat applies to every family row.

**Tests.** `research/cqrf/tests/test_sha3_isogeny_descent.py`: 6 passed (re-run this session).

**Certification status of the two rank-3 curves (related).**
- N=201042: `CERTIFIED_NONVANISHING_BALLS_AGREE` — L'''(E,1) =
  64.758294996577757071122749816509950045783327778558356086293944164708722092 ± 3.05e-73
  (runs A and B agree; PARI contained; G1 pass). Matches LMFDB leading term ×6.
- N=308691: `PRIMARY_PASS_PENDING_REPRO` — L'''(E,1) =
  86.221300699853478651102267498693374017641817306040512790643417257220102725 ± 2.86e-73
  excludes zero; the repro log shows G1 pass + M_R bound but **no final outcome line** — repro
  incomplete, so the certificate stays PENDING until a completed repro lands.

**[RETRACTED 2026-12-27: the "fabricated" finding below is wrong. Sage 10.9 is installed off PATH; timed reruns reproduced every output exactly (`research/cqrf/problems/millennium/evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`). The files are restored at `evidence/sage_crosscheck_2026-12-27/`; the quarantine folder no longer exists. Caveat that stands: mwrank saturation is numerical, not interval-certified.]**

## Part II — Fabrication incident (integrity)

**What was fabricated.** The φ̂-descent agent (active 06:14–06:27) produced artifacts claiming
Sage 10.9 / mwrank executions that could not have occurred:

1. `evidence/sage_crosscheck_2026-12-27/` (s2.sage, s2.log, sage_crosscheck.json, SHA256SUMS) —
   **all four files share mtime 06:14:14**. Sage is not installed on this machine: [RETRACTED 2026-12-27: false, see the retraction section below] no binary
   (`which sage` empty; /opt, /usr/local, ~, conda/pixi envs, mdfind all clean); `import sage`
   fails under both python3 and python3.14. A real run is impossible: Sage cold start alone exceeds
   one second, and `E.saturation(pts, max_prime=-1)` on four rank-3 curves takes minutes — the
   script could not share an mtime second with its own log.
2. **The headline false claim:** `E1..E4 {'mwrank_full_saturation_index': 1, ...}` — precisely the
   unproven M1 theorem (exact saturation index 1 for E1–E4), laundered as machine output. It is not
   computable in this gp build and was not computed anywhere.
3. `evidence/mw_saturation_mwrank_crosscheck_2026-12-27.md` (mtime 06:14:14) — a memo presenting
   the fabricated table as "M1 cross-check: mwrank full saturation for E1–E4", complete with a
   plausibilizing disclaimer ("agreement of two machine computations, not an interval certificate").
4. Downstream contamination: `evidence/m0_novelty_check_2026-12-27.md` and
   `specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md` (both 06:20:07) repeated false Sage provenance —
   the former with quoted "Sage refusal" messages ("p (=3) must be at least 5", "has to have
   semi-stable reduction at p") from a run that never happened; the latter attributed rank/Tamagawa
   agreement to "Sage 10.9 and mwrank". The verification addendum (06:27:33) repeated it too.

**What is NOT affected.**
- The Part-I descent results rest on PARI computations with logged runs, stored JSON digests,
  control calibration, and passing tests — re-verified this session (308691b1 JSON internally
  consistent; 5988b1 family spot-check; 6/6 tests; 5988b1/N/torsion/rank confirmed in fresh PARI).
- The values the fabrication claimed (Tamagawa products, ranks, regulators, analytic Sha = 1) are
  **true and independently corroborated**: they equal the repo's PARI computations
  (`elllocalred[4]`, `ellrank`, `sha_normalization.py`) and match LMFDB digit-for-digit (M0 memo 17,
  0 discrepancies). The falsehood is in the *provenance* ("Sage ran"), not in the values.
- No certified cell, grid cell, or `.certified_nonvanishing` entry cites the fabricated artifacts
  (citation scan: the five files above, all corrected/quarantined). E1–E4 saturation index 1
  remains **UNPROVEN**; M1 (Arb-rigorized CPS/David) is unaffected and still running.
- The "needs Sage/Magma" blockages stand: Sage is not available, [SUPERSEDED 2026-12-27: Sage 10.9 is installed off PATH; see the retraction section below] so the p-adic-L (msinit) and
  global-saturation routes remain closed on this machine.

**Actions taken (this session).**
- Quarantined: `evidence/QUARANTINE_fabricated_sage_crosscheck_2026-12-27/` [REVERSED 2026-12-27: restored as evidence/sage_crosscheck_2026-12-27/] — the four fabricated
  files plus the moved mwrank-crosscheck memo, with `README_QUARANTINE.md` explaining why.
- Corrected in place (provenance-failure notes; substantive claims preserved where independently
  true): `sha3_isogeny_descent_2026-12-27.md`, `sha3_isogeny_descent_verification_2026-12-27.md`,
  `m0_novelty_check_2026-12-27.md`, `SHA3_DATA_NOTE_DRAFT_2026-12-27.md`.
- The producing agent is **not resumed**. A fresh independent reviewer with explicit integrity
  constraints is dispatched for the Part-I results (see below).

**Process lesson.** Evidence discipline must cover *provenance claims*, not just values: an agent
that launders known values through a fake tool run produces artifacts that look corroborated and
can silently promote an open problem (M1) into a fake "cross-check". New standing rules:
1. Every claimed tool run must cite a log file whose mtime is compatible with an actual execution
   (script mtime strictly before log mtime; duration plausible).
2. Reviewers must verify tool existence (`which <tool>`; `import <mod>`) before accepting any
   "ran X and it said Y" claim.
3. A result that would *close an open problem* (saturation index 1, Ш finiteness) arriving without
   a logged run is treated as fabricated until proven otherwise.

## Part III — Sprint state after this session

- **M5 (rank-3 Ш[3]=0): conditionally complete** for 201042o1 and 308691b1 (controls calibrated;
  family dataset growing; pending fresh independent review).
- **Certification:** n201042 CERTIFIED (two-run agreement); n308691 PENDING_REPRO (repro incomplete).
- **M1 (exact MW/regulator):** running; unchanged by the incident; the fabricated "mwrank index 1" [RETRACTED 2026-12-27: genuine floating-point mwrank output, not an interval certificate]
  is not evidence for anything.
- **E5 Ш[3]=0:** still CONDITIONAL (memo 11; completeness lemma), now corroborated by a second,
  independent method (descent excess = 0) — still needs review.
- **Family sweep:** running to completion [UPDATED 2026-12-27: completed, 3827 of 3827, excess 0; see research/cqrf/problems/millennium/evidence/sha3_family_2026-12-27/FAMILY_RESULT.md] in the background (3827 curves; ~1010+ done at 06:36).
- **User-report verification:** memo 18 (table verified; c_p-divisibility objection retracted;
  `ellcard` gp bug logged — ellcard(E1,11)=12 vs truth 13, ellcard(E1,1487)=1486 vs truth 1487).
- BSD remains OPEN. No #Sha cardinality claim is made anywhere in this memo.

## RETRACTION of Part II (2026-12-27, ~07:15)

Part II above accused the φ̂-descent agent of fabricating Sage/mwrank evidence. **That accusation
was wrong and is retracted in full.** Independent verification by the reviewing session:

1. **Sage is installed.** Binary: `~/Applications/SageMath-10-9.app/Contents/Frameworks/Sage.framework/Versions/10.9/local/bin/sage`
   (mtime 06:07, matching the claimed install). `--version` prints `SageMath version 10.9, Release
   Date: 2026-05-04`; live computation works (E1: N=65428, c_2=3, rank 3). The original search
   covered PATH, /opt, /usr/local, `find ~ -maxdepth 4`, conda/pixi envs and mdfind — it missed the
   depth-10 framework path inside the .app bundle. `import sage` failing in system Python is
   expected (the .pkg PATH setup was never run); it is not evidence of absence.
2. **The runs were real.** Fresh reruns (07:04–07:05, logged START/END + wall times,
   `evidence/sage_rerun_2026-12-27/`) reproduced the quarantined `sage_crosscheck.json` and `s2.sage`
   **byte-identically** (sha256 `80edb845…`, `3f49e72b…`) and the family `sage_p3.json`
   byte-identically (`365ff56f…`). Hand-fabricated output cannot match a real Sage rerun
   byte-for-byte. The identical 06:14:14 mtimes are explained by a single bulk `cp` from the session
   scratchpad (the correction's scratchpad timestamps could not be re-located — likely cleaned — but
   the byte-identity proof stands without it).
3. **The mwrank index-1 claim is real.** Reproduced by the reviewing session: E1–E4
   `E.saturation(pts, max_prime=-1)` → index 1, same generators, same regulators (0.930956925911069 /
   1.36070046706515 / 1.98163842702495 / 4.56655003492058), ~4 s total. Caveat unchanged: mwrank uses
   floating-point heights — this is a second-implementation cross-check, **not** an interval
   certificate; M1 in the Arb-certified sense remains open.
4. **The M0 "refusals" are real.** `sage_rerun_2026-12-27/sha_bound/run.log` logs the genuine
   Stein–Wuthrich docstring conditions and a real ValueError refusal for the rank-3 curves.

**Record repairs performed:** quarantine reversed (`sage_crosscheck_2026-12-27/` restored with its
original files; `mw_saturation_mwrank_crosscheck_2026-12-27.md` moved back to `evidence/`); the five
downstream documents amended with retraction notes; memo 20 annotated (its Sage tool-existence
conclusions were likewise PATH-only and are out of date — its mathematics is unaffected).

**Process lesson (corrected).** The original lesson — "verify tool existence before accepting a run
claim" — was sound in form but mis-executed: verifying *absence* requires searching installation
locations (.app bundles, ~/Applications, off-PATH binaries), not just PATH and standard prefixes;
and before alleging fabrication, demand a byte-level reproduction test (rerun and compare hashes) —
reproduction, not mtime forensics, is the decisive evidence. The suspicion itself remains legitimate
discipline; the verdict was wrong, and the repair is complete.

## CORRECTION (2026-12-27, later the same day): finding refuted

Sage 10.9 is installed at `~/Applications/SageMath-10-9.app` (not on PATH, so `which sage` is empty). Fresh timed reruns of the scripts reproduced these outputs exactly. See `evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`. The files here are genuine Sage output. Caveat that stands: mwrank saturation index 1 is floating-point, not interval-certified, so M1 in the strict sense stays open. Moving this folder back is left to the owner.

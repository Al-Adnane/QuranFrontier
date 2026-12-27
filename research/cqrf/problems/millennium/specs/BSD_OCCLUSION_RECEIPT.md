# Spec: Occlusion receipt — (−16,16), the compositional case

## Purpose

The companion calling card to `BSD_RECEIPT.md`. That receipt keeps exactly one moving
part (u = 2, rank 0). This one documents the single curve where the two defects stack —
u = 2 AND index = 3, `Sha_pred = 2/9` — pairing its graded numbers with the
precision-sensitive vs composition-locked classification and the refusal payload it must
ship with. The artifact is a receipt about the instrument's occlusion behavior, never
about BSD.

## Status

Spec written, awaiting approval. Nothing below is built until the spec is approved.

## Deliverables

1. `research/cqrf/problems/millennium/tooling/occlusion_repro.py`
   Single command: `python3.14 research/cqrf/problems/millennium/tooling/occlusion_repro.py`
   - GP block A (survey path): `build_gp_script([(−16,16)])` through the survey's own
     `run_gp` → `real_period` → `leading_coefficient` — the before-number comes from the
     same code the R=20 survey ran.
   - GP block B (witness): `ellglobalred` (N, v), exact integer Δ arithmetic in Python,
     `ellbsd`, `elltors`, rank bounds.
   - GP block C (index witness): `regulator_diagnosis([row])` on the (−16,16) row —
     the survey never runs this on the curve (2/9 is not a rational square, so the row
     lands in `not_a_square` and `survey()` passes only `fractional` rows to the
     diagnosis); the receipt runs it directly.
   - The ladder: before → ÷u → diagnosed basis → joint, each with `_fmt` enclosure and
     rational-square classification.
   - The T1 sweep: full before-number at (Arb PREC=192, GP realprecision=80) and at
     (384, 160); record both balls and the midpoint shift.
   - Checks O1–O6, non-zero exit on any failure; each declares its discriminating
     power (`degenerate` flag, after `core/nulls.py`):
     - O1 witness `degenerate: false` — N=37; v=[2,0,0,4] (u=2); Δ = 151552 = 4096·37
       exact integer arithmetic and Δ/u¹² = N; tam=1; tors=1;
       rank = rank_upper = analytic = 1.
     - O2 ladder `degenerate: false` — before is not a rational square; ÷u is the
       rational square (1/3)²; diagnosed is not a square; joint = 1 ± ball ≤ 1e-49;
       the shadowing equalities hold (÷u-only output = 1/9, diagnose-only = 2).
     - O3 index witness `degenerate: false` — 3Q = −P as an exact GP coordinate
       equality; h(P)/h(Q) = 9 ± 1e-55; regulator ratio 9 ± 1e-55.
     - O4 mechanism `degenerate: false`, cross-tool —
       `|2·Ω_ours − ellbsd·t²/c| <= 1e-49 · value` (Arb period vs PARI ellbsd).
     - O5 consistency `degenerate: false`, single-source —
       `|L/ellbsd − h(Q)| <= 1e-55`: PARI's ellbsd against PARI's ellheight of the
       diagnosed generator (equal to Sha·R under BSD; discriminates assembly errors,
       not tool independence — declared as such).
     - O6 sweep `degenerate: true`, classifier — values invariant across both axes,
       balls overlap, every printed enclosure goes through `_fmt` (the 53-bit display
       control). Composition-locked values pass T1 by design; it only screens drift.
   - Refusal at emission (after `agent/epistemic.py`, `tests/test_warrant.py`):
     `evidence/receipt_m16.md` is written **only when every check passes**; a failed
     run writes nothing and names the failing check. Before writing, the body is
     scanned against `FORBIDDEN_CLAIMS` (after `core/guardrails.py`, enforced not
     documentary) — a hit raises: "proves BSD", "proves #Sha", "independent
     confirmation", "passes at 1e-", "test passes". Emission also fails unless the
     refusal payload is attached and every refused claim carries a `grade_cap`.
   - Grades are imported from `proof_ledger.GRADES` (`tools/proof_ledger.py:32`),
     never invented; output carries `NOT_CHECKED` (positive residuals, after
     `proof_ledger.py:103`) and an inputs header (commit / PARI / python-flint /
     python / stdout digest; an absent input is recorded, not failed).

2. `research/cqrf/problems/millennium/evidence/receipt_m16.md`
   One page. Sections: inputs header, graded number table, THE LADDER (the shadowing
   matrix), CLASSIFICATION (T1–T3 verdict), REFUSAL PAYLOAD, CLAIM GRADES,
   `doesNotEstablish`, `NOT_CHECKED`, REPRODUCE, SCOPE. Every digit appears in
   `occlusion_repro.py` output; the acceptance test recomputes each figure and fails on
   drift (figure-as-fact, after `core/facts.py` — dual-path mismatch is an error).

3. `research/cqrf/problems/millennium/tooling/registry.py`
   Append `occlusion_repro.py` to the BSD scope string. Safe: `test_registry_covers_
   seven_problems` asserts only `TOOLING` keys and `["tool"]`, not the scope text.

## Measured facts this spec rests on (verified this session)

| quantity | value | source |
|---|---|---|
| N, v, tam, tors, rank | 37, [2,0,0,4] (u=2), 1, 1, 1 = upper = analytic | PARI `ellglobalred`/`elltors`/`ellrank`/`ellanalyticrank` |
| Δ | 151552 = 4096·37; Δ/u¹² = 37 = N | exact integer arithmetic |
| L^(1)(E,1) | 0.30599977383405230182048368332167647445263777459077199853454183248101605046929017 | PARI, 80-digit GP |
| reg (returned P=[−4,4]) | 0.46000267415971956212297489781247819448584382052767667824318485368987346499041734 | PARI `ellheight` det |
| ellbsd | 5.9869172924639192596640199589050163555951675827402659706810467571265007139733658 | PARI |
| Ω_ours (2 components) | 2.99345864623195962983200997945250817779758379137013 ± 7.18e-51 | Arb, `_fmt` |
| before (returned basis) | 0.2222…222 ± 5.33e-52 = 2/9; not a rational square | survey path |
| ÷u | 0.1111…111 ± 2.67e-52 = 1/9 = (1/3)² | working precision |
| diagnosed basis (Q=[0,4]) | 2.0000…000 ± 6.80e-51; not a square | `regulator_diagnosis` |
| joint (diagnosed ÷ u) | 1.0000…000 ± 3.41e-51 = (1/1)² | working precision |
| 3Q vs P | 3Q = −P exact; h(P)/h(Q) = 9 ± 5.89e-57; reg ratio 9 ± 5.89e-57 | GP exact coordinates |
| L/ellbsd = h(Q) | 0.051111408239968840235886099756942021609538202280852964249242761521097051665601926 (both, 80 digits) | PARI vs PARI |
| mechanism | 2·Ω = 5.9869172924639192596640199589050163555951675827403 ± 4.25e-50 vs ellbsd ± 1.93e-57; \|diff\| = 8.38e-51 | Arb vs PARI |
| T1 sweep | (192,80) and (384,160): L/reg identical through 78 digits; Ω and before identical balls; midpoint shift 1.07e-51, balls overlap | both axes |

- Why the Ω ball does not tighten under the bump: `_integrate` pins
  `rel_tol = abs_tol = 1e-40` ([bsd_leading_coefficient.py:267](bsd_leading_coefficient.py))
  independently of `ctx.prec`, and the root scan pins 256 bits — the enclosure is
  tolerance-bounded by design. T1 tests whether the **value** moves; it does not.
- `became_integer_squares = 0` on this curve is the instrument itself showing the
  stacking: the index-only repair leaves 2 (the u-signature), which is not a square.

## The ladder (the shadowing matrix — the receipt's centerpiece)

| repair applied | value | what a single-layer detector sees |
|---|---|---|
| none (before) | 2/9 ± 5.3e-52 | not a rational square → routed to `not_a_square` → the survey's diagnosis never runs on it |
| ÷u only | 1/9 ± 2.7e-52 = (1/3)² | the same rational the 7 benign index-3 curves report — center equal, a pipeline keyed on "rational square with denominator 3" cannot tell them apart |
| diagnose only | 2 ± 6.8e-51 | the same value the (−11,6) u-defect class reports — a u-only pipeline sees its own known class |
| joint | 1 ± 3.4e-51 | only the joint lands on 1 |

Two shadowing mechanisms, both structural: (a) the u-layer's doubling moved (−16,16)
out of the fractional bucket, so the survey's index diagnosis — wired only to that
bucket — never saw it; (b) each single-layer repair emits the *other* defect class's
raw signature, so a pipeline that applies one repair and asks "does it now look like a
known class?" passes the curve while the other defect hides inside that class.

## Classification: precision-sensitive vs composition-locked (triage kernel, three branches)

- **T1 precision-sensitive:** recompute the full before-number at two precision
  settings; precision-sensitive iff the midpoint moves beyond ball overlap. Measured:
  shift 1.07e-51, balls overlap → value invariant → not precision-sensitive.
  `degenerate: true` as a composition-lock detector — composition-locked values pass by
  design; T1 only screens drift. The known true precision-sensitive instance stays
  quarantined as the contrast case: `str(arb)` at python-flint's 53-bit default renders
  a 1e-57 ball as `[+/- 3.4e-15]` — it evaporates under `_fmt`.
- **T2 composition-locked:** neither single-layer repair lands on 1 (they land
  on 1/9 and 2 — each the other class's raw signature); only the joint does.
  `degenerate: false`, O(1) power against clean, pure-u and pure-index classes.
- **T3 missing-witness:** if the diagnosis finds no non-torsion Q, refuse typed
  `SILENT` with a provenance cap instead of classifying. Not triggered here — the
  witness exists (3Q = −P exact).
- **Verdict: composition-locked**, one precision-sensitive instance quarantined
  (display artifact), no missing-witness case.

## Refusal payload (attached at emission; typed after `agent/epistemic.py`)

`type: UNMODELED` — the witness exists, but a claimed reading exceeds it. Refuses, each
with a `grade_cap`:

- **"#Sha(E/Q) = 1"** → cap `assumption`: the joint correction equals 1 ± 3.4e-51
  *under the assumption that Q generates E(Q)/tors*; a further index-3 fits the same
  measured inputs with #Sha = 9 (quotient 9, also a square). Not computed, not
  established.
- **"independent confirmation"** → cap `measured`: L, ellbsd, ellrank and ellheight are
  single-source PARI 2.19.1; only the period is cross-tool (Arb vs PARI).
- **"index = 3"** unqualified → cap `machine_bounded` in the Q-direction only (exact
  coordinate equality); the global generation claim stays `assumption`.

Emits instead: the graded table, the classification, `doesNotEstablish`,
`NOT_CHECKED`. Emission fails unless every refused claim carries a `grade_cap`.

## Claim grades (vocabulary imported from `tools/proof_ledger.py: GRADES`)

| claim | grade |
|---|---|
| N=37, v=[2,0,0,4], Δ=4096·37, tam, tors, rank (one named curve) | `machine_bounded` |
| Ω, before = 2/9, ÷u = 1/9, diagnosed = 2, joint = 1 (enclosed) | `machine_bounded` |
| 3Q = −P exact; ratios 9 ± 5.9e-57 | `machine_bounded` |
| 2·Ω = ellbsd·t²/c at 8.4e-51 (cross-tool) | `machine_bounded` |
| T1 value-invariance; the joint correction = 1 ± 3.4e-51 | `measured` |
| "2/9 cannot be #Sha(E/Q)" | `cited` (Cassels: finite Sha ⟹ perfect square; it is not even an integer) |
| "dx/(2y) picks up 1/u" | `hand_proof` (two-line algebra, never machine-checked) |
| Q generates E(Q)/tors; index = 3 globally | `assumption` (explicitly not established) |
| BSD | `assumption` — status OPEN, never claimed |

## doesNotEstablish

- #Sha is never computed; the ladder is an assembly, and the generation assumption is
  exactly what refuses the "#Sha = 1" reading.
- Route independence: only the period is cross-tool; the L-value is PARI in both routes.
- BSD; the ledger status is unchanged (BSD OPEN).
- Anything beyond this one curve (N = 37, one model, one family member).

## NOT_CHECKED

- Whether Q′ = Q/3 exists in E(Q): the diagnosis scans integral points |x| ≤ 20000
  only; a non-integral or larger generator is not excluded.
- #Sha by descent; an independent L-value computation (blocked: no second toolchain).
- The other five R=20 non-squares (separate decision; not in this receipt).
- Tamagawa product, torsion, rank: PARI single-source.

## Claims allowed in the receipt

1. Every `machine_bounded` / `measured` row of the graded table, with its ball.
2. The classification verdict with its T1–T3 tests and degenerate flags.
3. The refusal itself as a first-class output — the payload is the point of the
   artifact.
4. The two shadowing mechanisms (bucket routing; single-layer repair emits the other
   class's signature) as statements about *this instrument on this curve*.

## Claims forbidden

- Anything about the truth of BSD; status stays OPEN.
- "#Sha = 1" as established, "independent confirmation", "index = 3" unqualified.
- Any tolerance claim not measured — quote balls and residuals.
- R=14/R=20 survey totals (not merged into `bsd_evidence.json`; a separate decision).

## Acceptance

1. `python3.14 research/cqrf/problems/millennium/tooling/occlusion_repro.py` → exit 0
   and `ALL CHECKS PASS`.
2. Every digit in `evidence/receipt_m16.md` appears in that run's output; the test
   recomputes each figure and fails on drift.
3. Emission checks: with a check forced to fail, no `receipt_m16.md` is written;
   forbidden-claims scan clean; every grade ∈ `proof_ledger.GRADES`; refusal payload
   present with a `grade_cap` on every refused claim; O1–O5 flagged
   `degenerate: false`, O6 `degenerate: true` (classifier); `NOT_CHECKED` and
   `doesNotEstablish` non-empty and naming the PARI single-source dependency.
4. Gates re-run on the current tree: `millennium.py --write` then `--check`, the ledger
   check, and `pytest research/cqrf/tests/test_millennium_tooling.py
   research/cqrf/tests/test_millennium_specs.py` → 22 passed.
5. Nothing staged beyond the files named here; nothing committed; nothing pushed.

## Out of scope (pending separate decisions)

- Merging the radius-14/20 leading-coefficient results and the radius-20 rank survey.
- Family fix: exclude u > 1 (a) or correct by u (b).
- The other five R=20 non-squares and any R=25/R=30 expansion.
- The adversarial twin-injection spec (follow-on; before any expansion).
- Independent L-value axis (blocked: no second toolchain installed).
- New test files (the gate count stays 22; emission checks live in the repro).

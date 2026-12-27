# 09 — BSD-model auto pipeline (`bsd_auto.py`): design and results (2026-12-27)

Agent 9 of 10, rank-3 BSD sprint. One new script, three curve receipts, this note.
No existing file was modified. BSD remains OPEN; nothing here proves BSD or `#Sha`.

Script: `research/cqrf/problems/millennium/tooling/bsd_auto.py` (schema `BSD-AUTO-1.0`).
Status/provenance enums and cell shape mirror `tooling/bsd_obligation_grid.py`;
the guarded-saturation-call discipline mirrors `tooling/instrument_guard.py` /
`bsd_leading_coefficient.py`. A machine_bounded cell is bound to the named curve,
PARI/GP version and script; it never lifts a general cell.

## 1. CLI

```
python3.14 -m research.cqrf.problems.millennium.tooling.bsd_auto <a> <b> [--write]
python3.14 -m research.cqrf.problems.millennium.tooling.bsd_auto --model a1,a2,a3,a4,a6 [--write]
```

`<a> <b>` is the short Weierstrass curve `y^2 = x^3 + Ax + B` (model `[0,0,0,A,B]`),
exactly as specified. `--write` emits
`research_notes/bsd_10_agents/09_auto_<A>_<B>.json`.

`--model` is an additive extension for general Weierstrass `[a1,a2,a3,a4,a6]`, and it
exists because the task's richer-curve example **11a1 has no integral short Weierstrass
model**: its only short form over Q is `Y^2 = X^3 - (31/3)X - 2501/108` (verified in
PARI: same `j = -122023936/161051`, same `disc = -161051`, `ellidentify` -> `11a1`).
The positional interface stays short-Weierstrass-only per spec; `--model` runs write
`09_auto_model_<a1>_..._<a6>.json`.

Exit codes: `0` receipt built, validation clean; `1` validation errors; `2` refused
(singular input; argparse usage errors also exit 2); `3` gp binary missing.

## 2. Stages (one bounded gp call each)

Environment pinned per call: `/opt/homebrew/bin/gp` (PARI/GP 2.19.1),
`default(parisizemax,1000000000)`, `default(realprecision,80)`, 300 s timeout, gp
exit code + elapsed recorded per stage; calls sequential (shared 8.6 GB machine,
9 agents). Each stage's exact gp script is stored in the receipt (auditable).

| Stage | PARI call | What it yields |
|---|---|---|
| S1 `init_nonsingular` | exact disc via `b2,b4,b6,c4,c6` (singular-safe), `ellidentify`, `factor(disc)` | disc, nonsingular flag, Cremona label, disc factorization |
| S2 `globalred` | `ellglobalred` | conductor N, Tamagawa product, `factor(N)` |
| S3 `localred` | `elllocalred(E,p)` per bad prime | conductor exponent f, raw Kodaira code, `c_p`; product cross-check vs S2 |
| S4 `rootno` | `ellrootno` | root number |
| S5 `rank` | `ellrank` | `[r1,r2,s,L]`, `r1 <= rank(E/Q) <= r2`; basis as exact num/den |
| S6 `saturation` | `ellsaturation(E,L,100)` + regulator ratio | index check (only when `#L > 0`; guarded off on rank 0) |
| S7 `torsion` | `elltors` | torsion order + structure + generators |
| S8 `analytic` | `ellanalyticrank` + `lfun(E,1,r)` | analytic rank, raw `L^(r)(E,1)` (80-digit float), string-equality cross-check |
| S9 `isogeny3` | `ellisomat(E,3,1)` | isogeny-class count + degree matrix -> rational 3-isogeny presence |

GP pitfalls found and handled (all recorded in receipts, none guessed):

1. **gp exits 0 even when a statement errors** (prints to stderr and moves on). A
   missing expected output line is therefore a stage failure (`ok=false`, stderr
   tail kept) — discovered while debugging the singular case.
2. **`ellinit` refuses a singular curve** (`E.disc` errors with `t_POL`). S1
   therefore computes the discriminant itself in exact integer arithmetic
   (`(c4^3-c6^2)/1728`), which works on singular input too.
3. **`Str(factor(n))` wraps a single-prime factorization as `Mat([p, e])`** (11a1:
   `Mat([11, 5])`, `Mat([11, 1])`); same 1-row/1-col wrapper quirk as `Mat(1)` for
   the ellisomat degree matrix. Parsers extract `(p,e)` pairs by regex.
4. **`ellsaturation` returns a reordered/re-signed basis** (confirmed: `S=[[0,1],[-4,1],[-2,5]]`
   vs input `[[-4,1],[-2,5],[0,1]]`), so list equality is the wrong invariant; the
   index is read off the regulator ratio `matdet(H_S)/matdet(H_L) = 1.000...` to 80
   digits (grid method note, reproduced).
5. **`ellisomat` representative-vector encoding is PARI-internal** (observed
   `[c4,c6,j]` for singleton classes vs `[A,B]` for multi-class; NOT decoded and not
   claimed). Detection uses only the documented degree matrix: `Mat(1)` = no
   non-trivial 3-isogeny; a larger matrix = 3-isogeny present.
6. `ellrank(E)` (effort 0) and the grid's `ellrank(E,4)` return identical results on
   (-16,1) (`[3,3,0,L]`); this pipeline records the plain form it actually ran.

## 3. Obligations and guardrails

Per-curve cells (stratum `single curve (auto)`, never a general stratum):
`nonsingular`, `conductor`, `tamagawa`, `torsion`, `root_number`, `rank` (PROVED
machine_bounded only when `r1 = r2`, with the grid's "relies on PARI's ellrank
implementation" caveat), `selmer2` (Sha[2]=0 vanishing claim when `s=0`),
`sha_2inf` (DERIVED from selmer2), `saturation`, `analytic_rank`,
`leading_coefficient`, `rank_equality`, `sha_3`, `sha_finiteness`, `bsd`.

Refusal rules recorded in every receipt (`refusals` list):

- **R1 singular refusal** — short form: `4A^3 + 27B^2 == 0` checked in exact integer
  arithmetic in Python before any gp curve stage; general models refuse when the S1
  disc is 0. Refused run: no obligations, exit 2. **Tested: `(-3,2)` (nodal cubic,
  `4(-27)+27(4)=0`) -> exit 2, 0 obligations, 0 stages.**
- **R2 floating L never PROVED** — `analytic_rank` and `leading_coefficient` are
  NUMERICAL, blocked by the missing certified (Arb) non-vanishing receipts (G1–G4
  are separate artifacts); validation forbids PROVED/DERIVED on these cells.
- **R3 no `#Sha` claim** — no cardinality/prediction cell is emitted; `sha_3` is
  UNMODELED in both branches (no 3-isogeny: general 3-descent missing, grid wording;
  3-isogeny present: phi-descent available in principle but not implemented here —
  explicit Kummer coverings + local solubility required); `sha_finiteness` UNMODELED
  (rank <= 1, Kolyvagin not applied without certified non-vanishing) or OPEN
  (rank >= 2). `Sha[2]=0` is a vanishing claim, not an order claim. Validation
  rejects any `#Sha` token in a claim and any banned sha cell id.
- **R4 saturation bound pinned to 100** — `ellsaturation(E,L,100)` only; validation
  greps the emitted gp script for that exact call; a failed call or index != 1
  refuses the PROVED cell.
- **R5 machine_bounded never lifts a general cell** — every cell sits in
  `single curve (auto)`; validation rejects machine_bounded cells in `all E/Q`.
- **R6 BSD stays OPEN** — `auto.bsd` is OPEN (validation-enforced on non-refused
  runs); the receipt note says the same.
- **R7 gp failures** — per-stage exit codes/times recorded; a missing output line
  (gp exit 0 + statement error) marks the stage failed and forces dependent cells
  to UNMODELED; nothing fabricated.

`rank_equality` branches: rank >= 2 -> OPEN (theoretical boundary,
`general.rank_eq_an_ge2`); rank <= 1 -> UNMODELED (Gross-Zagier/Kolyvagin would
apply but need certified non-vanishing; this run has only an 80-digit float).

Receipt digests exclude `generatedAt` and per-stage `elapsedSec`, so re-running the
same curve reproduces the same digest (drift detection); timing stays in the record
as evidence. Each receipt records the sha256 of `bsd_auto.py` itself.

## 4. Results (three curves, all validation-clean, exit 0)

| | (-16,1) cycle 1 | (0,1) = 36a1 | 11a1 (`--model 0,-1,1,-10,-20`) |
|---|---|---|---|
| Cremona | 65428d1 | 36a1 | 11a1 |
| disc | 261712 = 2^4·11·1487 | -432 = -2^4·3^3 | -161051 = -11^5 |
| conductor N | 65428 | 36 | 11 |
| Tamagawa prod c_p | 3 (c_2=3, c_11=1, c_1487=1) | 6 (c_2=3, c_3=2) | 5 (c_11=5) |
| torsion | 1 | 6 (Z/6) | 5 (Z/5) |
| root number | -1 | +1 | +1 |
| ellrank | [3,3,0], pts (-4,1),(-2,5),(0,1) | [0,0,0,[]] | [0,0,0,[]] |
| saturation @100 | index 1, ratio 1.000...(80 dig) | vacuous (guarded off) | vacuous (guarded off) |
| analytic rank / L-value | 3; L'''(E,1)=44.1788... (lfun equal) | 0; L(E,1)=0.7010910526... (lfun equal) | 0; L(E,1)=0.2538418608... (lfun equal) |
| ellisomat(E,3,1) | 1 class, Mat(1) -> **no** 3-isogeny | 2 classes, [1,3;3,1] -> **3-isogeny** (reps [0,1],[0,-27]: y^2=x^3+1 <-> y^2=x^3-27) | 1 class, Mat(1) -> **no** 3-isogeny |
| sha_3 branch | UNMODELED (general 3-descent missing) | UNMODELED (phi-descent not implemented) | UNMODELED (general 3-descent missing) |
| cells | 8 PROVED, 1 DERIVED, 2 NUMERICAL, 3 OPEN, 1 UNMODELED | 8 PROVED, 1 DERIVED, 2 NUMERICAL, 3 UNMODELED, 1 OPEN | 8 PROVED, 1 DERIVED, 2 NUMERICAL, 3 UNMODELED, 1 OPEN |
| digest (16) | ebf8319b6cbab49c | 6a77ddf20ee4c70c | 856ce030b80f1945 |
| receipt | `09_auto_-16_1.json` | `09_auto_0_1.json` | `09_auto_model_0_-1_1_-10_-20.json` |

Why three curves: the task asks for a cycle-1 curve plus one richer curve of my
selection (its example: 11a1). 11a1 runs through `--model` (no integral short form,
section 1); I additionally ran 36a1 = (0,1), a short-Weierstrass curve with torsion
Z/6 **and a rational 3-isogeny**, which exercises the second `sha_3` guardrail
branch that neither (-16,1) nor 11a1 can exercise. The two rank-0 curves also
exercise the vacuous-saturation and GZK-not-applied branches. (-16,1) reproduces
the grid's cycle-1 data independently: N=65428, W=-1, rank 3 with the same three
points, c_2=3, no rational 3-isogeny.

Refusal checks passed in these runs: R1 tested on (-3,2) (exit 2, no obligations);
R2/R3 fired in every run (the only refusals marked fired on the three curves);
R4 bound pinning verified against the emitted gp script text (index 1 on (-16,1)
allows PROVED; rank-0 runs record "guarded off"); R5 stratum check clean; R6
`auto.bsd` OPEN in all receipts; R7 all stages exited 0 within timeout, no missing
lines.

## 5. Reproduction

```
cd /Users/mac/Desktop/QuranFrontier
python3.14 -m research.cqrf.problems.millennium.tooling.bsd_auto -16 1 --write
python3.14 -m research.cqrf.problems.millennium.tooling.bsd_auto 0 1 --write
python3.14 -m research.cqrf.problems.millennium.tooling.bsd_auto --model 0,-1,1,-10,-20 --write
python3.14 -m research.cqrf.problems.millennium.tooling.bsd_auto -3 2   # refusal demo, exit 2
```

Note for the instrument epoch: this sprint adds `tooling/bsd_auto.py`; the next
`instrument_guard.py` run will list it under BLAST_RADIUS as "(new)". That tool was
not run from this lane (it writes `evidence/instrument_epoch.json`, out of scope
for agent 09).

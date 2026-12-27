# Agent 09 — BSD-model auto pipeline (Phase 4): stages → obligations → guardrails → refusal → receipt

Date: 2026-12-27. Tool: `/opt/homebrew/bin/gp` (GP/PARI 2.19.1, arm64, GMP 6.3.0).
Script: `research/cqrf/problems/millennium/tooling/bsd_auto.py` (new; no existing tooling file
was edited). Receipts: `09_auto_-16_1.json`, `09_auto_model_0_-1_1_-10_-20.json` (this note's
directory). Constraints honored: `default(parisizemax,1000000000)`, 300 s timeout per gp call,
gp calls sequential, shared 8.6 GB machine. **BSD remains OPEN; this pipeline establishes
nothing about BSD and makes no #Sha claim.**

## 1. What it is

One curve is run through PARI/GP with a bounded stack and the run is turned into an obligation
record in the repo's grid discipline — same status enum, provenance enum and cell shape as
`tooling/bsd_obligation_grid.py`:

    PROVED / DERIVED / CONDITIONAL / NUMERICAL / OPEN / UNMODELED

Every cell sits in the stratum `single curve (auto)`; a machine_bounded cell here never lifts a
general cell. Each receipt carries the full gp script text, stdout lines, gp exit code, timing,
`parisizemax`, the script's own sha256, and a digest over everything except `generatedAt` and
per-stage `elapsedSec` (so re-running the same curve reproduces the same digest — drift
detection; timing stays in the record as evidence).

CLI:

    python3.14 -m research.cqrf.problems.millennium.tooling.bsd_auto <a> <b> [--write]
    python3.14 -m research.cqrf.problems.millennium.tooling.bsd_auto --model a1,a2,a3,a4,a6 [--write]

`<a> <b>` is the short Weierstrass curve y² = x³ + Ax + B (model `[0,0,0,A,B]`, the 5-component
form this gp build requires). `--model` takes a general Weierstrass `[a1,a2,a3,a4,a6]`; it exists
because some curves have no *integral* short Weierstrass model (11a1: Y² = X³ − (31/3)X −
2501/108, Q-isomorphic to [0,-1,1,-10,-20], same j and disc — checked by hand, same c4/c6).
`--write` emits `research_notes/bsd_10_agents/09_auto_<A>_<B>.json` (or
`09_auto_model_<a1>_..._<a6>.json`). Exit codes: 0 receipt built + validation clean; 1 validation
errors; 2 refused (singular input; argparse usage); 3 gp binary missing.

## 2. Stages (one bounded gp call each, -f file mode)

| # | stage | PARI call | what it yields |
|---|-------|-----------|----------------|
| S1 | init_nonsingular | exact disc via b2/b4/b6/c4/c6 (singular-safe), ellidentify, factor(disc) | disc ≠ 0 gate, Cremona label, disc factorization |
| S2 | globalred | ellglobalred | conductor N, Tamagawa product, factor(N) |
| S3 | localred | elllocalred(E,p) per bad prime | f, Kodaira code (raw), c_p; product cross-check vs S2 |
| S4 | rootno | ellrootno | root number W(E) |
| S5 | rank | ellrank | [r1, r2, s, L]; r1 ≤ rank ≤ r2; free generators |
| S6 | saturation | ellsaturation(E,L,100) + regulator ratio | index check, **only when #L > 0** (guarded-call discipline, cf. instrument_guard.py) |
| S7 | torsion | elltors | torsion order and structure |
| S8 | analytic | ellanalyticrank + lfun(E,1,r) | analytic rank, raw L^(r)(E,1), string cross-check |
| S9 | isogeny3 | ellisomat(E,3,1) | rational 3-isogeny presence (degree matrix) |

Layout facts verified empirically before use (2026-12-27): `ellglobalred(E)` = [N, u, **Tamagawa
product**, factor(N), local data]; `elllocalred(E,p)` = [f, kod, u, **c_p**]. A single-prime
factor(N) prints as `Mat([p, e])`, multi-prime as `[p, e; ...]` — both parsed.

## 3. Guardrails / refusals (recorded per run, never silently dropped)

| rule | content | enforcement |
|------|---------|-------------|
| R1 | singular input refused | short form: 4A³ + 27B² = 0 checked in exact integer arithmetic in Python **before any gp call**; general model: S1 disc = 0. Refused run carries no obligations, exits 2 |
| R2 | no PROVED for any floating L-value | auto.analytic_rank and auto.leading_coefficient are NUMERICAL, blocked by the missing certified (Arb) non-vanishing receipts (G1–G4 are separate artifacts); validate() rejects PROVED/DERIVED on these cells |
| R3 | no #Sha claim of any kind | no cardinality/prediction cell is emitted (SHA_CLAIM_IDS validated absent; no literal "#Sha" in any claim); sha_3 always UNMODELED (no 3-isogeny → general 3-descent missing; 3-isogeny present → phi-descent not implemented here); sha_finiteness UNMODELED (rank ≤ 1, needs certified non-vanishing) or OPEN (rank ≥ 2); Sha[2] = 0 (s = 0) is a vanishing claim, not an order claim |
| R4 | saturation bound pinned to 100 | ellsaturation(E,L,100) only; validate() checks the emitted gp script text contains `ellsaturation(E,L,100)`; a failed call or index ≠ 1 refuses the PROVED cell |
| R5 | machine_bounded never lifts a general cell | every cell in stratum `single curve (auto)`; validate() rejects machine_bounded in `all E/Q` |
| R6 | BSD stays OPEN | auto.bsd = OPEN, enforced by validate(); the receipt note says the same |
| R7 | gp failures recorded, never hidden | gp exits 0 even on statement errors, so a missing expected output line marks the stage failed; exit code, timeout flag and stderr tail recorded per stage; dependent cells forced UNMODELED |

Additional discipline inherited from the grid: PROVED rank requires r1 = r2 in the stage data
(validated); DERIVED requires derivedFrom a PROVED cell; OPEN/UNMODELED/CONDITIONAL/NUMERICAL
cells require a blocker; machine_bounded PROVED requires a note.

## 4. Results (two curves, final script sha256 fc7a5e8dc6e6794e…, both receipts validation-clean)

### 4.1 Cycle-1 curve (-16,1): y² = x³ − 16x + 1, N = 65428

Receipt `09_auto_-16_1.json`, digest 737544fe9b4a9d8c. All 9 stages exited 0 (≤ 0.23 s each).

| quantity | value | independent cross-check |
|----------|-------|-------------------------|
| disc | 261712 = 2⁴·11·1487 | matches agent 08's disc_model |
| Cremona label | 65428d1 (ellidentify) | — |
| conductor N | 65428 | grid CURVES, agent 04 |
| Tamagawa product | 3 (c_2=3, c_11=1, c_1487=1) | grid c_product = 3, c_2 = 3 |
| torsion | 1 | grid, agent 08 |
| rank | 3 (ellrank [3,3,0,L], r1 = r2) | grid, agent 04 |
| free generators | (-4,1), (-2,5), (0,1) | agent 04's recovered basis, identical |
| s = 0 → Sha[2] = 0; Sha[2^∞] = 0 (DERIVED) | | grid .selmer2/.sha_2inf |
| ellsaturation(E,L,100) | regulator ratio 1.000… (80 digits), index 1 | agent 04 (index 1 to B = 10⁴) |
| root number | −1 | grid .root_number |
| analytic rank / L'''(E,1) | 3 / 44.178861742581283663011262423768116167653966333915248250481576314230196808052298 (80 digits; lfun string-equal) | agent 08's L1 = 44.178861742581283663011262423768116168… — identical prefix |
| ellisomat(E,3,1) | 1 class, degree matrix [1] → no rational 3-isogeny | agent 08 (psi_3 irreducible, no 3-isogeny) |

Status counts: PROVED 8, DERIVED 1, NUMERICAL 2, OPEN 3 (rank_equality, sha_finiteness, bsd —
all rank-3/theoretical boundaries), UNMODELED 1 (sha_3).

### 4.2 Richer curve 11a1: [0,-1,1,-10,-20], y² + y = x³ − x² − 10x − 20, N = 11

Receipt `09_auto_model_0_-1_1_-10_-20.json`, digest 6367a08af58812d8. All executed stages exited
0 (≤ 0.36 s each). No integral short form exists (docstring §Usage), so `--model` was used.

| quantity | value | note |
|----------|-------|------|
| disc | −161051 = −11⁵ | exact integer arithmetic |
| Cremona label | 11a1 (ellidentify) | confirms the input curve |
| conductor N | 11 | minimal |
| Tamagawa product | 5 (c_11=5, f=1 = exponent in factor(N)) | cross-checked vs ellglobalred[3] and factor(N) |
| torsion | Z/5Z (order 5) | elltors [5,[5],[[5,5]]] |
| rank | 0 (ellrank [0,0,0,[]]) | |
| s = 0 → Sha[2] = 0; Sha[2^∞] = 0 (DERIVED) | | torsion is odd, consistent |
| saturation | SKIPPED — rank 0, empty basis; ellsaturation guarded off (#L > 0 guard); obligation vacuous | guard discipline per instrument_guard.py |
| root number | +1 | parity consistent with rank 0 |
| analytic rank / L(E,1) | 0 / 0.25384186085591068433775892335090946104389844836612173359342738424608166772255554 (80 digits; lfun string-equal) | NUMERICAL only (R2) |
| ellisomat(E,3,1) | 1 class, degree matrix [1] → no rational 3-isogeny | |

Status counts: PROVED 8, DERIVED 1, NUMERICAL 2, UNMODELED 3 (rank_equality, sha_3,
sha_finiteness), OPEN 1 (bsd). rank_equality and sha_finiteness stay UNMODELED even at rank 0:
Kolyvagin/Gross-Zagier would apply, but only from *certified* (Arb) non-vanishing, which this
auto run does not produce — the 80-digit float is a reading, not a proof.

A third receipt, `09_auto_0_1.json` (y² = x³ + 1, N = 36, Tamagawa 6, validation clean), exists
from a smoke run of an earlier revision of the script (different scriptSha256); it is kept as
extra coverage but the two receipts above are the ones pinned to the final script.

## 5. Refusal checks exercised (all passed)

- **R1 singular**: `bsd_auto 0 0` → refused before any gp call (4A³+27B² = 0), 0 obligations,
  0 stages, exit 2. `bsd_auto --model 0,0,0,0,0` → S1 computes disc = 0 exactly (the S1 script
  is singular-safe: it computes the discriminant from the a-invariants instead of calling
  ellinit, which refuses singular input), refused, exit 2.
- **R2 floating L**: both receipts carry auto.analytic_rank / auto.leading_coefficient as
  NUMERICAL with the certified-receipts blocker; validate() would reject PROVED/DERIVED there.
- **R3 #Sha**: no sha_pred/sha_order/sha cell in either receipt; sha_3 UNMODELED with the
  no-3-isogeny blocker recorded verbatim (ellisomat raw output kept in stages).
- **R4 bound pinning**: validate() checks `ellsaturation(E,L,100)` appears in the emitted gp
  script; (-16,1) index 1 → PROVED allowed; 11a1 rank 0 → guarded off; any other bound, failure
  or index ≠ 1 refuses PROVED.
- **R5/R6**: stratum and auto.bsd = OPEN enforced by validate() on every run.
- **R7 failure path**: gp exit codes, timeout flags and stderr tails recorded per stage; a
  missing expected output line (gp exits 0 even on statement errors) marks the stage failed and
  forces dependent cells UNMODELED. Both runs: all stages exit 0 within the 300 s cap.

## 6. Bugs found and fixed during the redo (honest log)

1. `gp --version` prints its banner on **stderr** in this build; the version probe only read
   stdout and recorded "unknown". Fixed to scan both; receipts now record gpVersion 2.19.1.
2. A single-prime factor(N) prints as `Mat([p, e])`; the line-based factor parser returned []
   for 11a1, failing the conductor-exponent cross-check and wrongly downgrading tamagawa to
   UNMODELED (the product cross-check had passed). Fixed with a regex parser handling both
   forms; 11a1 tamagawa is now PROVED (c_11 = 5).
3. First-revision `basis=`/`{BASIS}` substitution case mismatch would have left a literal
   `{BASIS}` in the S6 gp script; fixed to `BASIS=`.
4. R1 refusal detail said "nodal cubic" for every singular short form; (0,0) is cuspidal
   (triple root). Wording fixed to "repeated-root cubic — nodal or cuspidal".

Environment quirks honored throughout (per agent 04's findings): single-line `for(...)` only in
-f scripts; `default(parisizemax,X)` never on stdin; 5-component `ellinit([0,0,0,A,B])`;
`ellsaturation` takes a LIST and returns the saturated (reordered) generator list — the index is
read off the regulator ratio matdet(H_S)/matdet(H_L), not list equality.

## 7. Bottom line

The pipeline turns one PARI invocation set into a receipt in the grid's discipline, with the
refusals doing the real work: floating L-values stay NUMERICAL, no #Sha claim is ever emitted,
saturation is bounded and guarded, singular inputs are refused before any computation, and BSD
stays OPEN. For (-16,1) the machine-bounded cells agree with every independent artifact in the
repo (grid, agents 04 and 08); for 11a1 they agree with the known curve data (N = 11, Z/5
torsion, rank 0, w = +1). Nothing here proves BSD, #Sha, or Sha finiteness for any curve.
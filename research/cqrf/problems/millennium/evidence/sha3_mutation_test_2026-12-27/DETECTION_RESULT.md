# Mutation test of the direct-Selmer descent code (2026-12-27)

Status: machine-bounded, internal. **BSD remains OPEN.** No #Sha-cardinality claim.
This tests whether the excess-0 detection would notice a planted defect — no existing
check does this directly. All runs logged; frozen original untouched.

## Setup

- **Frozen original** (never modified): `../sha3_repro_2026-12-27/sel_phi_direct.py`
  (sha256 `b936ae91…`). Four mutated **copies** were made in scratch and run on the
  same inputs; the original was not executed by this test (baseline = a fifth copy,
  byte-identical to the frozen file's logic).
- **Control set = 239 curves**: 10 rank-2 controls (`controls_r2.tsv`), 28 rank-1
  controls (`controls_r1.tsv`), 201 stratified family curves (`family_subset.tsv`).
- **Baseline** (unmutated copy): all 239 `complete=true`, 0 errors, 0 incomplete.
  Excess distribution `{2: 38, 0: 201}` — the 38 = 28 rank-1 + 10 rank-2 (all excess
  2, matching stored values), 201 family all excess 0.
- Each mutation ran on all 239; a second full rerun (`verify_*`) of baseline and all
  four mutations confirmed **determinism**: 0 differing rows on every pair when the
  `seconds` timing field is excluded (the only difference is wall-clock timing).

## Mutations and detection

A mutation is **caught** if every curve where it is expected to matter shows a visible
deviation from baseline. Two deviation channels exist: the **headline excess** and the
**`complete` flag** (the internal duality check `dim W_φ + dim W_φ̂ = dim H¹(Q_v, Z/3)`
at each place).

| # | Mutation | deviated | excess changed | complete changed | caught? |
|---|---|---:|---:|---:|---|
| M1 | swap φ ↔ φ̂ (consistent) | 227/239 | 0 | 0 | **not flagged (benign — see below)** |
| M2 | invert a Tamagawa ratio | 239/239 | 0 | 239 | **yes, 239/239** (completeness gate) |
| M3 | drop the p=3 scaling term | 239/239 | 0 | 239 | **yes, 239/239** (completeness gate) |
| M4 | wrong local image (wrong isogeny side) | 196/239 | 54 | 186 | **yes, 196/239; blind on 43** |

### M1 — consistent φ/φ̂ swap: benign relabeling, correctly not flagged

The internal split `dim_sel_phi_direct / dim_sel_phihat_direct` flipped on 227/239
(e.g. `1↔4`, `3↔1`, `0↔3`), but the **headline excess was invariant on all 239**.
This is *expected*: the excess is `Sha(E)[φ] + Sha(E′)[φ̂]`, a **sum** of the two
dual terms, so a consistent swap exchanges the two summands and leaves the sum
unchanged. A consistent relabeling is mathematically equivalent (it does not change
any answer), so **not flagging it is correct** — flagging it would be a false positive.
This is a useful *negative control*: the pipeline does not spuriously flag a benign
relabeling.

**Honest gap:** M1 tested only the *consistent* swap. An **inconsistent** swap (swap
the class computation but not the formula, or vice versa) — the kind that would produce
a wrong excess — was **not** tested. That is the one mutation class left open.

### M2 — Tamagawa inversion: caught 239/239

Every curve's `complete` flag flipped (True → False): inverting a Tamagawa factor
breaks the local duality check `dim W_φ + dim W_φ̂ = dim H¹` at the affected place, so
the run **refuses to certify**. The family result requires `complete=true` on all
curves, so this mutation would make the family run fail loudly. Headline excess was
unchanged (the duality gate fires before the excess is trusted).

### M3 — dropped p=3 scaling term: caught 239/239

Same mechanism as M2: dropping the u-scaling term at p=3 changes the local image
dimensions at p=3, the duality check fails, `complete` flips on all 239. Caught by the
completeness gate.

### M4 — wrong local image: caught 196/239, blind on 43

- **Caught on 196/239** (9/10 rank-2, 23/28 rank-1, 164/201 family): 54 curves got a
  **different headline excess**, 186 got a different `complete` flag.
- **Blind on 43 curves** (1/10 rank-2 — **`r2_124_239`**, 5/28 rank-1, 37/201 family):
  no visible change at all. On these curves the φ-side and φ̂-side **local images
  coincide** (both trivial or both full at every place), so using the wrong side
  produces the same span — the result is still *correct*, the mutation is simply
  invisible.
- Note `r2_124_239` (the curve with the dedicated-torsor deliverable) is one of the
  blind curves. This is a property of that curve's local images, not a defect in the
  detection of the other 196.

## What this means for the family result

The family excess-0 is protected against M2, M3 and M4-on-54:
- M2/M3 make every curve `complete=false` → the family run refuses to certify → caught.
- M4 changes the excess on 54 curves → those would show nonzero excess → caught.
- The one class NOT covered by the excess output is a *consistent* φ/φ̂ relabeling
  (M1), which is benign by construction.

**Scope honesty:** detection was demonstrated on 239 controls, **not** the full 3,827
family. Family-wide detection is not claimed beyond what these 239 show; the family
subset here is stratified, not arbitrary.

## Discarded attempt (documented, not used)

A first M4 variant (`sel_phi_direct.m4_bad.py`, qclass on the phi side) crashed with
`IndexError` on all 10 rank-2 controls; it was discarded and replaced by the M4 above.
Log: `run/m4_failed.log`; rows: `run/m4_failed.jsonl` (10 rows, all errors). This is
recorded for audit, not part of the detection verdict.

## Files

- `baseline.jsonl`, `m1.jsonl`–`m4.jsonl`, `verify_baseline.jsonl`, `verify_m1.jsonl`–
  `verify_m4.jsonl` (239 rows each).
- `inputs/` (control-set tsv's + `build_inputs.py`), `run/` (logs, `compare.py`,
  `compare_full.txt`, `summary.json`).
- Mutated copies (scratch, not in repo): `sel_phi_direct.{baseline,m1,m2,m3,m4}.py`.
- `SHA256SUMS` (this directory).

Reproduce: `python3.14 run/compare.py` (compares baseline vs each mutation); the
`verify_*` reruns are the determinism check.

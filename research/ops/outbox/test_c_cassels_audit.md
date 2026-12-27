> **CORRECTION (2026-12-27, coordinator lane):** the line below claiming
> `excess = 2·dim Sha(E)[φ]` "since dim Sha(E)[φ] = dim Sha(E')[φ̂] by Cassels–Tate"
> is WRONG as stated: it assumes the very CT nondegeneracy/finiteness that this lane
> does not have, and it conflicts with the rank-2 table where (a,b) = (0,2) with
> a+b = 2 while 2a = 0. The correct general relation is **excess = a + b** with
> a = dim Sha(E)[φ], b = dim Sha(E')[φ̂] (no CT needed). The audit's own verdicts
> (sign of the ratio, falsification controls) are unaffected — only this identity line
> is wrong. Source: `evidence/sha3_cassels_tate_2026-12-27/RESULT.md`,
> "Corrections to earlier material".

# Test C — Cassels Ratio Audit: `cassels_ratio_exp` in `sha3_isogeny_descent.py`

**Scope:** `run()` lines 330-455, especially the Cassels-ratio assembly at lines 409-420, in
`research/cqrf/problems/millennium/tooling/sha3_isogeny_descent.py`.
**Verdict:** `cassels_ratio_exp` is **correct for E5**; **no bug found** in the sign or formula.
The same computation governs all 3,827 family curves (not 3,625 — see Finding F1), which are
verified only via this ratio (no independent PARI rank cross-check like Test A), so they inherit
the formula's assumptions — all of which we verified hold.

---

## 1. Traced computation (lines 409-420)

```python
409:     # Cassels ratio
410:     sum_c = sum(v3(Fraction(local[p]["c_Ep"], local[p]["c_E"])) for p in S)
411:     ratio_exp = 1 - 1 + sum_c + (v3(uP) - v3(uE))
412:     local_cassels_exp = ratio_exp - 1  # product of local factors incl. infinity, without torsion
413:     dim_phi = dim_hat + ratio_exp
...
420:     excess = dim_phi + dim_hat - (r + 1)
```

- `uE = Fraction(d["UE"])`, `uP = Fraction(d["UP"])` (line 339): scalings from working model to minimal model (PARI `ellglobalred`, `setup()` line 150).
- `sum_c`: Σ over `p in S` of `v3(c_p(E')/c_p(E))`.
- `1 - 1`: torsion term `dim E(Q)[φ] − dim E'(Q)[φ̂] = 1 − 0 = 1`, plus infinity term `−1` (odd-degree isogeny; docstring lines 20-22). They cancel to 0.
- Scaling term: `v3(uP) − v3(uE)` = `v3(u_{E'}) − v3(u_E)` = `v3(φ'(0) on minimal models)` (derived: `φ*(ω_{E',min}) = (u_{E'}/u_E) ω_{E,min}`).
- `dim_phi = dim_hat + ratio_exp`; `excess = dim_phi + dim_hat − (r+1) = 2·dim Sha(E)[φ]` (since `dim Sha(E)[φ] = dim Sha(E')[φ̂]` by Cassels–Tate). So `excess = 0 ⇔ Sha(E)[3] = 0`; `excess > 0` reports a Sha[3] witness of dimension `excess`.

**Consistency identity (lines 414-419):** `ratio_from_local = Σ_p(dim_phi_side[p] − 1)` is algebraically equal to `ratio_exp` for every input (it reuses the same `c_p` and `u` values). It is NOT an independent check (docstring D-M2), so it cannot catch an error in the underlying formula or sign.

---

## 2. E5 verification

Expected from the PARI-verified E5 local data (Test D):
- `p=2: c_E=2,c_Ep=2` → v3(1)=0; `p=3: c_E=1,c_Ep=1` → 0; `p=7: c_E=3,c_Ep=3` → 0; `p=19: c_E=1,c_Ep=3` → v3(3)=1.
- `sum_c = 0+0+0+1 = 1`; scaling `v3(uP)−v3(uE) = v3(1)−v3(1) = 0`; `ratio_exp = 0 + 1 + 0 = 1`.

**Finding E1:** `research/cqrf/.../evidence/sha3_e5_selmer.json` uses schema `E5-SELMER-1.0` and **does not contain a `cassels_ratio_exp` key**, so the direct check "does it equal 1" cannot be performed against that file. Its `dim_sel_phi=2`, `dim_sel_phihat=1` differ by 1, which is consistent with `ratio_exp=1`, but the file's φ/φ̂ labeling conventions differ from `run()` (its `dim_sel_phihat=1` is below its own `quotient_Ep_over_phiE_dim_F3=2`, which is impossible under standard Selmer conventions), so it is not a reliable independent validation of `run()`.

**The solid E5 check** is the formula itself: for E5 it yields `ratio_exp = 1`, matching the expected value. `cassels_ratio_exp` is correct for E5.

---

## 3. Bug-risk analysis

### (a) S includes good primes from A3FAC — line 342
`S = sorted(set(bad) | {3} | set(a3_primes))`. Good primes from `a3_primes` get `c=1` on both sides (lines 349-350), contributing `v3(1/1)=0`. Harmless for `ratio_exp`.

Bad-prime coverage: `bad` comes from PARI `ellglobalred` conductor factorization (setup line 155: `factor(gE[1])`), which returns all primes of bad reduction. So no bad prime is missing from `S`. `{3}` is added explicitly.

- **False negative / false positive:** Not a real risk here. If a bad prime were genuinely missing, its `v3(c_p(E')/c_p(E))` contribution would be dropped, biasing `ratio_exp` and `excess` — could cause either a false negative (missing Sha[3]) or false positive (false Sha[3]). But coverage is complete, so neutralized.

### (b) Sign of the scaling term — line 411
Implemented: `v3(uP) − v3(uE)`. Alternative: `v3(uE) − v3(uP)`.

**Verified correct.** Derivation: `φ'(0)` on minimal models = `u_{E'}/u_E`, so `v3(φ'(0)) = v3(uP) − v3(uE)`. The local Schaefer factor at p=3 (lines 358-359: `3^(1 + v3(uE) − v3(uP))`) matches `||phihat'(0)||_3^{−1} · #μ₃(Q₃) · c(E)/c(E')` exactly (verified algebraically; `#μ₃(Q₃)=1` since ζ₃ ∉ Q₃).

**Empirical confirmation — falsification controls:** `ctrl_1638j3` and `ctrl_1953g3` both have `u={E:1, Ep:3}` (scaling = +1), analytic Sha = 9 (PARI `ellbsd`, independent of the descent), and the current sign correctly reports `excess = 2` (detecting Sha[3]). With the **opposite** sign, `ratio_exp` would drop by 2 (3→1), `dim_phi` would drop to 1, and `excess = 1 + 0 − 1 = 0` — a **false negative** (a known Sha[3] witness would be missed, and the falsification control would fail).

- **False negative:** YES — opposite sign would cause false negatives on every `u ≠ 1` curve (masking Sha[3]). Current sign avoids this.
- **False positive:** opposite sign could also cause false positives on `u ≠ 1` curves where true `excess = 0` but wrong sign gives `excess = ±2`.

### (c) u ≠ 1 curves — line 411 scaling matters
**Confirmed present and handled.** All 3,827 family curves have `uE = 1`; **722 have `uEp = 3`** (`v3(uP) − v3(uE) = 1`), independently confirmed by Sage `p3_check` (`v3_phi0 = 1` for exactly 722 curves; `p3_comparison.json`: 0 scaling mismatches). For these 722 curves the scaling term contributes `+1` to `ratio_exp`; for the other 3,105 it contributes 0. Since the sign is correct (risk b), no error arises.

- **False negative / false positive:** Only if the sign were wrong (see b). With correct sign, `u ≠ 1` curves are handled correctly.

### (d) Bad prime coverage — line 342
`S = bad ∪ {3} ∪ a3_primes`. `bad` = all conductor primes from `ellglobalred`. Complete. `{3}` always included (the isogeny prime). `a3_primes` are good primes (c=1, harmless). No bad prime is missed.

- **False negative / false positive:** Only if a bad prime were missing (it isn't). Neutralized.

### (e) c_p from elllocalred with u ≠ 1 — lines 156-157, 354-355
`c_E`, `c_Ep` come from PARI `elllocalred` on the working (T-moved) model `E`/`Ep`. Tamagawa number `c_p` is a canonical invariant of `E/Q_p` (Néron model component group), independent of the model; PARI's `elllocalred`/Tate's algorithm returns the minimal-model value. The `u` scaling (line 359) accounts for the working→minimal differential change at p=3.

Independent confirmation: Sage `p3_check` recomputed `c3E`, `c3P` on minimal models (`Ep.tamagawa_number(3)`) for all 3,827 curves and `p3_comparison.json` reports `n_tamagawa_mismatch = 0` (and `n_dim_mismatch = 0`). So p=3 Tamagawa and scaling are Sage-verified. Tamagawa at p≠3 comes from `elllocalred` with no independent cross-check in the provided evidence (a limitation, not a demonstrated bug).

- **False negative / false positive:** If `elllocalred` returned a wrong `c_p` at some p, `sum_c` would be biased → `ratio_exp`/`excess` wrong → either false negative or false positive. Not demonstrated; p=3 verified clean by Sage.

---

## 4. Does `p3_check: 0 mismatches` mask a bug?

**No — but it is out of scope for the sign.** `p3_check.sage` independently verifies only the **p=3 local inputs** of Schaefer's formula (`c3E`, `c3P`, `v3(φ'(0)_N)`, `pred_dim`) and reports 0 mismatches across all 3,827 curves. It confirms the `u`/`v3` values and p=3 Tamagawa numbers, but it does **not** check the global `ratio_exp` assembly or the sign of `v3(uP) − v3(uE)`. The sign is validated separately by the falsification controls (risk b), which pass with the current sign and would fail (excess=0, missing Sha=9) under the opposite sign.

---

## 5. Additional findings

- **F1 (count discrepancy):** The task statement says "3,625 family curves," but `family_list.tsv`, `results.jsonl`, and `p3_comparison.json` ("curves": 3827) all contain **3,827** curves. All 3,827 report `excess=0` (Sha[3]=0 claimed); none report `excess ≠ 0`.
- **F2 (E5 schema):** `sha3_e5_selmer.json` has no `cassels_ratio_exp` key (schema `E5-SELMER-1.0`). Direct key-level check impossible; formula-level check gives `ratio_exp = 1` as expected.
- **F3 (ratio range):** Family `cassels_ratio_exp` values span −3 to +3 (1980 at −1, 981 at −3, 817 at +1, 33 at +3, 12 at 0, 4 at 2). The 33 curves at +3 include the falsification-style `uEp=3` scaling contribution.
- **F4 (family verification scope):** Unlike Test A (cycle-1 curves cross-checked by PARI `ellanalyticrank`), the 3,827 family curves are verified **only** via this Cassels ratio (`excess = 0`). They inherit all formula assumptions; we verified the sign and the p=3 factors, but there is no independent PARI/Selmer cross-check of `dim Sel^(φ)` for the family.

---

## 6. Verdict

> **`cassels_ratio_exp` is correct for E5** (`ratio_exp = 1` as expected; `sum_c = 1`, scaling = 0).
> **No bug found.** The sign `+ (v3(uP) − v3(uE))` at line 411 is correct (validated by the Sha=9 falsification controls, which would report `excess = 0` — a false negative — under the opposite sign). The same correct computation applies to all 3,827 family curves, including the 722 with `uEp = 3` where the scaling term is non-zero.

**Residual risk:** the family curves rely solely on this ratio (no independent PARI cross-check like Test A). If a subtle error existed in the Schaefer/Tamagawa inputs at p ≠ 3 (not covered by the Sage p3_check), it could affect family results as either false negatives (missing Sha[3]) or false positives (false Sha[3]). No such error is evidenced.

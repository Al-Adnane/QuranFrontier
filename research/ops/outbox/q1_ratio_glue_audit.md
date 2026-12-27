# Q1: Ratio-glue & direct-descent invariance — Audit

**Verdict: PARTIAL** — the ratio-based table is NOT independently verified. Only 237 of 3,827 curves were directly re-run via `sel_phi_direct.py`. The ratio computation itself is verified correct for E5 (and validated by falsification controls), but the 3,625 remaining curves inherit Cassels' ratio without direct descent.

## 3-hash provenance (H₁, H₂, H₃) — NOT PRESENT

No file `3isogeny_certificates.jsonl` exists in the repo (find returned nothing). No 3-hash provenance scheme exists. Scripts `sha3_isogeny_descent.py` and `sel_phi_direct.py` have no sha256 records in any evidence file. **The gate artifact is absent.**

## Direct descent coverage

| Group | Curves | Direct descent? |
|---|---|---|
| Named (1862a1_E5, 201042o1, 308691b1) | 3 | YES |
| Rank-0 controls | 6 | YES |
| Rank-1 controls | 28 | YES |
| Family sample (200) | 200 | YES |
| Extra rank-0 (2709b3, 5859e1) | 2 | YES |
| **Total directly checked** | **237** | **237/3,827** |

The 3,625 remaining family curves were verified ONLY via Cassels' ratio, not direct descent.

## Code-trace: ratio_exp correctness

Lines 409-420 of `sha3_isogeny_descent.py`:
```
sum_c = Σ v₃(c_p(E')/c_p(E))  for p ∈ S        # Tamagawa sum
ratio_exp = 1 - 1 + sum_c + (v₃(uP) - v₃(uE))  # torsion + infinity + scaling
dim_phi = dim_hat + ratio_exp
excess = dim_phi + dim_hat - (r+1)
```
- The `1-1` cancellation (torsion + infinity both 1 in absolute value) is a hardcoded constant, NOT computed from local data at ∞. This is standard but not independently verified.
- The scaling term sign `v₃(uP) - v₃(uE)` is validated by falsification controls: under the opposite sign, `ctrl_1638j3` and `ctrl_1953g3` (u={E:1, Ep:3}, analytic Sha=9) would report excess=0 instead of 2 — a false negative.
- Local data at p=3: Sage p3_check confirmed 0 mismatches across all 3,827 curves. But this covers ONLY p=3 local inputs, not the global assembly or sign.
- Bad primes: S = bad ∪ {3} ∪ A3_primes. All bad primes from `ellglobalred` are included. A3_primes (line 342) are good primes that contribute c=1 — harmless but include them in S.
- p ≡ 1 mod 3 shortcut: No — p=3 gets special handling (scaling term), p≠3 uses mu (3 if p≡1 mod 3 else 1) as #mu_3(Q_p), which is correct for local image sizes. Not a shortcut.
- Infinity place: not computed from local data; hardcoded as 1-1 cancellation.

## What this blocks

The ratio-based table cannot be treated as independently verified until direct descent agrees. Only 237/3827 curves (~6%) have direct-descent verification. The remaining 3,625 curves carry the same epistemic status as E5: ratio-based, with sign validated by falsification controls but not by per-curve direct descent.
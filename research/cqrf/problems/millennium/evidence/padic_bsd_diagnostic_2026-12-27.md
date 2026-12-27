# p-adic BSD diagnostic at p = 5: exact resource boundary (2026-12-27)

Status: diagnostic only. No p-adic leading term computed; nothing here proves a p-adic BSD statement. BSD remains OPEN.

## 1. Correction to the obligation grid

The grid previously claimed `p = 47` was "the first good ordinary prime" for the four rank-3 curves. That is false. PARI/GP 2.19.1 `ellglobalred` + `ellap` (script `/tmp/ap.gp`, `/tmp/apsmall.gp`, run 2026-12-27) gives:

| Curve | N | a_5 (ordinary) | a_7 (ordinary) | a_47 |
|---|---|---|---|---|
| y^2 = x^3 − 16x + 1 | 65428 | −2 (yes) | −4 (yes) | −1 |
| y^2 = x^3 − 13x + 4 | 66848 | −1 (yes) | −2 (yes) | −1 |
| y^2 = x^3 + 14x + 1 | 88024 | −2 (yes) | −4 (yes) | 13 |
| y^2 = x^3 + 19x + 16 | 274784 | −2 (yes) | −1 (yes) | 3 |

Good ordinary primes ≤ 47 per curve:
- N = 65428: 5, 7, 13, 19, 23, 29, 31, 37, 41, 43, 47
- N = 66848: 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47
- N = 88024: 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 43, 47
- N = 274784: 5, 7, 11, 13, 17, 19, 29, 37, 41, 43, 47

So **p = 5 is the smallest good ordinary prime for all four curves**, and p = 7 is second. p = 47 is good ordinary but is not first. The grid's `.padic_L` cells have been corrected.

## 2. `ellpadicL` probe at p = 5 and exact boundary

Machine: 8.6 GB physical RAM, PARI/GP 2.19.1 at `/opt/homebrew/bin/gp`. Bounded `parisizemax` in every run.

| Target | parisizemax | Result |
|---|---|---|
| `ellpadicL(ellinit([0,-1,1,-10,-20]),5,5,0,0)` (conductor 11) | 1 GB | `5 + 4*5^2 + 4*5^3 + O(5^5)` in 6 ms |
| `ellpadicL(ellinit([0,0,0,-16,1]),5,10,0,0)` | 1 GB (953.7 MB) | `PARI stack overflows` |
| `ellpadicL(ellinit([0,0,0,-16,1]),5,10,0,0)` / `s=1,r=0` / `s=1,r=3` | 1 GB | `PARI stack overflows` (all three) |
| `ellpadicL(ellinit([0,0,0,-16,1]),5,1,0,0)` | 1 GB, 2 GB (1907.4 MB), 4 GB (3814.7 MB) | `PARI stack overflows` at every bound, including the smallest p-adic precision n=1 |

The failure is in PARI's modular-symbol precomputation for conductor 65428, not in the p-adic precision argument n. Going from n = 1 to n = 10 does not change the failure; the stack is exhausted before the p-adic expansion begins. No leading term, order of vanishing, normalization, or algebraic BSD comparison was obtained.

No probe was run at p = 7 or on the other three curves: with the same order of conductors (66848, 88024, 274784) and a 4 GB ceiling already exhausted at p = 5, n = 1 on the smallest conductor, the resource boundary is established on the cheapest case and the timebox stops there.

## 3. What would unblock Phase 1

- A modular-symbols precomputation path that shares work across curves (PARI's `msinit` / `ellpadicL` does not expose a reusable precomputed modular symbol object for this call), or
- an alternative implementation of the p-adic L-function (e.g. Sage's `E.padic_lseries` or Magma), neither of which is installed here, or
- a larger memory envelope (> 4 GB) with an explicit time cap, noting that the machine has 8.6 GB physical RAM so this is a narrow margin.

## 4. Status in the grid

Each curve's `.padic_L` cell stays `UNMODELED`, with the corrected p = 5 / p = 7 ordinary primes and the exact stack boundary recorded as its blocker. It is a diagnostic only and can never be a PROVED step toward BSD.

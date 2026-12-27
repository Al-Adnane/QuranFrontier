# E_t family T=10^3 and T=10^4 pilot (2026-12-27)

Status: machine-bounded pilot data only; BSD remains OPEN. This is **not** the proposed
`delta_3(T)` sweep: full 3-Selmer dimensions are not available in this environment
(no Magma / full 3-descent engine), so `dim_sel_3` is explicitly null and `delta_3` is
not claimed. No script for a full Sel_3 sweep was found in the repository or temp
directories.

## Family and computed fields

The family matching the discriminant named in the v2 plan:

    E_t : y^2 = x^3 + t*x + 1,   disc(E_t) = -16*(4*t^3 + 27),   |t| <= T.

For every t the pilot records: conductor N, root number w, torsion order, PARI
`ellrank` lower/upper rank bounds and `s = rank Sha[2]/2Sha[4]`, plus discriminant.
Run script: `research/ops/weiss_zou_pilot.py`. Outputs: `e_t_T1000.jsonl` (2,001 rows),
`e_t_T10000.jsonl` (20,001 rows), summaries `summary_T1000.json`, `summary_T10000.json`.

## Results (computable invariants only)

| statistic | T=10^3 | T=10^4 |
|---|---:|---:|
| curves | 2,001 | 20,001 |
| rank bounds certified (`r_lo == r_hi`) | 2,000 | 19,940 |
| rank_lo distribution | 0:2, 1:660, 2:929, 3:358, 4:49, 5:3 | 0:2, 1:5863, 2:9219, 3:4041, 4:791, 5:83, 6:2 |
| root number `-1` / `+1` | 1,021 / 980 | 9,987 / 10,014 |
| `s=0` / `s=2` / `s=4` | 1,916 / 85 / 0 | 18,713 / 1,287 / 1 |
| `dim_sel_3`, `delta_3` | **not computed** | **not computed** |

Root-number strata (II-2-piggyback on computable invariants):
- T=10^3: w=-1 has rank 1/3/5: 660/358/3; w=+1 has rank 0/2/4: 2/929/49.
- T=10^4: w=-1 has rank 1/3/5: 5,863/4,041/83; w=+1 has rank 0/2/4/6: 2/9,219/791/2.
- The rank parity tracks the root number in every certified row, as expected; this is a
  sanity check, not a Sel_3 distribution.

## What remains blocked for II-1/II-2

1. Full `dim F_3 Sel_3(E_t)` requires a full 3-descent implementation (Magma's
   `ThreeDescent` or a custom 3-covering engine); Sage 10.9's `three_selmer_rank` was
   already probed and needs Magma, which is not installed.
2. Therefore `delta_3(10^3)`, `delta_3(10^4)`, `rho_k(T)` for Sel_3, and the gap statistic
   `dim Sel_3 - r_alg` are **not computed**; no conclusion about plateau/growth is made.
3. T=10^5/10^6 were not run; even the rank/root-number pilot at that scale was not
   attempted in this session. The script supports any `T` argument.
4. The family `E_t` is not the Weiss–Zou `E_{A,B}: y^2+Axy+By=x^3` normal form; the
   latter has rational 3-torsion and is the setting of the 3-isogeny scripts. No
   repository sweep script for either family's `Sel_3` was found.

# MW saturation candidate certificate — E1–E4 (2026-12-27)

Status: **CANDIDATE, not yet a reviewed theorem.** Parallel to
`mw_saturation_candidate.json` and `mw_saturation_sat_run.log`.

## Data (reproduced by `tooling/mw_saturation/run_certify.gp`, float height constants)

| curve | generators | Reg Γ | C | c_lb | B | 2-saturated (exact) |
|---|---|---:|---:|---:|---:|---|
| E1 y²=x³−16x+1 | (−4,1),(−2,5),(0,1) | 0.9309569259 | 3.82387 | 0.9310779 | 2.05110 | yes |
| E2 y²=x³−13x+4 | (−3,4),(−1,4),(0,2) | 1.3607004671 | 3.14759 | 1.0890146 | 1.96034 | yes |
| E3 y²=x³+14x+1 | (0,1),(1,4),(4,11) | 1.9816384270 | 3.69220 | 0.9819481 | 2.76300 | yes |
| E4 y²=x³+19x+16 | (1,6),(3,10),(28,150) | 4.5665500349 | 3.63181 | 1.3219445 | 2.68519 | yes |

- 2-saturation was **[re]checked with exact rational-root factorization**
  (`tooling/mw_saturation/two_exact.gp`). The older `two.gp` used
  `polrootsreal` whose `t_REAL` output cannot pass its `t_INT/t_FRAC` guard, so its
  “not in 2E(Q)” output was vacuous; do not cite `two.gp`. `two_exact.gp` checks
  all 7 nonzero mod-2 combinations per curve by exact factorization of the quartic.
- `sat.gp`'s reduction 2-saturation test also fails for E2–E4 on combos with a
  denominator divisible by the test prime (division-by-zero); it is superseded by
  `two_exact.gp`.
- B values have a thin margin: E2 B=1.96034 is only 1.98% below 2; E1 is 2.55%
  above 2. Any rigorous argument must show B<2 (E2) with certified enclosures.

## What is still needed before calling bases exact

1. **Rigorous height constants:** replace floating `ellheight` / `archbound`
   (`polroots` + float matrix) with Arb/interval enclosures; verify
   `B(E2) < 2` with explicit error bounds.
2. **Written p-adic M_p proof:** document the argument that
   gcd(δ1,δ2) | Res(δ1,δ2), exact M_p maxima, and Müller–Stumpe Thm 4.2
   hypotheses (arXiv:1807.04153).
3. **Independent review** of the final certificate script and values.
4. Then (and only then) update `.saturation` / add exact-regulator cells; the
   current grid saturation cells only claim finite bounds (B=10000/100000).

## Relation to grid / M1

If the above closes, this is the M1 exact Mordell–Weil basis + regulator
certificate for E1–E4, and the exact BSD quotient becomes 1 under BSD with no
index ambiguity. It remains curve-level and does not prove BSD.

## Update (2026-12-27): Arb certificate reproduced
`evidence/mw_saturation/m1_arb_cert.py` (python-flint 0.9.0 ball arithmetic, 300 bits) was rerun independently in a clean directory: 41 s, exit 0, and `m1_certificate.json` came out identical. Rigorous upper bounds: B(E1) < 2.0516, B(E2) < 1.9606, B(E3) < 2.7634, B(E4) < 2.6857. The E2 "thin margin" does not matter: the certificate uses n < B < 3, and n is odd by exact 2-saturation, so n = 1 for all four curves whether or not B < 2. Still needed before calling the bases exact: the written p-adic M_p argument, a check of the Müller–Stumpe Theorem 4.2 hypotheses (arXiv:1807.04153), and independent review.

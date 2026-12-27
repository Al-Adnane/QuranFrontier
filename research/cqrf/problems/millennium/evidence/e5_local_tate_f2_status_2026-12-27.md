# F2 local Tate-pairing certificate status for E5 (2026-12-27)

Status: partial exact F3-linear-algebra certificate; machine-bounded. BSD remains OPEN.

## What was computed

For E5 = 1862a1 at p = 2, 3, 7, 19 the direct local spans were expanded into explicit
F3 row bases in the coordinate spaces used by the direct Selmer implementation, together
with their annihilator computed by standard dot pairing. Full data:
`e5_local_tate_certificate_2026-12-27.json`.

| p | type | dim phi-space | dim phihat-space | dim W_phi | dim W_phihat | direct dimension sum ok | standard dot applicable |
|---:|---|---:|---:|---:|---:|---|---|
| 2 | inert | 2 | 1 | 1 | 0 | yes | no (different spaces) |
| 3 | ramified | 4 | 2 | 1 | 1 | yes | no (different spaces) |
| 7 | split | 2 | 2 | 1 | 1 | yes | yes |
| 19 | split | 2 | 2 | 2 | 0 | yes | yes |

The direct-script dimension-sum check holds at all four primes. The spans at p=2 and p=3
live in different coordinate dimensions (`h_phi=2, h_phihat=1` at p=2; `h_phi=4,
h_phihat=2` at p=3), reflecting the need to convert between
`H^1(Q_p,E[phi])` and `H^1(Q_p,E'[phihat])` bases (and wild local filtration at p=3).

## What failed / what remains for full F2

- The standard dot pairing in the direct implementation's coordinates is **not** the
  local Tate pairing: at p=7 the two one-dimensional spans are `[[1,0]]` and `[[1,0]]`,
  whose standard dot is `1 mod 3`, not zero. Therefore `span_hat = ann(span_phi)` does not
  hold in these coordinates at p=7, and is not meaningful as written at p=2 or p=3.
- To close F2 we still need:
  1. an explicit basis of `H^1(Q_p,E[phi])` vs `H^1(Q_p,E'[phihat])`;
  2. the local Tate pairing matrix between the two dual spaces (including the p=3
     ramified filtration and the real-place case);
  3. computation of the exact annihilator matrix and verification that the two image
     subspaces are exact orthogonal complements.
- The current certificate therefore proves the direct-script dimension-sum condition,
  not the full annihilator identity. This is an explicit failure mode for the proposed
  F2 module, not a proof of local completeness beyond the direct-script duality
  assumption.

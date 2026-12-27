# E5 direct local-image certificate (Gate I-2, 2026-12-27)

Status: machine-bounded internal certificate. BSD remains OPEN. This documents the
already-computed direct Selmer record for E5 (1862a1); it does not upgrade any claim to a
formal proof.

## Inputs and result

- Curve: 1862a1, Cremona model `[1,0,1,-75,242]`, T=(4,1), rank 2; the direct script uses
  the equivalent Tate normal form with T=(0,0).
- Script: `evidence/sha3_repro_2026-12-27/sel_phi_direct.py`, SHA-256
  `b936ae91c3514d7c49724ea8e3e6282260401f6ca4f38b15138499bedb2736ae`.
- Direct full-family record: `evidence/sha3_direct_selmer_full_2026-12-27/results.jsonl`
  (label `1862a1`), joined in `comparison.json` (all_match true).
- Direct result: `dim_sel_phi_direct = 2`, `dim_sel_phihat_direct = 1`,
  `excess_direct = 0`, `complete = true`, `global_alpha_norms_are_cubes = true`.

## Local certificate (K = Q(zeta_3) direct code)

`dim_W_phi` is the sampled span dimension on the E' side (phi-Kummer map);
`dim_W_phihat` is the sampled span on the E side (dual map); `duality_sum_ok` is the local
Tate-duality completeness test `dim_W_phi + dim_W_phihat == dim H^1(Q_p, Z/3)`.

| p | place | dim H^1(Q_p,Z/3) | dim W_phi | dim W_phihat | duality_sum_ok |
|---:|---|---:|---:|---:|---|
| 2 | inert | 1 | 1 | 0 | true |
| 3 | ramified | 2 | 1 | 1 | true |
| 7 | split | 2 | 1 | 1 | true |
| 19 | split | 2 | 2 | 0 | true |

The four dimensions match the previously hand-tabulated local image dimensions
`d_phi = 1,1,1,2` and `d_alpha = 0,1,1,0` at p=2,3,7,19. The direct record supplies local
span equality and a duality-sum completeness certificate at every prime in
S={2,3,7,19}, replacing the hand-argument in the grid cell `curveE5.sha_3`.

## What this does and does not establish

- It establishes, within the direct implementation, that the local spans at all four
  primes are exact because both dual sides attain the full local Tate-duality dimension.
- It still assumes PARI/GP 2.19.1, the sampled local points (with the direct script's
  precision screen), the direct implementation's global basis and the rank/generator
  input. It is not an independent formal proof of the local-completeness lemma; a referee
  may still ask for a line-by-line check of the local Tate-duality identity and precision
  bounds.
- It is a Gate I-2 evidence document, not a proof of Sha finiteness, `#Sha`, or BSD.
- The E5 direct check used `results.jsonl` (SHA-256 `da6eee87...` for the full 3,827-row
  file); the exact record is reproducible from the family input
  `evidence/sha3_family_2026-12-27/family_list.tsv`.

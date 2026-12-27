# Direct Selmer check and Sha side for the 10 rank-2 excess-2 controls (2026-12-27)

Status: machine-bounded local evidence; BSD remains OPEN. These are out-of-family
rank-2 calibration curves. The oracle used to select them is BSD-conditional; the
excess and group identifications below come from the direct Selmer computation,
conditional on PARI/GP, the explicit rank certificates, and the cited exact sequences.
Not a proof of Sha finiteness, `#Sha`, or BSD.

## Direct Selmer result

`../sha3_repro_2026-12-27/sel_phi_direct.py` (SHA-256 `b936ae91...`) run on all 10
control curves (input `controls.tsv`, output `results.jsonl`):

- 10 / 10 records `complete: true`;
- direct dimensions agree with the stored ratio-based blind descent on every curve:
  - 8 curves: `(dim Sel^phi, dim Sel^phihat) = (1, 4)`;
  - 2 curves (`r2_124_239`, `r2_159_449`): `(4, 1)`;
- every direct record has `excess_direct = 2`;
- every record passes `global_alpha_norms_are_cubes: true`.

This removes the Cassels-ratio step for these 10 curves; they are direct-Selmer verified
in addition to the 3,827-family full direct run.

## Which Sha side carries the excess

Using saturated E and E' bases (`rank2_sha_side.py`) and the two Kummer maps, the rational
point image dimensions are:

| label | `dim Sel^phi` | `dim Sel^phihat` | `dim E'/phiE` | `dim E/phihatE'` | `dim Sha(E)[phi]` | `dim Sha(E')[phihat]` | nonzero Sha group |
|---|---:|---:|---:|---:|---:|---:|---|
| r2_11_630 | 1 | 4 | 1 | 2 | 0 | 2 | `Sha(E')[3]` dim 2 |
| r2_16_546 | 1 | 4 | 1 | 2 | 0 | 2 | `Sha(E')[3]` dim 2 |
| r2_17_1932 | 1 | 4 | 1 | 2 | 0 | 2 | `Sha(E')[3]` dim 2 |
| r2_29_1610 | 1 | 4 | 1 | 2 | 0 | 2 | `Sha(E')[3]` dim 2 |
| r2_29_462 | 1 | 4 | 1 | 2 | 0 | 2 | `Sha(E')[3]` dim 2 |
| r2_38_1638 | 1 | 4 | 1 | 2 | 0 | 2 | `Sha(E')[3]` dim 2 |
| r2_47_1155 | 1 | 4 | 1 | 2 | 0 | 2 | `Sha(E')[3]` dim 2 |
| r2_73_1260 | 1 | 4 | 1 | 2 | 0 | 2 | `Sha(E')[3]` dim 2 |
| r2_124_239 | 4 | 1 | 2 | 1 | 2 | 0 | `Sha(E)[3]` dim 2 |
| r2_159_449 | 4 | 1 | 2 | 1 | 2 | 0 | `Sha(E)[3]` dim 2 |

All rows satisfy `dim E'/phiE + dim E/phihatE' = rank + 1 = 3`. In every row the exact
sequences
`0 -> Sha(E)[phi] -> Sha(E)[3] -> Sha(E')[phihat]` and
`0 -> Sha(E')[phihat] -> Sha(E')[3] -> Sha(E)[phi]`
force the displayed 3-torsion group to have dimension 2 when the other kernel vanishes;
thus each of the 10 curves has one of `Sha(E)[3]`, `Sha(E')[3]` isomorphic to
`(Z/3)^2` under the direct Selmer computation.

Evidence: `sha_side.jsonl`.

## Explicit Selmer classes (not yet torsor equations)

- For the 8 `Sha(E')[3]` curves, `sha_classes.jsonl` gives explicit exponent vectors and
  rational representatives in `Q(S,3)` outside the image of `E(Q)`. They represent
  nonzero classes in `Sha(E')[phihat]`.
- For the 2 `Sha(E)[3]` curves, `phi_side_classes.jsonl` gives explicit minus-part
  `K(S,3)` classes (K=Q(zeta_3)) outside the image of `E'(Q)`, representing nonzero
  classes in `Sha(E)[phi]`.
- These are explicit Selmer/cohomology classes. For `r2_11_630`, explicit locally
  soluble genus-1 torsors are now constructed in `sha3_cassels_tate_2026-12-27`
  and consolidated in `r2_11_630_WITNESS_NOTE_2026-12-27.md`; for the other nine
  curves, explicit torsor equations remain open.

## Caveats

- The rank-2 blind descent used the frozen pre-hardening ratio code; the direct check here
  matches it on all 10. The rank-2 oracle selection is BSD-conditional; the excess=2 and
  side determinations do not use analytic Sha, but do use the direct Selmer calculation.
- `r2_124_239` had a stalled mwrank 2-descent (`work/sage/verify_7.jsonl`); its rank is
  certified by PARI `ellrank` lower=upper=2 and the direct/Sage saturation checks.
- Under spec section 10 decision 7, this out-of-family rank-2 material was not inserted
  into the paper note pending owner approval.

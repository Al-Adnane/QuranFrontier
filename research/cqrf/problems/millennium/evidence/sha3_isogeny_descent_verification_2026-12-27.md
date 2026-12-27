# Verification addendum: 3-isogeny descent on 1862a1, 201042o1, 308691b1

Date: 2026-12-27. Independent rerun of
`tooling/sha3_isogeny_descent.py` (current working copy). No evidence file or
tracked source was modified. BSD remains OPEN.

## Main results reproduced

| curve | rank | Sel^φhat dim | Sel^φ dim | r+1 | excess | ∏_v c_v (incl. ∞) | torsion ratio | #Selφ/#Selφhat |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1862a1 (E5) | 2 | 1 | 2 | 3 | 0 | 1 | 3 | 3 |
| 201042o1 | 3 | 2 | 2 | 4 | 0 | 1/3 | 3 | 1 |
| 308691b1 | 3 | 2 | 2 | 4 | 0 | 1/3 | 3 | 1 |

For both rank-3 curves, `dim Sel_3 <= 2 + 2 = 4 = rank + dim E[3](Q)`,
while `0 -> E(Q)/3E(Q) -> Sel_3 -> Sha[3] -> 0` gives the reverse inequality;
hence `dim Sha[3] = 0`.

## Local c_v(φ) values

`c_v(φ) = |coker φ_v| / |E(Q_v)[φ]| = 3^(dim_phi_side - 1)`; the kernel has
size 3 at every place because `E(Q)[φ] = Z/3`.

| curve | places: c_v(φ) | product incl. ∞ |
|---|---|---:|
| 1862a1 | p=2:1, p=3:1, p=7:1, p=19:3 | 3 · (1/3) = 1 |
| 201042o1 | p=2:1, p=3:1, p=17:1/3, p=73:3 | 1 · (1/3) = 1/3 |
| 308691b1 | p=3:1, p=37:1/3, p=103:3 | 1 · (1/3) = 1/3 |

Here `c_∞ = 1/3` in all three cases (odd-degree φ is surjective on the real
circle and `E(R)[φ]` has size 3). The global Selmer-ratio formula is
`#Sel^φ/#Sel^φhat = (∏_v c_v) · |E(Q)[φ]|/|E'(Q)[φhat]|`; this matches the
dimension differences in the table above.

At p=3 the additive type-IV/Kodaira reduction of both rank-3 candidates still
gives local equal dims `dim_alpha = 1`, `dim_phi = 1`, hence `c_3(φ)=1`; no
local correction at 3 is needed in these examples. (The difference from E5 is
in the other finite places and the infinite factor, not at p=3.)

## Stored-field drift (non-substantive)

The current script added the diagnostic field `local_cassels_exp` after the
original JSONs were written. Fresh reruns differ from the stored JSONs only by
that field; all result fields are identical. Values: E5 `0`, 201042o1 `-1`,
308691b1 `-1`. Fresh digests under the current script:
`020e1ba39e591cf33f6143ec206c850f9a4262df361342344fa4aa951ddf1822` (E5),
`59a5d7d3b6e2fc99870397a5876a97278d570d6bda265f425d7c86a084c48c67` (201042),
`f36621a0998364351db36b9995a1f0011561efd8dc93f1404756d518c6945fe3` (308691).
The original evidence digests remain valid for the stored payloads; the memo's
cited script hash and the stored digests must not be treated as matching the
current script byte-for-byte.

## Controls and checks

- Five rank-0 `Sha_an = 9` controls (`ctrl_1638j3`, `ctrl_1953g3`,
  `ctrl_2366d1`, `ctrl_4914n1`, `ctrl_5514a2`) reproduce `excess = 2`;
  `ctrl_14a1` (`Sha_an = 1`) reproduces `excess = 0`. Their stored payloads
  likewise differ from fresh reruns only by `local_cassels_exp`.
- `research/cqrf/tests/test_sha3_isogeny_descent.py`: 6 passed.
**[RETRACTED 2026-12-27: the "fabricated" finding below is wrong. Sage 10.9 is installed off PATH; timed reruns reproduced every output exactly (`research/cqrf/problems/millennium/evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`). The files are restored at `evidence/sage_crosscheck_2026-12-27/`; the quarantine folder no longer exists. Caveat that stands: mwrank saturation is numerical, not interval-certified.]**

- Sage 10.9 cross-check (`evidence/sage_crosscheck_2026-12-27/`) confirms
  conductors, Tamagawa numbers, mwrank ranks, and analytic Sha = 1 for the
  three main curves. [Provenance note, RETRACTED 2026-12-27: this bullet was briefly struck as
  "fabricated"; that claim was a FALSE POSITIVE and is retracted — Sage 10.9 is installed at
  `~/Applications/SageMath-10-9.app/...` (not on PATH), the runs were real, and were re-verified
  byte-identically (`evidence/sage_rerun_2026-12-27/`). See memo 19 retraction section.]

## Caveats

- Local-image equality uses Schaefer's lemma (cited, not re-proved) plus
  deterministic p-adic sampling: the sampled spans meet the formula size at
  every bad prime. External review is still pending.
**[RETRACTED 2026-12-27: the "fabricated" finding below is wrong. Sage 10.9 is installed off PATH; timed reruns reproduced every output exactly (`research/cqrf/problems/millennium/evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`). The files are restored at `evidence/sage_crosscheck_2026-12-27/`; the quarantine folder no longer exists. Caveat that stands: mwrank saturation is numerical, not interval-certified.]**

- Ranks are machine-bounded (PARI `ellrank` for the three named curves). [Provenance note, RETRACTED 2026-12-27: the Sage/mwrank cross-check and `p3_check` Sage outputs are REAL — Sage 10.9 is installed off PATH at `~/Applications/SageMath-10-9.app/Contents/Frameworks/Sage.framework/Versions/10.9/local/bin/sage`, and timed reruns reproduced the outputs byte-identically (`evidence/sage_rerun_2026-12-27/`). An earlier note here claimed they were "quarantined because Sage is not installed"; that was a false positive, retracted (memo 19).]
- `tooling/sha3_n308691_descent.py` is an abandoned draft with an incorrect
  `h(37)=h(103)=3`; for p ≠ 3 with p ≡ 1 (mod 3), `U_1/(U_1)^3 = 0`, so
  `dim Q_p*/(Q_p*)^3 = 2` (valuation + residue μ-coordinate). Use
  `sha3_isogeny_descent.py`, which uses `hdim(p)=2` there.
- No claim about Sha finiteness beyond the shown 3-primary part, no claim about
  `#Sha = 1`, and no BSD proof.


## CORRECTION (2026-12-27, later the same day): finding refuted

Sage 10.9 is installed at `~/Applications/SageMath-10-9.app` (not on PATH, so `which sage` is empty). Fresh timed reruns of the scripts reproduced these outputs exactly. See `evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`. The files here are genuine Sage output. Caveat that stands: mwrank saturation index 1 is floating-point, not interval-certified, so M1 in the strict sense stays open. Moving this folder back is left to the owner. [UPDATED 2026-12-27: done; the folder is restored at evidence/sage_crosscheck_2026-12-27/.]

# E5 Selmer review: pasted third-party verdict, checked against the script (2026-12-27)

Source: text pasted into the session by the owner. The author is not identified on file. It is treated as a second opinion, not as the external review that M4 requires.

## The verdict as pasted (summary)

- (1) Local images at 2 and 3: valid, with an argument. At p = 2, v2(y) = 0 mod 3 and all 2-adic units are cubes, so the image is trivial. At p = 3, v3(y) = 0 mod 3 and alpha(T) = 1/7 = 4 mod 9 is a non-cube unit, so the image is exactly the unit classes. Same method gives <7> at 7 and trivial at 19 (asserted, no detail).
- (2) Orientation: dim Sel^phi - dim Sel^phihat = 1 + dim Sha(E)[3] given the global indices, so the ratio must come from the local formula. The reviewer reports verifying the local dimensions: phihat side 0, 1, 1, 0 and phi side 1, 1, 1, 2 at p = 2, 3, 7, 19. Caution: mu_3 lies in Q_7 and Q_19, and dropping those terms shifts the ratio by 3^2 and flips the result. Opening line says (2) "could not confirm independently"; the body says the local inputs were verified. Read as: local inputs checked, ratio formula itself not re-derived.
- (3) Exact sequence and torsion: consistent. E'(Q)[phihat] = 0; E(Q)[3] = <T>; 9 x 3 = 27 = |E(Q)/3E(Q)|.
- (4) No hidden 3-torsion locally at 2, 7, 19.
- Saturation of P1, P2, S1, S2 is not implied by the descent.

## Check against `tooling/sha3_e5_selmer.py`, `_selmer_ratio` (lines 221-241)

| p | h = dim Q_p*/Q_p*^3 | d_alpha (phihat side) | d_phi = h - d_alpha | review phi side | c_v exponent |
|---|---|---|---|---|---|
| 2 | 1 | 0 | 1 | 1 | 0 |
| 3 | 2 | 1 | 1 | 1 | 0 |
| 7 | 2 | 1 | 1 | 1 | 0 |
| 19 | 2 | 0 | 2 | 2 | 1 |

- The mu_3 terms the reviewer warns about are included: h = 2 at 7 and 19.
- Local sum 1, infinity -1, torsion ratio +1: dim Sel^phi - dim Sel^phihat = 1, so dim Sel^phi = 2. Matches the reviewer.
- The infinity factor assumes E'(R)/phi(E(R)) is trivial. Neither the script nor the review proves this in writing. Open item.

## Saturation is not load-bearing for Sha[3] = 0

Sel^phihat is computed from local conditions, and the ratio formula is local plus torsion. Then dim Sel_3 <= dim Sel^phi + dim Sel^phihat = 3, and dim E(Q)/3E(Q) = rank + dim E(Q)[3] = 2 + 1 = 3 needs only rank 2 and torsion Z/3, not a saturated basis. So Sha(E)[3] = 0 does not depend on saturation. Saturation matters only for the stated global indices |E'(Q)/phiE(Q)| = 9, which are a consistency check.

## Status after this

- Local images at 2 and 3: written argument now exists (from the review). At 7 and 19: still asserted, needs a written argument (spec step 1).
- Infinity factor: needs a written argument.
- External review (M4): still pending. This pasted verdict does not replace it.
- Grid cells `curveE5.selmer_phi`, `selmer_phihat`: unchanged (UNMODELED). BSD remains OPEN.

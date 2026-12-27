# F2 module — Local Kummer / Tate-pairing annihilators

Status: partial certificate; not complete; BSD remains OPEN.

Contract:
- For every bad prime and 3, compute explicit bases of local Kummer images in
  H^1(Q_v,E[phi]) and H^1(Q_v,E'[phat]) over F3.
- Certify the nondegenerate local Tate pairing matrix and that the two images are
  exact orthogonal complements.
- Require certified local Kodaira/Tamagawa data; no floating-point thresholds.

Current state (E5, p=2,3,7,19):
- explicit F3 span bases and direct-script dimension sums exist;
- local dimension-sum check passes at all four primes;
- direct-script coordinates use different local spaces at inert p=2 and ramified p=3
  (dimensions 2 vs 1, 4 vs 2), and the standard dot product is not the local Tate
  pairing (p=7 counterexample: both spans [1,0], dot = 1); therefore the exact
  annihilator module is not yet closed.

Next work:
1. Choose explicit bases for H^1(Q_v,E[phi]) and H^1(Q_v,E'[phat]).
2. Implement the local Tate pairing including p=3 ramified filtration and the real place.
3. Verify annihilator equality, then run controls.

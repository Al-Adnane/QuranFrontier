> **SUPERSEDED (2026-12-27):** This file records the early torsor/local-solubility
> and CT-not-computed status. The Cassels-Tate pairing was subsequently computed in
> `sha3_cassels_tate_pairing_2026-12-27/RESULT.md` (rank 2 on `<7,5>`), and explicit
> torsors are complete for all 17 rank-2 positives. Use that folder and
> `TORSOR_CONSOLIDATION_2026-12-27.md` as current.

# Cassels-Tate pairing on r2_11_630 (2026-12-27): NOT COMPUTED

Status: no Cassels-Tate value was computed. No pairing code exists in this folder, so there is nothing to test for alternation or bilinearity, and no control case was run. BSD remains OPEN; analytic Sha is BSD-conditional.

## What was computed and verified (PARI 2.19.1 / Sage 10.9; raw outputs saved)
1. Jacobian (`jac_check.sage` -> `jac_check.out`). The cubic aX^3+bY^3+cZ^3 = 11XYZ with abc = 630 has Jacobian j-invariant equal to j(E'), not j(E). Checked with the trivial-class cubic (1,1,630), which has the rational point (1:-1:0), via Sage EllipticCurve_from_cubic. E' = [1,0,0,-31490,-3203730], conductor 3292590, is the 3-isogenous curve (Sage isogeny with kernel x). So the cubics (7,1,90) and (5,1,126) are E'-torsors. The Jacobian was checked on the trivial class, and it depends only on abc and d, so it holds for the two nontrivial classes.
2. Local solubility (`torsor_check.gp`, `torsor_check2.gp` -> `.out`). Smooth F_p-points were found and Hensel-lifted to p^12 for both cubics at p = 2, 3, 5, 7. At p = 15679 a smooth F_p point was found for both: (1:0:272) and (1:0:67). The p = 15679 point is the first full check; earlier files called it heuristic. Infinity: odd-degree cubic, so real points exist. disc(E') = -2*3^2*5*7*15679^3, so S = {2,3,5,7,15679} covers all bad primes of E'. For primes outside S the Hasse-Weil bound plus Hensel is the argument, assuming the cubic's own bad primes lie in S. This was not checked against the cubic's discriminant, only against disc(E'). Together with the earlier independence check (`../sha3_rank2_controls_2026-12-27/direct_selmer/r2_11_630_image_check.json`), this gives two explicit everywhere-locally-soluble E'-torsors, independent mod the image of E(Q).
3. `ellisomat`: the isogeny class has two curves, [E, E'] (matrix [1,3;3,1]), so no cyclic 9-isogeny exists. A Selmer group for an isogeny of degree 9 cannot be used as a shortcut.

## Derivation (unverified; not a computation)
Notation: phi: E -> E' with kernel <T>, phihat: E' -> E. For classes a, b in Sel^phihat(E') inside Q*/Q*^3, the Cassels-Tate pairing on Sha(E')[phihat] should reduce to a sum of local terms:

    <a,b> = sum_v < gamma_v , Q_v^(b) >_Tate

- gamma is any global class in H^1(Q,E[3]) with phi_* gamma = beta_a. Such a gamma exists because the obstruction lies in H^2(Q,Z/3), which is detected locally (Sha^2(Z/3) = Sha^1(mu_3)^dual = 0) and vanishes locally since a is locally a point class.
- Q_v^(b) is a point of E(Q_v) with phihat-Kummer image equal to beta_b at v.
- The sum should not depend on the choice of gamma, by global reciprocity.
- The term at v should also equal the cubic Hilbert pairing (beta_b, theta_v), where theta_v is the Z/3-character defined by iota(theta_v) = gamma_v - delta_3(P_v).

Over K = Q(zeta_3) the E[3]-cocycle is (f, beta~) with df = c U beta~. Here c is the Kummer character of the extension class m of E[3], and Q is recovered from K via <a,b>_Q = 2 <a,b>_K. To make this computable you need three things: an explicit lift gamma obtained by solving a norm equation for K(cuberoot m)/K; the local cocycles of delta_3(P_v) at v in {2,3,5,7,15679}, including the wild prime 3; and local reciprocity maps. None of these is implemented. Magma has this (Fisher's CasselsTatePairing), and it is not obtainable.

## Why it was not completed
The missing piece is explicit 3-division-field cocycle arithmetic at 5 places, including the wild prime 3. Writing it from scratch with no verified control case would give an unverifiable number, which the honesty rules forbid. A deliberately wrong output would be worse than none.

## Corrections to earlier material (read as observations, nothing was edited)
- `r2_11_630_cassels_tame_2026-12-27.md` already states the tame symbol is not a CT pairing; `OUTBOX/cassels_tate.gp` still labels it "Cassels-Tate pairing". It should not be cited.
- `OUTBOX/test_c_cassels_audit.md` says dim Sha(E)[phi] = dim Sha(E')[phihat] "by Cassels-Tate", so excess = 2 dim Sha(E)[phi]. This conflicts with the rank-2 table, where (a,b) = (0,2) with a+b = 2. The correct relation is excess = a+b, so the earlier line should be fixed.
- For r2_11_630 the structure is Sha(E')[3] = Sha(E')[phihat] = (Z/3)^2. Whether Sha(E)[3] = 0 is not decided by the descent. (Z/3)^2 for Sha(E')[3] gives <a,b> != 0 for the independent classes 7 and 5 if Sha(E')[3^inf] is finite. That prediction rests on finiteness and is not a result.

## Files
`torsor_check.gp/.out`, `torsor_check2.gp/.out`, `jac_check.sage/.out`, `DOWNLOADS.md`, `SHA256SUMS`.

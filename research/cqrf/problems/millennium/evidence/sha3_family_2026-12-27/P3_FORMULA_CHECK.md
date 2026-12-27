# Per-prime check of the Schaefer-formula inputs at p = 3 (2026-12-27)

Scope: the three named curves (1862a1, 201042o1, 308691b1) and all 3827 family curves.
Status: machine-bounded; two independent implementations agree on every input. External review still pending. BSD remains OPEN.

## 1. The formula and its inputs at 3

For phihat : E' -> E (kernel mu_3), Schaefer's lemma over Q_3 gives

  #E(Q_3)/phihat E'(Q_3) = ||phihat'(0)||_3^-1 * #E'(Q_3)[phihat] * c_3(E)/c_3(E'),

with phihat'(0) computed on Neron (minimal-model) invariant differentials. At p = 3:
- #E'(Q_3)[phihat] = #mu_3(Q_3) = 1, since Q_3 contains no primitive cube root of 1.
- phi o phihat = [3], so phi'(0) phihat'(0) = 3 and ||phihat'(0)||_3^-1 = 3^(1 - v3(phi'(0)_N)).

Hence
  dim alpha(E(Q_3)) = v3(c_3(E)/c_3(E')) + 1 - v3(phi'(0)_N).
The descent script writes the last term as 1 + v3(u_E) - v3(u_E'), where u is the scaling from its working model to a minimal model (`ellglobalred`) and phi'(0) = 1 on the Velu working models. The two forms are equal because phi'(0)_N = phi'(0)_model * u_E'/u_E.

Inputs to check per curve: (a) c_3(E), (b) c_3(E'), (c) v3(phi'(0)_N), (d) the resulting dimension, (e) that explicit 3-adic points realise that many classes.

## 2. How each input was checked

| input | implementation 1 (descent script, PARI/GP 2.19.1) | implementation 2 (Sage 10.9, `p3_check/p3_check.sage`) |
|---|---|---|
| c_3(E), c_3(E') | `elllocalred` on the Tate-form model and on the Velu quotient | `tamagawa_number(3)` on the Cremona model and on a minimal model of `E.isogeny(T).codomain()` |
| v3(phi'(0)_N) | from u_E, u_E' (`ellglobalred`), assuming the Velu normalisation phi'(0) = 1 | `scaling_factor()` of (isomorphism to minimal model) o (Velu isogeny on the minimal Cremona model): phi'(0) on Neron differentials directly |
| dim alpha at 3 | formula value, and the F_3-span of classes of y(P) over sampled 3-adic points (x = a/3^(2k), x = a 3^j, precision O(3^24)) plus global generators | formula value from Sage's inputs |

Unit classes at 3: a 3-adic unit is a cube iff it is = +-1 mod 9, so Q_3*/Q_3*^3 has F_3-basis (valuation mod 3, class of u mod 9 in (Z/9)*/{+-1}); the script uses exactly this.

## 3. Result over the family (`p3_check/p3_comparison.json`)

- 3827 / 3827 curves: Sage's predicted dimension = the script's formula dimension = the sampled span dimension. 0 mismatches.
- Tamagawa numbers at 3: 0 mismatches between PARI and Sage.
- Scaling term: 0 mismatches between 1 + v3(u_E) - v3(u_E') (PARI) and 1 - v3(phi'(0)_N) (Sage).
- phi'(0) on Neron differentials: 1 for 3105 curves, 3 for 722 curves.

41 local types occur. Within each type, dim alpha at 3 is constant. Two contrasts, corrected after review:
- v3(N) = 4, Kodaira (IV, IV*): c_3 = 3/3 gives dim 1 (100 curves); c_3 = 3/1 gives dim 2 (77 curves). Here phi'(0)_N = 1 in both groups; the difference is the Tamagawa ratio.
- v3(N) = 3, c_3 = 3/1 in both: (IV, II) has phi'(0)_N = 3 and dim 1 (99 curves); (IV*, II*) has phi'(0)_N = 1 and dim 2 (157 curves). Here the difference is the scaling term.
This is the formula at work on the types that occur; it is an observation, not a new theorem.

## 4. The three named curves, prime by prime at 3

| curve | reduction at 3 (E / E') | c_3(E) / c_3(E') | v3(phi'(0)_N) | formula: v3(c ratio) + 1 - v3(phi'(0)) | sampled span |
|---|---|---|---|---|---|
| 1862a1 | good / good | 1 / 1 | 0 | 0 + 1 - 0 = 1 | 3 classes (dim 1): units mod 9 classes |
| 201042o1 | IV / IV* | 3 / 3 | 0 | 0 + 1 - 0 = 1 | 3 classes (dim 1) |
| 308691b1 | IV / IV* | 3 / 3 | 0 | 0 + 1 - 0 = 1 | 3 classes (dim 1) |

For 1862a1 the reviewer's hand argument gives the same: v3(y) = 0 mod 3 on E(Q_3), and alpha(T) = 1/7 = 4 mod 9 is a non-cube unit, so the image is exactly the unit classes.

## 5. What remains cited, not proved here
- Schaefer's lemma itself (coker formula over local fields).
- Correctness of Tamagawa numbers from Tate's algorithm in PARI and Sage (two implementations agree).
- Finite p-adic precision: classes depend only on valuation mod 3 and the unit mod 9, far inside O(3^24).

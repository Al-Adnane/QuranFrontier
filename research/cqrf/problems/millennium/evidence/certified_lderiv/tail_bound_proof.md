# Hand derivation of the tail bound for the certified L'''(E,1) computation

Date: 2026-12-27. Scope: the tail bound used in the G4 run (script `tooling/certified_lderiv_g4.py`) and, for the same formula, the G1-G3 builder (`tooling/certified_lderiv.py`). Parameters: r = 0.3, R = 0.95, N_nodes = 260, precision 288 bits, tail target 10^-72.

Status labels used below:
- PROVED-BY-HAND: argument written out here.
- CITED: a standard theorem, with source.
- CHECKED-NUMERICALLY-ONLY: a numerical check, not a proof and not a machine-verified enclosure.

Nothing here is machine-proved.

## 0. Conventions taken from the code (checked, not assumed)

- Completed L-function: Lambda(s) = N^{s/2} (2 pi)^{-s} Gamma(s) L(E,s). Set G(s) = N^{s/2}(2 pi)^{-s} Gamma(s), so L = Lambda / G. Code: `G(z) = (z*lnN/2).exp() * (-(z*ln2pi)).exp() * z.gamma()`. Matches.
- c = 2 pi / sqrt(N). Code: `c = arb.pi()*2/arb(N).sqrt()`. Matches.
- AFE, as coded in `Lam(z)`: Lambda(z) = sum_{n<=M} a_n [ (cn)^{-z} Gamma(z, cn) + eps (cn)^{z-2} Gamma(2-z, cn) ]. Code: `P1 = exp(-z*lx)` (= (cn)^{-z}), `G1 = gamma_upper(z, cn)`, `P2 = exp((z-2)*lx)` (= (cn)^{z-2}), `G2 = gamma_upper(2-z, cn)`. Matches. Here Gamma(a, x) is the upper incomplete gamma function.
- eps is taken from PARI `ellrootno` (value -1 for all four curves).
- Tail constant: T_Lambda(M) = (8/c) e^{-c(M+1)} / (1 - e^{-c}). Code: `T_lam(M) = 8/c * exp(-c(M+1)) / (1 - exp(-c))`. Matches `tail_bound` in the G1-G3 builder.
- M is the smallest integer with T_L(M) := T_Lambda(M)/m_G below 10^-72, where m_G = 0.99 * min_box |Gamma| * N^{0.025} (2 pi)^{-1.95} (see step 9).
- L'''(1) is the raw third derivative: L'''(1) = 3! c_3, with c_3 the third Taylor coefficient at 1.

## 1. Approximate functional equation (the identity used)

For E/Q of conductor N with root number eps, Lambda(s) extends to an entire function with Lambda(s) = eps Lambda(2-s). Its Mellin representation is Lambda(s) = int_0^inf F(t) t^{s-1} dt, with F(t) = sum_n a_n e^{-cnt}. Splitting at t = 1 and substituting t -> 1/t on (0,1) gives the AFE in step 0 above.

- Modularity of E (Wiles, Taylor-Wiles; Breuil-Conrad-Diamond-Taylor): CITED.
- The Mellin splitting and the substitution: PROVED-BY-HAND (standard).
- The value eps = -1: CHECKED-NUMERICALLY-ONLY (PARI `ellrootno`). G1 agreement with PARI `lfun` at two points is numerical support only, not a derivation.

## 2. Steps of the tail bound

**S1. Coefficient size, |a_n| <= d(n) sqrt(n).**
- For a prime p not dividing N: |a_p| <= 2 sqrt(p). CITED (Hasse 1933; Silverman, AEC, reduction/Hasse theorem). Deligne is not needed for elliptic curves.
- For p dividing N: |a_p| <= 1 (a_p in {0, +1, -1}). CITED (Silverman, AEC, reduction types).
- For good p: a_{p^k} from the Hecke recursion a_{p^{k+1}} = a_p a_{p^k} - p a_{p^{k-1}}. Writing a_p = alpha + beta with alpha beta = p and |alpha| = |beta| = sqrt(p) gives a_{p^k} = sum_{i=0}^k alpha^i beta^{k-i}, so |a_{p^k}| <= (k+1) p^{k/2}. PROVED-BY-HAND from Hasse.
- Multiplicativity a_{mn} = a_m a_n for coprime m, n: CITED (Hecke theory; Koblitz, Introduction to Elliptic Curves and Modular Forms).
- Combining, |a_n| <= prod (k+1) p^{k/2} = d(n) sqrt(n): PROVED-BY-HAND.
- Scope: this holds for every n, by the theorem. The code checks it only for n <= M (up to 15106) with 0 violations: CHECKED-NUMERICALLY-ONLY for that range. The tail sum over n > M uses the theorem, not a check.

**S2. d(n) <= 2 sqrt(n).** PROVED-BY-HAND: divisors pair up as (d, n/d); at most floor(sqrt n) pairs have d < sqrt n, so d(n) <= 2 sqrt(n). Numerical check for n < 2000: CHECKED-NUMERICALLY-ONLY, no violations.

**S3. |a_n| <= 2n.** From S1 and S2: |a_n| <= d(n) sqrt(n) <= 2 sqrt(n) sqrt(n) = 2n. PROVED-BY-HAND.

**S4. Modulus of the incomplete gamma function.** For real x > 0 and complex z with sigma = Re z: |Gamma(z, x)| = |int_x^inf t^{z-1} e^{-t} dt| <= int_x^inf t^{sigma-1} e^{-t} dt = Gamma(sigma, x). PROVED-BY-HAND (triangle inequality under the integral, |t^{z-1}| = t^{sigma-1}).

**S5. Gamma(a, x) <= 2 x^{a-1} e^{-x} for a in [0,2], x >= 1.** Proof.
- Substitute t = x + u: Gamma(a, x) = e^{-x} int_0^inf (x+u)^{a-1} e^{-u} du.
- Case a in [0,1]: exponent a-1 <= 0, so (x+u)^{a-1} <= x^{a-1}. Hence Gamma(a,x) <= x^{a-1} e^{-x}.
- Case a in [1,2]: (x+u)^{a-1} = x^{a-1}(1+u/x)^{a-1} and, for p = a-1 in [0,1], (1+y)^p <= 1 + p y (Bernoulli). So (x+u)^{a-1} <= x^{a-1}(1 + u/x). Integrating against e^{-u}: Gamma(a,x) <= x^{a-1} e^{-x} (1 + 1/x) <= 2 x^{a-1} e^{-x}, using x >= 1.
- PROVED-BY-HAND.
- Remark: the constant 2 is needed for a > 1. The form x^{a-1}e^{-x} (no constant) fails for a = 2, x = 1 (Gamma(2,1) = 2/e, while 1 * e^{-1} is smaller). The bound is sharp at a = 2, x = 1 (ratio exactly 1).
- Numerical grid check (a in [0,2], x in [1,41]): no violations, max ratio 1: CHECKED-NUMERICALLY-ONLY.
- Applied only for n > M, where x = cn >= c(M+1) is about 180, so x >= 1 holds.

**S6. One AFE term, tail part.** For n > M and z with sigma in [0.05, 1.95] (the disk |z-1| <= 0.95 lies in this strip, and sigma in [0,2] is what S5 needs):
- |(cn)^{-z}| = (cn)^{-sigma}, and |(cn)^{z-2}| = (cn)^{sigma-2} (eps = +-1 has modulus 1).
- By S4 and S5: (cn)^{-sigma} Gamma(sigma, cn) <= (cn)^{-sigma} 2 (cn)^{sigma-1} e^{-cn} = 2 e^{-cn}/(cn).
- Also (cn)^{sigma-2} Gamma(2-sigma, cn) <= (cn)^{sigma-2} 2 (cn)^{1-sigma} e^{-cn} = 2 e^{-cn}/(cn).
- So each term is at most 4 |a_n| e^{-cn}/(cn), and by S3 at most 8 e^{-cn}/c. The bound is uniform in z on the strip. PROVED-BY-HAND.

**S7. Geometric sum.** Sum over n >= M+1 of 8 e^{-cn}/c = (8/c) e^{-c(M+1)} / (1 - e^{-c}) = T_Lambda(M). PROVED-BY-HAND.

So |Lambda(z) - Lambda_M(z)| <= T_Lambda(M) for all z in the strip. This is the constant `Eb` added to Lambda in the code.

**S8. Lower bound on |G| on the disk.** |G(z)| = N^{sigma/2} (2 pi)^{-sigma} |Gamma(z)|, exactly. For sigma in [0.05, 1.95]: N^{sigma/2} >= N^{0.025} and (2 pi)^{-sigma} >= (2 pi)^{-1.95}. So |G(z)| >= N^{0.025}(2 pi)^{-1.95} min|Gamma| on the box. The modulus formula: PROVED-BY-HAND.
- The minimum of |Gamma| over [0.05,1.95] x [-0.95,0.95]: computed by float grid cells with a 0.99 factor (code). The G4 summary states this is a judgement, not a pure Arb bound: CHECKED-NUMERICALLY-ONLY.
- The bound is very loose. For curve 0 the receipt gives m_G = 0.01237. A 61 x 61 grid over the closed disk gives min |G| about 2.97 (mpmath, CHECKED-NUMERICALLY-ONLY). The loss is about a factor 240. This is safe, but it makes M larger than needed.

**S9. Tail in L-scale over the disk.** L = Lambda/G, so |L(z) - L_M(z)| <= T_Lambda(M) / |G(z)| <= T_Lambda(M)/m_G =: T_L(M). PROVED-BY-HAND. Numerical values (recomputed with mpmath from the receipt M):

| Curve | N | M | T_Lambda(M) | T_L (receipt) | T_L margin to 1e-72 |
|---|---|---|---|---|---|
| 0 | 65428 | 7314 | 1.235e-74 | 9.980e-73 | 0.2 % |
| 1 | 66848 | 7394 | 1.230e-74 | 9.934e-73 | 0.7 % |
| 2 | 88024 | 8498 | 1.223e-74 | 9.815e-73 | 1.9 % |
| 3 | 274784 | 15106 | 1.282e-74 | 9.995e-73 | 0.05 % |

So T_L is about 1.0e-72 (just under the target), not about 1e-73 as the G4 summary and the request state. The formula reproduces the receipt values exactly. CHECKED-NUMERICALLY-ONLY.

**S10. Cauchy integral and trapezoid.** c_3 = (1/2 pi i) oint L(z)/(z-1)^4 dz over |z-1| = r equals (1/2 pi) int_0^{2 pi} L(1 + r e^{i theta}) r^{-3} e^{-3 i theta} d theta. The trapezoid with N_nodes equally spaced nodes gives c~_3. L is entire (from modularity), so the trapezoid error is pure aliasing. PROVED-BY-HAND.
- Aliasing: the Taylor coefficients satisfy |c_m| <= M_R R^{-m} on |z-1| <= R. Then |c~_3 - c_3| <= M_R R^{-3} q/(1-q), with q = (r/R)^{N_nodes}. For L''' = 6 c_3 this gives the code's `alias = 6 M_R R^{-3} q/(1-q)`. PROVED-BY-HAND (argument in G4 summary item (c)).
- M_R = sup bound of |L| on the closed disk, from the box formula in the code. Its value (about 6e11) is a crude upper bound. Numerically: q = 6.9e-131, aliasing about 3.0e-118. CHECKED-NUMERICALLY-ONLY for the numbers.

**S11. Tail contribution to L''' (what the code actually uses).** The code adds the constant ball `Eb` to Lambda and then divides by the arb value of G at each node, so the node error is T_Lambda/|G(z_j)|, not T_L. The contribution to L''' is then at most
  6 r^{-3} (1/N_nodes) sum_j T_Lambda / |G(z_j)|.
PROVED-BY-HAND (triangle inequality).
- Node values (mpmath, 260 nodes on |z-1| = 0.3): min |G(z_j)| about 17.4 (curve 0), and the result is 8.3e-74 (curve 0), 8.1e-74 (curve 1), 7.2e-74 (curve 2), 4.6e-74 (curve 3). CHECKED-NUMERICALLY-ONLY.
- The receipt ball radius for L''' is about 1.4e-73 (curve 0). The tail part alone is about 8e-74; the rest comes from other arb enclosures, which I did not split out.
- Warning: the naive worst case 6 r^{-3} T_L(M) = 222 T_L is about 2.2e-70. That does not meet 1e-72. The 1e-72 target is met for the L''' ball only because the node-by-node evaluation uses the actual |G(z_j)|, which is far from m_G on the circle.

**S12. Final tail bound.** Total L''' error from the tail and aliasing: at most 6 r^{-3}(1/N) sum_j T_Lambda/|G(z_j)| + 6 M_R R^{-3} q/(1-q), about 8e-74 + 3e-118. Against the target 1e-72 (the L-scale statement in S9 meets it directly). All of this is conditional on the AFE identity (step 1), which uses modularity.

## 3. Steps that depend on Hecke/Deligne beyond the checked range

- The bound |a_n| <= 2n is used for every n > M (M is 7314 to 15106). For n > M it rests on S1, which rests on Hasse, Hecke multiplicativity and the Hecke recursion (CITED). Deligne is not needed for weight 2.
- The code checks coefficients only up to M. The n > M part is a theorem, not a computation.
- Bad primes: a_p for p dividing N is taken from PARI `ellan`. Its bound |a_p| <= 1 is CITED; the values are not independently checked.

## 4. Status summary

| Step | Status |
|---|---|
| AFE identity, modularity | CITED (Wiles, BCDT; Silverman, Koblitz) |
| Mellin split of AFE | PROVED-BY-HAND |
| eps = -1 | CHECKED-NUMERICALLY-ONLY (PARI) |
| Hasse bound for good p | CITED (Hasse; Silverman AEC) |
| Bad primes |a_p| <= 1 | CITED |
| Hecke recursion, multiplicativity | CITED (Hecke; Koblitz) |
| prime powers, |a_n| <= d(n) sqrt(n) | PROVED-BY-HAND |
| d(n) <= 2 sqrt(n) | PROVED-BY-HAND (numerics for n < 2000 agree) |
| |a_n| <= 2n | PROVED-BY-HAND |
| |Gamma(z,x)| <= Gamma(sigma,x) | PROVED-BY-HAND |
| Gamma(a,x) <= 2 x^{a-1} e^{-x} | PROVED-BY-HAND (grid check agrees) |
| Per-term bound and geometric sum, T_Lambda | PROVED-BY-HAND |
| |G| lower bound formula | PROVED-BY-HAND |
| min over box of |Gamma| (m_G) | CHECKED-NUMERICALLY-ONLY (float cells, 0.99 factor) |
| T_L values in receipts | CHECKED-NUMERICALLY-ONLY (recomputed, match) |
| Trapezoid and aliasing | PROVED-BY-HAND (numbers CHECKED-NUMERICALLY-ONLY) |
| Node-by-node tail in L''' | PROVED-BY-HAND (values CHECKED-NUMERICALLY-ONLY) |

## 5. Points for the owner

1. The T_L values are about 1.0e-72, just under the target. Margins are 0.05 % to 1.9 %. The G4 summary's "about 1e-73" is off by roughly a factor 10.
2. m_G is loose by about a factor 240, so M is larger than necessary. This is safe, not wrong.
3. The 1e-72 target holds for the L''' ball only through node-by-node evaluation. The naive worst case is about 2e-70.
4. Nothing here is machine-proved. No receipt emits CERTIFIED_NONVANISHING.

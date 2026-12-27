# 02 — φ-descent / Sel^φ for the rank-3 BSD candidate (Agent 2, Phase 2 Track 2A) — REDO

**Status: the prior attempt's single blocker is REMOVED.** This session derives and
*verifies* the explicit degree-3 isogeny φ: E → E₂ as rational functions (the exact missing
formula the killed attempt reported). With φ in hand the φ̂-descent coverings C_d and the
Q*/Q*³ Selmer box are now *mechanical*; the per-d local-solubility table is the remaining
step and is NOT yet computed here, so **no Selmer box / dim_F3 bound is claimed**. No Sha[3]
or Cassels–Tate statement is made.

Every number below comes from a run recorded in the Appendix (PARI/GP at
`/opt/homebrew/bin/gp`, python3.14 + sympy; scripts under
`/private/var/folders/7w/vjsfclmj3s7drbt7x9bcm_6c0000gn/T/opencode/bsd02/`).

---

## 0. The candidate (re-verified)

E: y² − 7xy + 7y = x³, a-invariants [a₁,a₂,a₃,a₄,a₆] = [−7,0,7,0,0].

| invariant | value | source |
|---|---|---|
| c₄, c₆ | 3577, −214669 | `t3.gp` |
| Δ(E) | −182476 = −2²·7⁴·19 | `t3.gp` |
| j(E) | −19061833/76 | `t3.gp` |
| conductor | 1862 = 2·7·19 | `ellglobalred` |
| root number | +1 | `ellrootno` |
| torsion | Z/3 = ⟨(0,0)⟩, 3·(0,0)=O | `elltors`, `verify_phi.gp` |
| rank / basis | 2 / [(−14,−49), (−7,−7)] | `ellrank` |
| 3-division polynomial | x·(3x³+49x²−147x+147) | (prior `a3.gp`) |

j(E) ∉ Z is **not** an error (a rational j-invariant need not be a rational integer). This
matters only for the CM remark in §2.

## 1. DATA ERROR (re-confirmed): the prompt's "E′" is isomorphic to E, not the 3-isogeny target

The prompt's E′: y² = x³ − (3577/48)x + 214669/864 (from `ellisomat(E,3,0)`) has
c₄=3577, c₆=−214669, Δ=−182476, j=−19061833/76 — **identical to E** (`t3.gp`). Explicit
isomorphism, verified point-by-point in PARI (`t5.gp`, exit 0):

  E → E′:  (x,y) ↦ (X,Y) = (x + 49/12,  y − (7x−7)/2).

It sends T=(0,0) ↦ (49/12, 7/2) (E′'s rational 3-torsion) and the rank basis
[(−14,−49),(−7,−7)] ↦ [(−119/12, 7/2), (−35/12, 21)]. So `ellisomat` class 1 is the
**degree-1 (identity)** class; the prompt misread it as the 3-isogeny.

**The true degree-3 isogeny target** (`ellisomat` class 2) is

  **E₂: y² = x³ + (8183/48)x + 1128421/864**,

with c₄=−8183, c₆=−1128421, Δ=−1053981376=−2⁶·7⁴·19³, j=228215687/438976, conductor 1862,
root number +1, rank 2 / basis [(−35/12,28),(49/12,91/2)], **torsion trivial** (`t3.gp`,
`final_check.gp`). E₂'s trivial torsion is decisive in §2.

## 2. COHOMOLOGICAL CORRECTION (re-confirmed): the Q*/Q*³ box is the φ̂-descent

For φ: E → E₂ with kernel E[φ]=⟨T⟩=⟨(0,0)⟩ **rational**, E[φ] ≅ Z/3 with the *trivial*
G_Q-action, so H¹(Q,E[φ]) = Hom_cont(G_Q, Z/3) ≠ Q*/Q*³ (Q*/Q*³ ≅ H¹(Q,μ₃), cyclotomic
action; over Q, Z/3_triv ≇ μ₃). The Q*/Q*³ box therefore belongs to the **dual** isogeny
φ̂: E₂ → E, whose kernel E₂[φ̂] ≅ E[3]/⟨T⟩ ≅ μ₃ (proved in the prior session: the
non-⟨T⟩ 3-torsion has x-coords the roots of 3x³+49x²−147x+147, Galois group S3, discriminant
−41604528 = −3·3724², so the character on E[3]/⟨T⟩ is the cyclotomic ω). Hence

  H¹(Q, E₂[φ̂]) = H¹(Q, μ₃) = Q*/Q*³,  and the correct object is
  **Sel^{φ̂}(E₂/Q) ⊂ Q*/Q*³**, with S = {2, 7, 19, 3, ∞}.

(The prompt's "Sel^φ ⊂ Q*/Q*³" is really this φ̂-descent. The φ-descent with rational kernel
lives in Hom(G_Q,Z/3) and is untouched here.)

## 3. NEW THIS SESSION: the explicit verified isogeny φ: E → E₂

Work on the completed-square model E₁: Y² = X³ + (49/4)X² − (49/2)X + 49/4 (X=x,
Y=y−(7x−7)/2; verified Y²≡f(X) mod E, `verify_isog.py`). The kernel of φ on E₁ is
⟨(0,7/2)⟩. Translation-by-T orbit sums (τ_T = +T) give the invariant functions

  σ₁ = X + τ_T(X) + τ_T²(X) = (X³ − 49X + 49)/X²,
  S_y = Y + τ_T(Y) + τ_T²(Y) = Y·(X³ + 49X − 98)/X³,

and (σ₁, S_y) satisfies the **quotient** curve equation (solved identically, `velu3.py`):

  **E′ : v² = u³ + (49/4)u² + (441/2)u + 8281/4**,  with c₄=−8183, c₆=−1128421,
  Δ=−1053981376, j=228215687/438976 — **exactly E₂'s invariants**. Depressing E′
  (u ↦ u + 49/12) gives E₂. (The prior attempt's residual test failed only because it
  compared against E₂'s *depressed* equation instead of the quotient's own equation.)

**The isogeny φ: E → E₂** (composition E ≅ E₁ → E′ ≅ E₂), verified identically and
numerically:

  **φ(x,y) = ( u , v ),  u = (x³ − 49x + 49)/x² + 49/12 = (12x³+49x²−588x+588)/(12x²),**
  **v = (y − (7x−7)/2)·(x³ + 49x − 98)/x³ = (2y−7x+7)(x³+49x−98)/(2x³).**

Verification (all exit 0):
- *Target identity:* v² − (u³ + (8183/48)u + 1128421/864) ≡ 0 mod E (sympy, residual
  coefficients all 0, `verify_isog.py`).
- *Kernel:* φ(0,0) = φ(0,−7) = O_{E₂} (u has a double pole at x=0); 3·(0,0)=O on E, so
  ker φ ⊇ ⟨(0,0)⟩, and deg φ = 3 forces ker φ = ⟨(0,0)⟩ exactly.
- *Homomorphism* (PARI `verify_phi2.gp`): φ(−14,−49)=(−37/6, 9/2) ∈ E₂, φ(−7,−7)=(61/12,48) ∈ E₂;
  φ(P+Q)=φ(P)+φ(Q) for P=(−14,−49),Q=(−7,−7) (both = (14431/900, −304912/3375)); φ(2P)=2φ(P),
  φ(2Q)=2φ(Q). ✓
- *Covering consistency:* for R=(x_r,y_r) ∈ E₂(Q), the fiber φ^{-1}(R) is cut by the cubic
  12x³+(49−12x_r)x²−588x+588 = 0, whose discriminant is 4704·(864x_r³+147294x_r+1128421)
  = 4704·864·y_r² (using E₂'s equation), `cover.py` — a clean perfect-square-in-y_r² factorization.

## 4. The φ̂-descent is now mechanical (setup; box NOT yet computed)

With φ (hence φ̂, φ̂φ=[3]) explicit, the φ̂-descent proceeds with no further theory:

1. Enumerate d ∈ Q*/Q*³ supported on S={2,7,19,3,∞}. Since −1=(−1)³ is a cube, signs add no
   new classes; the representatives are the 2⁴=16 squarefree subset-products of {2,3,7,19}
   (inside (Z/3)⁴).
2. For each d write the covering C_d → E₂ (the μ₃-twisted homogeneous space from φ̂, built
   from φ's descent data / the function g=y with div(g)=3(0,0)−3(O)).
3. Test local solubility of C_d at every v ∈ S: p-adic point search / Hensel at 2,7,19,3;
   real solubility at ∞; μ₃ local-norm/index criteria.
4. The d passing all local tests form the exact box Sel^{φ̂}(E₂/Q) ⊂ Q*/Q*³; report the
   per-d obstruction (first v with C_d(Q_v)=∅) and the dim_F3 bound.

This step is **not completed in this session**, so no box, no per-d obstruction, and no
dim_F3 bound are asserted.

## 5. Proved vs NOT proved

**PROVED this session:**
- The data correction: prompt's E′ ≅ E (explicit isomorphism); true target E₂ with invariants.
- The cohomological correction: Q*/Q*³ box = φ̂-descent (E₂[φ̂]≅μ₃).
- **The explicit degree-3 isogeny φ: E → E₂** (§3), verified as (i) an identity onto E₂,
  (ii) kernel exactly ⟨(0,0)⟩, (iii) a group homomorphism on tested points. This removes the
  prior attempt's sole blocker.
- E₂ needs a minimal integral model before `ellsaturation`/`ellheightmatrix` (it errors on the
  rational model); E₂'s global reduction data is recorded (`final_check.gp`).

**NOT proved (no claim made):**
- Any explicit Selmer box, per-d local obstruction, or dim_F3 Sel^{φ̂} bound (§4 is setup only).
- Any Sha[3] / Cassels–Tate statement (would additionally need the φ̂-half pairing and the
  Cassels–Tate form on Sha[3]×Sha[3]).
- The φ-descent (rational kernel) Selmer group in Hom(G_Q,Z/3) is untouched.

## Appendix — scripts and exit codes

All under `/private/var/folders/7w/vjsfclmj3s7drbt7x9bcm_6c0000gn/T/opencode/bsd02/`.
PARI: `/opt/homebrew/bin/gp -q`, `default(parisizemax,1000000000)`.

| script | tool | key verified output | exit |
|---|---|---|---|
| `t3.gp` | gp | E: c4=3577,c6=−214669,Δ=−182476,j=−19061833/76; E1≡E (same c4,c6,Δ,j); E2: c4=−8183,c6=−1128421,Δ=−1053981376,j=228215687/438976 | 0 |
| `t5.gp` | gp | iso E→E1: (x,y)↦(x+49/12,y−(7x−7)/2) maps gens & (0,0)↦(49/12,7/2); 3·iso(0,0)=O; elltors(E1)=[3,[3],[[49/12,7/2]]] | 0 |
| `velu.py` | py3.14/sympy | σ₁=(X³−49X+49)/X² (X-only); S_y=Y(X³+49X−98)/X³; P+T,P−T at (−7,21) | 0 |
| `velu2.py` | py3.14/sympy | residual of (σ₁,S_y) vs E₂-depressed eq ≠ 0 (factor recorded) | 0 |
| `velu3.py` | py3.14/sympy | **quotient eq** v²=u³+(49/4)u²+(441/2)u+8281/4; c4=−8183,c6=−1128421,Δ=−1053981376,j=228215687/438976 = E₂ | 0 |
| `verify_isog.py` | py3.14/sympy | Y²≡f(X) mod E (0); v²−(u³+(8183/48)u+1128421/864)≡0 mod E (coeffs [0]) — φ maps E→E₂ identically | 0 |
| `verify_phi2.gp` | gp | φ(−14,−49)=(−37/6,9/2)∈E₂; φ(−7,−7)=(61/12,48)∈E₂; φ(P+Q)=φ(P)+φ(Q); φ(2P)=2φ(P); φ(2Q)=2φ(Q) | 0 |
| `cover.py` | py3.14/sympy | fiber cubic 12x³+(49−12x_r)x²−588x+588; disc=4704·(864x_r³+147294x_r+1128421)=4704·864·y_r² | 0 |
| `final_check.gp` | gp | E₂: N=1862, rootno=+1, rank 2 basis [(−35/12,28),(49/12,91/2)], tors trivial; globalred data | 0 |

Prior-session scripts (`a3,a7,a8,b1,b2,b4,b6,b7,b8.gp`, `verify.py`, `decode2/3.py`,
`orbit/orbit2.py`, `galois2.py`, `final_check.py`) remain referenced for the S3/Galois and
E₂[φ̂]≅μ₃ arguments (§2); they were not re-run this session.
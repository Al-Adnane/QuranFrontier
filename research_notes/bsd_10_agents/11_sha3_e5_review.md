# Independent review: Sha(E5/Q)[3] = 0 (2026-12-27)

Reviewer: independent math subagent (fresh PARI/GP verification; did not trust or re-run
`tooling/sha3_e5_selmer.py` as evidence). Toolchain: `/opt/homebrew/bin/gp` (PARI/GP 2.19.1,
arm64), `default(parisizemax,1000000000)`, `timeout 300` per call, 5-component
`ellinit([a1,a2,a3,a4,a6])`, single-line/block `for()` in `-f` file mode.
Build quirks encountered and worked around: `ellj`, `elldiscriminant`, `ellison` are broken
("incorrect type"/"not a function"); j-invariant read from `ellinit` component 13,
disc from 12, c4 from 10, c6 from 11; on-curve checks by direct substitution.

All logs: `research_notes/bsd_10_agents/_scratch_e5_review/` (v1_identity, v1c_j2,
v2_points, v3c_local, v3e_pts, v3g_pts, v4_sample_{2,3,7,19}, v5_j, v6_oncurve + .log/.out).

## Claim under review

E5: y²−7xy+7y=x³ (a=[−7,0,7,0,0]), N=1862, rank 2, torsion Z/3, T=(0,0).
E' = y²−7xy+7y=x³+245x+2058 claimed to be the true quotient E/⟨T⟩ (torsion 1, rank 2);
φ:E→E' kernel ⟨T⟩; φ̂:E'→E kernel μ₃; dual descent α:E(Q)→Q*/Q*³, α(P)=y(P), α(T)=1/7;
local images α(E(Q_p)) at p=2,3,7,19 of dims 0,1,1,0; Sel^{φ̂}≅Z/3=⟨7⟩ (dim 1);
Sel^φ≅(Z/3)² (dim 2, Selmer ratio 3); exact sequence 0→Sel^φ→Sel_3→Sel^{φ̂}→0 with
dim Sel_3=3=dim E/3E ⇒ Sha(E5/Q)[3]=0.

## Verdict: ACCEPT-WITH-CAVEATS

Every machine-checkable fact in the chain was reproduced fresh and exactly. The descent
machinery (descent exact sequences, isogeny Selmer ratio, graded-piece/Sel_3 sequence) is
standard and correctly applied. The single ingredient that is NOT machine-verified is the
**local-image completeness lemma** (α(E(Q_p)) equals the sampled subspace at each of
p=2,3,7,19): it is a hand argument, sketched in one line per prime in the memo, not fully
written out, and the point-sampling table is finite. My independent structural analysis and
finite-field checks *support* the lemma at every prime (details in §5), but it remains a
lemma, not a certificate. Hence ACCEPT-WITH-CAVEATS, and the grid cell for Sha[3]=0 is
recorded as **CONDITIONAL** (weakest status the evidence warrants), not PROVED+machine_bounded.

## 1. E' identity — VERIFIED (no REJECT-level finding)

- `ellisogeny(E5,[0,0])` returns a-invariants **[-7,0,7,245,2058]** = exactly the claimed
  E' (v1_identity.log: "Ep == claimed E' :1"); kernel point (0,0)=T has order 3
  (`elltors(E5)=[3,[3],[[0,0]]]`), so φ has degree 3.
- E': N=1862, torsion 1, rank 2 (`ellrank(Ep,10)=[2,2,0,[[-7,0],[0,42]]]`) — all as claimed.
- j-invariants (component 13; `ellj` broken in this build): j(E5)=−19061833/76,
  **j(E')=228215687/438976 = j(E₂)** (v5_j.log); c₄(E')=c₄(E₂)=−8183,
  c₆(E')=c₆(E₂)=−1128421, disc(E')=disc(E₂)=−1053981376. E₂=y²=x³+(8183/48)x+1128421/864
  has N=1862, torsion 1, rank 2, j=228215687/438976 as claimed. ⇒ **E' ≅ E₂**, the 3-isogenous
  partner. j(E5)≠j(E₂) (isogenous, not isomorphic) ✓.
- Global root number W(E5)=+1 (v5_j.log), parity-consistent with rank 2.

## 2. Points, saturation, isogeny images — VERIFIED

- On-curve by direct substitution (v6_oncurve.log, all 0): P₁=(−7,−7), P₂=(−14,−56), T=(0,0)
  on E5; S₁=(9,104), S₂=(28,−105) on E'; φ(P₁)=(1,48) on E'.
- P₂=−(−14,−49) (the two points with x=−14 are negatives; `ellrank` returned (−14,−49)).
- E5 saturation: `ellsaturation(E5, ellrank(E5,10)[4], 100)` returns [[−7,−7],[−14,−56]]
  with height-matrix determinant ratio **exactly 1** ⇒ E(Q)=⟨P₁,P₂⟩⊕⟨T⟩, saturated (v2_points.log).
- E' saturation: `ellsaturation(Ep, ellrank(Ep,10)[4], 100)` returns exactly **[S₁,S₂]**,
  height ratio det(sat)/det(gen)=1/9 ⇒ the original `ellrank` generators (−7,0),(0,42) have
  index **3** in ⟨S₁,S₂⟩ — confirms the memo's caveat "saturation index 3" (which the memo
  itself flagged with a question mark). S₁,S₂ are a saturated basis (B=100).
- Isogeny images by exact rational arithmetic: **φ(P₁)=(1,48)=−3S₁** and
  **φ(P₂)=(−41/4,−351/8)=3S₂** (v2_points.log: both `==1`). φ(T)=O (h(T)=0, as expected).
- Hence φ(E(Q))=⟨−3S₁,3S₂⟩ in the saturated basis ⇒ **[E'(Q):φE(Q)]=9**,
  E'(Q)/φE(Q)≅(Z/3)², dim 2. (3E'(Q)⊆φE(Q) since φφ̂=[3], so the quotient is elementary abelian.)
- Dual-side index (script hardcodes `index_E_over_phihatEp_free=1`): independently confirmed —
  ker α = φ̂E'(Q) (standard descent), and α(E(Q))=⟨7⟩≅Z/3 since α(P₁)=−7=7(−1)³,
  α(P₂)=−56=7(−2)³, α(T)=1/7=7²·(1/7³) (all identities checked, v2_points.log), with
  P₁,P₂,T generating E(Q). ⇒ E(Q)/φ̂E'(Q)≅Z/3, dim 1 ✓.

## 3. dim E(Q)/3E(Q) = 3 — VERIFIED

`ellrank(E5,10)=[2,2,0,·]` (rank 2) and `elltors(E5)=[3,[3],[[0,0]]]` (torsion Z/3) ⇒
E(Q)/3E(Q)≅(Z/3)³, dim 3. The classes of P₁,P₂,T generate (saturation ratio 1, §2).

## 4. Local reductions at 2,3,7,19 — VERIFIED (all memo claims)

`elllocalred` (f, kod, change-of-vars, c_p) + `ellap` + valuations of c₄,Δ (v3c_local.log,
v3g_pts.log); kod decoding cross-checked: good↔1, IV↔4, I_n↔n+4 (E' at 19: I₃↔7, c₁₉=3 ✓).

| p | verified data | memo claim | status |
|---:|---|---|---|
| 2 | v₂(c₄)=0 (3577 odd), v₂(Δ)=2, a₂=−1 ⇒ multiplicative I₂ **nonsplit**; c₂=2; 3 affine pts on singular reduction ((0,0),(0,1),(1,1)); (1,1) singular (∇F≡0 mod 2); nonsingular locus E_ns(F₂)={Ō,(0,0),(0,1)} order 3; #E(F₂)=p+1−a₂=4 | I₂ nonsplit, c₂=2, #E_ns(F₂)=3 | ✓ (notation note: "3" = nonsingular locus incl. Ō; smooth affine points = 2) |
| 3 | f=0 (good); a₃=−2 ≢0 mod 3 ⇒ ordinary; #E(F₃)=6 (5 affine + Ō) | good ordinary, a₃=−2, #E(F₃)=6 | ✓ |
| 7 | v₇(c₄)=2 (3577=7²·73), v₇(Δ)=4 ⇒ additive type **IV**; c₇=3; a₇=0; 7 affine pts, node (0,0) | IV, c₇=3 | ✓ |
| 19 | v₁₉(c₄)=0, v₁₉(Δ)=1, a₁₉=+1 ⇒ **split I₁**; c₁₉=1; 18 affine pts, node (3,7) (F=0, ∇F=0 mod 19, v3e_pts.log) | split I₁, c₁₉=1 | ✓ |

Finite-field cube checks (v3g_pts.log): at p=7 and p=19 **every y-value of every affine point
with y≠0 is a cube in F_p*** (empty non-cube lists); at p=19 the node's y=7 is a cube
(7=2⁶); cubes in F₁₉* = {1,7,8,11,12,18}. These are exactly the finite inputs the structural
completeness argument needs for "unit parts are cubes".

## 5. Local-image completeness — SUPPORTED, but a hand lemma (the caveat)

Fresh sampling (my own script, not the repo's): x=a/p^k+O(p^12), k=0..4, a-ranges
{2:15,3:26,7:48,19:120}; 57/103/155/355 nonzero y-values (v4_sample_*.out). Class maps
re-implemented independently (discrete logs; hand-verified: cubes in Z₃*={±1}(1+9Z₃) i.e.
u≡1,8 mod 9; 1+7Z₇ and 1+19Z₁₉ consist entirely of cubes since ×3 is surjective on 7Z₃, 19Z₃;
Q₂*-units are all cubes). **All four class tables reproduce exactly**:
p=2: {(0)} dim 0; p=3: {(0,0),(0,1),(0,2)} dim 1; p=7: {(0,0),(1,0),(2,0)} dim 1;
p=19: {(0,0)} dim 0. Global Q_S*/Q_S*³ re-enumeration (independent code): admissible
count 3, basis (0,0,1,0)=class of 7, Sel^{φ̂} dim 1 ✓.

Structural assessment of the memo's one-line argument ("p=2,19 trivial; p=3 valuation≡0 mod 3;
p=7 component group order 3"):

- **p=2 (sound):** α is a homomorphism; on the formal group E₁(Q₂), v₂(y)=−3v₂(t)≡0 mod 3 and
  all Q₂*-units are cubes, so ν(α(P))=0 on E₁; reduction E(Q₂)→E(F₂) is surjective with
  E(F₂)≅Z/3=⟨T̄⟩ (a₂=−1, #E(F₂)=4, T̄ of order 3); ν(α(T))=v₂(1/7)=0. ⇒ image trivial.
  (Not written out in the memo; standard ingredients.)
- **p=3 (sound):** general good-reduction fact: on E₁(Q₃), v₃(y)=−3v₃(t)≡0 mod 3; elsewhere
  y is a 3-adic unit. So image ⊆ unit classes; sampling attains all 3 unit classes ⇒ dim 1,
  image = all unit classes. (The memo's "valuation multiple of 3" is exactly this.)
- **p=7 (claim sound, memo justification incomplete):** "component group order 3" does not by
  itself give "image = valuation classes". The actual argument: unit parts are cubes because
  (i) finite check — E_ns(F₇) y-values ∈{1,6}=cubes ✓ (v3g_pts.log); (ii) cusp branch
  y≈x³/7 has unit part x³·(1+7Z₇-cube) ✓; valuation classes 0,1,2 all attained by sampling.
  Claim holds; flag the incomplete one-line justification.
- **p=19 (sound):** split I₁: points reducing to the node have y≡7 mod 19 (cube ✓, v₁₉(y)=0);
  points reducing to T̄ have v₁₉(y)=3v₁₉(x)≡0 mod 3 with unit part u³/7, 7 a cube ✓;
  remaining smooth reductions: y-values are cubes by the finite check ✓. ⇒ image trivial.
- **∞ (verified):** E(R) connected — D=4x³+49x²−98x+49 has exactly one real root
  (−14.0551…, v5_j.log polroots; the other two roots are complex) ⇒ E(R)≅R/Z, 3-divisible;
  also R*/R*³=0 trivially. Memo's ∞ row correct. (My first hand sign-analysis wrongly
  suggested 3 real roots; GP corrected it.)

**Gap flagged:** the lemma is plausible, internally consistent, and supported by the finite
checks above, but it is a hand argument: the memo states it in one line per prime, it is not
machine-verified, and the sampling table is finite (the script's own caveat says exactly this).
The sampling "plausibly captures" α(E(Q_p)) (it attains precisely the claimed classes and the
structural upper bounds match), but capture is not proof; completeness rests on the lemma.

## 6. Descent logic — STANDARD and CORRECTLY APPLIED

- Descent exact sequences 0→E'(Q)/φE(Q)→Sel^φ→Š(E')[φ̂]→0 and
  0→E(Q)/φ̂E'(Q)→Sel^{φ̂}→Š(E)[φ]→0: standard isogeny descent.
- Selmer ratio ingredients hand-verified: h=dim Q_p*/Q_p*³ = {2:1, 3:2, 7:2, 19:2} ✓;
  d_φ=h−d_α = {1,1,1,2} ✓; c_v=3^{d_φ−1} = {1,1,1,3} ✓; c_∞=|L_∞|/|E(R)[φ]|=1/3 ✓;
  torsion ratio |E(Q)[φ]|/|E'(Q)[φ̂]|=3/1 (T rational of order 3; E'(Q)[φ̂]=0 since
  E'(Q)_tors=1) ✓; ratio exponent = 0+1 = 1 ⇒ dim Sel^φ = dim Sel^{φ̂}+1 = 2 ✓.
- Final step: 0→Sel^φ→Sel_3→Sel^{φ̂}→0 is standard isogeny-descent machinery. Even under the
  most conservative reading (only the injection Sel^φ↪Sel_3 via local compatibility of the
  descent diagrams, and π(Sel_3)⊆Sel^{φ̂}), the squeeze 3 = dim E/3E ≤ dim Sel_3 ≤ 2+1 = 3
  forces dim Sel_3 = 3 ⇒ Š[3]=0. Equivalently, the graded-piece sequence filters Š(E)[3] by
  Š(E)[φ] and Š(E')[φ̂], and the dimension matches 1=1 (Sel^{φ̂} vs E/φ̂E') and 2=2
  (Sel^φ vs E'/φE, cross-checked against [E':φE]=9) kill both pieces.
- Cross-check requested: dim Sel^φ=2 against rational index [E'(Q):φE(Q)]=9 (dim 2) ✓ —
  consistent, Sha(E')[φ̂]-piece = 0 given the descent sequence.

## 7. Defects found (none rejection-level)

1. **Stale digest citation in the memo**: sha3_e5_selmer_2026-12-27.md cites digest
   afd1b121…; the evidence file's self-consistent digest is 38b6cfe0… (recomputed from the
   canonical body; file is internally consistent). Documentation defect only.
2. Memo's p=7 one-line justification ("component group order 3") is incomplete (see §5);
   the claim itself is supported.
3. "#E_ns(F₂)=3" is correct under the nonsingular-locus-including-Ō convention; notation note.
4. The script hardcodes `index_E_over_phihatEp_free=1` (independently confirmed in §2) and
   `index_Ep_over_phiE=9` (confirmed via φ-images + saturation in §2).
5. E(R) "connected" claim: correct (one real root of D); recorded here because it initially
   looked wrong by hand — GP is authoritative.

## 8. Integration decision

Grid cell `curveE5.sha_3` added to `tooling/bsd_obligation_grid.py` with status
**CONDITIONAL** (not PROVED+machine_bounded: the completeness lemma is a hand argument),
provenance machine_bounded, sources citing evidence/sha3_e5_selmer.json (digest
38b6cfe0…), the memo, and this review; the local-image-completeness caveat recorded verbatim:
"Caveat: local image completeness is argued from reduction/formal-group structure plus
deterministic point sampling; the point-sampling table is not a standalone proof."
The two stale UNMODELED E5 cells (selmer_phi, selmer_phihat — "missing 3-descent engine")
updated to CONDITIONAL with the same sources and caveat; dim_Sel3_lower_bound blocker updated.
BSD remains OPEN; no #Sha cardinality claim beyond Sha[3]=0 (nothing about Sha at other
primes, finiteness, or the BSD order formula).

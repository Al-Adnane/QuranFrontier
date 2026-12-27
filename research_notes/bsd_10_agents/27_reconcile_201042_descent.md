# 27 — Reconciliation of the 201042o1 φ/φ̂-descent discrepancy (reconciliation agent, memo 27)

Date: 2026-12-27. Dispatcher: BSD sprint coordinator. Scope: resolve the material discrepancy
between the two independent descent computations for **201042o1** (N=201042,
a=[1,−1,0,−3516,81116], rank 3, torsion Z/3=⟨T=(37,7)⟩, partner
E₂: y²+xy=x³−x²−8871x−211267, φ:E→E₂ ker⟨T⟩, φ̂:E₂→E ker≅μ₃).

**BSD remains OPEN. No #Sha claim is made here. This memo edits no JSON/memo/script/evidence
file; it writes only itself (+ the scratch log dir).**

---

## 0. VERDICT (up front)

- **201042o1 — SIDE 1 IS RIGHT; SIDE 2'S LATTICE IS WRONG.** Side 2 (A-201042, memo 12,
  `evidence/sha3_n201042_descent.json`) computed the lattice quotients
  `(dim E₂(Q)/φE(Q), dim E(Q)/φ̂E₂(Q)) = (1,3)` and derived "rigorous bounds
  dim Sel^φ̂ ≥ 3, dim Sel^φ ≥ 1" plus the claim "α ≠ δ". **Both are false.** Side 2 used
  `ellrank`'s **non-saturated** generators for E₂(Q); the saturation index is **3**. With the
  saturated basis the true lattice is **(2,2)** (|det|=9, invariant factors (1,3,3); rank-mod-3
  = 2), which sums to r+1=4 as the proved Arg-A identity requires. Side 1's Selmer dims
  (2,2), Cassels ratio exponent 0, excess 0 and **Ш[3]=0 are consistent with the corrected
  lattice and survive**. Side 2's "α is not the descent map" collapses: with dim E/φ̂E₂ = 2
  (not 3) and α's image dim = 2, the dimension coincidence forces ker α = φ̂E₂(Q), i.e. α *is*
  a valid φ̂-descent map.
- **308691b1 — NO CONFLICT.** Both Mordell–Weil bases are saturated (no index defect). The
  lattice is (2,2) (independently recomputed), matching side 1's (2,2)/excess 0 and
  A-308691's. The 201042o1 defect is curve-specific and does **not** recur here.
- **The single wrong input:** side 2's failure to saturate the E₂(Q) `ellrank` generators for
  201042o1 (saturation index 3). Everything downstream in memo 12 (the (1,3) lattice, the
  bounds ≥3/≥1, the "α≠δ / α-box INVALID" conclusion) is invalidated by it. Side 1's local
  c_v values, Schaefer inputs and Cassels ratio are independently verified correct (§5).

---

## 1. Tools, environment, integrity

- PARI/GP **2.19.1** at `/opt/homebrew/bin/gp` (verified present, `gp --version`). All gp runs
  sequential, `default(parisizemax,1000000000)` in-file (and `-s 1000000000` stack), each
  inside a 300 s timeout; every run finished well inside. Logs (start/end wall times in the
  shell wrapper) in
  `/private/var/folders/7w/vjsfclmj3s7drbt7x9bcm_6c0000gn/T/opencode/reconcile_201042/`.
- python3.14 present; Sage 10.9 off PATH (not needed for this memo — no Sage run was made).
- gp-parser caveats hit and worked around (documented so the runs are reproducible): this gp
  build rejects (i) top-level multi-line `for`/`if`/`while` (works *inside* a function),
  (ii) `for(var,list,body)` (only `for(i=a,b,...)`), (iii) `else`, (iv) multi-statement `if`
  bodies, (v) `Str`/`setinsert` as used. All math below was therefore written inside a
  `main()={...}` function with index loops and a `lincomb` helper. No number below is invented;
  each is from a logged run (§9) or quoted from a repo file with its path.

---

## 2. What each side computed — the groups and conventions (task 1)

Both sides use the same isogeny data and the same Selmer groups; the conventions match:

- **φ:E→E₂**, ker φ = ⟨T⟩ ≅ Z/3 (constant, T rational); **φ̂:E₂→E**, ker φ̂ ≅ μ₃ (Cartier dual,
  non-rational). I rebuilt both from scratch in gp: `ellisogeny(E0,T)` returns φ with target
  exactly E₂_min=[1,−1,0,−8871,−211267] (`02_iso_explore.log`); `ellisomat(E0,3)` returns the
  degree matrix [1,3;3,1] and the same φ, φ̂ polynomial coefficients that side 2's script
  hard-codes (`02b_iso_struct.log`). Verified **φ̂∘φ=[3] on E and φ∘φ̂=[3] on E₂** on all
  generators (`03b_iso_verify.log`: all `eq=1`).
- **Side 1** (`tooling/sha3_isogeny_descent.py`, evidence
  `evidence/sha3_isogeny_descent_201042o1.json`): computes
  `Sel^φ̂ = ker[H¹(Q,μ₃)→∏_v H¹(Q_v,E₂)]` as the admissible tuples in (Z/3)^S (S={2,3,17,73})
  meeting every local condition, the local images being the spans of the Kummer map
  **α(P)=[y(P)]** on E_T (T moved to (0,0), flex tangent; side 1's `tate_model_E`=[21,0,51,0,0])
  with sizes from Schaefer's lemma. `dim Sel^φ` from the Cassels ratio. Exact sequences used:
  `0→E₂(Q)/φE(Q)→Sel^φ→Ш(E)[φ]→0` and `0→E(Q)/φ̂E₂(Q)→Sel^φ̂→Ш(E₂)[φ̂]→0`. Result:
  dim Sel^φ̂ = dim Sel^φ = 2, ratio exp 0, excess 0 ⇒ Ш[3]=0.
- **Side 2** (`tooling/sha3_n201042_descent.py`, memo
  `research_notes/bsd_10_agents/12_certify_phiphi_descent_201042.md`, evidence
  `evidence/sha3_n201042_descent.json` + `..._run.log`): same φ, φ̂, same α (side 2's normalized
  model Y²+21XY+51Y=X³ via x=X+37, y=Y+10X+7 is *literally* side 1's E_T=[21,0,51,0,0], and
  α=[Y]=[y−10x+363] is side 1's α=[y]). Side 2 did **not** close the δ-descent; instead it
  computed the two lattice quotients exactly and used them as rigorous Selmer lower bounds, and
  compared α's image to the lattice to argue α≠δ.

**So the two sides compute the same groups.** The conflict is purely numerical: side 1 says
dim Sel^φ̂ = 2; side 2's lattice (dim E/φ̂E₂ = 3) forces dim Sel^φ̂ ≥ 3. These cannot both hold
because `E(Q)/φ̂E₂(Q) ↪ Sel^φ̂` (δ injective on the quotient by exactness). One of the two
computations is wrong. §3–§4 show it is side 2's.

---

## 3. The crux: side 2's E₂(Q) basis is not saturated (task 2)

Side 2's script (`sha3_n201042_descent.py`, lines 162–168) sets the E₂(Q) basis to the raw
`ellrank(E2m)` output `S1=(−53,355), S2=(−26,49), S3=(118,553)` and the E(Q) basis to
`ellrank(E)` gens (reordered), with the comment "saturated: ellsaturation returned the same
points, reordered, index 1" — **that comment is about E, not E₂.** Side 2 never saturates the
E₂ gens. My gp runs:

- `01_setup.log`: `ellrank(E2M,12)` gens = [[−53,355],[−26,49],[118,553]] (= side 2's S1,S2,S3);
  `ellrank(E0,12)` gens = [[−65,211],[−31,415],[−14,364]] (= side 1's
  `generators_input_model`, saturated).
- `04d_latA.log`: `ellsaturation(E0,Bv,1000)` returns Bv reordered ⇒ **E-basis saturated,
  index 1**. `ellsaturation(E2M,Sv,1000)` returns
  `[[109,−383],[766,−21407],[−221/4,−2407/8]]` ≠ Sv ⇒ **E₂-basis NOT saturated**.
- `05_sat.log`: the saturated basis `Sv2=[[109,−383],[766,−21407],[−221/4,−2407/8]]` is
  idempotent under `ellsaturation` (so it is saturated); each `Sv[i]` decomposes in `Sv2` with
  coefficient matrix `T=[[1,0,1],[−1,1,1],[1,1,0]]`, `|det T|=3`; and each `Sv2[i]` fails to
  decompose in `Sv` (returns 0). Hence **index k=[E₂(Q):⟨Sv⟩]=3**, confirmed independently by
  `06e_lattices_sat.log`: `3·Sv2[i] ∈ ⟨Sv⟩` for all i (coords [1,−1,1],[−1,1,2],[2,1,−1]).

Side 2's lattice arithmetic was then performed in the index-3 sublattice ⟨Sv⟩, so it computed
`⟨Sv⟩/φE(Q)` and `E(Q)/φ̂⟨Sv⟩`, **not** `E₂(Q)/φE(Q)` and `E(Q)/φ̂E₂(Q)`.

---

## 4. Independent lattice recomputation — 201042o1 (task 2)

All decompositions below are by bounded search (range ±20/±40) **plus exact group-law
re-verification** (`verified=1` on every line); because the bases are saturated the
decomposition is unique, so a verified decomposition is *the* decomposition. φ, φ̂ from
`ellisogeny`/`ellisomat` (§2). Logs: `04d_latA.log`, `05_sat.log`, `06e_lattices_sat.log`.

**Lattice A = E₂(Q)/φE(Q).** φ(B_i)∈E₂(Q): φ(B₁)=[−301/4,1589/8], φ(B₂)=[−739/16,21547/64],
φ(B₃)=[−34,241] (B_i = ellrank order (−65,211),(−31,415),(−14,364)).
- In the **non-saturated** Sv basis (`04d_latA.log`): coords [[0,1,1],[1,−2,0],[−1,0,1]],
  |det|=3, invariant factors (1,1,3) ⇒ **dim 1** — this reproduces side 2's number exactly.
- In the **saturated** Sv2 basis (`06e_lattices_sat.log`): coords
  `MA_Sv2=[[0,2,1],[3,−2,−1],[0,1,−1]]`, d1=1, d2=3, **|det|=9**, invariant factors
  **(1,3,3)** ⇒ **dim E₂(Q)/φE(Q) = 2**, quotient ≅ (Z/3)².
- Cross-check: [E₂:φE]=[E₂:⟨Sv⟩]·[⟨Sv⟩:φE]=3·3=9. ✓ (side 2's [⟨Sv⟩:φE]=3 is correct; it only
  missed the factor 3 from saturation).

**Lattice B = E(Q)/φ̂E₂(Q).** φ̂(Sv2_j)∈E(Q): φ̂(Sv2₁)=[35,−21], φ̂(Sv2₂)=[92,−774],
φ̂(Sv2₃)=[83/4,−1119/8] (all `onE0=1`). Decompose in (B₁,B₂,B₃,T), T=(37,7):
`[1,1,0,2], [1,0,1,0], [1,0,−2,0]` (all `verified=1`). Since 3=φ̂φ gives 3E(Q)⊆φ̂E₂(Q) and
E(Q)/3E(Q)≅(Z/3)⁴ (B saturated, E(Q)[3]=Z/3), dim B = 4 − rank_mod3 of the class vectors
`[1,1,0,2],[1,0,1,0],[1,0,1,0]` (−2≡1). The three classes span a **rank-2** subspace
(`06e_lattices_sat.log`: `rank_mod3 =2`) ⇒ **dim E(Q)/φ̂E₂(Q) = 2**.
(Side 2's rank_mod3=1/dim 3 came from φ̂(Sv_j) in the index-3 sublattice: φ̂⟨Sv⟩ ⊊ φ̂E₂(Q).)

**Arg-A cross-check (memo 23 §5b, PROVED four-term sequence):** dim A + dim B = 2+2 = **4 =
r+1**. ✓ (`06e_lattices_sat.log`: `SUM dimA+dimB ... =4`). Side 2's (1,3) also sums to 4 — the
identity does not distinguish them; only the saturated-basis computation does.

**Consequence for side 2's "α≠δ".** Side 2's JSON: `alpha_image_dim=2`, `dim_E_over_phihat_E2=3`,
`alpha_is_the_descent_map=false`, with the contradiction "cokernel dim 2−3=−1<0". With the
correct dim E/φ̂E₂ = **2**, α's image dim (2) equals the required dim, and since
ker α ⊇ φ̂E₂(Q) and 3E(Q)⊆ker α, im α ≅ E/ker α is a quotient of E/φ̂E₂ of the same dim 2,
forcing **ker α = φ̂E₂(Q) = ker δ**. So α is a valid φ̂-descent map (the E5-style "coincidence"
that memo 12 itself said forces kernel exactness — it holds here too, once the lattice is
right). Side 2's "α-box INVALID for Sel^{φ̂}" and "methodology not validated in general" are
**not supported**.

---

## 5. Local data, Schaefer inputs, and the Cassels ratio (tasks 3, 4)

All from `01_setup.log` (`elllocalred`), `09b_ratio_inputs.log`, and the stored side-1 JSON;
all independent of side 2.

- **Tamagawa numbers** (`01_setup.log`): at (2,3,17,73), c(E)=(2,3,3,1) [Kodaira 6,4,7,5],
  c(E₂)=(2,3,1,3) [Kodaira 10,−4,5,7]. Matches side-1 JSON and side-2
  `local_reduction_E_raw`/memo 12. u_E=u_E₂=1 (both minimal), root numbers −1.
- **μ₃(Q_p) and hdim** (`09b_ratio_inputs.log`): #μ₃(Q_p)=3 iff p≡1 mod 3 (p≠3), else 1. So
  #μ₃(Q₂)=1, #μ₃(Q₃)=1, **#μ₃(Q₁₇)=1 (17≡2 mod 3)**, #μ₃(Q₇₃)=3. Side 1's
  `mu = 3 if (p≠3 and p%3==1) else 1` and `hdim` (2 for p≡1 mod 3 or p=3, else 1) are correct.
- **Schaefer local image sizes** #α(E(Q_p))=#μ₃(Q_p)·c_p(E)/c_p(E₂)·(3^{1+v₃u_E−v₃u_E₂} at 3):
  p=2→1 (dim 0), p=3→1·(3/3)·3=3 (dim 1), **p=17→1·(3/1)=3 (dim 1)**, p=73→3·(1/3)=1 (dim 0).
  These are side 1's `dim_alpha_formula` = (0,1,1,0). ✓
- **The unusual c₁₇(φ)=1/3 is correct** (task 3's flagged value): c₁₇(E)=3, c₁₇(E₂)=1,
  #μ₃(Q₁₇)=1 ⇒ dim_alpha(17)=1; hdim(17)=1 (17≡2 mod 3) ⇒ dim_phi_side(17)=1−1=0 ⇒
  c₁₇(φ)=3^{0−1}=**1/3**. Side 1's hdim/dim_phi_side convention does exactly this and is right.
  Full c_v(φ)=3^{dim_phi_side−1}: (2,3,17,73) ↦ (1,1,1/3,3); finite product = 1.
- **Ratio formula (task 4):** |E(Q)[φ]|=|⟨T⟩|=**3** (T rational order 3, `09b`);
  |E₂(Q)[φ̂]|=#E₂(Q)[μ₃]=**1** (E₂ torsion trivial `01_setup`/`09b`: `elltors(E2M)=[1,[],[]]`,
  and μ₃(Q)=0 since Q(ζ₃)≠Q — this is exactly why ker φ̂≅μ₃ is non-rational). ∏_v c_v(φ)
  including c_∞=1/3 is (1/3)·1·1·(1/3)·3 = **1/3**. Hence
  #Sel^φ/#Sel^φ̂ = (1/3)·3/1 = **1 = 3⁰**, i.e. dim Sel^φ − dim Sel^φ̂ = 0 (`09b_ratio_inputs.log`).
  This is side 1's `cassels_ratio_exp=0` and `ratio_from_local_dims=0`; the ratio and every
  local input are **correct**. (c_∞=1/3: φ has odd degree, surjective on E(R), E(R)[φ]=⟨T⟩
  order 3 — memo 23 §3, memo 20 §5; not re-derived here.)

So the prompt's trichotomy resolves cleanly: **the lattices were wrong; the local c_v values
and the ratio formula are right.** With dim Sel^φ̂ ≥ 2 (corrected lattice) and ratio 0, the
prompt's "dims equal and ≥3, excess ≥2" scenario does not arise.

---

## 6. Same-pattern check — 308691b1 (task 5)

Curve E: y²+y=x³+306x+2135, a=[0,0,1,306,2135], T=(3,55); partner
E′=[0,0,1,−3024,−98098] (= `ellisogeny(E,T)` target, `07_308691_setup.log`; = memo 20 §5 and
A-308691's `Ep`). N=308691=3⁴·37·103, root −1, u=1; E torsion Z/3, rank 3; E′ torsion
trivial, rank 3 (`07_308691_setup.log`).

- **Saturation (`07_308691_setup.log`):** `ellsaturation(E, gens_E,1000)` and
  `ellsaturation(E′, gens_E′,1000)` each return the **same** generators reordered ⇒ **both
  bases saturated, index 1**. The 201042o1 E₂ defect does **not** occur here.
- **Local red (`08_308691_lat.log`):** E: (3,37,103)↦Kodaira (4,7,5), c=(3,3,1);
  E′: Kodaira (−4,5,7), c=(3,1,3). Matches side-1 JSON `sha3_isogeny_descent_308691b1.json`
  and the prompt's c_v(φ): p=3→1, p=37→1/3, p=103→3 (finite product 1, ·c_∞=1/3, ratio 1).
- **Lattice A (independent, saturated E′ basis Sp=[[273/4,923/8],[84,490],[300,5098]],
  `08_308691_lat.log`):** φ(B_i) coords `MA=[[1,1,2],[2,−1,1],[1,1,−1]]`, d1=1, d2=3,
  **|det|=9**, invariant factors (1,3,3) ⇒ **dim E′(Q)/φE(Q)=2**. (A-308691's
  `phi_P_coords_in_Ep_basis`=[[2,1,1],[−1,1,1],[1,2,−1]] is the same lattice in a different
  basis order — also |det|=9, factors (1,3,3); I recompute the invariants: its 2×2 minors all
  divisible by 3 with gcd 3, so d2=3, not 1.) By Arg-A, dim E(Q)/φ̂E′(Q)=4−2=**2**. Lattice
  **(2,2)**.
- **No conflict:** side 1 gives (2,2)/excess 0/Ш[3]=0; A-308691
  (`evidence/sha3_n308691_descent.json`) gives lattice a_dim=b_dim=2 and Ш[3]=0; my independent
  lattice is (2,2). The rigorous bounds here are dim Sel^φ̂ ≥ 2, dim Sel^φ ≥ 2 — consistent with
  side 1. (Caveat recorded, not resolved here: A-308691's *script* `sha3_n308691_descent.py`
  uses h=3 at 37/103, which memo 20 §6 flags as the wrong convention — that affects A-308691's
  Selmer bookkeeping, not the lattice, and does not create a side-1 conflict.)

So tasks 2–3 need **no extension** to 308691b1 beyond the lattice A check above: the conflict
that gates 201042o1 is absent.

---

## 7. Verdict (task 6)

**201042o1.** Side 1's numbers are right. Side 2's lattice computation is wrong: it ran in
`ellrank`'s index-3 non-saturated E₂(Q) basis, producing (dim A, dim B)=(1,3) instead of the
true **(2,2)**. Wrong input, exactly: *the unsaturated E₂ basis* (side 2 saturated the E basis
and noted index 1, but used raw `ellrank` gens for E₂). Cascading errors in memo 12 /
`sha3_n201042_descent.json`: (i) `quotients.E2_over_phiE.dim_F3=1` and
`E_over_phihatE2.dim_F3=3` → true 2 and 2; (ii) `dim_sel_phihat_lower_bound=3`,
`dim_sel_phi_lower_bound=1` → true lower bounds 2 and 2; (iii) `alpha_is_the_descent_map=false`
and `alpha_box_INVALID_for_selmer` → **unsupported**; with dim E/φ̂E₂=2 the coincidence
dim(im α)=dim E/φ̂E₂=2 forces ker α=φ̂E₂(Q), so α is a valid descent map. Side 1's local c_v,
Schaefer sizes and Cassels ratio are independently confirmed correct (§5), so side 1's
dim Sel^φ̂=dim Sel^φ=2, excess 0 stand, and are *consistent* with the corrected lattice bounds
(≥2,≥2) and with LMFDB Ш_an=1 / repo Q=1.000 (which force excess=0, hence both dims =2).

**What survives of "excess = 0 ⇒ Ш[3] = 0":** it **survives** for the rank-3 curves. The
implication itself is the memo-23-proved chain (four-term sequence + Selmer sequences +
downstream Š[φ],Š[φ̂]→Š[3]); nothing in this reconciliation touches it. For 201042o1 the
premise "excess=0" is side 1's, its intermediates (2,2) are corroborated by the corrected
lattice, and side 2 no longer contradicts it. **Loudly stated: side 2's memo 12 does NOT
refute Ш[3]=0 for 201042o1 — its refutation rested on a saturation bug.** (Usual caveats
unchanged: machine-bounded ranks/local spans, cited-not-reproved theorems, BSD OPEN, no #Sha.)

**308691b1.** No defect; side 1 and A-308691 agree on (2,2)/excess 0/Ш[3]=0; independent
lattice confirms (2,2).

---

## 8. Corrected data-note wording

The data note's *conclusion* (Ш(E)[3]=Ш(E′)[3]=0 for 201042o1, 308691b1) needs **no change** —
it survives. What must change is any statement inherited from side 2's memo 12, and a
saturation caveat should be added wherever a lattice/quotient index is quoted. Exact wording
(to be placed by the coordinator; I edit nothing):

- **In `specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md` §3 (or the paper/ note's rank-3 section),
  append:** "Reconciliation (memo 27): the φ̂-descent lattice for 201042o1 is
  E₂(Q)/φE(Q) ≅ (Z/3)² and E(Q)/φ̂E₂(Q) ≅ (Z/3)² (sum r+1=4), computed in a *saturated*
  Mordell–Weil basis for E₂(Q) (the raw `ellrank` generators have saturation index 3). The
  earlier bounds dim Sel^φ̂ ≥ 3, dim Sel^φ ≥ 1 and the claim that the Kummer map α=[y] is not
  the descent map (memo 12) are withdrawn: with dim E(Q)/φ̂E₂(Q)=2 the dimension coincidence
  dim(im α)=dim E(Q)/φ̂E₂(Q)=2 forces ker α=φ̂E₂(Q), so α is a valid φ̂-descent map. The
  descent dims (2,2), Cassels ratio exponent 0, excess 0 and Ш[3]=0 are unaffected."
- **General caveat for any future lattice/quotient index:** "Always saturate the Mordell–Weil
  basis (`ellsaturation`) before expressing an isogeny image as a coordinate matrix; an
  unsaturated basis of index k scales the quotient order by k and can invert a Selmer lower
  bound." (This is the concrete lesson; 201042o1's E₂ had index 3, 308691b1's bases index 1.)
- **Memo 12 (`12_certify_phiphi_descent_201042.md`) should carry a correction banner** pointing
  to memo 27 for §2.1 (quotient indices), §2.2 (α≠δ / α-box INVALID) and the
  `sha3_n201042_descent.json` fields `quotients.*`, `dim_sel_*_lower_bound`,
  `alpha_analysis.*`. I do not edit it here.

---

## 9. Logged runs (integrity index)

Scratch dir `/private/var/folders/7w/vjsfclmj3s7drbt7x9bcm_6c0000gn/T/opencode/reconcile_201042/`
(all gp 2.19.1, `/opt/homebrew/bin/gp -q -s 1000000000`, sequential, ≤300 s each; wall times in
the shell wrapper `date` stamps):

- `01_setup.log` — 201042o1/E₂ setup: torsion, ranks, gens, conductors, u, root numbers,
  `elllocalred` Tamagawa/Kodaira at 2,3,17,73. (08:43)
- `02_iso_explore.log`, `02b_iso_struct.log` — `ellisogeny(E0,T)` target = E₂_min; `ellisomat`
  structure; φ, φ̂, isomorphism coefficients. (08:43, 08:49)
- `03b_iso_verify.log` — φ̂φ=[3], φφ̂=[3] on all generators (all `eq=1`); φ(B_i)∈E₂, φ̂(S_j)∈E.
  (08:50)
- `04d_latA.log` — lattice A in the **non-saturated** Sv basis: |det|=3, dim 1 (reproduces side
  2); `ellsaturation` reveals E₂ basis ≠ saturated. (09:05)
- `05_sat.log` — saturation index: Sv→Sv2 coords |det|=3; Sv2∉⟨Sv⟩; idempotence. (09:14)
- `06e_lattices_sat.log` — **definitive**: 3·Sv2[i]∈⟨Sv⟩; lattice A in Sv2 basis |det|=9,
  factors (1,3,3), dim 2; lattice B class vectors rank_mod3=2, dim 2; SUM=4. (09:30)
- `07_308691_setup.log` — 308691b1/E′ setup; both bases saturated (index 1); local red. (09:33)
- `08_308691_lat.log` — 308691b1 lattice A in saturated basis: |det|=9, factors (1,3,3), dim 2;
  local red E/E′ at 3,37,103. (09:39)
- `09b_ratio_inputs.log` — μ₃(Q_p), hdim, Schaefer sizes, c_v(φ), ∏c_v·c_∞=1/3, ratio=3⁰;
  |E(Q)[φ]|=3, |E₂(Q)[φ̂]|=1. (09:50)
- Parser-diagnostic logs (no math): `test_for.log`, `test_for2.log`, `test_if.log`. Failed/draft
  gp scripts `04_lattice`, `04b_lattice`, `04c_latA`, `06`, `06b`, `06c`, `06d`, `09` are
  superseded by the above and kept only as provenance.

Repo files read (paths, unedited): `research/cqrf/problems/millennium/evidence/
sha3_isogeny_descent_201042o1.json`, `..._308691b1.json`, `sha3_n201042_descent.json`,
`sha3_n201042_descent_run.log`, `sha3_n308691_descent.json`; `tooling/
sha3_isogeny_descent.py`, `sha3_n201042_descent.py`; `research_notes/bsd_10_agents/
12_certify_phiphi_descent_201042.md`, `20_review_rank3_descent.md`, `23_descent_proof_audit.md`,
`17_m0_novelty.md`; `specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md`.

**BSD remains OPEN. No #Sha cardinality claim. This memo proves nothing about Ш finiteness; it
corrects one computational input (a Mordell–Weil saturation) and shows the rank-3 Ш[3]=0
statement is not undermined by side 2.**

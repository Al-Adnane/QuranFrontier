# 23 — Descent proof audit (Q2): reference-checker-style proof audit of the 3-isogeny descent package (2026-12-27)

Auditor: fresh Q2 subagent, dispatched to audit what is written and what the reviewers logged — not to
recompute. Builds on memo 20 (§2 crux analysis, §7 honest caveat list); does not redo it.
Integrity rules honored: every literature citation below was actually located this session (URL +
access date recorded; unreachable sources are marked NOT REACHED, never guessed). All machine numbers
are quoted from stored artifacts or from gp runs I logged this session (`opencode/q2_audit/`,
sequential, `/opt/homebrew/bin/gp -q -s 1000000000`, timeout 300 s/call). No computation was invented.
BSD remains OPEN; no #Sha claim is made here.

## 0. Artifacts audited (paths resolve under `research/cqrf/problems/millennium/` unless noted)

- Script `tooling/sha3_isogeny_descent.py` (367 lines; docstring + code) — read in full.
  Current working-copy sha256 `6d8b48e0cc42cf2b979e718b74379c74ec6ac5c179255d86cff0d739a85b43b0`.
  **Provenance note:** the evidence md cites script hashes `58d0189f…` (final) and `367b9d67…`
  (earlier); the current working copy matches neither. This is consistent with the drift the
  verification md itself documents (the diagnostic field `local_cassels_exp` was added after the
  stored JSONs were written) and with memo 20 §3, which reproduced results from the "current working
  copy" and verified the fresh digest `f36621a0…` for 308691b1 byte-exactly. Not a mathematics issue,
  but the data note should pin the script version it cites.
- Evidence `evidence/sha3_isogeny_descent_2026-12-27.md`,
  `evidence/sha3_isogeny_descent_verification_2026-12-27.md`,
  `evidence/sha3_family_2026-12-27/P3_FORMULA_CHECK.md`,
  `evidence/sha3_family_2026-12-27/FAMILY_RESULT.md` — read in full.
- Stored JSONs `sha3_isogeny_descent_1862a1_E5.json`, `_201042o1.json`, `_308691b1.json`,
  `_ctrl_1953g3.json` — read; local fields cross-read against the md tables.
- Spec `specs/SHA3_P3_PROOF_2026-12-27.md` (the written argument) and
  `specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md` (target of item 6) — read.
- Reviewer memos `research_notes/bsd_10_agents/20_review_rank3_descent.md` (§2, §7) and
  `19_sha3_descent_rank3_and_integrity.md` (retraction section) — read; quoted below with attribution.
- gp spot-checks I ran this session (logged in `research_notes/bsd_10_agents/opencode/q2_audit/`:
  `spotcheck.gp/.log`, `spotcheck2.gp/.log`, `spotcheck3.gp/.log`).

### Fresh gp confirmations this session (sequential; `spotcheck.log`)

For each of the three named curves, after the script's own setup (T moved to (0,0), flex tangent,
Velu quotient via `ellisogeny`):

| curve | N(E)/N(E′) | u_E / u_E′ | `elllocalred(E,3)` | `elllocalred(E′,3)` | tors E / E′ |
|---|---|---|---|---|---|
| 201042o1 | 201042 / 201042 | 1 / 1 | [4, 4, [1,0,0,0], 3] | [4, −4, [1,0,0,0], 3] | [3] / [] |
| 308691b1 | 308691 / 308691 | 1 / 1 | [4, 4, [1,0,0,0], 3] | [4, −4, [1,0,0,0], 3] | [3] / [] |
| 1862a1_E5 | 1862 / 1862 | 1 / 1 | [0, 1, [1,0,0,0], 1] | [0, 1, [1,0,0,0], 1] | [3] / [] |

(`elllocalred` layout in this PARI build: [v_p(Δ_min), Kodaira code, change-of-coords to minimal,
Tamagawa c_p]; Kodaira codes observed across the stored data: good→1, I_n→n+4, IV→4, IV*→−4. These
match the md local tables, the stored JSONs, and — per the verification md — the Sage
`tamagawa_number` cross-check.) So: **201042o1 and 308691b1 have additive type IV at 3 with c₃ = 3,
and type IV\* on E′ with c₃ = 3; 1862a1 has good reduction at 3 with c₃ = 1; E(Q)[3] = Z/3 and
E′(Q)[3] = 0 on all three.** The last two facts are the hypotheses Argument A needs (§5b), confirmed
fresh here and already stored (`"torsion": "[[3], []]"`).

u-scaling direction test (`spotcheck3.log`, ctrl_1953g3, the stored non-minimal-quotient case
u_E = 1, u_E′ = 3): `ellglobalred(Ep)` returns ch = [3, −507, 39, −19760];
v₃(Δ(Ep_work)) = 21, v₃(Δ(ellchangecurve(Ep, ch))) = 9 = v₃(Δ(ellminimalmodel(Ep))) (and the two
minimal models are coefficient-identical). So PARI's convention is **working model = u-scaled minimal
model** (Δ_work = u¹²·Δ_min up to units), which fixes the direction of the derivative identity (§2).

## 1. Schaefer's lemma — **PROVED-WITH-CITATION** (statement + hypotheses located and verified)

**Exact source located.** E. F. Schaefer, *Class groups and Selmer groups*, J. Number Theory 56
(1996), no. 1, 79–114, DOI 10.1006/jnth.1996.0006, MR1370197 (97e:11068). The ScienceDirect original
returned 403 (NOT REACHED), but the author's own updated version of the same paper is on arXiv:
**arXiv:1507.08324** (posted 2015; the author notes an error pointed out by K. Česnavičius "has been
fixed in this version"). I read it there: `https://arxiv.org/abs/1507.08324` and the full HTML,
accessed 2026-12-27. The lemma number matches both the repo's citation ("Schaefer, J. Number Theory
1996, Lemma 3.8", spec SHA3_P3_PROOF §1) and Miller–Stoll's ("Lemma 3.8 in [30]", §3 — see §3 below).

**Exact statement (Lemma 3.8, as printed in the arXiv version).** Let K be the completion of a number
field at a finite prime, A, A′ abelian varieties over K of the same dimension, ϕ: A → A′ a K-defined
isogeny, A₀(K) the points with nonsingular reduction (identity component of the Néron model), and
|ϕ′(0)| the normalized absolute value of the Jacobian determinant of ϕ at 0 ("does not depend on the
choice of parameters" — i.e. the invariant-differential ratio; on minimal models, the Néron
differential ratio). Then

  #A′(K)/ϕA(K) = |ϕ′(0)|⁻¹ · #A(K)[ϕ] · (#A′(K)/A′₀(K)) / (#A(K)/A₀(K)),

i.e. an **equality**, with the **codomain's** Tamagawa number in the numerator. The proof (snake
lemma + formal group at level n where log is an isomorphism + component groups; the step
"#A₀(K)/A₁(K) = #A′₀(K)/A′₁(K) since A, A′ are isogenous" is the standard equal-#Ẽ_ns(k̄) fact:
good — same #E(k̄); multiplicative — same a_p hence same split type, q∓1; additive — q in both cases)
is exactly the sketch recorded in the repo's spec SHA3_P3_PROOF §1. The sketch is faithful.

**Hypotheses: none on reduction type.** The statement is for an arbitrary isogeny over an arbitrary
local field of finite residue characteristic — good, multiplicative (split/nonsplit), and additive
(II, III, IV, star types) alike. This is the key point for the audit: **the lemma applies at the
additive type-IV/IV\* reduction at p = 3 of 201042o1 and 308691b1 without modification.** The only
p = 3-specific inputs are the derivative factor ||φ̂′(0)||₃ and #μ₃(Q₃) = 1 (§2).

**Orientation in the script.** The script computes #α(E(Q_p)) = #E(Q_p)/φ̂E′(Q_p) with φ̂: E′→E, i.e.
Lemma 3.8 with A = E′, A′ = E, ϕ = φ̂: #E(Q_p)/φ̂E′(Q_p) = ||φ̂′(0)||_p⁻¹ · #E′(Q_p)[φ̂] ·
c_p(E)/c_p(E′), and #E′(Q_p)[φ̂] = #μ₃(Q_p) (ker φ̂ ≅ μ₃ as Galois modules — Cartier duality of
ker φ = ⟨T⟩ ≅ Z/3; standard, and realized concretely by the script's α(P) = y(P), div y = 3(T)−3(O),
which the reviewer traced, memo 20 §1/§7). The script's factor order `mu * cE / cP` matches the
lemma's orientation exactly.

**Direction: equality, not merely an upper bound.** The script uses the formula as the exact image
size and confirms it from below by sampling (span ⊆ image trivially; |span| = formula by machine;
abort if span > formula; INCOMPLETE if span < formula). Since the lemma gives equality, the
sandwich is sound; memo 20 §7's phrasing "the upper bound '#image ≤ formula' is Schaefer" slightly
understates the lemma (it is an equality), but the script's logic is correct either way. The sampled
spans meet the formula at every prime of every stored run (`all_local_spans_meet_formula: true`),
and the family run reports the same for all 3827 curves (FAMILY_RESULT.md).

**Bad primes of the three named curves** (md table + stored JSONs + my §0 gp check at p = 3):
1862a1: 2 (I2/I6, c 2/2), 3 (good/good, c 1/1), 7 (IV/IV, c 3/3), 19 (I1/I3, c 1/3);
201042o1: 2 (I2/I6, c 2/2), 3 (IV/IV\*, c 3/3), 17 (I3/I1, c 3/1), 73 (I1/I3, c 1/3);
308691b1: 3 (IV/IV\*, c 3/3), 37 (I3/I1, c 3/1), 103 (I1/I3, c 1/3).
All types (good, multiplicative I_n split/nonsplit, additive IV/IV\*) are covered by the lemma with no
extra hypotheses. The Tamagawa numbers were independently cross-checked in Sage
(verification md: "identical to the table above, all three curves"; P3_FORMULA_CHECK §3: 0 mismatches
at 3 over 3827 curves), and memo 20 §5 independently confirmed the p = 37 chain for 308691b1.

**One caveat to record (do NOT over-cite).** Miller–Stoll (arXiv:1010.3334, §2) remark that "this
everything we do still works for ℓ = 3, under the condition that E and E′ have no special fibers of
type IV or IV\*". That caveat concerns **their** explicit kernel description (Theorem 7.1), not
Schaefer's Lemma 3.8, and the repo does not use Miller–Stoll's machinery at all. The two rank-3
curves sit exactly in the excluded stratum (IV/IV\* at 3), so a future writer must **not** cite
Miller–Stoll for the p = 3 IV/IV\* local images; cite Schaefer Lemma 3.8 plus the repo's per-curve
machine checks (P3_FORMULA_CHECK: the (IV,IV\*) stratum, 177 curves, dim 1, span = formula).

## 2. The p = 3 local formula — **PROVED-WITH-CITATION** (derivation) + **CONDITIONAL-MACHINE-SUPPORTED** (inputs)

The two forms to compare (script docstring step 3 and P3_FORMULA_CHECK §1):

  (F1)  dim α(E(Q₃)) = v₃(c₃(E)/c₃(E′)) + 1 − v₃(φ′(0)_N)
  (F2)  dim α(E(Q₃)) = v₃(c₃(E)/c₃(E′)) + 1 + v₃(u_E) − v₃(u_E′)   [script's `ratio *= 3^(1+v3(uE)-v3(uP))`]

Step-by-step derivation audit:

1. Lemma 3.8 with ϕ = φ̂: #α(E(Q₃)) = #E(Q₃)/φ̂E′(Q₃) = ||φ̂′(0)||₃⁻¹ · #E′(Q₃)[φ̂] · c₃(E)/c₃(E′).
   No reduction-type hypothesis (§1) — valid at IV/IV\*.
2. #E′(Q₃)[φ̂] = #μ₃(Q₃) = 1: Q₃ contains no primitive cube root of unity (Q₃(ζ₃)/Q₃ is the ramified
   quadratic extension) — standard; P3_FORMULA_CHECK §1 states it; script's `mu = 3 if (p != 3 and
   p % 3 == 1) else 1` gives mu = 1 at p = 3 ✓.
3. ||φ̂′(0)||₃⁻¹ = 3^{v₃(φ̂′(0)_N)} (normalized |π| = q⁻¹ = 1/3, per Schaefer's normalization).
   φ′(0)·φ̂′(0) = 3 on any model ((φ̂φ)\*ω_E = [3]\*ω_E = 3ω_E), so on Néron differentials
   v₃(φ̂′(0)_N) = 1 − v₃(φ′(0)_N), giving ||φ̂′(0)||₃⁻¹ = 3^{1−v₃(φ′(0)_N)}. With step 2: (F1) ✓.
   (This is exactly Miller–Stoll's p = ℓ correction: "#E(Q_p)/φ′(E′(Q_p)) … has to be multiplied by
   ℓ^{v_ℓ(γ′)}", §3, with γ′ = φ̂′(0) on minimal differentials — consistent.)
4. **The claimed identity φ′(0)_N = φ′(0)_model · u_E′/u_E — verified.** Algebraically: if the
   working model is the u-scaled minimal model (E_work ≅ (x,y) = (u²x_min, u³y_min)E_min), then
   ω_work = (1/u)·ω_min, i.e. ω_min = u·ω_work, and φ′(0)_N·ω_{E,min} = φ\*ω_{E′,min} =
   u_E′·φ′(0)_model·ω_{E′,work} = (u_E′/u_E)·φ′(0)_model·ω_{E,min}, so φ′(0)_N =
   (u_E′/u_E)·φ′(0)_model. The direction hinges on PARI's `ellglobalred` convention, which I pinned
   numerically (§0): `ellchangecurve(Ep, ellglobalred(Ep)[2])` returns the minimal model and drops
   v₃(Δ) by exactly 12·v₃(u) (21 → 9 for u = 3, ctrl_1953g3) — working = u-scaled minimal, so the
   identity holds **as claimed in P3_FORMULA_CHECK** (u_E′/u_E, not u_E/u_E′). Substituting into
   (F1): v₃(φ′(0)_N) = v₃(φ′(0)_model) + v₃(u_E′) − v₃(u_E), so (F1) = (F2) **iff
   v₃(φ′(0)_model) = 0**.
5. v₃(φ′(0)_model) = 0 — machine-verified, not proved here. The script asserts "Velu, φ′(0) = 1 on
   these models" (docstring step 2); only v₃ = 0 is needed. P3_FORMULA_CHECK §3 reports the
   two-form scaling term "1 + v3(u_E) − v3(u_E′)" (PARI) vs "1 − v3(φ′(0)_N)" (Sage,
   `scaling_factor()` of isogeny∘minimal-iso, computed directly on Néron differentials): **0
   mismatches over 3827 curves**, with φ′(0)_N = 3 on 722 curves (v₃ = 1) and = 1 on 3105 — these
   exercise the scaling term. The Sage runs are genuine per the memo 19 retraction (byte-identical
   timed reruns, `evidence/sage_rerun_2026-12-27/`). The two rank-0 controls with u = 3 at 3
   (1638j3, 1953g3) calibrate the scaling against known Ш[3] = (Z/3)² (excess 2 on both).
   For ctrl_1953g3 the arithmetic closes by hand: u_E = 1, u_E′ = 3, c₃ = 2/2 ⇒ (F2) gives
   0 + 1 + 0 − 1 = 0 = stored `dim_alpha_formula` ✓, and (F1) requires v₃(φ′(0)_N) = 1, i.e.
   φ′(0)_N = 3·unit = (u_E′/u_E)·φ′(0)_model ✓ consistent with step 4.

**Missing hypotheses at additive reduction at 3: none for the formula.** Lemma 3.8 is
reduction-type-independent (§1); μ₃(Q₃) = 1 is standard; the u-identity is pure algebra (§0/§4).
One honest gap to flag: the integrality range v₃(φ′(0)_N) ∈ {0,1} is **not** covered by a cited
theorem for ℓ = 3 with IV/IV\* fibers — Miller–Stoll's Lemma 3.4 (|γ′| ∈ {1, ℓ}, i.e. w = v_ℓ(γ′) ∈
{0,1}) is proved for ℓ > 3, and their ℓ = 3 remark excludes IV/IV\* (§1 caveat). But this does not
affect correctness: (F1) holds for any value of v₃(φ′(0)_N) (it is Lemma 3.8 + φ′φ̂′ = 3), and the
resulting dimension is independently confirmed by the sampled span on every curve (0/3827 mismatches,
two implementations). On the actual data v₃(φ′(0)_N) ∈ {0,1} is machine-verified (Sage: 722/3105
split). The p = 3 formula is therefore PROVED-WITH-CITATION as a derivation, with its numeric inputs
CONDITIONAL-MACHINE-SUPPORTED.

## 3. Cassels ratio — **CITED-STANDARD** (formula located; original paper NOT REACHED)

**Formula (as used by the script and the verification md):**

  #Sel^φ(E) / #Sel^φ̂(E′) = (∏_v c_v(φ)) · |E(Q)[φ]| / |E′(Q)[φ̂]|,  with c_∞ = 1/3.

**Source located.** The formula is stated and used in R. L. Miller, M. Stoll, *Explicit isogeny
descent on elliptic curves*, arXiv:1010.3334v2 (2011), accepted for publication in Mathematics of
Computation — §6 "Cassels' formula": #Sel^{(φ)}(Q,E)/#Sel^{(φ′)}(Q,E′) =
(#E(Q)[φ]/#E′(Q)[φ′])·(Ω(E′)/Ω(E))·∏_q (c_q(E′)/c_q(E)), attributed there to **Cassels [6] =
J. W. S. Cassels, *Arithmetic on curves of genus 1. VIII. On conjectures of Birch and
Swinnerton-Dyer*, J. reine angew. Math. 217 (1965), 180–189** (pages per Miller–Stoll's reference
list; one search hit gave 180–199 — the paper itself was not reached, so the page range and any
internal lemma number are unverified). I read Miller–Stoll at `https://arxiv.org/html/1010.3334v2`,
accessed 2026-12-27. The repo's spec cites "Cassels, J. reine angew. Math. 217 (1965), Lemma; in the
form used by Schaefer and Stoll" — consistent with Miller–Stoll's unspecific attribution; the exact
lemma within Cassels is NOT REACHED (paywall/not fetched) and should not be numbered in the data note.
Schaefer–Stoll, *How to do a p-descent on an elliptic curve*, Trans. Amer. Math. Soc. 356 (2004),
1209–1231 (Miller–Stoll's reference [32], "our reference for the following") is the general theory
source; it was NOT REACHED (not fetched) and is cited only via Miller–Stoll.

**Orientation.** #Sel^φ/#Sel^φ̂ with φ: E→E′ in the numerator — matches the script
(`dim_phi = dim_hat + ratio_exp`, `ratio_exp = 1 − 1 + Σv₃(c_E′/c_E) + (v₃u_E′ − v₃u_E)`) and the
verification md table. Cross-checked against Miller–Stoll Lemma 6.2 (dim Sel^{(φ)} + #Σ₁ + w =
dim Sel^{(φ′)} + #Σ₂ + dim E(Q)[φ], w = v_ℓ(γ′)): with dim E(Q)[φ] = 1 this gives
dim Sel^φ − dim Sel^φ̂ = (#Σ₂−#Σ₁) + 1 − w, and 1 − w = 1 − v₃(φ̂′(0)_N) = v₃(φ′(0)_N) =
v₃(u_E′) − v₃(u_E) (§2 step 4) — the exponents match the script's `ratio_exp` exactly.

**c_∞ = 1/3.** φ has odd degree 3, hence is surjective on E(R) (identity component ≅ circle);
coker φ(R) = 0; E(R)[φ] = ⟨T⟩ has order 3 (T real, stored `disc_signs` nonzero ⇒ E(R) has a
component, T ∈ E(R)); so c_∞(φ) = |coker|/|E(R)[φ]| = 1/3 ✓ (verification md lines 30–31; memo 20
§5 global product). The verification md's c_v(φ) tables (E5: (1,1,1,3)@finite, ∏ incl. ∞ = 1;
201042o1: (1,1,1/3,3), ∏ = 1/3; 308691b1: (1,1/3,3), ∏ = 1/3) reproduce
3^{dim Sel^φ − dim Sel^φ̂} = 3, 1, 1 after multiplying by |E(Q)[φ]|/|E′(Q)[φ̂]| = 3 ✓ (E5: 1·3 = 3 =
3^{2−1}; others: (1/3)·3 = 1 = 3^{2−2}). Memo 20 §5 verified the p = 37 local chain and the global
product for 308691b1 independently.

**Verdict.** CITED-STANDARD: the formula is a published theorem (Cassels 1965, as restated in
Miller–Stoll §6, reached); the repo cites it, does not re-prove it (correctly); orientation and
c_∞ factor check out; internal consistency (`ratio_from_local_dims == cassels_ratio_exp` on every
stored run, memo 20 §3) is machine-supported.

## 4. The exact sequence 0 → E(Q)/3E(Q) → Sel₃ → Ш[3] → 0 — **CITED-STANDARD** (re-audit confirms memo 20)

**Precise statement and hypotheses.** Sel₃ here is the **full E[3]-Selmer group**
Sel^{(3)}(E/Q) = ker(H¹(Q,E[3]) → ∏_v H¹(Q_v,E[3])) — the kernel of local maps into cohomology, not
a flat/strict Selmer variant. The sequence is exact with no extra hypotheses beyond E/Q elliptic and
the [3]-Kummer sequence 0 → E[3] → E →[3] E → 0:
- Injectivity: ker(H¹(Q,E[3]) → H¹(Q,E)) = im(E(Q)/3E(Q) → H¹(Q,E[3])) (connecting map of [3]);
  these classes are locally in im(E(Q_v)) hence in Sel₃.
- Exactness at Sel₃: c maps to 0 in Ш[3] iff its image in H¹(Q,E) vanishes iff c ∈ E(Q)/3E(Q).
- Surjection onto Ш[3] — **this is where local triviality is used**: given x ∈ Ш[3] ⊆ H¹(Q,E)[3],
  x lifts to some c ∈ H¹(Q,E[3]) (ker of [3]\* = im of the E[3]-pushforward); x locally trivial
  means x|_Qv = 0 in H¹(Q_v,E), and since the local image of H¹(Q_v,E[3]) → H¹(Q_v,E) is
  E(Q_v)/3E(Q_v) ⊆ im(E(Q_v)), the restriction c|_Qv lies in im(E(Q_v)) for every v, i.e. c ∈ Sel₃.
- dim E(Q)/3E(Q) = r + dim_{F₃} E(Q)[3] = r + 1 (Mordell–Weil E(Q) ≅ Z^r ⊕ Z/3; E(Q)[3] = ⟨T⟩ given;
  stored `torsion: [[3], …]` and my §0 gp `elltors` confirm [3] on all three curves).

Memo 20 §2 traced this and found it correct ("x ∈ Ш[3] means 3x = 0 in H¹(Q,E), locally trivial;
ker[3] = imρ from the [3]-Kummer sequence, so x = ρ(c) with c locally in im(E(Q_v)→H¹(Q_v,E[3])),
i.e. c ∈ Sel_3. So dim Sel_3 = (r+1) + dim Ш[3] exactly. ✓"). I re-trace it above and agree; the
parenthetical is right in substance.

**Sources located.** Miller–Stoll state it in their introduction (reached, 2026-12-27): "for each
ℓ≥1, there is a finite computable group Sel^{(ℓ)}(Q,E) … and an exact sequence of abelian groups
0 → E(Q)/ℓE(Q) → Sel^{(ℓ)}(Q,E) → Ш(Q,E)[ℓ] → 0". The standard book source is Silverman, *The
Arithmetic of Elliptic Curves*, 2nd ed. (GTM 106), Ch. 10 (Galois cohomology / Selmer and
Shafarevich–Tate groups) — the book was NOT REACHED this session; a community pointer (Math
StackExchange question 802775) locates it "pg. 331 onwards" in the 2nd edition, unverified. The form
of the sequence is also confirmed by a MathWorld "Selmer Group" search snippet ("0->E(K)/nE(K)->
Sel^{(n)}-> Ш(E/K)[n]->0", seen in search results, page not fetched). Verdict: CITED-STANDARD; the
reviewer's trace stands.

## 5. The squeeze — the crux. Verdicts: (a) upper bound is a theorem but not via the local-compatibility step; (b) Argument A's identity is **PROVED**; (c) downstream chain confirmed. The single gating link (Argument A's identity) is CLOSED.

Notation: Š(A)[ψ] = Ш(A)[ψ] = kernel of ψ\* on Š(A); φ: E→E′, φ̂: E′→E, φ̂φ = [3] on E, φφ̂ = [3] on
E′ (both automatic for dual isogenies).

### 5(c) first (it gates both arguments): the downstream chain — **CONFIRMED**

  0 → Š(E)[φ] → Š(E)[3] → Š(E′)[φ̂]   (and symmetrically for E′).

- ker φ\* ∩ Š[3] = Š(E)[φ], and Š(E)[φ] ⊆ Š(E)[3]: ker φ\* = Š(E) ∩ im(H¹(Q,E[φ]) → H¹(Q,E)), and
  E[φ] = ⟨T⟩ ≅ Z/3 (trivial module), so H¹(Q,E[φ]) = H¹(Q,Z/3) is an F₃-space — its image consists
  of 3-torsion classes.
- im φ\* ⊆ Š(E′)[φ̂]: φ̂φ = [3] ⇒ φ̂\*∘φ\* = [3]\* = multiplication by 3 on H¹(Q,E), which kills Š[3].
- Hence dim Š(E)[3] ≤ dim Š(E)[φ] + dim Š(E′)[φ̂], and symmetrically for E′.

This is the sequence Miller–Stoll display in the proof of their Lemma 6.3 ("0 ⟶ Ш(Q,E)[ϕ] ⟶
Ш(Q,E)[ℓ] ⟶ Ш(Q,E′)[ϕ′]," reached 2026-12-27); memo 20 §2 verified it independently ("im φ_* ⊆
Ш(E')[φ̂] because φ̂φ=[3], and dim Ш[3] = dim Ш[φ] + dim im φ_*"); I re-derive it above. Confirmed.

### 5(b) Argument A's identity — **PROVED** (this audit); the candidate route survives

**Claim.** Under E′(Q)[φ̂] = 0 and E(Q)[3] = Z/3:

  dim E′(Q)/φE(Q) + dim E(Q)/φ̂E′(Q) = dim E(Q)/3E(Q) = r + 1.

**Proof (four-term exact sequence + diagram chase).** For φ̂φ = [3] the sequence

  0 → E′(Q)[φ̂]/φ(E(Q)[3]) → E′(Q)/φE(Q) →^{α} E(Q)/3E(Q) →^{β} E(Q)/φ̂E′(Q) → 0,
  α(P′) = φ̂(P′) mod 3E(Q),  β(P) = P mod φ̂E′(Q)

is exact. Verification of each step (all I did by hand this session):
- α well-defined: P′ ↦ P′+φ(P) gives φ̂P′ − 3P ≡ φ̂P′ mod 3E(Q) (uses φ̂φ = [3]).
- ker α = {P′ : φ̂(P′) ∈ 3E(Q)}/φE(Q). If φ̂(P′) = 3Q then φ̂(P′−φ(Q)) = 3Q − φ̂φ(Q) = 0, so
  P′ ∈ E′(Q)[φ̂] + φE(Q); conversely φ̂(E′(Q)[φ̂]) = 0. And E′(Q)[φ̂] ∩ φE(Q) = φ(E(Q)[3]):
  φ(Q) killed by φ̂ ⇒ 3Q = φ̂φ(Q) = 0. So ker α ≅ E′(Q)[φ̂]/φ(E(Q)[3]).
- β well-defined and surjective (3E(Q) = φ̂φ(E(Q)) ⊆ φ̂E′(Q)); ker β = φ̂E′(Q)/3E(Q) = im α.
With E′(Q)[φ̂] = 0 the first term vanishes, α is injective, and

  dim E′(Q)/φE(Q) = dim φ̂E′(Q)/3E(Q) = dim ker β,

so the sum telescopes to dim E(Q)/3E(Q) = r + dim E[3](Q) = r + 1. ∎

**Citation for the four-term sequence.** It is stated in Schaefer, *Class groups and Selmer groups*
§2 (arXiv:1507.08324, reached 2026-12-27): "If ϕ is a map from A to A′ and ϕ′ is a map from A′ to A
with the property that ϕ′∘ϕ = [n] then the following is an exact sequence … 0 →
A′(K)[ϕ′]/ϕ(A(K)[n]) → A′(K)/ϕA(K) → A(K)/nA(K) → A(K)/ϕ′A′(K) → 0" — with A = E, A′ = E′,
ϕ = φ, ϕ′ = φ̂, n = 3 this is exactly the sequence above. Miller–Stoll use it in the proof of their
Lemma 6.3 (third displayed sequence, reached 2026-12-27): "0 = E′(Q)[ϕ′] → E′(Q)/ϕE(Q) →
E(Q)/ℓE(Q) → E(Q)/ϕ′E′(Q) → 0". The repo's spec SHA3_P3_PROOF §4 displays the same sequence. So
Argument A's identity is a standard theorem, cited in three reached sources and re-derived here.

**Hypotheses, exactly.** (i) φ̂φ = [3], φφ̂ = [3] — automatic. (ii) E′(Q)[φ̂] = 0 — true for the three
curves and the whole family: φ̂ has kernel ≅ μ₃, and μ₃(Q) = 0 (standard, Q has no primitive cube
root of 1); moreover E′(Q)[3] = 0 (trivial torsion) — machine-verified: stored JSONs `"torsion":
"[[3], []]"` and my fresh gp `elltors(Ep)[2] = []` (§0). (iii) E(Q)[3] = Z/3 — given (stored torsion
[3]; gp-confirmed). **Rank invariance rank E = rank E′ is NOT needed for the identity** (the
telescoping uses only rank E); it is nevertheless standard (finite kernel both ways: φ and φ̂ give
mutually finite-index maps on Mordell–Weil modulo torsion) and machine-verified here (stored
`rank_Ep_bounds: "[3, 3]"` / `"[2, 2]"`; ellrank run on Ep in the main-script mode).

**The task's candidate route survives — and is stronger than needed.** The route
"T ∉ φ̂(E′(Q)) because φ̂(P′) = T ⇒ φ(T) = 0 = φφ̂(P′) = [3]P′ ⇒ P′ ∈ E′(Q)[3] = 0 ⇒ P′ = O ⇒ T = O,
contradiction; so δ = 1 and LHS = dim E′(Q)/3E′(Q) + 1 = (r′ + dim E′[3](Q)) + 1 = r + 1" is correct
step by step (I checked each implication; E′(Q)[3] = 0 is the machine-verified input). But note:
(i) the identity holds **unconditionally** under E′(Q)[φ̂] = 0 — the T ∉ φ̂(E′(Q)) argument is not
needed, because the four-term sequence forces dim E′(Q)/φE(Q) = dim φ̂E′(Q)/3E(Q) directly; and
(ii) in memo 20's δ-decomposition, δ = 1 **always** under the hypotheses — the δ = 0 branch
(T ∈ φ̂(E′(Q))) is impossible by exactly the candidate-route argument. So memo 20 §2's hesitation
("curve-dependent, not identically r+1") is resolved: the ingredient he was missing is the
four-term exact sequence, which is cited (Schaefer §2, Miller–Stoll Lemma 6.3) and re-derived here.
What remains cited-not-proved in this link: the four-term sequence itself (cited + re-derived), the
two Selmer sequences 0 → E′(Q)/φE(Q) → Sel^φ → Š(E)[φ] → 0 and 0 → E(Q)/φ̂E′(Q) → Sel^φ̂ → Š(E′)[φ̂] → 0
(standard; Miller–Stoll display both, reached), and the structure theorem for E(Q)/3E(Q) (standard).

### 5(a) Argument B's upper bound — **a theorem, but not via the local-compatibility step; the step is not needed**

Memo 20 §2 could not close the local compatibility of the filtration route (0 → ⟨T⟩ → E[3] → μ₃ → 0
via e₃(·,T); map Sel₃ → H¹(Q,μ₃) = Q\*/Q\*³; kernel injects into Sel^φ; image should land in the
φ̂-Kummer image). The filtration itself is correct (e₃(·,T) has kernel ⟨T⟩^⊥ = ⟨T⟩ — order 3, contains
⟨T⟩ since e₃ is alternating — and image μ₃ by nondegeneracy). But the audit does **not** need that
route, and the upper bound

  dim Sel₃ ≤ dim Sel^φ + dim Sel^φ̂

is a theorem by a dimension count that bypasses the local step entirely:

- dim Sel₃ = (r+1) + dim Š[3]  (§4 exact sequence).
- dim Sel^φ + dim Sel^φ̂ = [dim E′(Q)/φE(Q) + dim Š(E)[φ]] + [dim E(Q)/φ̂E′(Q) + dim Š(E′)[φ̂]]
  (the two Selmer sequences, §5b) = (r+1) + dim Š(E)[φ] + dim Š(E′)[φ̂]  (Argument A's identity, §5b).
- Hence the upper bound ⟺ dim Š[3] ≤ dim Š(E)[φ] + dim Š(E′)[φ̂], which is §5(c), a standard theorem.

So Argument B's upper bound is equivalent to (Argument A's identity) + (the downstream chain) — both
now cited/re-derived. Memo 20's observation that "they are two faces of the same missing ingredient"
is exactly right, and the missing ingredient (the four-term sequence) is resolved. The
local-compatibility step the reviewer could not close is **not required** for the upper bound; the
audit neither confirms nor refutes it (it is simply unnecessary). Note also: Miller–Stoll's Lemma 6.3
gives a related bound r + dim Ш[ℓ] ≤ dim Sel^φ + dim Sel^φ̂ − dim E(Q)[φ] for ℓ > 3, but their ℓ = 3
remark excludes IV/IV\* fibers (§1) — do not cite Lemma 6.3 for the two rank-3 curves; the repo's
route (four-term sequence + downstream chain) has no such exclusion.

### 5 — the squeeze, closed

excess = dim Sel^φ + dim Sel^φ̂ − (r+1) = dim Š(E)[φ] + dim Š(E′)[φ̂] (§5b + Selmer sequences).
excess = 0 ⇒ Š(E)[φ] = Š(E′)[φ̂] = 0 ⇒ Š(E)[3] = Š(E′)[3] = 0 (§5c, symmetrically). This is exactly
the script's conclusion logic and spec SHA3_P3_PROOF §4. **The single gating link — Argument A's
identity, i.e. the four-term exact sequence — is CLOSED.** The theorem "excess = 0 ⇒ Ш[3] = 0" is now
PROVED modulo: the cited standard theorems (§1 Lemma 3.8, §3 Cassels ratio, §4 Selmer sequence, §5b
four-term sequence, §5c downstream chain — all reached or standard), the machine data (ranks via two
independent 2-descents — mwrank tables + PARI `ellrank`, LMFDB/Cremona cross-check per FAMILY_RESULT
"Rank provenance"; local spans; Tamagawa numbers; torsion), and correctness of PARI/Sage. Nothing in
the mathematical chain remains a GAP.

## 6. Proposed exact wording for the data note (per link)

For each link in "excess = 0 ⇒ Ш[3] = 0", what may be stated:

| link | status | wording / citation |
|---|---|---|
| Local image size #α(E(Q_p)) = #μ₃(Q_p)·c_p(E)/c_p(E′)·(3-scaling at 3) | **PROVED-WITH-CITATION** (theorem) + **CONDITIONAL-MACHINE-SUPPORTED** (the equality image = sampled span) | "By Schaefer's lemma [Schaefer, J. Number Theory 56 (1996) 79–114, Lemma 3.8; author's updated version arXiv:1507.08324], #E(Q_p)/φ̂E′(Q_p) = ‖φ̂′(0)‖_p⁻¹·#μ₃(Q_p)·c_p(E)/c_p(E′) — an equality, for any isogeny over any local field, with no restriction on reduction type. Explicit p-adic points realise exactly this many classes at every prime (machine-bounded, O(p^24); classes depend only on valuation mod 3 and unit mod 9), so the local images are exactly the sampled spans." Do **not** cite Miller–Stoll for the p = 3 IV/IV\* case (§1 caveat). |
| p = 3 formula, both forms | **PROVED-WITH-CITATION** (derivation) + **CONDITIONAL-MACHINE-SUPPORTED** (inputs c₃, u, v₃(φ′(0)_N)) | "At p = 3, #μ₃(Q₃) = 1 and φ′(0)φ̂′(0) = 3 give dim α(E(Q₃)) = v₃(c₃(E)/c₃(E′)) + 1 − v₃(φ′(0)_N); with φ′(0)_N = φ′(0)_model·u_E′/u_E (PARI's ellglobalred scaling; verified direction) and v₃(φ′(0)_model) = 0 (machine-checked over 3827 curves against Sage's direct Néron-differential computation, 0 mismatches) this equals the script's 1 + v₃(u_E) − v₃(u_E′). The additive type-IV/IV\* reduction at 3 of 201042o1 and 308691b1 requires no extra hypothesis: Schaefer's lemma is reduction-type-independent." |
| Cassels ratio #Sel^φ/#Sel^φ̂ = (∏_v c_v)·|E(Q)[φ]|/|E′(Q)[φ̂]|, c_∞ = 1/3 | **CITED-STANDARD** | "By Cassels' formula [Cassels, J. reine angew. Math. 217 (1965) 180–189, as stated in Miller–Stoll, Math. Comp. / arXiv:1010.3334 §6], #Sel^φ(E)/#Sel^φ̂(E′) = (∏_v c_v(φ))·|E(Q)[φ]|/|E′(Q)[φ̂]|; φ has odd degree, hence is surjective on E(R), and |E(R)[φ]| = 3, so c_∞ = 1/3." (Do not give a lemma number inside Cassels — the original was not reached.) |
| 0 → E(Q)/3E(Q) → Sel₃ → Ш[3] → 0 | **CITED-STANDARD** | "The full E[3]-Selmer group sits in the exact sequence 0 → E(Q)/3E(Q) → Sel₃(E/Q) → Ш(E/Q)[3] → 0 [Miller–Stoll, intro; Silverman, *Arithmetic of Elliptic Curves* 2nd ed., Ch. 10]; dim E(Q)/3E(Q) = r + 1 since E(Q)[3] = Z/3." |
| Argument A identity dim E′(Q)/φE(Q) + dim E(Q)/φ̂E′(Q) = r+1 | **PROVED** (four-term exact sequence; re-derived; cited) | "The four-term exact sequence 0 → E′(Q)[φ̂]/φ(E(Q)[3]) → E′(Q)/φE(Q) → E(Q)/3E(Q) → E(Q)/φ̂E′(Q) → 0 [Schaefer 1996 §2; Miller–Stoll Lemma 6.3] with E′(Q)[φ̂] = μ₃(Q) = 0 and E(Q)[3] = Z/3 gives dim E′(Q)/φE(Q) + dim E(Q)/φ̂E′(Q) = dim E(Q)/3E(Q) = r + 1." |
| Downstream chain 0 → Š[φ] → Š[3] → Š[φ̂] | **CITED-STANDARD** (reviewer-verified; re-derived) | "Since φ̂φ = [3], φ\* maps Š(E)[3] into Š(E′)[φ̂] with kernel Š(E)[φ], so dim Š[3] ≤ dim Š[φ] + dim Š[φ̂] [Miller–Stoll Lemma 6.3]." |
| Conclusion excess = 0 ⇒ Ш[3] = 0 | **PROVED** (modulo cited theorems + machine data + software correctness) | "excess = dim Š(E)[φ] + dim Š(E′)[φ̂]; excess = 0 forces both to vanish, hence Ш(E)[3] = Ш(E′)[3] = 0. This is a proof of the 3-primary vanishing, conditional on the cited theorems and on the machine data (ranks from two independent 2-descents; local spans; Tamagawa numbers; software correctness). It is not a machine-proof of the cited theorems, and it says nothing about Š finiteness, #Š, or BSD." |

**What the p = 3 additive-reduction hypotheses do and do not require.**
- They require **nothing beyond Schaefer's general hypotheses** (any isogeny, any local field): the
  lemma applies at type IV/IV\* without modification. No semistability hypothesis is needed anywhere.
- The p = 3-specific inputs are: #μ₃(Q₃) = 1 (standard); the derivative factor
  ‖φ̂′(0)‖₃⁻¹ = 3^{1−v₃(φ′(0)_N)} (φ′φ̂′ = 3); the u-scaling identity
  φ′(0)_N = φ′(0)_model·u_E′/u_E (algebra + verified PARI convention); v₃(φ′(0)_model) = 0
  (machine-checked over the family); and the Tamagawa numbers c₃(E), c₃(E′) from Tate's algorithm
  (two implementations agree, 0/3827 mismatches at 3).
- They do **not** require the Miller–Stoll "no IV/IV\*" exclusion — that caveat is about their
  Theorem 7.1 explicit-kernel machinery at ℓ = 3, which this descent does not use. Do not cite
  Miller–Stoll Lemma 3.4/6.3 or their ℓ = 3 remark for the p = 3 IV/IV\* local images; cite Schaefer
  Lemma 3.8 plus the repo's per-curve machine checks (P3_FORMULA_CHECK (IV,IV\*) stratum: 177 curves,
  dim 1, span = formula).
- The integrality range v₃(φ′(0)_N) ∈ {0,1} is not covered by a cited theorem at ℓ = 3 with IV/IV\*
  (Miller–Stoll Lemma 3.4 is ℓ > 3), but it is machine-verified on the data and irrelevant to
  correctness (the formula holds for any value; the span check confirms the result).

## 7. Provenance notes (non-mathematical)

- **Script hash drift.** Current working copy sha256 `6d8b48e0…` ≠ the hashes cited in the evidence md
  (`58d0189f…` final, `367b9d67…` earlier). Consistent with the documented `local_cassels_exp`
  field drift (verification md "Stored-field drift"; memo 20 §3 reproduced results from the current
  working copy and verified the fresh 308691b1 digest `f36621a0…` byte-exactly). The data note should
  pin the script version it cites.
- **Stored vs fresh digests.** Stored JSON `digest` fields (E5 `f648cd42…`, 201042o1 `d98eea72…`,
  308691b1 `7dff5cae…`) are digests of the stored payloads; the verification md's "fresh digests"
  (`020e1ba3…`, `59a5d7d3…`, `f36621a0…`) are digests of reruns that include `local_cassels_exp`.
  The verification md states this explicitly; memo 20 §3 confirmed the fresh 308691b1 digest is
  genuine. No discrepancy.
- **Sage evidence.** P3_FORMULA_CHECK / FAMILY_RESULT cite Sage 10.9 runs. Per the memo 19 retraction
  (and its CORRECTION), Sage 10.9 is installed off-PATH at
  `~/Applications/SageMath-10-9.app/Contents/Frameworks/Sage.framework/Versions/10.9/local/bin/sage`
  and the runs were reproduced byte-identically on timed reruns
  (`evidence/sage_rerun_2026-12-27/`). I did not re-run Sage this session; I cite these as
  repo-stored, retraction-verified artifacts.
- **gp spot-checks this session** (`opencode/q2_audit/spotcheck*.log`): p = 3 local data and torsion
  for the three named curves (§0 table); u-scaling direction for ctrl_1953g3 (§0). Sequential,
  `/opt/homebrew/bin/gp -q -s 1000000000`, 300 s timeout/call, all finished well inside.

## 8. Verdict summary

| item | verdict |
|---|---|
| 1. Schaefer's lemma | **PROVED-WITH-CITATION** — located (JNT 56 (1996) 79–114, Lemma 3.8; arXiv:1507.08324 reached 2026-12-27); equality; codomain Tamagawa in numerator; **no reduction-type hypothesis**; applies at additive IV/IV\* at 3. |
| 2. p = 3 local formula | **PROVED-WITH-CITATION** (derivation) + **CONDITIONAL-MACHINE-SUPPORTED** (inputs); the two forms are equal (u-identity verified algebraically + numerically; v₃(φ′(0)_model) = 0 machine-checked over 3827 curves). No missing hypothesis at additive reduction at 3. |
| 3. Cassels ratio | **CITED-STANDARD** — formula located via Miller–Stoll §6 (reached), attributed to Cassels 1965 (J. reine angew. Math. 217, 180–189; original NOT REACHED, paywall); orientation (φ numerator) and c_∞ = 1/3 check out; exponent consistency with Miller–Stoll Lemma 6.2 verified. |
| 4. Exact sequence 0 → E(Q)/3E(Q) → Sel₃ → Ш[3] → 0 | **CITED-STANDARD** — Sel₃ is the full E[3]-Selmer group; local triviality used in the surjection and exactness; dim = r+1; reviewer's trace (memo 20 §2) re-confirmed; sources: Miller–Stoll intro (reached), Silverman AEC 2nd ed. Ch. 10 (book not reached). |
| 5. The squeeze | **(a)** upper bound dim Sel₃ ≤ dim Sel^φ + dim Sel^φ̂ is a **theorem** — equivalent to (Arg A identity) + (downstream chain); the local-compatibility step is **not needed** (neither confirmed nor refuted). **(b)** Argument A's identity is **PROVED** (four-term exact sequence, cited Schaefer §2 + Miller–Stoll Lemma 6.3, re-derived); candidate route survives; δ = 0 branch impossible. **(c)** downstream chain **confirmed**. **Single gating link (Arg A identity) CLOSED.** |
| 6. Data-note wording | §6 table: per-link PROVED-WITH-CITATION / CITED-STANDARD / CONDITIONAL-MACHINE-SUPPORTED, with exact citations and the p = 3 additive-reduction do/don't-require list. |

**What remains open / caveated.** The cited theorems are cited, not re-proved in the repo (all were
located this session except Cassels' original paper and Schaefer–Stoll 2004, marked NOT REACHED).
The machine data is conditional on PARI/Sage correctness and finite p-adic precision (classes depend
only on valuation mod 3 and unit mod 9, far inside O(p^24) — P3_FORMULA_CHECK §5). Family ranks rest
on two 2-descents (mwrank tables + PARI `ellrank`, 0 conflicts — FAMILY_RESULT "Rank provenance").
Nothing here proves Š finiteness, #Š = 1, or BSD; BSD remains OPEN; no #Sha claim is made. The
M1 saturation question is untouched by this audit.

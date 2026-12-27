# 32 — Tate-duality annihilator theorem: source pinning + finalized trust inventory (2026-12-27)

Agent T2 (BSD sprint), spawned to (1) pin the exact literature source for the local
Tate-duality annihilator theorem that `sel_phi_direct.py`'s completeness argument rests on,
and (2) produce the finalized trust-inventory comparison (ratio method vs direct method) for
the data note. This is the "Source pinning pending T2/memo 32" marker in memo 30 §3.1 and the
"last pending marker before the trust inventory is submittable" (memo 30 §5).

Read-only audit: no script, paper, or evidence file was edited; the only file written is this
memo (plus scratch under `opencode/t2_duality/`). Integrity rules (memo 19) honored: every
source below was actually fetched this session (URL + access date 2026-12-27 recorded) or marked
NOT REACHED; no invented citations or theorem numbers; no gp/Sage run (machine load high: this
memo rests on code reading + web fetches only). BSD remains OPEN; no #Sha claim is made.

## 0. What is being pinned, and where it is used

Script: `evidence/sha3_repro_2026-12-27/sel_phi_direct.py`, sha256
`b936ae91c3514d7c49724ea8e3e6282260401f6ca4f38b15138499bedb2736ae` — verified identical to the
copy in `evidence/sha3_direct_family_2026-12-27/` and to the hash recorded in memo 30 and in
`evidence/sha3_direct_selmer_full_2026-12-27/RESULT.md`. The copy read in full this session
(530 lines).

The completeness argument (docstring step 5; REPRO_RESULT.md Task 2 item 5; memo 26 §4(c) last
bullet) rests on one cited-but-unsourced theorem. Verbatim, docstring steps 4–5:

> "Local condition at p in S: test at ONE prime pr | p; the local image is the span of alpha'(P)
> for sampled P in E'(Q_p) (the Galois-invariant part of the K_pr image equals the image of
> E'(Q_p))."
>
> "Completeness of the sampled image, with no Tamagawa numbers: the phihat image (y on the Tate
> model of E, sampled on E(Q_p)) and the phi image are exact annihilators under local Tate
> duality, so dim W_phi + dim W_phihat = dim H^1(Q_p, Z/3) (2 if p = 3 or p = 1 mod 3, else 1).
> Both spans are lower bounds; if they sum to that dimension, both are exact. Otherwise the curve
> is INCOMPLETE."

The theorem to be pinned: **for a 3-isogeny φ: E → E′ with dual φ̂ over Q_p, the images of the
two Kummer maps (into H¹(Q_p, Z/3)-type and H¹(Q_p, μ₃)-type groups) are exact annihilators of
each other under the local Tate/cup-product pairing, and dim im + dim im^⊥ = dim H¹(Q_p, …).**

The surrounding linear algebra is sound and machine-checkable (verified by reading, §2.3):
sampled spans are rigorous lower bounds (a₁ ≤ b₁, a₂ ≤ b₂, where bᵢ are the true image dims);
the theorem gives b₁ + b₂ = dim H¹(Q_p, Z/3); the code checks a₁ + a₂ = dim H¹(Q_p, Z/3) per
prime; equality forces a₁ = b₁, a₂ = b₂. Note the check is robust: even orthogonality alone
(b₁ + b₂ ≤ dim H¹) combined with the sampled lower bounds and the equality test forces
b₁ + b₂ = dim H¹ and aᵢ = bᵢ. The code does not need the full "exact annihilator" strength,
only the dimension-sum consequence.

## 1. The pinned source

### 1.1 Primary — Miller–Stoll, in the exact form the script uses (REACHED this session)

R. L. Miller, M. Stoll, *Explicit isogeny descent on elliptic curves*, **Math. Comp. 82 (2013),
no. 281, 513–529**, doi 10.1090/S0025-5718-2012-02619-6 (metadata per `paper/refs.bib` key
`MillerStoll2013`, "Journal, volume, issue and pages confirmed by Crossref"). The verified text
is the arXiv version **arXiv:1010.3334v2** (memo 23 §3 records it as the accepted version);
fetched this session at `https://arxiv.org/abs/1010.3334` and `https://arxiv.org/html/1010.3334v2`,
accessed 2026-12-27 (full HTML read; scratch `html_1010.3334v2.html/.txt`). The published AMS
full text was NOT REACHED this session (not fetched).

**The theorem, verbatim (Section 3 "The basic idea", immediately following Lemma 3.2; HTML
paragraph id S3.p5):**

> "We denote by K′, F′, F′_p, H′_p, U′_p etc. the objects corresponding to K, F, F_p, H_p, U_p
> etc. for the dual isogeny. Then it is a fact that there is a perfect pairing
> H_p × H′_p → (1/ℓZ)/Z ≅ F_ℓ (induced by cup product and the Weil pairing on H¹'s) such that
> the images of F_p and F′_p are exact annihilators of each other. (See [24, Cor. I.2.3 and
> I.3.4]; the last statement follows from the compatibility of the two pairings.) In particular,
> im(F_p) = 0 is equivalent to im(F′_p) = H′_p, and im(F_p) = H_p is equivalent to
> im(F′_p) = 0. In addition, we find that the F_ℓ-dimensions satisfy
> dim H_p = dim H′_p = dim im(F_p) + dim im(F′_p)."

Reference [24] in their bibliography is "J.S. Milne: Arithmetic duality theorems, Perspectives in
Mathematics, vol. 1, Academic Press, Orlando, Florida, 1986" (verified in the fetched reference
list).

**Setup and correspondence with the script** (from the same fetched text, §2–§3): φ: E → E′,
φ′ = φ̂: E′ → E the dual; the descent (Kummer) map F: E(Q) → K(S,ℓ) is given by a function on E
with a zero of order ℓ at the kernel point and a pole of order ℓ at O; F_p: E(Q_p) →
K_p^×/(K_p^×)^ℓ is its local map; Sel^{(φ′)}(Q,E′) = {ξ ∈ K(S,ℓ)^{(1)} : r_p(ξ) ∈ F_p(E(Q_p))
for all p ∈ S} (their eq. 2.2); S = primes p with ℓ | c_p(E) or c_p(E′), together with ℓ itself.
Mapping to the script:

| Miller–Stoll | sel_phi_direct.py |
|---|---|
| F_p (descent map on E, for φ̂: E′ → E; ker φ̂ ≅ μ₃) | phihat side: class of y on E(Q_p) on the Tate model, `qclass` into Q_p^*/Q_p^{*3} = H¹(Q_p, μ₃) |
| F′_p (descent map on E′, for φ: E → E′; ker φ ≅ Z/3) | phi side: `alpha(P) = y − y0 − lam(x − x0)` on E′(Q_p), class in K_pr^*/K_pr^{*3} |
| H_p, H′_p (the two local groups, paired by cup product + Weil) | the two local cohomology groups, each of dim hq = dim H¹(Q_p, Z/3) = dim H¹(Q_p, μ₃) |
| "images of F_p and F′_p are exact annihilators"; "dim H_p = dim H′_p = dim im(F_p) + dim im(F′_p)" | `ok = (dphi + dhat == hq)` per prime — the duality_sum check |
| K(S,ℓ)^{(1)} (global space) | minus part of K(S,3), K = Q(ζ₃) |

This is the theorem in the exact form used: local Kummer maps of φ/φ̂, F_ℓ-cohomology, local Tate
pairing (cup product + Weil), exact annihilators, and the dimension-sum consequence the script
checks. It is freely reachable (arXiv HTML). **Pinned.**

### 1.2 Underlying standard duality theorems (REACHED this session, verbatim)

Miller–Stoll cite Milne for the duality fact. Both underlying sources were fetched and read this
session (access date 2026-12-27):

**(a) J.S. Milne, *Arithmetic Duality Theorems*, second edition (2004/2006, BookSurge; viii+339pp;
CC-licensed electronic version).** PDF: `https://www.jmilne.org/math/Books/ADTnot.pdf` (347-page
TeXed PDF with text layer; landing pages `…/Books/adt.html`, `…/Books/index.html` fetched). In
Chapter I "Galois Cohomology":

- **Corollary 2.3 (§I.2 "Local fields")**, verbatim: *"Let M be a finitely generated G-module
  whose torsion subgroup has order prime to char.K/. Then cup-product defines isomorphisms
  H^r(G, M^D) → H^{2-r}(G, M)^∗ for all r ≥ 1, and an isomorphism (of compact groups)
  H^0(G, M^D)^ → H^2(G, M)^∗. The groups H^1(G, M) and H^1(G, M^D) are finite."*
  This is local Tate duality for finite modules; for i = 1 it is the perfect pairing
  H¹(K, M) × H¹(K, M^D) → Q/Z.
- **Corollary 3.4 (§I.3 "Abelian varieties over local fields")**, verbatim: *"If K has
  characteristic zero, then there is a canonical pairing H^r(K, A^t) × H^{1-r}(K, A) → Q/Z, which
  induces an isomorphism of compact groups A^t(K) → H^1(K, A)^∗ (case r = 0) and an isomorphism of
  discrete groups of cofinite-type H^1(K, A^t) → A(K)^∗ (case r = 1). For r ≠ 0, 1, the groups
  H^r(K, A) and H^r(K, A^t) are zero."*

The corollary numbering (2.3, 3.4) matches Miller–Stoll's citation "Cor. I.2.3 and I.3.4".
**First-edition caveat:** Miller–Stoll cite the 1986 first edition; that edition is posted only as
a 400-dpi scan (`https://www.jmilne.org/math/Books/adt1.pdf`, fetched; pdftotext returns no text
layer — scanned images). Its content is therefore **NOT REACHED by text**; the numbering match in
the second edition is what was verified.

**(b) J. Neukirch, A. Schmidt, K. Wingberg, *Cohomology of Number Fields*, second edition
(corr. sec. print. 2013; author page: 826pp; electronic version v2.3, May 2020 — PDF: 840 pages;
"A pdf-file of the book, free for private, not for commercial use").** PDF:
`https://www.mathi.uni-heidelberg.de/~schmidt/NSW2e/NSW2.3.pdf` (author page
`…/~schmidt/NSW2e/` fetched; text layer extracted; scratch `NSW2.3.txt`). Chapter VII "Cohomology
of Local Fields", §2 "The Local Duality Theorem" (pp. 378–381):

- **(7.2.6) Theorem (Tate Duality)**, verbatim: *"Let k be a p-adic local field. Let A be a
  finite G_k-module and set A⁰ = Hom(A, μ). Then the cup-product
  H^i(k, A⁰) × H^{2-i}(k, A) → H²(k, μ) ≅ Q/Z induces for 0 ≤ i ≤ 2 an isomorphism of finite
  abelian groups H^i(k, A⁰) → H^{2-i}(k, A)^∗."*
  For i = 1 this is the perfect pairing H¹(k, A) × H¹(k, A⁰) → Q/Z. For A = Z/3 (trivial module):
  A⁰ = Hom(Z/3, μ) = μ₃ — **exactly the script's pairing H¹(Q_p, Z/3) × H¹(Q_p, μ₃) → Q/Z**, with
  no restriction on p or on reduction type.
- **Chapter VII §1 (p. 377), Kummer sequence**, verbatim: *"The Kummer sequence (for n prime to
  char(k)) 1 → μ_n → k̄^× → k̄^× → 1 yields H¹(k, μ_n) ≅ k^×/k^{×n} and H²(k, μ_n) ≅ (1/n)Z/Z."*
  This gives H¹(Q_p, μ₃) ≅ Q_p^*/Q_p^{*3}, the script's phihat-side group.

The Weil identification ker φ̂ ≅ Hom(ker φ, μ₃) (Miller–Stoll's "Weil pairing on H¹'s"; for the
script: ker φ = ⟨T⟩ ≅ Z/3, ker φ̂ = ⟨T′⟩ ≅ μ₃ over K = Q(ζ₃)) is the standard Cartier/Weil
duality of the finite subgroup schemes of an isogeny pair; it is used, not restated, by both
Miller–Stoll and Milne.

### 1.3 The ℓ = 3 / IV-IV* caveat — scope analysis (important for the data note)

Miller–Stoll §2 states, verbatim: *"We remark that everything we do in this paper still works for
ℓ = 3, under the condition that E and E′ have no special fibers of type IV or IV∗. For simplicity,
we do not discuss this case in more detail."* The paper is written for ℓ > 3.

Scope of that caveat: it concerns Miller–Stoll's **explicit kernel description** (their Theorem
7.1: expressing the Selmer groups as kernels of explicit maps defined via the splitting fields of
the isogeny kernels), which is the machinery memo 23 §1 already warned not to cite for the p = 3
IV/IV* case. The duality fact quoted in §3 is a separate statement, cited by them to Milne, and
is a formal consequence of local Tate duality: NSW (7.2.6) and Milne Cor. I.2.3 carry **no
restriction on the prime p versus ℓ and no restriction on reduction type** (NSW: any finite module
over a p-adic field; Milne: torsion prime to char K). The script uses the dimension-sum consequence
at p = 3 = ℓ, including additive type-IV/IV* reduction at 3 (201042o1, 308691b1), and the check
passes there — REPRO_RESULT Task 2 (237 curves, "duality-complete" column all ✓) and memo 30 §2
(3,827/3,827 curves, duality_sum_ok true at every prime of every curve). Empirically and
formally, the theorem applies in the script's full range. The data note should cite Miller–Stoll
§3 for the combined statement and (optionally) Milne/NSW for the underlying duality, with this
scope note; it should NOT cite Miller–Stoll's Theorem 7.1 machinery at p = 3 IV/IV* (memo 23 §1).

### 1.4 Candidates checked and rejected as sources (all fetched this session)

| candidate | result |
|---|---|
| E. F. Schaefer, *Class groups and Selmer groups*, arXiv:1507.08324 (already the Lemma 3.8 citation of the ratio method) | fetched (`…/abs/1507.08324`, `…/html/1507.08324`, accessed 2026-12-27): 0 hits "annihilator", 0 hits "perfect pairing"; cites Milne ADT as ref [17]. Does NOT state the annihilator theorem. |
| J.S. Milne, *Elliptic Curves* (2006 Booksurge book) | fetched `https://www.jmilne.org/math/Books/ectext6.pdf` (246pp, accessed 2026-12-27): 0 hits "annihilator", 0 hits "Tate duality|local duality". Introductory book; does not state the theorem. |
| T. Dokchitser, *Parity of ranks for elliptic curves with a cyclic isogeny*, arXiv:math/0604149 | fetched `https://arxiv.org/pdf/math/0604149` (accessed 2026-12-27): 0 hits "annihilator". Global root-number/p-Selmer-parity result; not a source for the local Kummer annihilator theorem. (No Dokchitser-brothers paper stating this local theorem was located by search.) |
| J. Cremona, *Algorithms for Modular Elliptic Curves* (2nd ed.) | book freely reachable `https://johncremona.github.io/book/contents.html` (accessed 2026-12-27). TOC verified: Ch. 3 "Elliptic curve algorithms" covers Tate's algorithm, torsion, heights, Mordell–Weil generators/rank (2-descent), period lattice, finding isogenous curves, twists/CM — **no Selmer-of-isogeny or local-Tate-duality section**; theorem not stated there. (Chapter HTML is section-split; `chapter3.html` returned 404, so full-text grep was not completed — the TOC check stands.) |

### 1.5 NOT REACHED (recorded, not cited as verified)

- **J.W.S. Cassels, *Arithmetic on curves of genus 1. VIII. On conjectures of Birch and
  Swinnerton-Dyer*, J. reine angew. Math. 217 (1965) 180–199** (doi 10.1515/crll.1965.217.180;
  pages per refs.bib and memo 26 — memo 23 records 180–189 per Miller–Stoll's reference list;
  discrepancy unresolved). Original paywalled, NOT REACHED (as in memo 23 §3); bridged via
  Miller–Stoll §6 (reached) and, in the data note, via Weiss–Zou (1.1) (`sha3_family_note.tex`
  L141: "Cassels VIII itself not read; Weiss-Zou (1.1) verified directly").
- **Silverman, *The Arithmetic of Elliptic Curves*, 2nd ed. (GTM 106)** — Springer paywall; no
  library access from this environment; no local copy in the repo (glob found none). NOT REACHED;
  whether it states this theorem was not verified.
- **Schaefer–Stoll, *How to do a p-descent on an elliptic curve*, Trans. AMS 356 (2004)
  1209–1231** — AMS page reached by memo 26 (§1, eq. 6.1 quoted there); not re-fetched this
  session; full text not verified by me.
- **Tate's public documents** — no specific public document stating this corollary located; the
  general local duality is standard and pinned via NSW (7.2.6) "Tate Duality" and Milne ADT I.2.
  NOT REACHED as a direct source.
- **H. Cohen, F. Pazuki, *Elementary 3-descent with a 3-isogeny*, Acta Arith. 140 (2009)
  369–404** — EuDML `https://eudml.org/doc/278479` returned 403 (bot-blocked), accessed
  2026-12-27. NOT REACHED. (The data note cites it for the Kummer map P ↦ y(P), not for duality.)
- **Schaefer 2014 corrigendum**, J. Number Theory 135 (2014) 390 — paywalled, NOT REACHED (memo
  26 §3; lemma statement verified in the corrected arXiv version).

## 2. Code-vs-theorem verification (hand-level reading; no computation)

### 2.1 What the code implements

- **Class maps** (`Place.cls`, lines 185–206; `qclass`, lines 222–236): `cls` maps K_pr^*/K_pr^{*3}
  to F_3-coordinates by prime type — split (p ≡ 1 mod 3): (v mod 3, discrete log of the residue
  mod 3 base w_res = image of w); inert (p ≡ 2 mod 3): (v mod 3, discrete log in F_{p²} base
  {1, w, w²}); ramified (p = 3): (v_π mod 3, coordinates in U1/U4 via the 27-element table of
  Z/9[w]-units ≡ 1 mod π, using U1³ = U4 = 1 + 9O). `qclass` maps Q_p^*/Q_p^{*3} to F_3-coordinates
  (an "independent rewrite" per its docstring): p = 3 → (v mod 3, unit mod 9 mapped to {0,1,2});
  p ≡ 2 → (v mod 3,); p ≡ 1 → (v mod 3, discrete log base z).
- **The Tate pairing is NOT computed anywhere in the code.** The `annihilator` function (lines
  266–278) computes the kernel of the RREF matrix under the **standard dot product** on F_3^h —
  used only for the Selmer conditions ("cls(x) ∈ span", via the double-annihilator identity
  (span^⊥)^⊥ = span, pure linear algebra). The duality theorem enters **only** through the
  dimension-sum consequence, checked per prime by `ok = (dphi + dhat == hq)` (line 437).
- **phi side** (lines 396–423): samples E′(Q_p) on the Velu model EP, computes alpha(P) ∈ K,
  takes `pl.cls(al)`; adds the global generators' classes (gEP) and, for split p, the class of T′
  via −T′. Precision guard `if vv + 6 > e*prc: continue` (e = 2 for ramified) — skipping a point
  only lowers the span, failing safe to INCOMPLETE, never to false exactness.
- **phihat side** (lines 424–436): samples E(Q_p) on the Tate model ET, takes `qclass(p, y)`;
  adds global generators (y ≠ 0). Guard `if v + 4 > prc: continue`.
- **Kummer construction asserts**: T′ on E′ (lines 353–355); T′ a flex, tangent meets E′ with
  multiplicity 3 (`c2 == (-3*x0)`, lines 363–366); exactly one μ₃-subgroup (`assert len(x0s) == 3`
  on the single triple [x0,B,D], line 345); global generators' alpha-norms are cubes in K
  (`global_alpha_norms_are_cubes`, lines 386–391, via PARI `nfroots`); basis elements satisfy
  x·σ(x) = 1 (line 379); inert-p minus-check `inert_minus_ok` (valuation ≡ 0 mod 3, line 440 —
  recorded, not used in the computation).

### 2.2 Dimension facts at each prime type (hand-checked)

dim H¹(Q_p, Z/3) = dim Hom(G_Q_p, Z/3); dim H¹(Q_p, μ₃) = dim Q_p^*/Q_p^{*3}; equal by NSW
(7.2.6). Computed by hand (Kummer + local class field theory):

| p | dim H¹(Q_p, Z/3) = dim H¹(Q_p, μ₃) | code `hq` (L425: `1 if p%3==2 else 2`) | pl.h = dim K_pr^*/K_pr^{*3} | code `pl.h` |
|---|---|---|---|---|
| p = 3 (ram; K_pr = Q₃(ζ₃)) | 2 (Frobenius-Z/3 + wild Z₃¹→Z/3; Kummer: 3^Z/3 × U1/U1³ ≅ 3Z₃/9Z₃) | 2 ✓ | 4 (v_π mod 3 × U1/U4 ≅ Z/3 × (Z/3)³) | 4 ✓ |
| p ≡ 1 mod 3 (split; ζ₃ ∈ Q_p, K_pr ≅ Q_p) | 2 (Frobenius + tame cubic char; Kummer: v mod 3 × F_p^*/(F_p^*)³) | 2 ✓ | 2 | 2 ✓ |
| p ≡ 2 mod 3 (inert) | 1 (Frobenius only; Kummer: v mod 3 only — 3 is a unit in Z_p^×, cubing is an automorphism on units) | 1 ✓ | 2 (v mod 3 × F_{p²}^*/(F_{p²}^*)³ ≅ Z/3) | 2 ✓ |
| p = 2 (inert in Q(ζ₃)) | 1 | 1 ✓ | 2 (v mod 3 × F₄^*/(F₄^*)³; |F₄^*| = 3, cubing trivial) | 2 ✓ |

All code values match the hand computation in every case, including p = 2.

### 2.3 The duality_sum check is a correct instantiation of the pinned theorem

- `hq` is the correct target dim H¹(Q_p, Z/3) = dim H¹(Q_p, μ₃) in all four cases (§2.2). ✓
- The phi-side coordinate space F_3^{pl.h} is **larger** than hq at p = 3 (4 vs 2) and at inert p
  (2 vs 1). This is **not a mismatch**: the restriction H¹(Q_p, Z/3) → H¹(K_pr, Z/3) ≅
  K_pr^*/K_pr^{*3} is **injective** — inflation–restriction gives kernel
  H¹(Gal(K_pr/Q_p), Z/3) = Hom(Gal, Z/3), and Gal(K_pr/Q_p) is trivial (split) or Z/2 (inert /
  ramified), with 3 odd, so this group is 0 in every case. The sampled phi classes (classes of
  actual points of E′(Q_p)) therefore lie in a faithful copy of the true image, and
  dphi = dim(sampled span) ≤ dim im δ_φ.
- Soundness chain (all steps verified by reading): sampled spans ⊆ true images (each sampled class
  is the class of an actual p-adic point; precision guards fail safe downward); theorem gives
  b₁ + b₂ = hq (exact annihilators + perfect pairing; orthogonality alone would give ≤, which
  suffices); code checks a₁ + a₂ = hq; since a₁ ≤ b₁, a₂ ≤ b₂ and b₁ + b₂ ≤ hq, the equality
  a₁ + a₂ = hq forces a₁ = b₁, a₂ = b₂, i.e. both spans equal the full images. Failure of the
  check sets `complete = False` → curve marked INCOMPLETE (fail-safe, never silently passes).
- The Selmer conditions (`cls(x) ∈ span_phi` via the dot-product annihilator, lines 444–452) are
  correct linear algebra given the (machine-verified) completeness; an incomplete span would make
  the conditions too strong, but that case is flagged INCOMPLETE.
- The phi-side formula [alpha(P)] = restriction of the local Kummer class of P is agent E's
  Kummer construction (flex-tangent function with divisor 3(T′) − 3(O)); its correctness is
  machine-checked in the script (global_alpha_norms_are_cubes; inert_minus_ok sanity) and
  empirically by agreement with the ratio method on 237 curves (REPRO_RESULT Task 2) and on the
  full 3,827-curve family (memo 30 §2: 0 mismatches). It is not re-derived here.

### 2.4 Verdict

**CONSISTENT — no mismatch between the code and the pinned theorem.** The duality_sum check
compares against the correct dim H¹(Q_p, Z/3) in each case (p = 3, p ≡ 1, p ≡ 2 incl. p = 2);
the larger phi-side coordinate space at p = 3 / inert is a faithful (injective) representation,
not an error; the code's use of the theorem is exactly its dimension-sum consequence (and is
robust to the weaker orthogonality form). The only wording nuance: the script's docstring says
"exact annihilators under local Tate duality" — the pinned theorem (Miller–Stoll §3) states
exactly that, plus the dimension sum; the code strictly needs only the dimension sum.

## 3. FINALIZED TRUST-INVENTORY TABLE (ratio method vs direct method)

### 3.1 Ratio-method dependencies (`tooling/sha3_isogeny_descent.py`)

| # | dependency | status / citation |
|---|---|---|
| R1 | Cassels' Selmer ratio #Sel^φ/#Sel^φ̂ = (∏_v c_v(φ))·\|E(Q)[φ]\|/\|E′(Q)[φ̂]\|, c_∞ = 1/3 | **CITED-STANDARD**; original Cassels, J. reine angew. Math. 217 (1965) 180–199 **NOT REACHED** (paywall), bridged via Miller–Stoll §6 (arXiv:1010.3334v2 reached; memo 23 §3) and in the note via Weiss–Zou (1.1) (tex L141) |
| R2 | Schaefer's local-image lemma #E(Q_p)/φ̂E′(Q_p) = ‖φ̂′(0)‖_p⁻¹·#μ₃(Q_p)·c_p(E)/c_p(E′) | **PROVED-WITH-CITATION**; Schaefer, J. Number Theory 56 (1996) 79–114, Lemma 3.8; arXiv:1507.08324 reached (memo 23 §1; corrigendum JNT 135 (2014) 390 NOT REACHED) |
| R3 | Tamagawa numbers + u-scaling at p = 3: dim α(E(Q₃)) = v₃(c₃(E)/c₃(E′)) + 1 + v₃(u_E) − v₃(u_E′); identity φ′(0)_N = φ′(0)_model·u_E′/u_E; v₃(φ′(0)_model) = 0 | **PROVED-WITH-CITATION (derivation) + CONDITIONAL-MACHINE-SUPPORTED (inputs)**; memo 23 §2; v₃(φ′(0)_model) = 0 machine-checked over 3,827 curves (Sage cross-check, 0 mismatches) |
| R4 | Sampling-completeness argument: span ⊆ image + Schaefer equality + span meets formula ⟹ span = image; abort/INCOMPLETE fail-safe | **AUDITED ARGUMENT**; memo 26 §4(c); closes per-curve via REPRO duality check on 237 curves |

### 3.2 Direct-method dependencies (`sel_phi_direct.py`, sha256 b936ae91…)

| # | dependency | status / citation |
|---|---|---|
| D1 | Tate-duality annihilator theorem (φ/φ̂ Kummer images exact annihilators; dim sum = dim H¹(Q_p, Z/3)) | **PINNED HERE (§1)**: Miller–Stoll, Math. Comp. 82 (2013) 513–529, §3 (arXiv:1010.3334v2 reached 2026-12-27); underlying duality: Milne ADT 2nd ed. Cor. I.2.3 (reached) and NSW (7.2.6) (reached); one cited standard theorem, no paywalled original |
| D2 | K-minus-part + flex-tangent Kummer construction: H¹(Q, Z/3) = minus part of K(S,3), K = Q(ζ₃) (basis w, π_p/conj(π_p)); alpha′(P) = y − y0 − lam(x − x0), div = 3(T′) − 3(O), T′ a flex; unique-μ₃-subgroup selection | **MACHINE-CHECKED**: global_alpha_norms_are_cubes (PARI nfroots), T′-on-E′ assert, flex assert, len(x0s)==3 assert, basis norm asserts; standard input h_{Q(ζ₃)} = 1 (stated in REPRO step 3, not machine-checked in-script) |
| D3 | Local class maps: `cls` (split/inert/ram coordinates) + `qclass` (independent rewrite) | **MACHINE**; dimensions hand-verified (§2.2); fail-safe precision guards |
| D4 | duality_sum per prime: dphi + dhat == hq at every p ∈ S; INCOMPLETE flag | **MACHINE CERTIFICATE**, per prime per curve; 3,827/3,827 curves ✓ (memo 30 §2); correct instantiation (§2.3) |
| D5 | rank + generators from Cremona's tables (mwrank / PARI ellrank 2-descents + tables) | **SHARED with ratio method** — machine-bounded; the direct method takes the SAME rank/gens input |

### 3.3 What the direct method eliminates, adds, and shares

**Eliminates** (each a cited dependency of the ratio pipeline; REPRO_RESULT.md: "Not shared:
Cassels' ratio, Schaefer's lemma, Tamagawa numbers and the minimal-model scaling. None of these
is used here."):
1. Cassels' Selmer ratio (R1) — paywalled original + bridged citation;
2. Schaefer's local-image lemma (R2) — cited theorem;
3. Tamagawa-number + u-scaling bookkeeping at p = 3 (R3), incl. the minimal-model scaling.

**Adds**:
1. ONE cited theorem — the Tate-duality annihilator theorem (D1), now pinned (§1); unlike R1, its
   reachable statement is free (arXiv + author-posted PDFs), with no paywalled original in the
   chain;
2. The Kummer construction over K = Q(ζ₃) (D2: minus part of K(S,3), flex-tangent function) and
   the local class maps (D3) — new code, machine-checked;
3. A per-prime machine certificate of completeness (D4) — the duality-sum check runs and is
   recorded at every prime of every curve, replacing the ratio method's audited argument (R4).

**Shares** (unchanged in both methods):
- rank + generators from tables (D5) — machine-bounded (two 2-descents + tables);
- PARI/GP 2.19.1 elliptic-curve arithmetic (`ellisogeny`, `ellordinate`, `elldivpol`);
- the Velu model of E′ and the Tate-model construction of E;
- the final squeeze: excess 0 ⟹ Š(E)[φ] = Š(E′)[φ̂] = 0 ⟹ Š[3] = 0, via the four-term exact
  sequence + downstream chain (memo 23 §5, memo 26 §1) — a theorem independent of the
  local-image method; the direct method changes only how dim Sel^φ, dim Sel^φ̂ and the local-image
  completeness are obtained, not the squeeze.

### 3.4 Alignment with memo 30 and the data note

This table finalizes memo 30 §3.1 (which marks D1's source "pending T2/memo 32") and supplies the
trust half of memo 30's measured artifact (run COMPLETE: 3,827/3,827 joined, 0 mismatches, 0
errors, 0 incomplete, duality_sum_ok true at every prime, excess_direct = 0 everywhere;
wall 14,456 s total, median 3.52 s/curve, max 16.42 s; certificate record sizes: direct
3,781,505 B vs ratio 4,155,944 B — memo 30 §3.3). The data note (`paper/sha3_family_note.tex`
L295) currently says "completeness confirmed by local Tate duality" **without a source** — §5
below gives the drop-in wording.

## 4. Note for the owner

1. **Memo 30 is already written** (the task brief predates it): the full-family direct run is
   COMPLETE at `evidence/sha3_direct_family_2026-12-27/` (GAP_SUMMARY.md; memo 30 §2), and memo
   30 §3.1/§5 explicitly wait on this memo's source pinning — now supplied (§1, D1).
2. **Two completed full-family direct-run directories exist**: `sha3_direct_family_2026-12-27/`
   (memo 30's artifact: chunks aa–ae, `gap_comparison.json`, joined against the ratio
   `results.jsonl`) and `sha3_direct_selmer_full_2026-12-27/` (RESULT.md:
   `comparison.json` SHA-256 5634d16d…, `results.jsonl` SHA-256 da6eee87…; 3,827/3,827,
   all_match true, 0 incomplete; sum 12,998.1 s, mean 3.396 s, max 16.34 s). Both use the same
   script (sha256 b936ae91…). The data note (tex L295) cites the **selmer_full** directory;
   memo 30 describes the **family** directory. Owner may want to reconcile the two artifacts and
   make the note's citation consistent (not done here — read-only).
3. The trust inventory (§3) is ready to drop into the data note's trust section / T5 integration
   Block 5 (memo 30 §5); the pinned source (§1) closes the last pending marker.

## 5. Proposed data-note wording (drop-in)

Short form (primary citation only; `MillerStoll2013` already in refs.bib):

> "Completeness of the sampled local images is proved by local Tate duality: for the 3-isogeny
> φ and its dual φ̂, the images of the two Kummer maps are exact annihilators of each other under
> the local Tate pairing H¹(Q_p, Z/3) × H¹(Q_p, μ₃) → Q/Z (cup product and Weil pairing), and
> their dimensions sum to dim H¹(Q_p, Z/3), which is 2 for p = 3 or p ≡ 1 mod 3 and 1 otherwise
> [MillerStoll2013, §3]. Since both sampled spans are lower bounds and their dimensions sum to
> dim H¹(Q_p, Z/3) at every prime of S (checked per prime per curve), both equal the full images."

Full form (adds the underlying duality theorems — requires two new refs.bib entries):

> "… [MillerStoll2013, §3; the underlying duality theorems are general, with no restriction on
> the prime versus the isogeny degree or on reduction type: Milne, *Arithmetic Duality Theorems*,
> 2nd ed. (2006), Cor. I.2.3; Neukirch–Schmidt–Wingberg, *Cohomology of Number Fields*, 2nd ed.,
> (7.2.6) 'Tate Duality'; H¹(Q_p, μ₃) ≅ Q_p^×/Q_p^{×3} by the Kummer sequence, ibid. Ch. VII §1.
> Miller–Stoll's §2 caveat for ℓ = 3 (no type-IV/IV∗ fibers) concerns their explicit kernel
> description (Thm. 7.1), not this duality fact.] …"

Bib-ready citations (metadata verified this session unless noted):
- `MillerStoll2013` (existing): Math. Comp. 82 (2013), no. 281, 513–529,
  doi 10.1090/S0025-5718-2012-02619-6; arXiv:1010.3334.
- `Milne2006`: J.S. Milne, *Arithmetic Duality Theorems*, second edition, BookSurge LLC, 2006;
  electronic version https://www.jmilne.org/math/Books/ADTnot.pdf (CC-licensed; accessed
  2026-12-27). First edition: Academic Press, Perspectives in Mathematics vol. 1, 1986 (scan-only).
- `NSW2013`: J. Neukirch, A. Schmidt, K. Wingberg, *Cohomology of Number Fields*, second edition,
  Springer Grundlehren 323 (corr. sec. print. 2013); electronic version v2.3 (May 2020),
  https://www.mathi.uni-heidelberg.de/~schmidt/NSW2e/NSW2.3.pdf (free for private, non-commercial
  use; accessed 2026-12-27).

## 6. Artifacts and scratch

Scratch under `research_notes/bsd_10_agents/opencode/t2_duality/` (all fetched 2026-12-27):
`abs_1010.3334.html`, `html_1010.3334v2.html/.txt` (Miller–Stoll); `abs_1507.08324.html`,
`html_1507.08324.html/.txt` (Schaefer); `milne_ADTnot.pdf/.txt` (Milne ADT 2nd ed., 347pp PDF);
`milne_adt1.pdf` (1st ed. scan — no text layer); `milne_adt_stein.pdf` (front matter/TOC copy);
`NSW2.3.pdf/.txt` (NSW 2nd ed. electronic, 840pp); `milne_ec.pdf/.txt` (Milne EC book);
`dok0604149.pdf/.txt` (Dokchitser parity paper); `cremona_ch3.html` (404 stub); `nsw2e.html`,
`cp_eudml.html` (Cohen–Pazuki 403); extracted-text grep logs inline in this session.

BSD remains OPEN. No #Sha cardinality claim is made or supported by this memo. No file other than
this memo (and the scratch directory) was created or modified.
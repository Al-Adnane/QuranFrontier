# Agent 06 — Track T memo: the rank-3 obstruction, and one conditional theorem

Phase 5 (bounded theory sprint). Date: 2026-12-27. Curves: the four rank-3 cycle-1 curves
(y^2 = x^3 + Ax + B, torsion 1, root number −1, certified L'''(E,1) ≠ 0, machine-bounded
rank equality 3 = 3).

**Status line: BSD remains OPEN. Nothing in this memo proves BSD, proves #Sha, or proves
Sha[3] = 0. This is a theory memo: an obstruction statement (§2), a result inventory with
exact hypotheses (§3), and one conditional theorem for one concrete curve (§4). No new
computation was run except re-verification of a_5, a_7 and the Tamagawa numbers of
curve (−16,1) with PARI/GP 2.19.1 (exact outputs below). No Quranic content enters the
mathematics.**

---

## 1. The verified data set (what the conditional theorem may use)

All rows are machine-verified in this repository; provenance in parentheses. "Machine-
verified" means exact PARI/GP or certified Arb output, not a hand proof; the global
caveats of §2.5 apply.

| # | curve | N | a_5 | a_7 | w | rank | tors | gens | Reg (det Gram) | c_v | #Sha_pred | sat. |
|---|-------|---|-----|-----|---|------|------|------|----------------|-----|-----------|------|
| 0 | y²=x³−16x+1 | 65428 = 2²·11·1487 | −2 | −4 | −1 | 3 | 1 | (−4,1),(−2,5),(0,1) | 0.93095692591106906065512136995578064150605454800891541577544771933315796885322898 | c₂=3, c₁₁=c₁₄₈₇=1 | 1 | <10⁴ (and <10⁵ per grid) |
| 1 | y²=x³−13x+4 | 66848 = 2⁵·2089 | −1 | −2 | −1 | 3 | 1 | (−3,4),(−1,4),(0,2) | 1.3607004670651470421227147444651081140892220175028191106343… | c₂=2, c₂₀₈₉=1 | 1 | <10⁴ (and <10⁵ per grid) |
| 2 | y²=x³+14x+1 | 88024 = 2³·11003 | −2 | −4 | −1 | 3 | 1 | (0,1),(1,4),(4,11) | 1.9816384270249490824556733800948479042813617978975163852821… | c₂=2, c₁₁₀₀₃=1 | 1 | <10⁴ |
| 3 | y²=x³+19x+16 | 274784 = 2⁵·31·277 | −2 | −1 | −1 | 3 | 1 | (1,6),(3,10),(28,150) | 4.5665500349205851172268690718761125788563497171206056623404… | c₂=2, c₃₁=c₂₇₇=1 | 1 | <10⁴ |

Sources: mw_inputs_curve*.json (regulators, generators, local reduction, 80-digit
precision); padic_bsd_diagnostic_2026-12-27.md (a_5, a_7, good-ordinary lists);
bsd_obligation_grid.json (#Sha_pred = 1, NUMERICAL, enclosure ~1e-51, rel dev ~2.5e-57,
convention L'''(E,1)/3! · tors²/(Ω·Reg·∏c_p)); 04_saturation.md (index 1 < 10⁴, all four);
00_direct_session_progress.md §2 (index 1 < 10⁵ for curves 0,1; agent 04's own B=10⁵ run
was killed under load — the <10⁵ readings come from the coordinator's runs, flagged).

Certified L'''(E,1) (raw, not divided by 3!; G3 ball midpoints, G4 + H1 confirmed,
balls exclude zero; certified_lderiv/summary.md, g4/g4_summary.md, 07_H1_summary.md):

- curve 0: 44.178861742581283663011262423768116167653966333915248250481576314230120
- curve 1: 46.595827025034489317849361218013423018965618219997979177651035017914542
- curve 2: 45.876136439476836810212156614894550249907366219003484094203484260384959
- curve 3: 101.753891034275200065576005332826610384957049034830471206449534661451…

Structural facts (agent 08, 08_cycle1_sha3_routes.md, verified there): all four are
non-semistable (additive reduction at 2); all four supersingular at 3 (a₃ = −3,−3,−3,0;
#E(F₃) = 7,7,7,4); ψ₃ = 3x⁴+6Ax²+12Bx−A² irreducible over Q with Galois group S₄
(full PGL(2,3) projective image); no rational 3-isogeny (ellisomat = 1 class; no rational
isogeny at all); 3-division field ramified at 3. Non-CM follows from the full projective
image plus the standard fact that a CM curve's mod-p projective image lies in the
normalizer of a Cartan (order ≤ 8 in PGL(2,3) for p = 3) — the latter fact was NOT
re-verified against a primary source in this sprint (flagged, §5).

Re-verified this sprint (PARI/GP 2.19.1, /opt/homebrew/bin/gp, exact outputs):
`ellap(E₀,5) = −2`, `ellap(E₀,7) = −4`; `elllocalred(E₀,2) = [2,4,[1,0,0,0],3]`,
`elllocalred(E₀,11) = [1,5,[1,0,0,0],1]`, `elllocalred(E₀,1487) = [1,5,[1,0,0,0],1]`
(so c₂ = 3, c₁₁ = c₁₄₈₇ = 1, matching mw_inputs); `ellglobalred(E₀)[1] = 65428`.
All four curves have good ordinary reduction at 5 and 7 (a_p ≢ 0 mod p; the diagnostic
file lists the full good-ordinary primes ≤ 47 per curve; p = 5 is the smallest for all
four).

The certified rank-equality chain (grid `.rank_equality` cells, PROVED, owner-approved
2026-12-27), stated exactly because the conditional theorem leans on it:
1. `ellrootno(E) = −1` (PARI) ⟹ by the functional equation, all even derivatives of
   Λ(E,s) vanish at s = 1 and the analytic order r_an ∈ {1, 3, 5, …} is odd (theorem).
2. Certified Arb ball for raw L'''(E,1) excludes zero (G1–G4 + H1) ⟹ r_an ≤ 4; with
   step 1, r_an ∈ {1, 3}.
3. PARI `ellrank(E,4)`: 2-Selmer rank 3 with three independent rational points, torsion
   1 ⟹ algebraic rank = 3 exactly (lower bound from the points; upper bound from the
   2-Selmer dimension minus dim E(Q)[2] = 0).
4. If r_an were 1, Gross–Zagier (1986) + Kolyvagin (1988) would force algebraic rank 1,
   contradicting step 3. Hence r_an = 3 = rank E(Q). (Theorem-level inference; GZ and
   Kolyvagin are theorems; the inputs are machine-verified.)
Caveats (from 07_H1_summary.md and the grid note): machine-bounded; root number and
bad-prime a_p come from PARI (not independently derived); the tail bound S1–S12 is
hand-derived (not machine-proved); G1–G4 share the PARI/Arb toolchain; H1 supersedes the
old 0.99 float factor with a rigorous Arb |Γ| bound (curve 274784's H1 bound is cruder,
min|Γ| ≥ 0.004475, still rigorous).

---

## 2. (a) Exactly what is needed to prove the BSD order formula for rank-3 curves

The target, for one of these curves (r = 3, tors = 1):

    L'''(E,1)/3!  =  Ω_E · Reg(E) · (∏_v c_v) · #Sha(E).          (BSD-ord)

It decomposes into five obligations. Status for the four curves:

**(B0) Analytic rank = 3.** DONE (machine-certified; §1 chain). Not a hand proof.

**(B1) Algebraic rank side: E(Q) ≅ Z³ with a verified basis and regulator.** DONE modulo
GLOBAL saturation. Index 1 is verified for primes < 10⁴ (all four; agent 04) and < 10⁵
(curves 0,1; coordinator runs). A global index-1 proof needs an explicit upper height
bound on all rational points (David-1996-style constants + elliptic logarithms /
Cremona–Prickett–Siksek; agent 04 §5 assessment): feasible in principle on a proper CAS,
not done. Crucially, for any prime p < 10⁴ the saturation gap is HARMLESS: the index n
has no prime factor < 10⁴, so v_p(Reg_true) = v_p(Reg_computed) exactly. This is why the
conditional theorem below fixes p = 5.

**(B2) Finiteness of Sha(E).** UNKNOWN, and no theorem reaches it. Every unconditional
finiteness/bound result in the literature stops at analytic rank ≤ 1: Kolyvagin (rank ≤ 1,
via Heegner points); Rubin (CM only — excluded, §3 row 9); Kato/Skinner–Urban Euler-system
non-degeneracy (rank ≤ 1); Burungale–Skinner–Tian–Wan 2024 (semistable + rank ≤ 1; our
curves are non-semistable); Skinner's Annals 2020 converse (semistable + rank 1). What
would be needed is a rank-3 non-degeneracy mechanism — something producing three
independent Mordell–Weil/Selmer classes from L'''(E,1) ≠ 0, plus a Kolyvagin-system
machinery converting that into Sha bounds. None exists over number fields (§3 rows
12–13): the only higher-derivative Gross–Zagier theorem is Yun–Zhang's, and it lives over
function fields; Kim's TAMS 2024 "higher Gross–Zagier" is a conditional structural
refinement that produces no points and no Sha bound; Darmon–Rotger-style generalized Kato
classes target rank 2 over auxiliary fields and are conjectural where it matters.

**(B3) The exact order #Sha = analytic quotient.** Requires a leading-term formula, which
at rank 3 is conjectural in every available form: the complex BSD order formula (open);
the p-parts via the cyclotomic main conjecture + Beilinson-element non-degeneracy (open
for non-CM curves over Q at rank ≥ 1 — Kato gives only one-sided divisibility, Thm 17.4;
Skinner–Urban give the opposite divisibility only in special rank-0-type settings); the
Mazur–Tate–Teitelbaum p-adic BSD formula (conjectural at rank ≥ 1 for non-CM; known only
at rank ≤ 1, Disegni 2020, and the rank-0 exceptional-zero case, Greenberg–Stevens 1993).
Numerically, even the statement cannot be checked here: `ellpadicL` and `msinit` overflow
at these conductors (padic diagnostic: stack overflow at N = 65428, p = 5, n = 1, up to
4 GB; msinit(65428,2) overflows up to 6 GB).

**(B4) The odd-primary Sha[3] sub-obstruction.** The only route that could yield a
theorem is general 3-descent proving dim_{F₃} Sel₃(E) = 3 (Magma `SelmerGroup(E,3)` or
explicit cubic étale/Thue enumeration), blocked for these curves by: ψ₃ irreducible over
Q (no 3-isogeny over any field of degree < 4), full PGL(2,3) projective image (H¹ does
not decompose), 3-division field ramified at 3, and PARI 2.19.1's lack of Galois-
cohomology/n-Selmer machinery (agent 08, verified). Parity theorems (Dokchitser–
Dokchitser, Nekovář) constrain only dim_{F₃} Sha[3] mod 2 and are structurally incapable
of proving Sha[3] = 0 (dim 0 and dim 2 are both even — agent 08 §2). The Cassels–Tate
square theorem gives #Sha[3] ∈ {1, 9, 81, …} conditional on finiteness — a consistency
filter only (#Sha_pred = 1 is a square, as it must be).

**Bottom line for (a).** Given the certified data, the remaining gap to a BSD-ord theorem
for these curves is exactly: (B2) + (B3) — a rank-3 non-degeneracy/Euler-system mechanism
and a rank-3 leading-term formula, neither of which exists in any form — plus the finite
work of (B1) global saturation and (B4) 3-descent on a proper CAS. The hard core is that
no known mechanism turns L'''(E,1) ≠ 0 into arithmetic data at rank 3. BSD-ord for these
curves is therefore out of reach of current technology, and this memo does not claim
otherwise.

### 2.5 Global caveat on "machine-verified"

Every input above is machine-bounded: PARI root numbers and bad-prime a_p, PARI descent
outputs, hand-derived tail bounds in the certification, a shared PARI/Arb toolchain across
G1–G4/H1, and receipts with four different schemas (agent 07). None of this is a hand
proof; it is exact-computation evidence with disclosed weak points. The conditional theorem
in §4 inherits these caveats through its "verified data" hypotheses.

---

## 3. (b) Result inventory: what applies under which exact hypotheses

Type codes: **T** = known theorem (as cited); **C** = conjecture; **T\*** = theorem whose
published proof is incomplete or whose hypotheses were not fully re-verified here (flag).
"Applies?" refers to the four rank-3 curves of §1.

1. **Modularity** (Wiles 1995; Taylor–Wiles 1995; the general statement "all elliptic
   curves over Q are modular" is cited e.g. in Kato 2004 as [Wi][BCDT]) — **T** — every
   E/Q — applies to all four — gives meromorphic continuation + functional equation for
   L(E,s), making the certified L''' meaningful and Kato's results available. Primary
   sources NOT re-verified this sprint (flag).

2. **Gross–Zagier** (Gross–Kohnen–Zagier, Invent. Math. 84 (1986) 225–320) — **T** —
   first derivative / Heegner points; the implication used in §1 step 4: L'(E,1) ≠ 0
   (with the GZ height formula) ⟹ algebraic rank ≤ 1. Applies as that implication; does
   NOT produce rank-3 data. URL verified:
   https://people.mpim-bonn.mpg.de/zagier/files/doi/10.1007/BF01388809/fulltext.pdf

3. **Kolyvagin** (1988/1990; the repo cites "Kolyvagin 1988") — **T\*** — L(E,1) ≠ 0 ⟹
   rank 0 + Sha finite; L'(E,1) ≠ 0 ⟹ rank 1 + Sha finite. Rank ≤ 1 only; inapplicable
   at rank 3, but used in §1 step 4 to exclude analytic order 1. Primary source NOT
   re-verified this sprint (flag).

4. **Kato, Astérisque 295 (2004) 117–290** — **T** — Thm 18.4: for E/Q with good ordinary
   reduction at p (E not a Tate curve over Q_p — automatic here), rank E(Q) ≤
   ord_{s=1} L_{p,α}(E,s); Thm 17.4: one-sided main-conjecture divisibility (char. ideal
   of the dual Selmer module divides p^n · L_p). Applies at p = 5, 7 for all four curves
   and yields the genuine theorem **3 ≤ ord_{s=1} L₅(E,s)** — one direction only; the
   converse (ord ≤ 3, the p-part) is the conjectural gap. The "easy inequality"
   ord_{s=1} L_p(E,s) ≥ r + δ (δ = 1 iff split multiplicative) is attributed to
   Kato–Kurihara–Tsuji in Bertolini–Darmon 2007 §2.3, with the disclosure "parts of the
   proof are still unpublished" (T\* as of that source). URL verified:
   https://smf.emath.fr/system/files/filepdf/AST_2004__295__117_2.pdf ;
   https://math.mcgill.ca/darmon/pub/Articles/Research/29.Millenium/paper.pdf

5. **Skinner–Urban** (SU14; "The Iwasawa main conjectures for GL2", Thm 3.6.11; ICM
   notes) — **T** — rank-0 p-part of BSD under: good ordinary at p, ρ̄_{E,p} irreducible,
   some q ∥ N_E, q ≠ p, with ρ̄ ramified at q (hypotheses auto-satisfied if E semistable
   and p ≥ 11 — our curves FAIL semistability at 2, so even this does not apply
   verbatim); and "L(E,1) = 0 ⟹ corank_p Sel_{p^∞}(E/Q) ≥ 1" (vacuous here: rank 3).
   Their book's main Euler-system theorem (non-degeneracy ord L_p = 1 ⟹ Selmer corank
   ≤ 1 + Sha[p^∞] finite) covers analytic rank ≤ 1 only. Inapplicable at rank 3. URL
   verified: https://www.math.columbia.edu/~urban/eurp/MC.pdf ;
   https://www.math.columbia.edu/~urban/eurp/icm.pdf

6. **Skinner, Annals 191 (2020) 329–354** (converse to Gross–Zagier–Kolyvagin) — **T** —
   semistable E/Q + (rank 1 + Sha finite) ⟹ ord_{s=1} L(E,s) = 1. Inapplicable
   (non-semistable; rank 3). URL verified:
   https://annals.math.princeton.edu/wp-content/uploads/annals-v191-n2-p01-s.pdf

7. **Burungale–Skinner–Tian–Wan, arXiv:2409.01350 (2024)** — **T** — Thm 1.3: Kobayashi's
   signed (supersingular) main conjecture for SEMISTABLE E/Q at supersingular p (first
   non-CM cases); Thm 1.5: p-part of BSD + p-converse to GZ/Kolyvagin at analytic rank
   0 or 1 (supersingular, semistable); Thm 1.7: first infinite families of non-CM curves
   with the full BSD formula (rank ≤ 1 setting). Our curves ARE supersingular at 3 but
   are NOT semistable (additive at 2) and have rank 3 — excluded on both counts. This is
   the closest modern machinery to a supersingular p = 3 treatment, and it still does not
   reach rank 3 or non-semistable curves. URL verified: https://arxiv.org/abs/2409.01350

8. **Parity theorems** — **T** — (i) Dokchitser–Dokchitser, Annals 172 (2010) 567–596:
   p-parity for ALL E/Q and ALL p (parity of the p^∞-Selmer rank = parity of the analytic
   rank); (ii) same authors, "Root numbers and parity of ranks of elliptic curves"
   (arXiv:0906.1815; J. reine angew. Math. 2011): Thm 1.2 (rank parity assuming Sha(E/
   K(E[2])) has finite 2- and 3-primary parts), Thm 1.9 ((−1)^{rk₃ E/L} = w(E/L) for
   every E/Q and L ⊂ Q(E[3^∞])), Thm 1.10; (iii) Dokchitser, "Notes on the Parity
   Conjecture" (arXiv:1009.5389), Thm A; (iv) Nekovář–Plater, Asian J. Math. 4 (2000),
   Thm C (conditional on Greenberg's conjecture); (v) Nekovář II, arXiv:math/0101271,
   Thm A (r_an ≡ s_p mod 2 for good ordinary p — unconditional); (vi) Nekovář IV,
   Compositio 145 (2009), Thm 1 (parity over odd-degree extensions of totally real
   fields, all p ≠ 2; p = 2 also when k = Q). Applies: dim Sel₃(E/Q) ≡ 3 ≡ 1 (mod 2) and
   corank₅ Sel₅(E/Q) ≡ 1 (mod 2) are THEOREMS for these curves — consistent with §4 —
   but parity sees only dim mod 2 and cannot prove Sha[3] = 0 (agent 08 §2: dim 0 vs
   dim 2 indistinguishable). URLs verified:
   https://annals.math.princeton.edu/2010/172-1/p11 ; https://arxiv.org/abs/0906.1815 ;
   https://arxiv.org/abs/1009.5389 ; https://webusers.imj-prg.fr/~jan.nekovar/pu/parity.pdf ;
   https://arxiv.org/abs/math/0101271 ; https://webusers.imj-prg.fr/~jan.nekovar/pu/parity4app.pdf

9. **Iwasawa main conjectures / Rubin** — cyclotomic main conjecture for non-CM E/Q at
   p-ordinary: NOT a theorem (Kato Thm 17.4 one-sided, row 4; Skinner–Urban opposite
   divisibility in special cases; see also Kurihara, Münster J. Math. 7 (2014),
   https://www.uni-muenster.de/FB10/mjm/vol_7/mjm_vol_7_09.pdf , Gauss-sum Kolyvagin
   systems and Selmer structure theorems for E/Q, and the remark in arXiv:2203.12157
   summarizing SU14's scope). Rubin 1991 (CM main conjecture for imaginary quadratic
   fields): CM only — EXCLUDED here: the four curves are non-CM by agent 08's verified
   full PGL(2,3) projective image plus the standard Cartan-normalizer containment for CM
   mod-p representations (the latter NOT re-verified this sprint, flag). Rubin primary
   source NOT re-verified (flag).

10. **Mazur–Tate–Teitelbaum p-adic BSD** (Mazur–Tate–Teitelbaum, Invent. Math. 84 (1986)
    1–48) — **C** at rank ≥ 1 — good ordinary or non-split multiplicative reduction at
    p: ord_{s=1} L_p(E,s) = r and the leading-term formula (Bertolini–Darmon 2007 §2.2,
    Conj. 2.5 normalization: L_p^{(r)}(E,1) = #Sha(E/Q) · Reg_p(E/Q) · ∏_v c_v, with
    Reg_p the p-adic height-pairing regulator). Known cases: exceptional zero (rank 0,
    split multiplicative) — Greenberg–Stevens 1993 (**T**, per BD §2.3 item 1; GS
    bibliographic details not re-verified, flag); analytic rank ≤ 1 — Disegni, Kyoto J.
    Math. 60 (2020) 473–510, Thms A/B (**T**, with condition (*) in the split-multiplicative
    rank-1 case; their BSD_p includes Hypotheses (BSD∞)-(1),(2): rank equality and
    rationality of the analytic Sha order, both theorems for r ≤ 1). Arbitrary rank:
    conjectural. A December-2026 preprint (Fan–Wan, hexagon:2612.02256) claims the
    integral cyclotomic main conjecture (non-CM irreducible) and the ordinary p-adic BSD
    formula up to p-adic units in arbitrary rank assuming Sha[p^∞] finiteness + cyclotomic
    height nondegeneracy — the host platform flags it "Primarily AI-generated text";
    unreviewed, two weeks old; NOT relied upon anywhere in this memo (flag). Inapplicable
    at rank 3 in any verified form; numerically blocked here (ellpadicL/msinit overflow,
    §2 B3). URLs verified:
    https://math.mcgill.ca/darmon/pub/Articles/Research/29.Millenium/paper.pdf ;
    https://projecteuclid.org/journals/kyoto-journal-of-mathematics/volume-60/issue-2/On-the-p-adic-Birch-and-Swinnerton-Dyer-conjecture-for/10.1215/21562261-2018-0012.pdf ;
    https://hexagonmath.org/2612.02256 (flagged).

11. **Higher-derivative Gross–Zagier** — the ONLY theorem is Yun–Zhang's, and it is over
    FUNCTION FIELDS: YZ15/YZ17/YZ19 relate the r-th central derivative of the base-change
    L-function of an unramified automorphic representation of PGL₂ over a function field
    to self-intersections of Heegner–Drinfeld cycles on Shtuka stacks (Oberwolfach Report
    18/2017, organized by Yun and Zhang; "In the number field case, the analogous spaces
    only exist (at least for the time being) when r ≤ 1"). URL verified:
    https://ems.press/content/serial-article-files/46682 . Chan-Ho Kim, "A higher
    Gross–Zagier formula and the structure of Selmer groups", Trans. AMS 377 (2024)
    3691–3725 (arXiv:2203.12161): Kolyvagin-system structural refinement of GZ with NO
    low-rank assumption (Thm 2.3: ord(κ^Heeg) + 1 = max{ord δ̃(E), ord δ̃(E^K)} = max of
    the two p^∞-Selmer coranks, under E non-CM, ρ̄ surjective, Manin constant prime to p,
    K imaginary quadratic, (D_K, Np) = 1, N⁻ squarefree, parity conditions) — but it is
    conditional (Kolyvagin-system non-triviality), produces no Mordell–Weil points from
    L''' ≠ 0, and gives no Sha bound; Kim's own introduction: "When the rank is larger
    than one, the situation becomes extremely puzzling. The only known work is essentially
    Yun–Zhang's … for the function field case … It seems that no similar result for the
    number field case is addressed yet." URLs verified: https://arxiv.org/abs/2203.12161 ;
    https://www.ams.org/journals/tran/2024-377-05/S0002-9947-2024-09125-0/home.html .
    Also: W. Stein, "Kolyvagin's Conjecture for Specific Higher Rank"
    (https://wstein.org/papers/kolyconj2/kolyconj.pdf): a higher-derivative GZ
    generalization "is an incredibly difficult open problem"; and Stein, "Heegner Points
    and the Arithmetic of Elliptic Curves over Ring Class Extensions"
    (https://www.wstein.org/papers/bs-heegner/), which flags "a small issue in the
    literature regarding generalizing the Gross-Zagier formula" and offers a
    conjecturally correct formula.

12. **Darmon–Rotger and the rank ≥ 2 programme** — all conjectural where BSD is concerned,
    all at rank 2 over auxiliary fields, NONE applicable to rank 3 over Q with L''' ≠ 0:
    (i) Darmon–Rotger, "Elliptic curves of rank two and generalised Kato classes", Res.
    Math. Sci. 3 (2016), DOI 10.1186/s40687-016-0074-9: generalized Kato classes κ(f,g,h)
    from weight-one forms/diagonal cycles; Thm 3.1: κ lies in the Bloch–Kato Selmer group
    ⟺ L(E, V_gh, 1) = 0 (**T**); Conjecture 3.2: non-triviality ⟺ double zero at the
    centre (rank 2 over H) (**C**); Thm 3.4: log_p(R_{αβ}) ∼ p-adic L-avatar, a "p-adic
    Gross–Zagier formula in analytic rank two" (**T**, up to nonzero p-adic periods).
    Their own words: Heegner points "are torsion in (analytic) rank > 1". URL verified:
    https://link.springer.com/article/10.1186/s40687-016-0074-9 ;
    (ii) "On the nonvanishing of generalised Kato classes for elliptic curves of rank 2",
    Forum of Mathematics, Sigma (2022) (authors not captured this sprint — flag):
    https://www.cambridge.org/core/journals/forum-of-mathematics-sigma/article/on-the-nonvanishing-of-generalised-kato-classes-for-elliptic-curves-of-rank-2/72ED842AB428A7ED619B1B84287A6864 ;
    (iii) Darmon–Lauder–Rotger elliptic Stark conjectures (rank-2 E(H) via dominant triple
    product p-adic L-functions; conjectural formula, proved in special cases — see
    https://arxiv.org/abs/2403.05183 for the rank-one analogue and the DLR statement);
    (iv) Darmon–Fornea, "Mock plectic points", J. Inst. Math. Jussieu 24 (2025) 2107–2131
    (rank 2 over real quadratic fields; conjectural):
    https://www.cambridge.org/core/journals/journal-of-the-institute-of-mathematics-of-jussieu/article/mock-plectic-points/1FB89BA4F920603AEE9D624B3897E876 ;
    (v) Caeiro–Darmon, "The Heegner–Stark theorem and Stark-Heegner points", Essential
    Number Theory 4 (2025) 67–99 (conditional on a Stark conjecture):
    https://doi.org/10.2140/ent.2025.4.67 .

13. **Cassels–Tate square theorem** — **T\*** (conditional on Sha[p] finite; primary
    source NOT re-verified this sprint, flag) — for odd p, #Sha[p] is a perfect square.
    Consistency only: #Sha_pred = 1 passes; 9, 81 would also pass. (Agent 08 §4.)

**Summary of (b).** Modularity, GZ, Kolyvagin, Kato's Thms 17.4/18.4, the parity
theorems, the SU rank-0 results, BSTW's semistable supersingular main conjecture, Kim's
structural refinement, and DR's Selmer-membership theorem are theorems; none reaches
rank 3 over Q. The MTT p-adic BSD formula, the complex–p comparison, the cyclotomic main
conjecture at rank ≥ 1 for non-CM curves, the Darmon-type rank ≥ 2 non-degeneracy
criteria, and every higher-derivative GZ statement over number fields are conjectural.
BSD itself is OPEN; no cited result proves it for these curves.

---

## 4. (c) One conditional theorem, for curve 0 at p = 5

**Curve.** E : y² = x³ − 16x + 1 over Q, conductor N = 65428 = 2² · 11 · 1487.
**Prime.** p = 5. Verified: good reduction (5 ∤ N), ordinary (a₅ = −2 ≢ 0 mod 5, so the
unit root α₅ ∈ Z₅^×), and 5 < 10⁴ so the saturation index at 5 is verified (index 1 for
primes < 10⁴, agent 04). p = 7 works identically (a₇ = −4). p = 3 is EXCLUDED: all four
curves are supersingular at 3 (a₃ = −3 ≡ 0 mod 3), so the MTT ordinary hypothesis fails;
the supersingular theories (Kobayashi/Pollack ±) would require the semistability that
fails at 2 (BSTW Thm 1.3), and no rank-3 supersingular leading-term formula exists in any
case.

**Hypotheses (all explicit; nothing hidden).**

- **(H1)** Sha(E/Q)[3] = 0.
- **(H2)** The Mazur–Tate–Teitelbaum p-adic BSD leading-term formula holds for E at p = 5
  (good ordinary): ord_{s=1} L₅(E,s) = 3 and
  L₅^{(3)}(E,1) = #Sha(E/Q)[5^∞] · Reg₅(E) · ∏_v c_v
  in the Bertolini–Darmon 2007 Conj. 2.5 normalization (L₅ the p-adic L-function, Reg₅ the
  p-adic height-pairing regulator on a basis of E(Q), the product over all places v),
  and in particular Sha(E/Q)[5^∞] is finite. [Conjectural at rank 3; not numerically
  checkable in this environment — the ellpadicL/msinit overflow is recorded in §2 B3.]
- **(H3)** The complex–p leading-term comparison holds for E at p = 5 (the
  Bloch–Kato/Mazur–Tate–Teitelbaum period-and-regulator comparison): the ratio of the
  p-adic and complex leading terms equals the explicit Euler factor at 5 times the period
  ratio; Reg₅ = Reg_NT × (an explicit 5-adic factor); and the algebraic part of the
  complex leading term,
  Q_an := L'''(E,1) / (3! · Ω_E · Reg(E) · ∏_v c_v),
  lies in Q^×. [Conjectural at rank 3 — rationality of the algebraic part is a theorem
  only for analytic rank ≤ 1 (Disegni Thm A); flagged. Note (H2)+(H3) together constitute
  the entire conjectural package for the 5-part of BSD at rank 3; the theorem below is
  honest precisely because it does not pretend otherwise.]

**Conclusions.**

- **(i)** dim_{F₃} Sel₃(E/Q) = 3, and Sha(E/Q)[3] = 0. This is UNCONDITIONAL given (H1)
  plus the verified data (rank 3, torsion 1): the standard exact sequence
  0 → E(Q)/3E(Q) → Sel₃(E/Q) → Sha(E/Q)[3] → 0 (cited e.g. in Nekovář II, which writes
  it verbatim for m = p^n) with E(Q)/3E(Q) ≅ (Z/3)³ gives Sel₃ ≅ (Z/3)³. No p-adic input.
  Consistency check (theorem, not needed): Dokchitser–Dokchitser p-parity forces
  dim Sel₃ ≡ 3 ≡ 1 (mod 2); 3 is odd ✓.

- **(ii)** The 5-part of the BSD order formula holds for E:
  v₅(#Sha(E/Q)) = v₅(Q_an),
  where Q_an is interpreted 5-adically via (H3)'s rationality. (This is the definition of
  the 5-part of BSD; (H2)+(H3) give it.)

- **(iii)** Sha(E/Q)[5^∞] = 0. Derivation: by (ii), #Sha(E/Q)[5^∞] has order 5^{v₅(Q_an)}.
  The certified grid data gives Q_an = 1 + O(10⁻⁵¹) (bsd_obligation_grid.json,
  curve(-16,1).sha_pred, NUMERICAL, enclosure ~1e-51). If Q_an ∈ Z_{(5)} (a 5-integral
  rational — expected, since the algebraic part of the leading term of a modular elliptic
  curve has denominator supported on bad primes, and 5 ∤ N = 65428; NOT a theorem at rank
  3, flagged), then v₅(Q_an) ≠ 0 would force the denominator of Q_an in lowest terms to
  exceed 10⁵¹ (if v₅(Q_an) = k ≥ 1, write Q_an = 5^k u/v with 5 ∤ uv; then |5^k u − v| =
  |Q_an − 1|·v < 10⁻⁵¹ v, and 5^k u ≠ v is a nonzero integer, so v > 10⁵¹ — impossible
  under any standard denominator expectation). Hence v₅(Q_an) = 0 and Sha(E/Q)[5^∞] is
  trivial. The integrality step is the only link not forced by (H1)–(H3) alone; without
  it, (ii) alone is the rigorous conclusion.

- **(iv)** The BSD order formula holds for E at the primes 2, 3, 5: Sha(E/Q)[2^∞] = 0
  (machine-verified 2-descent, §1), Sha(E/Q)[3] = 0 ((H1), via (i)), Sha(E/Q)[5^∞] = 0
  ((iii)). The FULL BSD order formula for E is equivalent to the analogous statements at
  all primes ℓ ∉ {2, 3, 5}; those remain open, as does finiteness of Sha(E/Q) itself (no
  theorem at rank 3 — §2 B2). In particular this theorem does NOT prove BSD for E.

**Proof-sketch status labels.** Step (i): theorem (standard exact sequence) + verified
data. Step (ii): by definition of (H2)+(H3). Step (iii): verified numerical data + the
flagged integrality expectation. Step (iv): assembly. No step is a hand proof of BSD; the
theorem is conditional exactly as stated.

**What this theorem is worth.** It isolates the gap with precision: for curve 0, everything
except (H2)+(H3) is either done (rank equality, 2-part, Tamagawa/period data, regulator at
p = 5, parity consistency) or a finite computation on a proper CAS ((H1) via 3-descent).
The entire remaining content at p = 5 is the rank-3 p-adic BSD leading-term formula plus
its complex–p comparison — for which no technology exists (no rank ≥ 1 instance is known
for non-CM curves over Q; Disegni covers rank ≤ 1; the Fan–Wan preprint, if it survives
review, would cover arbitrary rank only up to p-adic units and only assuming Sha[p^∞]
finiteness + height nondegeneracy). The same statement holds verbatim for p = 7, and for
the other three curves at their own smallest good ordinary primes (all four: p = 5),
mutatis mutandis.

---

## 5. Citation verification table

Verified against primary/authoritative sources THIS sprint (URLs in §3 above): GZ 1986;
Kato Astérisque 295 (Thms 17.4, 18.4); Skinner–Urban MC.pdf Thm 3.6.11 + ICM notes;
Skinner Annals 2020; BSTW arXiv:2409.01350 (Thms 1.3, 1.5, 1.7); Dokchitser–Dokchitser
Annals 2010 + arXiv:0906.1815 + arXiv:1009.5389; Nekovář–Plater 2000; Nekovář II
arXiv:math/0101271; Nekovář IV Compositio 2009; Bertolini–Darmon 2007 (MTT Conj. 2.5–2.7,
GS93 and KKT attributions); Disegni Kyoto 2020 (Thms A/B); Yun–Zhang via Oberwolfach
Report 18/2017; Kim TAMS 2024 / arXiv:2203.12161 (incl. the "no number-field case"
statement); Darmon–Rotger Res. Math. Sci. 2016 (Thms 3.1, 3.4, Conj. 3.2); Forum Math.
Sigma 2022 GKC nonvanishing (title/journal/year only); Darmon–Fornea JIMJ 2025;
Caeiro–Darmon ENT 2025; Stein kolyconj2 + bs-heegner; Kurihara Münster J. Math. 2014;
Fan–Wan hexagon:2612.02256 (platform-flagged "Primarily AI-generated text" — NOT relied
upon).

NOT verified against a primary source in this sprint (flagged where used): Wiles 1995 /
Taylor–Wiles 1995 / BCDT 2001 (textbook standard); Kolyvagin 1988/1990 primary papers (the
repo's chain cites "Kolyvagin 1988"; the rank ≤ 1 statement is standard); Rubin 1991;
Greenberg–Stevens 1993 bibliographic details (asserted via BD §2.3); Kato–Kurihara–Tsuji
"easy inequality" (asserted via BD §2.3, with BD's own "parts of the proof are still
unpublished" disclosure); the Cartan-normalizer containment for CM mod-p representations
(used only to exclude CM from agent 08's verified S4 projective image); the Cassels–Tate
square theorem (standard, via agent 08); the exact authors of the Forum Math. Sigma 2022
paper; the SU14 book's main Euler-system theorem statement (cited via secondary summaries:
arXiv:2203.12157 Remark 1.14 and the Kurihara paper).

---

## 6. Honesty statement

- BSD is OPEN. No result cited or proved here proves BSD for any of the four curves.
- "Machine-verified" ≠ "proved": §1 and §2.5 disclose the weak points (PARI-sourced root
  numbers and bad-prime a_p, hand-derived tail bounds, shared toolchain, schema
  inconsistency in the H1 receipts, the <10⁵ saturation readings resting on coordinator
  runs rather than agent 04's own).
- The conditional theorem's hypotheses (H2), (H3) and the integrality expectation in
  (iii) are conjectural at rank 3; the theorem is a precise conditional implication, not
  a step toward an unconditional proof, and §2 states plainly that no known mechanism
  produces rank-3 arithmetic data from L'''(E,1) ≠ 0.
- No Sha[3] = 0, no #Sha value, no p-adic leading term, and no BSD order formula is
  claimed anywhere in this memo. The odd-primary Sha[3] question remains UNMODELED with
  the obstruction of agent 08 in force; the only route to a theorem there remains general
  3-descent on Magma/Sage.
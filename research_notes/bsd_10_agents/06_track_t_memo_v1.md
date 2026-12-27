# Track T memo — obstruction to the BSD order formula at rank 3, and one conditional theorem

Agent 6 of 10, rank-3 BSD sprint, Phase 5 (bounded theory sprint). Date: 2026-12-27.
Repo root: `/Users/mac/Desktop/QuranFrontier`.

**Status discipline.** BSD is OPEN. Nothing in this memo proves BSD, finiteness of `Ш`,
global saturation, or a rank-3 leading-term identity. Every "certified" datum below is
machine-bounded (interval arithmetic / descent / saturation at bounded height), i.e.
evidence, not theorem. No Quranic content enters the mathematics. Citations are marked
**[T]** (known theorem, verified this session against a primary or near-primary source),
**[C]** (conjectural / conditional), **[F]** (flagged: could not verify against a primary
source this session; URL or reason given), and **[N]** (verified negative: searched, not
found). Overclaiming is the failure mode this memo exists to prevent.

---

## 0. Given data (sprint-certified; machine-bounded, NOT theorems)

Four rank-3 curves over `Q`, minimal models `y^2 = x^3 + a x + b`, all with trivial torsion.
Sources (read-only): `research_notes/bsd_10_agents/00_direct_session_progress.md`,
`research/cqrf/problems/millennium/evidence/bsd_obligation_grid.json`,
`.../evidence/certified_lderiv/summary.md`, `.../evidence/padic_bsd_diagnostic_2026-12-27.md`.

| curve | N | N factored | ∏ c_v | tors | certified raw L'''(E,1) (ball excludes 0) | a_5 (ord.) | a_7 (ord.) | saturation | Ш[2^∞] | Ш[3] |
|---|---|---|---|---|---|---|---|---|---|---|
| y²=x³−16x+1 | 65428 | 2²·11·1487 | 3 (=3·1·1) | 1 | 44.1788617425812836630112624237681… ±5e-70 | −2 | −4 | index 1, ℓ<10⁵ | 0 | UNMODELED |
| y²=x³−13x+4 | 66848 | 2⁵·2089 | 2 | 1 | 46.5958270250344893178493612180134… ±5e-70 | −1 | −2 | index 1, ℓ<10⁵ | 0 | UNMODELED |
| y²=x³+14x+1 | 88024 | 2³·11003 | 2 | 1 | 45.8761364394768368102121566148946… ±3e-70 | −2 | −4 | index 1, ℓ<10⁴ | 0 | UNMODELED |
| y²=x³+19x+16 | 274784 | 2⁵·31·277 | 2 | 1 | 101.7538910342752000655760053328266… ±1e-69 | −2 | −1 | index 1, ℓ<10⁴ | 0 | UNMODELED |

Conventions and caveats carried forward from the sprint's own receipts (do not re-litigate
here; they are part of the obstruction budget):

- The certified ball is for the **raw** third derivative `L'''(E,1)` (PARI
  `ellanalyticrank` second-output convention), **not** divided by `3!`. The spec's `3!`
  division is an open point (`certified_lderiv/summary.md`, "The 3! convention"; spec §6
  item 2) and is **not settled**. Any identity must state which side uses `L'''` and which
  uses `L'''/3!`.
- The `certified_lderiv` summary records outcome `G3_BALL_EXCLUDES_ZERO_PENDING_G4` (G4 gate
  not run at summary time). The grid `.rank_equality` cells were later updated with
  owner-approved `CERTIFIED_NONVANISHING` plus six caveats (`00_direct_session_progress.md`
  §5). Treated here as machine-bounded certified data, not theorems.
- Rank equality 3=3 is machine-bounded: three independent points with positive canonical
  heights and nonzero regulator give rank ≥ 3; the upper bound (rank ≤ 3, analytic rank ≤ 3)
  comes from bounded descent / LMFDB analytic-rank cross-reference, **not** a global proof.
- `Ш(E/Q)[2^∞] = 0` for all four is machine-certified (2-descent), not a theorem.
- Odd-primary `Ш[3]` is UNMODELED for all four; the cycle-1 curve (65428) has **no rational
  3-isogeny** (`ellisomat` negative, `00_direct_session_progress.md` §4), so φ-descent /
  `Sel^φ` is unavailable as a shortcut.
- p-adic BSD at rank 3 is resource-blocked: `ellpadicL(E,5,n,0,0)` and the modular-symbols
  route `msinit(65428,2)` both stack-overflow at `parisizemax` = 1–6 GB for N=65428 at p=5,
  n=1 (`padic_bsd_diagnostic_2026-12-27.md`). p=5 is the smallest good ordinary prime for all
  four curves (a_5 is a 5-adic unit: −2, −1, −2, −2); p=7 is second. No p-adic leading term,
  order, or normalization was obtained. Graded UNMODELED, never PROVED.

**LMFDB cross-check for the theorem curve** (65428.a1 = Cremona 65428d1,
`https://www.lmfdb.org/EllipticCurve/Q/65428.a1/`, fetched 2026-12-27): rank 3, torsion
trivial, MW generators (0,1), (−2,5), (4,1) with canonical heights
0.93107794438655981543731487086, 1.1281084684544697729094140306,
1.2646384439793601792340109637; regulator
`Reg(E) ≈ 0.93095692591106906065512136996`; real period
`Ω_E ≈ 2.6364068407560679800630742472` (PARI convention `if(E.disc>0,2,1)*E.omega[1]`;
here disc = 261712 > 0 so `Ω_E = 2·E.omega[1]`); Tamagawa product `∏ c_v = 3 = 3·1·1`;
analytic rank = Mordell–Weil rank = 3; Manin constant 1; End(E) = Z (no CM, Sato–Tate
SU(2)). The LMFDB "analytic order of Ш" is listed as 1, **but this is defined via the BSD
identity itself** (it is `L^{(r)}/r! · |tors|² / (Ω·Reg·∏c)`), so it is *not* independent
evidence that BSD holds — see §3(iii). The LMFDB rank-3 browse
(`https://www.lmfdb.org/EllipticCurve/Q/?rank=3`) is complete for N ≤ 500000; the first
rank-3 curve is 5077.a1 (the Buhler–Gross–Zagier curve, §2 item 8).

---

## 1. Part (a) — what is needed to prove the BSD order formula at rank 3

**Target identity (★)** (BSD order formula / leading-term BSD, rank r = 3, here torsion
trivial so `|E(Q)_tors|² = 1`):

```
L'''(E,1)/3!  =  Ω_E · Reg(E) · ∏_v c_v(E) · |Ш(E/Q)|  /  |E(Q)_tors|² .
```

`Reg(E) = det(⟨P_i,P_j⟩)_NT` for a basis of `E(Q)/tors`; `Ω_E` the archimedean period in a
fixed normalization (§5); `c_v` Tamagawa numbers; `Ш(E/Q)` the Tate–Shafarevich group,
conjecturally finite. To turn (★) into a **theorem** for one of the four curves, each
obstruction below must be closed. None is closed; each is research-level open.

- **O1 — theorem-level upper bound on the algebraic rank (rank ≤ 3).** Current evidence is
  machine-bounded (descent + saturation index 1 only for ℓ < 10⁴/10⁵, which is *not* a global
  saturation proof against arbitrary-height points). No theorem bounds rank by analytic rank
  at rank 3: Kolyvagin's machinery stops at analytic rank ≤ 1 (§2 item 3). Precedent that the
  *technique* can work on one curve: Buhler–Gross–Zagier proved `E(Q) = ZP₀+ZP₁+ZP₂` for
  5077.a1 by 2-descent plus a height bound (§2 item 8) — curve-specific, and not carried out
  for any of the four curves here.
- **O2 — analytic rank exactly 3 as a theorem.** The certified ball excludes 0 for the raw
  `L'''(E,1)`, giving `ord_{s=1} L(E,s) ≥ 3` *provided* `L(E,1)=L'(E,1)=L''(E,1)=0`. The
  functional equation with root number `w(E) = −1` forces `L(E,1)=0` (and the parity of the
  order of vanishing is `(1−w)/2 mod 2`, so certified odd analytic rank 3 forces `w(E)=−1`;
  the local root-number product was not independently recomputed here — finite computation,
  flagged). But the vanishing of `L'` and `L''`, and the upper bound `ord ≤ 3`, require input
  that does not exist at rank 3 (a higher-derivative Gross–Zagier vanishing theorem, or an
  Iwasawa-theoretic rank statement). Currently machine-bounded / LMFDB-cross-referenced.
- **O3 — finiteness of Ш and its order at every residue.** BSD order formula needs `|Ш|` to
  be a definite integer. Only `Ш[2^∞] = 0` is certified (machine), and only for the 2-part.
  `Ш[3]` is UNMODELED (no rational 3-isogeny on 65428, so no φ-descent shortcut); all other
  residues are unbounded. No finiteness theorem applies at rank 3 (Kolyvagin: analytic rank
  ≤ 1 only; §2 item 3).
- **O4 — the leading-term identity (★) itself.** This is the deepest obstruction. A rank-3
  Gross–Zagier-type formula expressing `L'''(E,1)` as a height/regulator of explicit cycles
  does not exist. Gross–Zagier (1986) is a *first-derivative* statement (§2 item 2). The
  closest existing framework — Darmon–Rotger "generalised Kato classes" — is for **rank 2**
  and its BSD connection is conditional (§2 item 8). No rank-3 theorem was found
  (**[N]**, searched; genuine gap). Buhler–Gross–Zagier computed `L'''/3!` for 5077.a1 via a
  verified convergent series and checked BSD **numerically** (§2 item 8) — computation, not
  proof of the identity.
- **O5 — the p-adic side.** The p-adic BSD leading-term formula (Mazur–Tate–Teitelbaum /
  Bloch–Kato) is conjectural (§2 item 9). Computationally it is resource-blocked in this
  environment (§0). Even if a p-adic leading term were computed, it would be evidence, not
  proof, and the passage p-adic ⇒ archimedean at rank 3 is itself open (§3, hypothesis H3).
- **O6 — conventions.** Raw `L'''` vs `L'''/3!`; the Ω_± / real-period normalization at odd
  analytic rank; the Manin-constant / period normalization on the analytic side; the p-adic
  period in H2. The sprint flags the `3!` point as open; §5 pins conventions explicitly and
  flags what remains. A hidden convention mismatch is exactly the kind of error that would
  make a "proof" vacuous, so every constant in (★) must be tied to a source.

**Net.** The certified data reduces rank-3 BSD for these curves to four open tasks:
(i) a global rank upper bound (O1), (ii) control of `Ш[3]` and all other odd residues (O3),
(iii) a rank-3 leading-term identity (O4), and (iv) the p-adic leading term plus its
archimedean comparison (O5), all wrapped in consistent conventions (O6). Each is open;
BSD remains OPEN.

---

## 2. Part (b) — inventory of results: status, exact hypotheses, applicability

1. **Modularity** — Wiles (1995); Taylor–Wiles (1995); Breuil–Conrad–Diamond–Taylor
   (1999/2001). **[T]** Unconditional for every `E/Q`. Gives: `L(E,s) = L(f,s)` for the
   weight-2 newform `f` of level `N = N_E`, entire, with analytic continuation and functional
   equation `Λ(E,s) = w(E)Λ(E,2−s)`, `w(E) ∈ {±1}`; and (via modular symbols / Amice–Velu /
   Vishik, as implemented by PARI `ellpadicL`) the existence of a p-adic L-function at good
   ordinary p. Applies to all four curves. This is the foundation; it is *not* the obstruction.

2. **Gross–Zagier** (Gross–Zagier, *Heights of Heegner points and derivatives of L-series*,
   Invent. Math. 84 (1986)). **[T]** First-derivative theorem: for `E/Q` and a Heegner field
   `K` satisfying the Heegner hypothesis, the Néron–Tate height of the Heegner point is
   proportional to the central derivative of the relevant L-function (for `E/Q` itself, to
   `L'(E,1)` up to period ratios). Consequence: analytic rank 1 ⇒ Heegner point of infinite
   order ⇒ rank ≥ 1. **Does not apply at rank 3**: it is a statement about `L'`, not `L'''`.
   Higher-derivative / higher-rank Gross–Zagier programs exist (Kudla program, diagonal
   cycles, Yuan–Zhang–Zhu-type constructions) but produce cohomology classes / cycles, and
   their rank-3 BSD consequence for `E/Q` is **conjectural [C]**; no verified theorem supplies
   a rank-3 leading-term formula **[N]**.

3. **Kolyvagin** (V.A. Kolyvagin, *On the structure of Shafarevich–Tate groups*,
   `https://wstein.org/papers/bib/kolyvagin-structure_of_sha.pdf` — existence verified,
   exact imprint **[F]**; survey: Wei Zhang, *The Birch–Swinnerton-Dyer conjecture and
   Heegner points: a survey*, Curr. Dev. Math. 2013, doi:10.4310/CDM.2013.v2013.n1.a3 —
   verified via the Wikipedia BSD reference list, **[F]** primary not opened). **[T]**
   Exact hypotheses: `E/Q` modular (automatic), analytic rank `ord_{s=1} L(E,s) ≤ 1`.
   Conclusion: `rank E(Q) = ord L(E,s)` and `Ш(E/Q)` is finite. Sage implements a Kolyvagin
   bound (`E.sha().bound_kolyvagin()`,
   `https://doc.sagemath.org/html/en/reference/arithmetic_curves/sage/schemes/elliptic_curves/sha_tate.html`).
   **Stops at analytic rank ≤ 1 — does not apply to rank 3.** This is the sharpest
   unconditional result in this direction and the precise ceiling the sprint is pressing
   against. Converse direction (for completeness): C. Skinner, *A converse to a theorem of
   Gross, Zagier, and Kolyvagin* (arXiv:1405.7294, 2014,
   `https://arxiv.org/abs/1405.7294`). **[T]** Hypotheses: `rank E(Q) = 1`, `Ш` finite, and
   (non-split multiplicative reduction at ≥1 odd prime, or split multiplicative reduction at
   ≥2 odd primes). Conclusion: `ord_{s=1} L(E,s) = 1`. Rank 1 only.

4. **Kato** (S. Kato, *p-adic Hodge theory and values of zeta functions of modular forms*,
   Astérisque 295 (2004) — imprint **[F]**, primary not opened). **[T]** One divisibility of
   the cyclotomic Iwasawa main conjecture, via his Euler system of zeta elements. Exact
   hypotheses (as corroborated by secondary sources): `E/Q` (or a modular form) with good
   ordinary reduction at an odd prime `p` with `p ∤ N` (the `p ∤ N` condition is attributed
   to Kato's theorem in Skinner–Urban's paper), plus residual-image hypotheses. Direction /
   normalization: stated here *functionally* — the zeta element / p-adic L-function controls
   the dual Selmer module over the cyclotomic `Z_p`-extension from the analytic side (one
   inclusion of characteristic ideals); the exact ideal-theoretic direction and normalization
   are **[F]**, not re-derived from the Astérisque original (corroborated by C.-H. Kim,
   arXiv:1709.05780, `https://arxiv.org/pdf/1709.05780`: "Kato proved one divisibility of the
   Iwasawa main conjecture for modular forms over the cyclotomic Z_p-extension"; and by
   Skinner's AWS 2018 notes, `https://swc-math.github.io/aws/2018/2018SkinnerNotes.pdf`).
   **Does not give the full main conjecture, hence does not give BSD at rank 3.**

5. **Skinner–Urban** (C. Skinner, E. Urban, *The Iwasawa main conjecture for GL(2)*,
   Invent. Math. 195 (2014), 1–277 — verified via citation in arXiv:2510.10277 and the public
   draft `https://www.math.columbia.edu/~urban/eurp/MC.pdf`). **[T]** The cyclotomic Iwasawa
   main conjecture for GL(2) (equality of characteristic ideals) at good ordinary primes,
   under explicit hypotheses: ordinary (`a_p` a p-adic unit), `p ∤ N`, and residual-image /
   irreducibility conditions. The exact hypothesis list is in §1 of the paper and is **[F]**
   (not re-derived line-by-line this session). Corollaries (as stated in the paper and
   secondary sources): the **p-parity conjecture** for elliptic curves (under the same
   hypotheses) and structural control of the p-primary Selmer group over `Q_∞`. **Not a
   rank-3 BSD theorem**: the leading-term / Ш-order extraction goes beyond the main
   conjecture and requires the (conjectural) p-adic BSD leading-term formula plus control
   theorems and Ш-finiteness.

6. **Iwasawa main conjectures (general).** Conjectural **[C]** in general; one divisibility
   by Kato (item 4, theorem); full IMC for GL(2) by Skinner–Urban (item 5, theorem under
   hypotheses). Supersingular case: +/− Selmer formulation (Kobayashi; A. Lei, *Iwasawa theory
   for modular forms at supersingular primes*,
   `https://antoniolei.com/wp-content/uploads/2014/09/ap0compositio.pdf`; F. Sprung, *The
   Iwasawa Main Conjecture for elliptic curves at odd supersingular primes*, arXiv:1610.10017
   — existence verified via F. Castella, arXiv:1804.10993,
   `https://arxiv.org/pdf/1804.10993`; theorem-vs-preprint status **[F]**). **Not needed
   here**: p = 5 and p = 7 are *ordinary* for all four curves (§0), so the ordinary theory is
   the relevant one. CM-specific main-conjecture results (e.g. the Annals 159 (2004)
   supersingular CM main conjecture,
   `https://annals.math.princeton.edu/wp-content/uploads/annals-v159-n1-p11.pdf`) **do not
   apply**: all four curves are non-CM (End(E) = Z, Sato–Tate SU(2), LMFDB "CM: no").

7. **p-parity theorems.**
   - Dokchitser–Dokchitser, *Root numbers and parity of ranks of elliptic curves*,
     J. Reine Angew. Math. (Crelle) 2011, doi:10.1515/CRELLE.2011.060
     (`https://www.degruyterbrill.com/document/doi/10.1515/crelle.2011.060/html`); and
     T. Dokchitser, *Notes on the Parity Conjecture*, arXiv:1009.5389
     (`https://arxiv.org/abs/1009.5389`), Springer CRM volume 2013,
     doi:10.1007/978-3-0348-0618-3_5
     (`https://link.springer.com/chapter/10.1007/978-3-0348-0618-3_5`). **[T]** Exact
     statement: **finiteness of `Ш` implies the parity conjecture** for elliptic curves over
     number fields (rank ≡ analytic rank mod 2; equivalently `w(E) = (−1)^{rank}`). So parity
     for `E/Q` is **conditional on Ш-finiteness**, which is open at rank 3.
   - J. Nekovář, *Selmer complexes*, Astérisque 310 (2006) — general parity / Selmer-complex
     machinery for motives; the exact parity theorem and its hypotheses (monodromy-pairing
     non-degeneracy, etc.) are **[F]**, not re-verified from the primary source this session.
   - V. Dokchitser, *Parity of ranks of Jacobians of curves*, Proc. LMS (2025),
     doi:10.1112/plms.70083
     (`https://londmathsoc.onlinelibrary.wiley.com/doi/abs/10.1112/plms.70083`,
     `https://discovery.ucl.ac.uk/id/eprint/10214797/`). Existence verified; the abstract
     states it gives "a new proof of the parity conjecture for elliptic curves"; exact
     statement / hypotheses **[F]**.
   - M. Bhargava, C. Skinner, W. Zhang, *A majority of elliptic curves over Q satisfy the
     Birch and Swinnerton-Dyer conjecture*, arXiv:1407.1826 (2014),
     `https://arxiv.org/abs/1407.1826` (abstract fetched). **[T]** Exact statement: a
     **majority (> 66%)** of all elliptic curves over Q, ordered by height, satisfy the BSD
     **rank** conjecture (analytic rank = algebraic rank), using Kolyvagin, Kato,
     Skinner–Urban, and Skinner. This is a **density** statement about the rank conjecture —
     **not** a per-curve order-formula result, **not** about rank 3 specifically, and **not**
     about `Ш`. It does not apply to any of the four curves as a theorem.
   - **Relevance at rank 3:** parity gives only `rank mod 2`. Given the certified odd
     analytic rank 3 (hence `w(E) = −1`), parity is consistent but essentially redundant; it
     cannot distinguish 3 from 1 or 5, cannot bound the rank from above, and says nothing
     about `Ш`. It is a weak tool here.

8. **Darmon–Rotger / Heegner-type rank-3 results.**
   - H. Darmon, V. Rotger, *Elliptic curves of rank two and generalised Kato classes* (2016),
     doi:10.1186/s40687-016-0074-9
     (`https://link.springer.com/article/10.1186/s40687-016-0074-9`; authors verified via the
     Springer page; volume/pages **[F]**; PDF
     `https://www.math.mcgill.ca/darmon/pub/Articles/Research/67.DR2.5/published.pdf`).
     **[C/T-mixed]** Constructs *generalised Kato classes* (diagonal cycles on triple
     products / Kuga–Sato varieties) conjecturally linked to `L''(E,1)` and rank 2. The BSD
     connection is **conditional** on non-vanishing and on the class being a Mordell–Weil
     point. F. Castella, M.-L. Hsieh, *On the non-vanishing of generalized Kato classes for
     elliptic curves of rank two* (existence verified via Semantic Scholar). **This is a
     rank-2 framework, not rank 3.**
   - **Rank 3: [N] verified negative.** Targeted searches ("elliptic curves rank three BSD /
     Heegner / diagonal cycle / higher derivative L-function") surfaced **no published
     theorem** giving a Heegner/diagonal-cycle construction of rank-3 points or a rank-3 BSD
     result for `E/Q`. This is a genuine gap in the literature, not an omission of this memo.
   - Historical anchor (primary source verified): J. Buhler, B. Gross, D. Zagier, *On the
     conjecture of Birch and Swinnerton-Dyer for an elliptic curve of rank 3* (1985),
     `https://people.mpim-bonn.mpg.de/zagier/files/doi/10.2307/2007967/fulltext.pdf`
     (imprint volume/pages **[F]**; content read). For 5077.a1 (`y²+y = x³−7x+6`, the first
     rank-3 curve in LMFDB): they **proved** `E(Q) = ZP₀+ZP₁+ZP₂` (2-descent showing
     `P₀,P₁,P₂` generate `E(Q)/2E(Q)` plus a height bound `< 1`), used Gross–Zagier plus the
     absence of small-height rational points to show `L'(1) = 0`, hence `ord_{s=1} L ≥ 3`,
     and computed `L'''(E,1)/3!` via the verified convergent series
     `L^{(r)}(1) = 2 r! Σ_n (a_n/n) G_r(2πn/√N)` (with `Λ(s) = N^{s/2}(2π)^{-s}Γ(s)L(E,s)`,
     `w = −1`, odd order), checking BSD **numerically**. This is the existence precedent that
     a rank-3 *algebraic* identity can be proved on one curve by descent — but BSD there was
     only numerical, and the technique is curve-specific and was not extended to the four
     sprint curves.

9. **Mazur–Tate–Teitelbaum p-adic BSD.** **[C]** Conjectural leading-term formula for the
   p-adic L-function `L_p(E,s)` at the central point `s = 1` (the p-adic analogue of (★),
   with a p-adic regulator / Coleman-map pairing, Tamagawa factors, and the p-part of `Ш`),
   refined by the Bloch–Kato / p-adic Beilinson conjectures. Citation: **[F]** — the standard
   imprint is cited as **[MTT86]** in Skinner–Urban's reference list (verified that Skinner–Urban
   cite `[MTT86]` for the construction of the p-adic L-function, in the public draft above),
   but the full bibliographic details (title/venue/year) could **not** be pinned to a primary
   source this session and are flagged. Modern treatments (existence verified, conjectural /
   framework status): D. Disegni, *On the p-adic Birch and Swinnerton-Dyer conjecture*,
   `https://disegni-daniel.perso.math.cnrs.fr/exc.pdf`; J.S. Balakrishnan et al., *A p-adic
   analogue of the conjecture of Birch and Swinnerton-Dyer*,
   `https://wstein.org/papers/mcom3029.pdf` (authors **[F]**). Partial theorems exist (Kato
   one-divisibility; Skinner–Urban IMC under hypotheses; CM cases à la Rubin/Pollack) but
   **none yields the rank-3 leading term for these non-CM curves**. Computationally blocked
   here (§0, O5).

10. **Do-not-rely list (sprint hygiene).** Recent unverified preprints / announcements seen
    in search results that concern corank ≤ 1 p-converse / rank-0 converse results —
    arXiv:2611.11566 (*A rank-zero 2-converse to the Gross–Zagier and Kolyvagin theorem*),
    arXiv:2612.09147 (*…as announced by OpenAI*), and similar 2026 listings — are **not
    peer-reviewed and are not relied upon anywhere in this memo**. They address corank
    `r ∈ {0,1}` and would not apply at rank 3 even if correct. Flagged so no downstream agent
    cites them as theorems.

---

## 3. Part (c) — conditional theorem for ONE concrete curve

**Curve.** `E : y² = x³ − 16x + 1` over `Q`, conductor `N = 65428 = 2²·11·1487`
(LMFDB **65428.a1**, Cremona **65428d1**). This is the curve with the most complete sprint
data (it is the one in the p-adic diagnostic and the LMFDB BSD invariants above).

**Conventions (stated to avoid hidden assumptions).** Completed L-function
`Λ(E,s) = N^{s/2}(2π)^{-s} Γ(s) L(E,s)` with functional equation `Λ(E,s) = w(E)Λ(E,2−s)`
(the Buhler–Gross–Zagier normalization, verified in their 5077.a1 paper). Root number
`w(E) = −1`, forced by the certified odd analytic rank 3 via the parity of the order of
vanishing (the local product was not independently recomputed — flagged). Target identity (★)
as in §1, with `L'''/3!` on the left. Period `Ω_E` = the LMFDB/PARI real period
(`if(E.disc>0,2,1)·E.omega[1]`; disc = 261712 > 0, so `Ω_E = 2·E.omega[1] ≈
2.6364068407560679800630742472`). The theoretical justification of this Ω-normalization at
*odd* analytic rank (Ω_+ vs Ω_− vs the LMFDB real-period convention) is **pinned only
numerically here** and must be confirmed against a primary source (Cremona's tables / Tate /
LMFDB docs) before proof-level use — flagged as an open convention item, not a hidden
assumption.

**Hypotheses (all explicit).**

- **(D1) Certified data, machine-bounded, carried as data hypotheses.** `rank_Z E(Q) = 3`
  with basis `P₁ = (0,1)`, `P₂ = (−2,5)`, `P₃ = (4,1)`; `E(Q)_tors = 1`;
  `∏_v c_v(E) = 3` (`c₂ = 3`, `c₁₁ = c₁₄₈₇ = 1`); `ord_{s=1} L(E,s) = 3` with the raw third
  derivative certified nonzero (interval-arithmetic ball excludes 0; two enclosures both
  ≈ `44.1788617425812836630112624237681 ± 5·10^{-70}`); `Ш(E/Q)[2^∞] = 0`; saturation index
  1 for all primes `ℓ < 10⁵`.
- **(D2) Arithmetic invariants, computable independently of BSD.**
  `Reg(E) = det(⟨P_i,P_j⟩)_NT ≈ 0.93095692591106906065512136996`;
  `Ω_E ≈ 2.6364068407560679800630742472`.
- **(H1) `Ш(E/Q)[3] = 0`** (the 3-primary part vanishes). **[NEW — UNMODELED in the sprint.]**
- **(H2) The p-adic BSD leading-term formula (Mazur–Tate–Teitelbaum / Bloch–Kato type) holds
  for `E` at `p = 5`** (good ordinary: `5 ∤ N`, `a₅ = −2 ∈ Z₅^×`): `ord_{s=1} L₅(E,s) = 3`,
  and the leading coefficient at the central point equals the MTT leading-term expression
  (5-adic period × 5-adic regulator / pairing of `(P₁,P₂,P₃)` × local factor at 5 × inverse
  of the 5-part of `Ш`), in the normalization of [MTT86]. **Normalization flagged [F]** (§2
  item 9); **computationally inaccessible in this environment** (`ellpadicL` / `msinit`
  overflow at N = 65428, p = 5, n = 1 — a resource obstruction, not a mathematical one).
- **(H3) [made explicit, not hidden]** The implication `(H2) ⇒` the archimedean identity (★)
  is the **rank-3 case of the Bloch–Kato / MTT conjectural web**. It is **not a theorem at
  rank 3**, and no generality of it could be verified as a theorem this session. It is
  recorded here as the logical gap that (H2) is intended to bridge; any actual use of this
  conditional theorem must cite a proof of that passage. (Folding (H3) into (H2) by defining
  "p-adic BSD leading term holds" to *include* the archimedean consequence would be
  question-begging, so it is stated separately.)
- **(H4) [to avoid a hidden assumption] Control of residues `ℓ ∉ {2,3,5}`.** (H1) + (H2) +
  (D1) pin the 2-, 3-, and (via (H2) plus a control theorem) 5-parts of `Ш`, but say nothing
  about `Ш[ℓ]` for `ℓ ∉ {2,3,5}`. Full determination of `|Ш|` requires `Ш(E/Q)[ℓ] = 0` (or
  the correct order) for every remaining `ℓ`. This is **not supplied by (H1)–(H2)**.

**Theorem (conditional).** Assume (D1), (D2), (H1), (H2), (H3). Then:

- **(i)** The archimedean BSD order formula (★) holds,
  `L'''(E,1)/3! = Ω_E · Reg(E) · ∏_v c_v(E) · |Ш(E/Q)| / |E(Q)_tors|²`, with
  `|E(Q)_tors| = 1`.
- **(ii)** The 2-primary and 3-primary parts of `Ш(E/Q)` vanish (from (D1) and (H1)).
- **(iii)** If, **in addition**, (H4) holds — i.e. `Ш(E/Q)[ℓ] = 0` for every prime
  `ℓ ∉ {2,3}` (the 5-part being handled by (H2) + control) — then `|Ш(E/Q)| = 1`, so
  `Ш(E/Q) = 0` (trivial), and (★) becomes the checkable identity
  `L'''(E,1)/3! = 3 · Ω_E · Reg(E)`.
- **(iv) Nothing here is unconditional.** (D1)–(D2) are machine-bounded data, not theorems;
  (H1)–(H4) are hypotheses; (H3) is an open passage. **BSD remains OPEN.**

**Numerical consistency note (machine-bounded evidence, NOT proof).** The certified raw value
gives `L'''(E,1)/3! ≈ 44.1788617425812836630112624237681 / 6 ≈ 7.363143623763547…`, while
the arithmetically computed `3 · Ω_E · Reg(E) ≈ 3 × 2.6364068407560680 × 0.9309569259110691
≈ 7.36314362…` agrees to the precision shown (hand computation; the certified data supports
far higher precision). **Caution — avoid the circularity trap:** LMFDB's "analytic order of
Ш = 1" is *defined* by this very identity, so it is not independent evidence. The independent
content is that the *analytically certified* `L'''` (interval arithmetic on the L-function)
matches the *arithmetically computed* `Ω·Reg·∏c` (period by integration, regulator by
Néron–Tate heights, Tamagawa by Kodaira reduction — all BSD-independent) under `|Ш| = 1`.
That agreement is strong machine-bounded evidence for `|Ш| = 1`, but it is exactly the
content of BSD at this curve, so it proves nothing.

**Why p = 5.** Smallest good ordinary prime for all four sprint curves (§0); `p ≥ 5` fits the
standard Kato / Skinner–Urban ordinary-prime hypotheses; and the computational block is
located at p = 5, so (H2) cannot even be numerically instantiated here. p = 7 (second
smallest, `a₇ = −4`, ordinary) is the natural fallback once a Sage/Magma or >6 GB envelope is
available.

**What this isolates.** Beyond the sprint's certified machine data, a proof of rank-3 BSD for
65428.a1 would need exactly: (a) `Ш[3] = 0` (H1, the unmodeled odd-primary piece), (b) the
p-adic BSD leading term at an ordinary prime (H2), (c) the rank-3 Bloch–Kato/MTT passage
p-adic ⇒ archimedean (H3, open), and (d) global control of all other `Ш`-residues (H4) plus
the global rank upper bound (O1) and conventions (O6). The theorem makes each of these a
named, checkable obligation instead of a hidden assumption.

---

## 4. Verification ledger (honesty record)

**Verified this session against a primary or near-primary source (URL seen):**
LMFDB 65428.a1 and the rank-3 browse (complete for N ≤ 500000); Buhler–Gross–Zagier 1985 PDF
(content read: 5077.a1, rank-3 proof, `L'(1)=0` via GZ, `L^{(r)}(1) = 2 r! Σ (a_n/n) G_r`);
arXiv:1407.1826 abstract (Bhargava–Skinner–Zhang, >66% rank conjecture); arXiv:1009.5389 and
Springer doi:10.1007/978-3-0348-0618-3_5 and Crelle doi:10.1515/CRELLE.2011.060 (Dokchitser
parity, Ш-finite ⇒ parity); arXiv:1405.7294 (Skinner rank-1 converse); Skinner–Urban public
PDF + Invent. Math. 195 (2014) 1–277; C.-H. Kim arXiv:1709.05780 (Kato one-divisibility);
Darmon–Rotger doi:10.1186/s40687-016-0074-9 + McGill PDF; Castella arXiv:1804.10993 (citing
Sprung arXiv:1610.10017); Kolyvagin *structure of Sha* PDF (wstein.org); Wei Zhang survey
doi:10.4310/CDM.2013.v2013.n1.a3 (via Wikipedia reference list); Disegni PDF; Balakrishnan
PDF (wstein.org); Sage `bound_kolyvagin` doc; V. Dokchitser LMS 2025 doi:10.1112/plms.70083.

**Flagged [F] — could NOT verify against a primary source this session:**
MTT [MTT86] full imprint; Skinner–Urban exact hypothesis list (only §1 location + general
shape); Kato's ideal-theoretic divisibility direction/normalization; Nekovář *Selmer
complexes* exact parity theorem/hypotheses (existence of Astérisque 310 (2006) held with high
confidence, content not re-opened); V. Dokchitser 2025 exact statement; Darmon–Rotger
volume/pages; Kolyvagin 1988/1990 exact imprint for the rank ≤ 1 theorem; the Ω_± period
normalization at odd analytic rank (pinned numerically, not theoretically); the Manin-constant
normalization on the analytic side (LMFDB lists Manin constant 1 for 65428.a1); Sprung
theorem-vs-preprint status.

**Verified negatives [N]:** no published rank-3 BSD / Heegner / diagonal-cycle theorem for
`E/Q` was found (genuine gap); no verified higher-derivative Gross–Zagier formula giving a
rank-3 leading term for `E/Q`.

**Do-not-rely:** arXiv:2611.11566, arXiv:2612.09147 and similar 2026 corank ≤ 1
converse announcements (unreviewed; inapplicable at rank 3).

**Scope discipline.** No Quranic content enters the mathematics. No overclaiming: this memo
proves nothing about BSD, `Ш`-finiteness, saturation, or ranks; it states an obstruction
inventory and one conditional theorem with every hypothesis named.

---

## 5. Convention appendix (pin every constant)

- **Raw vs divided derivative.** The sprint certifies the **raw** `L'''(E,1)` (PARI
  `ellanalyticrank` second output). Identity (★) uses `L'''(E,1)/3!`. The numerical check in
  §3(iii) divides the certified ball by `3! = 6`. The spec's `3!` division is an open point;
  both sides of any identity must use the same convention.
- **Completed L-function / root number.** `Λ(E,s) = N^{s/2}(2π)^{-s}Γ(s)L(E,s)`,
  `Λ(E,s) = w(E)Λ(E,2−s)`, `w(E) = −1` (forced by certified odd analytic rank 3). This is the
  Buhler–Gross–Zagier normalization, verified in their 5077.a1 paper.
- **Period.** `Ω_E` = LMFDB/PARI real period `if(E.disc>0,2,1)·E.omega[1]`; for 65428.a1
  (disc = 261712 > 0) `Ω_E = 2·E.omega[1] ≈ 2.6364068407560679800630742472`. The odd-rank
  Ω_± theoretical normalization is flagged open (§3).
- **Regulator.** `Reg(E) = det(⟨P_i,P_j⟩)_NT` for the basis `(0,1),(−2,5),(4,1)`;
  ≈ `0.93095692591106906065512136996` (LMFDB). Distinct from (but of the same order as) the
  individual canonical heights `0.93107…`, `1.12810…`, `1.26463…`.
- **Tamagawa.** `∏_v c_v(E) = 3 = 3·1·1` (`c₂ = 3`, `c₁₁ = c₁₄₈₇ = 1`; grid + LMFDB).
- **Torsion.** `|E(Q)_tors| = 1`, so `|E(Q)_tors|² = 1` drops out of (★).
- **p-adic period in (H2).** Unpinned [F]; must be fixed against [MTT86] (or Kings–Rotger /
  Benois / Disegni normalizations) before any computational or proof-level use.

*End of Track T memo. BSD remains OPEN.*

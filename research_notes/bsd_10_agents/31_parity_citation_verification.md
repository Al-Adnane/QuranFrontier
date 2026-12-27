# 31 — Parity citation verification (T1, BSD sprint)

Date: 2026-12-27. Agent: T1 (subagent). Task: verify the parity citation chain in
`paper/sha3_family_note.tex` (line ~178) and `evidence/sha3_family_2026-12-27/FAMILY_RESULT.md`
(line 18), especially the DD2011 reference; cross-check the CFKS/Česnavičius chain proposed by
memo 25; resolve the tension between the two chains. Method: fetched arXiv abs pages, arXiv full
texts (HTML, converted to text locally), Crossref API records, and DOI redirects; grepped the
fetched texts for exact theorem statements. Every quote below is from a document actually fetched
this session (URL + access date in §8). No external computation run; no gp invoked. Scratch:
`/private/var/folders/7w/vjsfclmj3s7drbt7x9bcm_6c0000gn/T/opencode/t1_citations/` (fetched HTML/text
of DD2010, DD2011, DD2008, Česnavičius, Weiss–Zou). This memo PROPOSES wording only; nothing
else was edited. BSD remains OPEN; no #Sha claim made or implied.

## 0. Verdict summary (one table)

| Citation | Resolves to | Verdict |
|---|---|---|
| DD2010, `\cite[Thm. 1.4]{DD2010}` (tex L178) | Ann. of Math. (2) 172 (2010) no. 1, 567–596; arXiv:math/0610290; doi:10.4007/annals.2010.172.567 | VERIFIED. Thm 1.4 exists, unconditional for all E/Q and all p (incl. additive at 3). Correct as cited. |
| DD2011, `\cite[Thm. 5.2]{DD2011}` for "Cassels' product formula" (tex L178; FAMILY_RESULT) | J. reine angew. Math. (Crelle) 658 (2011) 39–64; arXiv:0906.1815; doi:10.1515/crelle.2011.060 | VERIFIED. Thm 5.2 is titled "Cassels' formula" and IS the product formula (−1)^{rk_p} = ∏_v σ_φ, with NO reduction hypothesis (at 3 or anywhere). Correct as cited. |
| DD2011, Thm 5.7 + Cor 5.8 bundled in the same citation (tex L178; FAMILY_RESULT) | same paper | VERIFIED but MISLABELED as a bundle: Thm 5.7 is the p=3 local root-number formula; Cor 5.8 is the p=3 parity theorem for curves with a rational p-isogeny. Neither is a product formula. Both are unconditional (no reduction hypothesis at 3). Not false to cite together; imprecise to call all three "Cassels' product formula". |
| DD2011, `\cite[Thm. 5.2]{DD2011}` for the Selmer DIMENSION formula (tex L141) | same paper | MISIDENTIFIED (secondary finding). Thm 5.2 does not state the dimension formula, and DD2011 states it nowhere (full-text search: no Sel^φ symbol in the paper). The dimension formula is stated in Weiss–Zou arXiv:2609.31330 (1.1), which the same sentence also cites — that citation is verified. Recommend deleting the DD2011 cite at L141. |
| CFKS chain (memo 25): CFKS J. Algebraic Geom. 19 (2010) 19–97 Thm 2.3, as invoked in Česnavičius Crelle 719 (2016) §1.13 | Crossref: doi:10.1090/S1056-3911-09-00504-9, JAG 19, 19–97 | EXISTS, and memo 25's description of Česnavičius §1.13 is verbatim-accurate (re-fetched). But it is REDUNDANT for the family claim: DD2011 Thm 5.2 is already an unconditional product formula. Memo 25's "gap" conclusion was an artifact of DD Crelle 658 being NOT REACHED by memo 25 (honestly flagged there). |
| refs.bib entries DD2010, DD2011 | — | CORRECT as they stand (authors, titles, journals, volumes, pages, DOIs, arXiv notes all confirmed). No bib change needed. |

Bottom line: the two chains are NOT in conflict. Both are valid unconditional sources for the
product formula; the DD2011 chain now in the tex/FAMILY_RESULT is correct and self-sufficient,
and is the more direct one (DD2011 Thm 5.2 is literally titled "Cassels' formula"). The only
actual defect found is the DD2011 cite at tex line 141 (dimension formula), which should be
dropped. Proposed wording for each location: §6.

## 1. DD2010 — VERIFIED, correct as cited

Bibliographic resolution (all fetched 2026-12-27):
- refs.bib `DD2010`: Tim Dokchitser and Vladimir Dokchitser, "On the Birch–Swinnerton-Dyer
  quotients modulo squares", Ann. of Math. (2) 172 no. 1 (2010) 567–596,
  doi 10.4007/annals.2010.172.567.
- arXiv abs page (https://arxiv.org/abs/math/0610290): journal reference "Annals of Math. 172
  no. 1 (2010), 567-596"; related DOI 10.4007/annals.2010.172.567. Abstract ends: "We also prove
  the p-parity conjecture for all elliptic curves over Q and all primes p: the parities of the
  p^∞-Selmer rank and the analytic rank agree."
- DOI redirect (https://doi.org/10.4007/annals.2010.172.567): "Dokchitser, T., & Dokchitser, V.
  (2010). On the Birch-Swinnerton-Dyer quotients modulo squares. Annals of Mathematics, 172(1),
  567–596."

Theorem statements (arXiv v3 full text, https://arxiv.org/html/math/0610290v3, fetched 2026-12-27):
- Conjecture 1.2 (p-parity): "rk_p(E/K) is even if and only if w(E/K) = 1."
- Theorem 1.4: "Conjecture 1.2 holds for all E/Q and all primes p."
- Theorem 4.19 (=Theorem 1.4): "For every elliptic curve E/Q and every prime p,
  rk_p(E/Q) ≡ ord_{s=1} L(E,s) mod 2." (memo 25 verified the full statement; I verified both
  anchors and the identification Thm 4.19 = Thm 1.4.)
- rk_p is the Z_p-corank of the p^∞-Selmer group (memo 25, from the same fetched paper; the
  identical quantity appears in DD2011 §1 and Česnavičius §1.1 eq. (4)–(5), both re-fetched by me).
- Published-version numbering "Theorem 1.4" is corroborated independently: Česnavičius
  (arXiv:1207.0431v3, fetched) cites his ref [11] (= the published Annals paper, "Ann. of Math.
  (2) 172 (1), pp. 567–596") as "[11]*Theorem 1.4" for unconditional p-parity cases.

Hypotheses: NONE — no reduction-type hypothesis at 3 (or at any prime), no Šafarevich–Tate
finiteness. The tex's phrase "the 3-parity theorem for the 3^∞-Selmer rank \cite[Thm. 1.4]{DD2010}"
is accurate, and it applies to all 3827 family curves including the 1502 additive-at-3 curves
(count per memo 25's recount of results.jsonl; not re-counted here).

## 2. DD2011 — VERIFIED (bibliography + all three cited statements)

Bibliographic resolution (all fetched 2026-12-27):
- refs.bib `DD2011`: Tim Dokchitser and Vladimir Dokchitser, "Root numbers and parity of ranks of
  elliptic curves", J. Reine Angew. Math. 658 (2011) 39–64, doi 10.1515/crelle.2011.060,
  note arXiv:0906.1815.
- arXiv abs page (https://arxiv.org/abs/0906.1815): "Journal reference: Crelle, Volume 2011,
  Number 658, 39-64"; "Related DOI: https://doi.org/10.1515/crelle.2011.060". Submitted 9 Jun 2009,
  25 pages. Dedicated "to J.W.S. Cassels on the occasion of his 87th birthday" (title page of the
  full text).
- Crossref record (https://api.crossref.org/works/10.1515/crelle.2011.060): title "Root numbers
  and parity of ranks of elliptic curves", authors Tim + Vladimir Dokchitser, publisher Walter de
  Gruyter, volume 2011, issue 658, published-print 2011-01. (Crossref's own reference list of this
  record includes doi 10.1090/S1056-3911-09-00504-9 = CFKS and 10.4007/annals.2010.172.567 =
  DD2010, matching the paper's bibliography.)
- Česnavičius ref [12] (fetched): "T. Dokchitser and V. Dokchitser (2011) Root numbers and parity
  of ranks of elliptic curves. J. reine angew. Math. 658, pp. 39–64."
→ The refs.bib entry is correct as it stands.

Published-vs-arXiv numbering: the published PDF was NOT REACHED (De Gruyter returned 405/202 bot
blocks on 2026-12-27). The arXiv v1 numbering is nonetheless the published numbering, cross-checked
three ways: Česnavičius (citing the published Crelle 658) cites "[12]*Conjecture 5.3",
"[12]*Theorem 5.7", "[12]*Corollary 5.8", "[12]*Theorem 1.2" and "[12]*§5" — and all four numbered
items plus the section exist in arXiv v1 with exactly the content Česnavičius attributes to them
(§2 below). A renumbering between 2009 and 2011 that moved Thm 5.2 but kept 5.3/5.7/5.8 fixed is
not possible (numbering is sequential).

### 2a. Theorem 5.2 ("Cassels' formula") — THE product formula, unconditional

Verbatim (arXiv v1 full text, https://arxiv.org/html/0906.1815v1, fetched 2026-12-27):

> Notation 5.1. Let 𝒦 be a local field of characteristic 0. For an elliptic curve E/𝒦 with a
> 𝒦-rational p-isogeny φ: E → E′ write φ_𝒦: E(𝒦) → E′(𝒦) for the induced map on 𝒦-rational
> points, and define
> σ_φ(E/𝒦) = (−1)^{ord_p (#coker φ_𝒦 / #ker φ_𝒦)} = (−1)^{ord_p C(E′/𝒦,ω′)/C(E/𝒦,φ*ω′)},
> for any invariant differential ω′ on E′. (The second equality is an elementary computation using
> the usual filtration on E(𝒦); e.g. it is spelled out for abelian varieties in [23] Lemma 3.8.)
>
> Theorem 5.2 (Cassels' formula). Let K be a number field and E/K an elliptic curve that admits a
> K-rational isogeny φ: E → E′ of prime degree p. Then
> (−1)^{rk_p E/K} = ∏_v σ_φ(E/K_v).
> Proof. Birch [1] p. 110, Fisher [9], Monsky [19] Cor. 2.8 or [4] Rmk. 4.4. ∎

Context: §5 preamble ("5. Elliptic curves with a p-isogeny"): "The purpose of the section is to
prove the p-parity conjecture for elliptic curves that admit a K-rational isogeny of degree p,
for p = 2 and 3." Conjecture 1.4 (§1): "(p-Parity Conjecture). (−1)^{rk_p E/K} = w(E/K)", where
rk_p E/K is "the ℤ_p-corank of the p^∞-Selmer group" — the same quantity as DD2010's rk_p and
Česnavičius's rk_p.

Hypotheses on Thm 5.2: NONE. No reduction hypothesis at p (in particular none at 3), no p ≥ 3
restriction in the statement, no Š finiteness, over ANY number field. This is exactly the claim
the tex/FAMILY_RESULT make: "Cassels' product formula for the local terms ... which has no
reduction hypothesis at 3". The family's curves (each with a rational 3-torsion point T, hence a
rational 3-isogeny φ: E → E/⟨T⟩) are covered in all 41 local types at 3, including the 1502
additive-at-3 curves. The proof route (Birch 1965 / Fisher 2005 appendix / Monsky 1996 Cor. 2.8 /
DD-Annals Rmk 4.4) is the unconditional Cassels–Tate/Poitou–Tate duality route; the semistability
hypothesis in Fisher's Prop. A.1 (memo 25) concerns only the EXPLICIT evaluation of the local
factors, not this formula.

### 2b. Theorem 5.7 — local root-number formula at p = 2, 3 (not a product formula)

Verbatim: "Theorem 5.7. Conjecture 5.3 holds for p = 2 and p = 3." Conjecture 5.3 is the local
"p-isogeny conjecture" w(E/𝒦) = (ψ,−1)·σ_φ(E/𝒦) (Hilbert-symbol term included); Česnavičius
Conjecture 1.12 states it as "(p-isogeny conjecture [12]*Conjecture 5.3). w(E/K_v) = (ψ,−1)_v ·
σ_{φ_v}". Unconditional (no reduction hypothesis — settling the remaining cases is the point).
Česnavičius §2.20 (verbatim, fetched): "2.20. The case p = 3. The argument of [9]*Lemma 9 used in
§2.12 faces complications if p = 3. Calculations are still manageable if char 𝔽_K ≠ p (see
[9]*Lemma 10), but get out of hand if char 𝔽_K = p. To treat these cases, and hence establish (7)
if p = 3, T. and V. Dokchitser have used a global-to-local deformation argument with
[20]*Theorem 1 as an input, see [12]*Theorem 5.7." ([20] = Nekovář, Compos. Math. 145 (2009)
1351–1359, with Wintenberger appendix — per Česnavičius's fetched bibliography.) So Thm 5.7 is
the right citation for the p=3 LOCAL formula (incl. wild/additive reduction at 3), via a route
that does not need DD2010 at all (∏_v w_v = w plus the Artin-symbol product formula).

### 2c. Corollary 5.8 — p = 2, 3 parity for isogeny curves (not a product formula)

Verbatim: "Corollary 5.8. Let p = 2 or 3 and K a number field. The p-parity conjecture holds for
every elliptic curve E/K that admits a K-rational p-isogeny,
(−1)^{rk_p E/K} = (−1)^{ord_p C_{E/K}/C_{E′/K}} = w(E/K), where E′/K is the isogenous curve."
Unconditional. This is the result Česnavičius's Theorem 1.3 cites for the "p ≤ 3" half (his Thm
1.3, verbatim: "The p-parity conjecture holds for E/K provided that E has a p-isogeny (defined
over K) and either p ≤ 3 or E has semistable reduction at all places of K above p", credited to
"[9]*Theorem 2, [12]*Corollary 5.8"), and it matches his abstract: "We complete the proof of the
p-parity conjecture for elliptic curves that have a p-isogeny for p > 3 (the cases p ≤ 3 were
known)."

### 2d. Assessment of the tex L178 / FAMILY_RESULT bundle

The citation "\cite[Thm.~5.2, Thm.~5.7, Cor.~5.8]{DD2011}" attached to "Cassels' product formula
for the local terms ... which has no reduction hypothesis at 3" is DEFENSIBLE but IMPRECISE:
- Thm 5.2 IS the product formula (correct, verified).
- Thm 5.7 is the local root-number formula; Cor 5.8 is a parity theorem. Both exist, are
  correctly numbered, and — the load-bearing point — both have no reduction hypothesis at 3.
- But calling all three "Cassels' product formula" conflates three distinct statements. The
  identity the parity check tests, w(E) = (−1)^{Σ_v v_3(local factors)}, follows from DD2010
  Thm 1.4 + DD2011 Thm 5.2 alone; Thm 5.7/Cor 5.8 are companions (Cor 5.8 could replace DD2010
  for this family; Thm 5.7 belongs to the alternative local route).
Nothing false needs retracting; §6 proposes wording that keeps all three but labels them.

## 3. Secondary finding — tex line 141 cites DD2011 Thm 5.2 for the WRONG formula

Tex L141 (current): "The group Sel^φ(E/Q) is not built directly. Its dimension comes from Cassels'
formula in the form stated for a general isogeny in \cite[Thm.~5.2]{DD2011} and
\cite[(1.1)]{WeissZou2026}; % Cassels VIII itself not read; DD2011 Thm 5.2 and Weiss-Zou (1.1)
verified directly." The displayed formula (L142–144) is the DIMENSION formula
#Sel^φ(E)/#Sel^φ̂(E′) = (#E(Q)[φ]/#E′(Q)[φ̂]) ∏_{v≤∞} (#E′(Q_v)/φE(Q_v))/(#E(Q_v)[φ]).

- DD2011 Thm 5.2 does not state this (it is the parity formula, §2a), and DD2011 states the
  dimension formula NOWHERE: full-text search of the fetched arXiv v1 text finds no Sel^φ symbol
  at all; §5 contains exactly Notation 5.1, Thm 5.2, Conj 5.3, Thm 5.4, Cor 5.5, Lemma 5.6,
  Thm 5.7, Cor 5.8. (DD2011 §6.1 cites "[4] Thm. 4.11" for a related tower formula; I checked
  DD2010 Thm 4.11 — it is the S_3/tower formula rk_p(A/K)+rk_p(A/L)+rk_p(A/M) ≡ ord_p C(A/F)/
  C(A/M) mod 2, not the dimension formula either.)
- The dimension formula IS stated in Weiss–Zou arXiv:2609.31330 (1.1) — verified verbatim
  (https://arxiv.org/html/2609.31330v1, fetched 2026-12-27): "by a formula of Cassels [6], we
  have (1.1) #Sel_φ(E)/#Sel_φ̂(E′) = (#E[φ](Q)/#E′[φ̂](Q)) c(φ,E) where c(φ,E) denotes the
  (global) Selmer ratio, a product c(φ,E) = ∏_{v≤∞} c_v(φ,E)" — with [CAS65] = Cassels, J. Reine
  Angew. Math. 217 (1965) 180–199 (= refs.bib Cassels1965). So the second citation in the sentence
  is correct and sufficient; the DD2011 citation is not.
- History: the paper's own `paper/CITATION_CHECK.md` (row "Form of the formula used") records that
  this sentence cited "Weiss–Zou (1.1) and Theorem 2.8 ... in place of Schaefer–Stoll 2004" —
  i.e. before the DD2011 cite was added, the sentence did NOT cite DD2011. The DD2011 cite at L141
  was added afterwards (with the comment "verified directly"); the verification apparently matched
  the theorem's NAME ("Cassels' formula") rather than its content.
- Fix: delete "\cite[Thm.~5.2]{DD2011} and" from L141 (Weiss–Zou (1.1) alone carries the formula);
  update the comment. Proposed verbatim wording in §6.2. This does NOT affect the parity chain at
  L178, where Thm 5.2 is cited for the product formula it actually states.

## 4. CFKS/Česnavičius chain (memo 25) — cross-checked

- CFKS exists exactly as memo 25 described: J. Coates, T. Fukaya, K. Kato, R. Sujatha, "Root
  numbers, Selmer groups, and non-commutative Iwasawa theory", J. Algebraic Geom. 19 (2010) no. 1,
  19–97. Verified 2026-12-27 via Crossref (doi 10.1090/S1056-3911-09-00504-9; container "Journal
  of Algebraic Geometry", volume 19, pages 19-97, issued 2009-04-15 online) and via two fetched
  bibliographies: DD2011 ref [2] ("2007, to appear in J. Algebraic Geom.") and Česnavičius ref [5]
  ("J. Algebraic Geom. 19 (1), pp. 19–97"). CFKS full text NOT REACHED (no arXiv version;
  paywalled); the content of its Thm 2.3 is known here only through Česnavičius §1.13 (below).
- Česnavičius §1.13 (verbatim, arXiv:1207.0431v3 fetched 2026-12-27): "A well-known global
  arithmetic duality argument using the Cassels–Poitou–Tate exact sequence (see, for instance,
  [5]*Theorem 2.3) shows that for p ≥ 3 (−1)^{rk_p(E/K)} = ∏_{v place of K} σ_{φ_v}, almost all
  factors on the right hand side being 1." — memo 25 quoted this accurately.
- Česnavičius Thm 1.4 (his main theorem): p-parity for every E/K with a p-isogeny (the p > 3
  completion); Thm 1.16 ([5]*Corollary 2.2): CFKS's own p > 3 result with reduction hypotheses.
- Conclusion: the CFKS/Česnavičius chain is REAL and correctly described by memo 25 — but it is an
  ALTERNATIVE, not a necessity. DD2011 Thm 5.2 (§2a) is itself an unconditional product formula
  (any prime-degree isogeny, any number field), and DD2011 Cor 5.8 is an unconditional p=3 parity
  theorem for isogeny curves. The family needs neither CFKS nor Česnavičius.

## 5. Which chain is correct for the load-bearing claim

Claim under test: "the product formula for the local Cassels factors has no reduction hypothesis
at 3" (needed because 1502 of the 3827 family curves are additive at 3).

- VERIFIED CORRECT chain (currently in tex L178 + FAMILY_RESULT L18):
  1. w(E/Q) = (−1)^{rk_3(E/Q)}: DD2010, Ann. of Math. 172 (2010) 567–596, Thm 1.4 (= Thm 4.19),
     unconditional for all E/Q, all p. [Family-restricted alternative: DD2011 Cor 5.8.]
  2. (−1)^{rk_3(E/Q)} = ∏_v σ_φ(E/Q_v): DD2011, Crelle 658 (2011) 39–64, Thm 5.2 ("Cassels'
     formula"), unconditional — no reduction hypothesis at 3 or anywhere.
  Together: w(E/Q) = ∏_v σ_φ(E/Q_v), which is exactly the identity the parity check tests
  (σ_φ(E/Q_v) = (−1)^{v_3(#coker φ_v/#ker φ_v)}, computed in the code from Tamagawa ratios +
  the p=3 scaling term — consistent with DD2011 Notation 5.1, whose second equality is Schaefer
  Lemma 3.8, already cited in the paper).
- The CFKS/Česnavičius chain (memo 25 §6 proposal) is also valid for step 2 (p ≥ 3, unconditional)
  but redundant; adopting it would have been a correct-but-unnecessary edit.
- The OLD chain that memo 25 actually audited (DD2008 JNT 128 (2008) 662–679 + Fisher appendix,
  PLMS 91 (2005) 300–324) IS semistability-restricted at 3, as FAMILY_RESULT now says: DD2008
  Thm 2 (verbatim, fetched 2026-12-27, https://arxiv.org/html/math/0604149v3): "If E/K has a
  rational isogeny of prime degree p ≥ 3, and E is semistable at all primes over p, then
  Conjecture 1 holds for E/K and p."; and DD2008's intro states the product formula "σ(E/K,p) =
  ∏_v σ_φ(E/K_v) (Cassels-Fisher, see [1] Appendix)" with [1] = the Fisher appendix, whose Prop.
  A.1 is semistable (memo 25, via search preview — see §7). The FAMILY_RESULT sentence "The older
  Fisher-appendix/DD2008 chain is semistability-restricted at 3" is accurate.
- Resolution of the "tension": BOTH chains are correct sources for the product formula; neither
  is misidentified. Memo 25 proposed CFKS because DD Crelle 658 was NOT REACHED by memo 25 (its
  §5 records this honestly); the parallel session reached DD2011 and cited Thm 5.2/5.7/Cor 5.8 —
  which is the better, more direct fix. The two documents were describing different states of
  FAMILY_RESULT: memo 25 audited the JNT2008-based wording; the current wording is DD2011-based.

## 6. Proposed wording (PROPOSALS ONLY — owner applies)

### 6.1 tex `sha3_family_note.tex` line 178 (parity paragraph)

Current:
"The second identity is predicted by the $3$-parity theorem for the $3^\infty$-Selmer rank
\cite[Thm.~1.4]{DD2010} together with Cassels' product formula for the local terms
\cite[Thm.~5.2, Thm.~5.7, Cor.~5.8]{DD2011}, which has no reduction hypothesis at $3$."

Option A (recommended — keeps all three theorems, labels each correctly):
"The second identity is predicted by the $3$-parity theorem for the $3^\infty$-Selmer rank
\cite[Thm.~1.4]{DD2010} together with Cassels' product formula for the local terms
\cite[Thm.~5.2]{DD2011}; neither has a reduction hypothesis at $3$. The same paper proves the
local root-number formula at $p=3$ \cite[Thm.~5.7]{DD2011} and the $p=3$ parity theorem for curves
with a rational $p$-isogeny \cite[Cor.~5.8]{DD2011}, also without a reduction hypothesis."

Option B (minimal — keep the bundle, fix only the relative clause):
"... \cite[Thm.~5.2, Thm.~5.7, Cor.~5.8]{DD2011}, none of which has a reduction hypothesis at
$3$."

(Option A is preferred: it tells a reader exactly which theorem does what, and pre-empts the
question of whether additive reduction at 3 is covered — it is, by three independent unconditional
statements. The current sentence is not false; this is precision, not correction.)

### 6.2 tex `sha3_family_note.tex` line 141 (dimension formula) — THE ONE ACTUAL FIX

Current:
"The group $\Sel^\phi(E/\Q)$ is not built directly. Its dimension comes from Cassels' formula in
the form stated for a general isogeny in \cite[Thm.~5.2]{DD2011} and \cite[(1.1)]{WeissZou2026};
% Cassels VIII itself not read; DD2011 Thm 5.2 and Weiss-Zou (1.1) verified directly."

Proposed:
"The group $\Sel^\phi(E/\Q)$ is not built directly. Its dimension comes from Cassels' formula in
the form stated for a general isogeny in \cite[(1.1)]{WeissZou2026};
% Cassels VIII itself not read; Weiss-Zou (1.1) verified directly. DD2011 Thm 5.2 was cited here
% until memo 31: it states the parity product formula, not this dimension formula (DD2011 contains
% no Selmer-dimension formula)."

Rationale: §3 above. Weiss–Zou (1.1) alone carries the displayed formula (and itself cites Cassels
1965). No refs.bib change needed (DD2011 remains cited at L178 and possibly L141-adjacent prose).

### 6.3 FAMILY_RESULT.md line 18 (data note)

Current (Backing sentence, p-parity row):
"... together with Cassels' product formula for the local terms (T. and V. Dokchitser, J. Reine
Angew. Math. 658 (2011) 39-64, Theorem 5.2, Theorem 5.7 and Corollary 5.8), which has no
reduction hypothesis at 3."

Proposed (adds the arXiv locator and labels each theorem):
"... together with Cassels' product formula for the local terms (T. and V. Dokchitser, J. Reine
Angew. Math. 658 (2011) 39-64, arXiv:0906.1815, Theorem 5.2; the same paper's Theorem 5.7 is the
local root-number formula at p = 3 and Corollary 5.8 the p = 3 parity theorem for curves with a
rational p-isogeny), none of which has a reduction hypothesis at 3."

The rest of the row (DD Annals Thm 1.4; "The older Fisher-appendix/DD2008 chain is
semistability-restricted at 3"; root numbers from PARI `ellrootno`) is accurate and needs no
change. Optionally add "arXiv math/0610290" after the Annals citation for symmetry with the tex's
bibliography (the Annals entry in refs.bib already carries the DOI).

### 6.4 Exact citations to record (data note + paper + FAMILY_RESULT)

For the parity identity w(E) = (−1)^{Σ_v v_3(local Cassels factors)} over the family:
1. T. Dokchitser and V. Dokchitser, On the Birch–Swinnerton-Dyer quotients modulo squares, Ann.
   of Math. (2) 172 (2010), no. 1, 567–596. doi:10.4007/annals.2010.172.567. arXiv:math/0610290.
   Theorem 1.4 (= Theorem 4.19). Unconditional, all E/Q, all p.
2. T. Dokchitser and V. Dokchitser, Root numbers and parity of ranks of elliptic curves, J. reine
   angew. Math. 658 (2011), 39–64. doi:10.1515/crelle.2011.060. arXiv:0906.1815. Theorem 5.2
   ("Cassels' formula"). Unconditional, any number field, any prime-degree isogeny.
3. Companions (optional): same paper, Theorem 5.7 (p=3 local root-number formula) and Corollary
   5.8 (p=3 parity for curves with a rational p-isogeny, any number field).
4. Alternative product formula (optional, not needed): J. Coates, T. Fukaya, K. Kato, R. Sujatha,
   J. Algebraic Geom. 19 (2010) 19–97, Thm 2.3, doi:10.1090/S1056-3911-09-00504-9, as invoked in
   K. Česnavičius, J. reine angew. Math. 719 (2016) 45–73, §1.13, arXiv:1207.0431 (publication
   details of the Crelle 719 article per memo 25's search record; arXiv page confirms only "to
   appear in Crelle").

## 7. What memo 25 got right / wrong

RIGHT (all re-verified by me this session, except where noted):
- DD2010 = arXiv math/0610290 = Annals 172 (2010) 567–596; Thm 1.4 = Thm 4.19; unconditional for
  all E/Q and all p, no reduction hypothesis at 3, no Š finiteness. ✓
- DD2008 = arXiv math/0604149 = JNT 128 (2008) 662–679; Thm 2 assumes semistability at primes
  over p (p ≥ 3); its intro states the product formula citing the Fisher appendix. ✓ (verbatim)
- Fisher appendix Prop. A.1 is semistability-restricted. ✓ per memo 25 (obtained via search
  preview of the paywalled PLMS paper; memo 25 flagged it for re-verification — I did NOT reach
  the PLMS text either; it remains preview-sourced. Not load-bearing for my verdicts.)
- CFKS = J. Algebraic Geom. 19 (2010) 19–97 exists; Česnavičius §1.13 cites [5] Thm 2.3 for the
  unconditional p ≥ 3 product formula; Thm 1.3, §2.20, and refs [9]/[12]/[20] as quoted. ✓ (all
  verbatim from the fetched arXiv:1207.0431v3; CFKS bibliographic details now additionally
  Crossref-confirmed by me.)
- The parity-logic caveat (parity of the product only) and the code match — memo 25's §4; not
  re-audited here (out of scope), but consistent with the theorems verified.
- The honest NOT REACHED log (DD Crelle 658, CFKS paywalled; De Gruyter 405). ✓

WRONG / INCOMPLETE:
- The central conclusion — "the cited backing chain is incomplete for the 1502 additive-at-3
  curves ... the unconditional product formula ... is CFKS Thm 2.3 ... That reference should be
  added" — is NOT correct as a necessary fix. DD2011 (Crelle 658) Thm 5.2, which memo 25 did not
  fetch (honestly flagged), is itself the unconditional Cassels product formula, and DD2011 Cor
  5.8 is an unconditional p=3 parity theorem for isogeny curves. The gap memo 25 identified was
  real for the JNT2008-based wording that FAMILY_RESULT carried at the time, but it is closed by
  the DD2011 chain (now in place), not by CFKS. Adding CFKS/Česnavičius on top of DD2011 would be
  harmless but redundant.
- Framing: memo 25 treated the product formula as requiring an external source (CFKS) beyond the
  Dokchitser papers. In fact DD2011 Thm 5.2 is titled "Cassels' formula" and is exactly that
  formula, with proof citing Birch/Fisher/Monsky/DD-Annals — the unconditional duality route.
- Memo 25 §6's proposed FAMILY_RESULT replacement (JNT2008 → CFKS via Česnavičius) was a valid but
  non-minimal edit; the minimal fix (which the parallel session independently found) was DD2011
  Thm 5.2 + DD2010 Thm 1.4.
- No factual misquotations found in memo 25; its errors were of omission (DD2011 unread) and of
  conclusion drawn from that omission.

## 8. Fetch log and integrity record

All fetched 2026-12-27 (URLs; arXiv full texts downloaded to scratch and converted to text):
- https://arxiv.org/abs/0906.1815 (DD2011 abs); https://arxiv.org/html/0906.1815v1 (full text:
  §1 Conj 1.4; §5 Notation 5.1, Thm 5.2, Conj 5.3, Thm 5.4, Cor 5.5, Lemma 5.6, Thm 5.7, Cor 5.8;
  §6.1; bibliography [1]–[32]).
- https://arxiv.org/abs/math/0610290 (DD2010 abs); https://arxiv.org/html/math/0610290v3 (full
  text: Conj 1.2; Thm 1.4; Thm 4.11; Rmk 4.4; Thm 4.19).
- https://arxiv.org/abs/1207.0431 (Česnavičius abs); https://arxiv.org/html/1207.0431v3 (full
  text: Thm 1.3, Thm 1.4, Thm 1.16, Conj 1.12, §1.13, §1.15, §2.20, p=2 discussion, bibliography
  [5], [9], [11], [12], [20]; rk_p def eq. (4)–(5)).
- https://arxiv.org/abs/2609.31330 (Weiss–Zou abs); https://arxiv.org/html/2609.31330v1 (full
  text: (1.1) Selmer-ratio formula; ref [CAS65]).
- https://arxiv.org/html/math/0604149v3 (DD2008 full text: Thm 2; intro product formula).
- https://api.crossref.org/works/10.1515/crelle.2011.060 (DD2011 metadata).
- https://api.crossref.org/works?query.bibliographic=Root+numbers+selmer+groups+non-commutative+
  Iwasawa+theory+Coates+Fukaya+Kato+Sujatha&rows=3 (CFKS: doi 10.1090/s1056-3911-09-00504-9,
  JAG 19, 19-97).
- https://doi.org/10.4007/annals.2010.172.567 (resolved: Annals 172(1) 567–596).
- https://doi.org/10.1090/S1056-3911-09-00504-9 via Crossref transform: rate-limited (429);
  metadata already obtained via the Crossref search above.

NOT REACHED (explicit):
- De Gruyter published PDF/HTML of DD2011 (Crelle 658): 405/202 bot-block. Published theorem
  numbering instead cross-verified via Česnavičius's citations of the published version (Conj
  5.3, Thm 5.7, Cor 5.8, Thm 1.2, §5 — all match arXiv v1).
- CFKS full text (JAG 19): no arXiv version; paywalled. Content of Thm 2.3 known only via
  Česnavičius §1.13 (fetched).
- Fisher appendix to PLMS 91 (2005): not fetched this session (memo 25 used a search preview;
  flagged there for re-verification; remains preview-sourced, not load-bearing here).
- ScienceDirect DD2008 full text: not attempted (arXiv full text used, as memo 25 did).
- Annals 172 article page: my guessed URL 172-1/p05 was a different paper (Lee–Lin–Wang); the DOI
  redirect was used instead and confirmed the DD2010 metadata.

Local files read (not modified): paper/refs.bib; paper/sha3_family_note.tex (L125–194);
paper/CITATION_CHECK.md; research_notes/bsd_10_agents/25_parity_citation_check.md;
evidence/sha3_family_2026-12-27/FAMILY_RESULT.md. The only file written is this memo (plus scratch
under /private/var/folders/.../t1_citations/). No paper, FAMILY_RESULT, or evidence file was
edited. Machine load noted; only web fetches + local text conversion were used; no gp/Sage run.
BSD remains OPEN; no #Sha claim made or implied by anything in this memo.

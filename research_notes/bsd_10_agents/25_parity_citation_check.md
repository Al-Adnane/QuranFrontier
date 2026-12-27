# 25 — Parity citation check (Q4, BSD sprint)

Date: 2026-12-27. Agent: Q4 (subagent). Task: verify the parity citation behind the family sweep's
p-parity check in `research/cqrf/problems/millennium/evidence/sha3_family_2026-12-27/FAMILY_RESULT.md`
(line 18). Method: fetched arXiv abs + full-text HTML pages and publisher metadata; read the sweep
scripts; websearch for the product-formula literature. All quotes below come from documents actually
fetched during this session (URLs + access dates recorded per item). No external computation was run
(PARI/Sage not needed for a bibliographic audit; none invoked). Scratch: `opencode/q4_parity/` (this
memo only; no scratch files were needed).

## Verdict (one paragraph)

Both cited papers exist and say what FAMILY_RESULT claims: the Annals paper (math/0610290, Thm 1.4 =
Thm 4.19) proves the 3-parity statement for ALL E/Q unconditionally (no reduction hypothesis at 3),
and the JNT paper (math/0604149) states the Cassels–Fisher product formula in its introduction
without an explicit reduction hypothesis, and its Theorem 2 does assume semistability at p (as the
FAMILY_RESULT parenthetical says). The parity-logic caveat ("parity of the product only") is correct
and matches the code. HOWEVER: the cited backing chain is incomplete for the 1502 family curves with
additive reduction at 3. The product formula's own cited proof source (the Fisher appendix to
Dokchitser, PLMS 91 (2005), Prop. A.1) is stated for SEMISTABLE E/Q, and the JNT paper's local
formulas (Thms 3, 5, 6) do not cover additive reduction at p itself. The unconditional product
formula for p ≥ 3 — the actual bridge from w(E) to the local Cassels factors — is Coates–Fukaya–Kato–
Sujatha, J. Algebraic Geom. 19 (2010) 19–97, Thm 2.3, as invoked in Česnavičius, Crelle 719 (2016)
45–73 (arXiv:1207.0431), §1.13. That reference should be added (proposed wording in §6). The check
itself is mathematically sound for all 3827 curves; the gap is in the citation chain, not the math.

## 1. Citation verification (Task 1)

### 1a. Annals paper — VERIFIED, correct as cited

- arXiv:math/0610290 (abs page fetched 2026-12-27, https://arxiv.org/abs/math/0610290):
  "On the Birch-Swinnerton-Dyer quotients modulo squares", Tim Dokchitser, Vladimir Dokchitser.
  Journal reference: "Annals of Math. 172 no. 1 (2010), 567-596". Related DOI 10.4007/annals.2010.172.567.
- Publisher page reached 2026-12-27 (annals.math.princeton.edu, via search; PDF text also reached):
  "SECOND SERIES, VOL. 172, NO. 1 July, 2010 — On the Birch-Swinnerton-Dyer quotients modulo squares
  By Tim Dokchitser and Vladimir Dokchitser — Annals of Mathematics, 172 (2010), 567–596".
  (One aggregator, Bristol Univ. research portal, lists "567 - 597"; arXiv and the Annals site both
  say 567–596, which is what FAMILY_RESULT cites. No issue.)
- Full text fetched: https://arxiv.org/html/math/0610290v3 (2026-12-27). Key statements, verbatim:
  - Conjecture 1.2 (p-parity): "rk_p(E/K) is even if and only if w(E/K) = 1", where (notation table,
    verbatim) "rk_p(E/K) | p^∞-Selmer rank of E/K, i.e. rk(E/K) + number of copies of Q_p/Z_p in Sh(E/K)".
  - "Theorem 1.4. Conjecture 1.2 holds for all E/Q and all primes p."
  - "Theorem 4.19 (=Theorem 1.4). For every elliptic curve E/Q and every prime p,
    rk_p(E/Q) ≡ ord_{s=1} L(E,s) mod 2." (Proof in §4.6: p=2 by Monsky; odd p via an imaginary
    quadratic M0 with all bad primes split, Kolyvagin, anticyclotomic Z_p-extension, dihedral
    extensions, Cornut–Vatsal, Tian–Zhang / Yuan–Zhang–Zhang. Unconditional; no hypothesis on
    reduction type at 3; no Šafarevich–Tate finiteness assumption.)
- FAMILY_RESULT's citation "Annals of Math. 172 (2010) 567-596, arXiv math/0610290" — CORRECT.
  The theorem number FAMILY_RESULT relies on is Theorem 1.4 (restated as Theorem 4.19).

### 1b. JNT 2008 paper — VERIFIED, correct as cited

- arXiv:math/0604149 (abs page fetched 2026-12-27, https://arxiv.org/abs/math/0604149):
  "Parity of ranks for elliptic curves with a cyclic isogeny", Tim Dokchitser, Vladimir Dokchitser.
  Journal reference: "J. Number Theory 128 (2008), 662-679". Related DOI 10.1016/j.jnt.2007.02.008.
- DOI resolved 2026-12-27 (https://doi.org/10.1016/j.jnt.2007.02.008): "Journal of Number Theory,
  128(3), 662–679". (ScienceDirect full text NOT REACHED — paywall/bot-block; arXiv full text used.)
- Full text fetched: https://arxiv.org/html/math/0604149v3 (2026-12-27). Key statements, verbatim:
  - Conjecture 1: "For any (some) prime p, the root number agrees with the parity of the p-Selmer
    rank, so w(E/K) = σ(E/K,p)"; p-Selmer rank defined (intro) as "the Mordell-Weil rank plus the
    number of copies of Q_p/Z_p in Sh(E/K)" — the same quantity as the Annals rk_p.
  - "Theorem 2. If E/K has a rational isogeny of prime degree p ≥ 3, and E is semistable at all
    primes over p, then Conjecture 1 holds for E/K and p. It also holds for p = 2 under the
    additional assumption that E is not supersingular at primes above 2."
    → CONFIRMS: Theorem 2 assumes semistability at p (for p ≥ 3). FAMILY_RESULT's parenthetical
    "the Theorem 2 of that 2008 paper assumes semistability at p and is not used here" — ACCURATE.
  - Introduction, product formula (verbatim): "If E has an isogeny φ of degree p over K, then there
    is also a product formula for the parity of the p-Selmer rank (Cassels-Fisher, see [1] Appendix),
    σ(E/K,p) = ∏_v σ_φ(E/K_v). Here σ_φ(E/K_v) ∈ {±1} is 1 if the power of p in
    #coker(φ:E(K_v)→E'(K_v)) / #ker(φ:E(K_v)→E'(K_v)) is even and −1 otherwise."
    → The product formula IS stated in the JNT paper, with NO explicit reduction hypothesis beyond
    existence of φ. FAMILY_RESULT's "as stated in" — ACCURATE as to the statement.
    Reference [1] of that paper (from its reference list, fetched): "V. Dokchitser, Root numbers of
    non-abelian twists of elliptic curves, with an appendix by T. Fisher, Proc. London Math. Soc.
    (3) 91 (2005), 300–324."
  - Theorems 3, 5, 6 (local formulas): Thm 3 (w(E/K_v) = (−1,K_{v,φ}/K_v)·σ_φ(E/K_v) for all v)
    assumes "E has semistable reduction at all primes above p". Thms 5/6 (case-by-case w and σ_φ)
    cover additive reduction only for "l ≠ p" — i.e., NOT additive reduction at p itself.
    → For p = 3 additive at 3 (the family's hard case), the JNT paper's local formulas do not apply.

## 2. What the Annals theorem proves, and does it apply to the family? (Task 2)

Precise statement (fetched text above): for EVERY elliptic curve E/Q and EVERY prime p (including
p = 3), w(E/Q) = (−1)^{rk_3(E/Q)}, where rk_3(E/Q) = the 3^∞-Selmer rank = Mordell–Weil rank +
number of copies of Q_3/Z_3 in Ш(E/Q). This is the WEAK (p^∞-Selmer) form — NOT a statement about
dim_{F_3} Ш[3]. (The strong form, w = (−1)^{rank + dim_{F_3} Ш[3]}, is equivalent to the parity
conjecture only under Š finiteness and differs in general; the Annals theorem is unconditional
precisely because it is the weak form.) Hypotheses: NONE — no reduction-type hypothesis at 3, no
semistability, no Š finiteness.

Applicability to the family: YES, unconditionally. Note the task premise "the family curves have
additive reduction at 3" is an overstatement — from `summary.txt` and a recount of `results.jsonl`
(3827 records, 0 errors), the reduction of E at 3 is:
- good (I0): 1345 curves;
- multiplicative (I_n, n≥1): 980 curves;
- additive: 1502 curves (I0*: 135, I1*: 174, I2*: 89, I3*: 58, I4*: 21, I5*: 17, I6*: 7, I7*: 5,
  I8*: 1, I9*: 1, II: 156, III: 222, IV: 384, IV*: 232).
The Annals Thm 1.4 applies to all 3827 regardless. The semistability issue (§3 below) concerns only
the 1502 additive-at-3 curves; for the 2325 good/multiplicative ones the JNT 2008 Thms 2/3 would
also apply (semistable at 3), but they are not needed since Thm 1.4 is unconditional.

## 3. The Cassels–Fisher product formula and the semistability gap (Task 3)

### 3a. What is verified

- JNT 2008 Thm 2 assumes semistability at p (p≥3): verified verbatim (§1b above). "Not used here":
  correct — the family check does not invoke Thm 2 (it would not apply to the 1502 additive-at-3
  curves anyway).
- The product formula σ(E/K,p) = ∏_v σ_φ(E/K_v) is stated in the JNT 2008 introduction without an
  explicit reduction hypothesis: verified verbatim (§1b above).
- The JNT paper cites "[1] Appendix" for it. The appendix is T. Fisher's "Appendix: Parity of the
  Selmer rank" in V. Dokchitser, "Root numbers of non-abelian twists of elliptic curves", PLMS 91
  (2005) 300–324. Appendix text reached 2026-12-27 via a websearch preview of the PLMS paper
  (academic.oup.com abstract page + academia.edu preview text; the PLMS full text itself is
  paywalled — NOT REACHED directly). From that text:
  - "Proposition A.1. Let E be a semistable elliptic curve over Q. Suppose that E admits a
    Q-rational isogeny of odd prime degree l. Then the parity of the l-Selmer rank of E over any
    number field K is u + s, where u is the number of infinite places of K, and s is the number of
    primes of K where E has split multiplicative reduction." → Prop. A.1 IS semistability-restricted.
  - The appendix's identity (15) (#E'(K)[φ̂]·#Ш^{(?)}(E/K)·∏_v #coker = #E(K)[φ]·#Ш^{(?)}(E'/K)·∏_v
    #ker) is attributed to "Poitou-Tate duality ... or the original work of Cassels" — unconditional.
  - The local formula (18) (#coker/#ker = (c_v(E')/c_v(E))·|λ_v|_v^{−1}) is unconditional; the
    semistability hypothesis is adopted explicitly ("We now adopt the hypotheses of Proposition
    A.1 ...") before Lemma A.3 (λ a unit at l), which is where semistability enters.
  → So: within the JNT paper's own citation chain, the product formula is proven only for semistable
  E/Q. For additive-at-3 curves the cited backing does not explicitly cover the product-formula step.

### 3b. The gap, precisely

The family check tests w(E) = (−1)^{Σ_v ord_3(local factor at v)}. The theorem chain needed:
1. w(E/Q) = (−1)^{rk_3(E/Q)} — Annals Thm 1.4: unconditional ✓ (this half of the FAMILY_RESULT
   backing is solid).
2. (−1)^{rk_3(E/Q)} = ∏_v σ_φ(E/Q_v) = (−1)^{Σ_v ord_3(local factor)} — the product formula.
   This bridge is NOT established by the cited sources for additive reduction at 3: the JNT paper
   states it but cites the semistable Fisher Prop. A.1; the JNT local formulas (Thms 3/5/6) exclude
   additive at p. So: the check is NOT backed by the Annals parity theorem ALONE; it implicitly
   needs a product formula valid beyond semistable reduction, and the cited references do not
   supply the proof for that case.

### 3c. The missing reference (found and verified)

- Česnavičius, "The p-parity conjecture for elliptic curves with a p-isogeny", J. reine angew. Math.
  (Crelle) 719 (2016) 45–73; arXiv:1207.0431 (abs + full HTML fetched 2026-12-27; De Gruyter page
  returned 405 — NOT REACHED directly, arXiv used). §1.13, verbatim: "A well-known global arithmetic
  duality argument using the Cassels–Poitou–Tate exact sequence (see, for instance, [5] Theorem 2.3)
  shows that for p ≥ 3 (−1)^{rk_p(E/K)} = ∏_{v place of K} σ_{φ_v}, almost all factors on the right
  hand side being 1." Here [5] (from the fetched reference list) = "J. Coates, T. Fukaya, K. Kato,
  and R. Sujatha (2010) Root numbers, selmer groups, and non-commutative iwasawa theory. J. Algebraic
  Geom. 19 (1), pp. 19–97", and σ_{φ_v} = (−1)^{ord_p(#coker φ_v / #ker φ_v)} (§1.11), rk_p = the
  Z_p-corank of the p^∞-Selmer group = rank + number of Q_p/Z_p copies in Ш (§1, eq. (5)) — the same
  quantity as Annals rk_p and JNT p-Selmer rank. → This is the unconditional product formula for
  p ≥ 3, with NO reduction hypothesis. It is the correct citation for the family check's bridge step,
  covering all 1502 additive-at-3 curves.
- Also verified from the same fetched paper (corroborating the p = 3 story):
  - Thm 1.3 (verbatim): "The p-parity conjecture holds for E/K provided that E has a p-isogeny
    (defined over K) and either p ≤ 3 or E has semistable reduction at all places of K above p",
    citing [9] Theorem 2 (= JNT 2008 Thm 2) and [12] Corollary 5.8, where [12] = "T. Dokchitser and
    V. Dokchitser (2011) Root numbers and parity of ranks of elliptic curves. J. reine angew. Math.
    658, pp. 39–64" (identified from the fetched bibliography; that paper was NOT fetched directly —
    paywalled; its content is known here only through Česnavičius's citations).
  - §2.20 (verbatim): for p = 3 with char F_K = p, the local formula ("p-isogeny conjecture",
    w(E/K_v) = (ψ,−1)_v·σ_{φ_v}, = [12] Conjecture 5.3) was established by "T. and V. Dokchitser ...
    [using] a global-to-local deformation argument with [20] Theorem 1 as an input, see [12] Theorem
    5.7" ([20] = Nekovář, "On the parity of ranks of Selmer groups. IV", Compos. Math. 145 (2009)).
    → An alternative route for the family: local formula at every place (JNT Thms 5/6 away from 3 +
    DD Crelle 658 Thm 5.7 at 3) + the Artin-symbol product formula ∏_v (ψ,−1)_v = 1 gives
    w = ∏_v σ_{φ_v} directly, without the CFKS product formula. Either route closes the gap; Route A
    (CFKS) is the minimal edit to the existing FAMILY_RESULT wording.

### 3d. Verdict on Task 3

- "Theorem 2 of the 2008 paper assumes semistability at p": TRUE (verified).
- "and is not used here": TRUE (the check does not invoke it).
- But the framing leaves the product-formula step under-cited for additive-at-3 curves: the JNT
  statement's own proof source (Fisher Prop. A.1) is semistable. The check IS mathematically backed
  for all 3827 curves once CFKS Thm 2.3 (via Česnavičius §1.13) is cited for the product formula
  (or DD Crelle 658 Thm 5.7/Cor 5.8 via the local-formula route). GAP = citation chain only; the
  parity results that passed (parity_ok true, 0 failures) are consistent with the theorems.

## 4. The parity-logic statement (Task 4)

FAMILY_RESULT: "This checks the parity of the product only: a local error by 3^2, or two compensating
errors, would pass."

Code verified (`tooling/sha3_family_run.py` line 45: `"parity_ok": (-1) ** (le % 2) == c["root_number"]`
with `le = r["local_cassels_exp"]`; `tooling/sha3_isogeny_descent.py` lines 307–313):
- `ratio_exp = 1 − 1 + Σ_{p∈S} v_3(c_p(E')/c_p(E)) + (v_3(u_E') − v_3(u_E))` (docstring item 5:
  Cassels ratio = dim Sel^φ − dim Sel^φ̂; the "+1" is #E(Q)[φ]=Z/3 minus #E'(Q)[φ̂]=μ_3(Q)=0; the
  "−1" is the archimedean factor #coker/#ker = 1/3, odd degree, cokernel trivial, E(R)[φ]=Z/3).
- `local_cassels_exp = ratio_exp − 1` ("product of local factors incl. infinity, without torsion")
  = Σ_v ord_3( #coker(φ: E(Q_v)→E'(Q_v)) / #ker(φ: E(Q_v)→E'(Q_v)) ) over ALL places v (finite p via
  Tamagawa ratios + the p=3 formal-group/scaling term; v=∞ via the −1; primes outside S have trivial
  factors). This matches the σ_φ of JNT 2008 / Česnavičius §1.11 exactly.
- Root numbers from PARI `ellrootno(E)` — verified in `family_list.gp` (line 1: `ellrootno(E)`).

LOGIC: the check tests only w(E) = (−1)^{Σ_v v_3(c_v(φ))}, i.e., the parity of the PRODUCT. A single
local factor wrong by 3^2 shifts the sum by 2 → parity unchanged → passes. Two compensating errors
(+1 and −1 in v_3 at two places) leave the sum unchanged → passes. Individual local factors are NOT
verified by this check (though the script's other checks — Schaefer span sizes, ratio_from_local
cross-check, excess — do test the local data more finely; those are separate checks, not part of
p-parity). The FAMILY_RESULT wording is CORRECT and matches the code. ✓

## 5. Search log for additional/better citations (Task 5)

All searches run 2026-12-27 via websearch; URLs fetched as noted.

1. "Dokchitser Fisher 'Root numbers of non-abelian twists of elliptic curves' arXiv appendix" →
   found PLMS 91 (2005) 300–324 (academic.oup.com, paywalled) + academia.edu preview text of the
   Fisher appendix (used for §3a quotes). No arXiv version of the PLMS paper found.
2. "Dokchitser Dokchitser 'p-parity' conjecture elliptic curves theorem Annals 2010 'semistable'
   product formula Selmer" → found: Annals publisher PDF (annals.math.princeton.edu, text reached);
   Česnavičius Crelle paper (degruyterbrill abstract + arXiv:1207.0431); "Regulator constants and
   the parity conjecture" (arXiv:0709.2852, T. Dokchitser, Invent. Math. 178 (2009) 23–71 — not
   needed); bris.ac.uk/~matyd/bsdparrf.pdf literature map (PDF fetch unsupported; preview fragment
   only: "[Monsky] (over Q), [DD-Squarity] semistable at additive 3), [DD-Parity] (all cases)").
3. "Miller 'LMS J. Comput. Math' 2011 elliptic curve 3-isogeny descent BSD conductor 5000 theorem
   7.2" → Miller, LMS J. Comput. Math. 14 (2011) 327–350 (arXiv:1010.2431): proves BSD(E,p) for
   rank ≤ 1, conductor < 5000 — consistent with FAMILY_RESULT's own citation of it (its Thm 7.2 is
   about rank ≤ 1; the FAMILY_RESULT correctly notes it "cannot cover rank-2 curves"). Also found
   Miller–Stoll, "Explicit isogeny descent on elliptic curves" (Math. Comp. 82 (2013) 513–529;
   arXiv:1010.3334): ℓ-isogeny descent for ℓ > 3; their remark is that everything "still works for
   ℓ = 3 ... under the condition that E and E' have no special fibers of type IV or IV*" — the family
   HAS type IV/IV*/II/II* at 3 (wild), so Miller–Stoll does NOT cover the family's 3-adic local
   computations. Not a citation for the parity check, but recorded to preempt confusion.
4. "'The p-parity conjecture for elliptic curves with a p-isogeny' Crelle 2014 author abstract" →
   confirmed Česnavičius, Crelle 719 (2016) 45–73, DOI 10.1515/crelle-2014-0040, arXiv:1207.0431;
   fetched arXiv abs + full HTML (§1.13, Thm 1.3, §2.20, references).
5. Monsky, "Generalizing the Birch-Stephens theorem. I: Modular curves", Math. Z. 221 (1996) 415–420:
   known via the JNT 2008 paper's statement (fetched): "For K=Q, the parity conjecture for E and p in
   the case that E has a p-isogeny is a theorem of P. Monsky [6], who also proved it unconditionally
   for K=Q, p=2." Monsky's paper itself NOT fetched (Springer paywall not attempted further) —
   recorded as an earlier alternative for the family's step 1 (E/Q with a rational 3-isogeny), but
   the Annals Thm 1.4 citation already in FAMILY_RESULT is stronger and sufficient.

Absence noted honestly: (i) no arXiv version of the PLMS 2005 paper (Fisher appendix) was found; the
appendix text was reached only through a search-engine preview of the paywalled PLMS/academia.edu
copy — quotes in §3a are from that preview and should be re-verified against the published appendix
if the owner wants to cite it. (ii) DD Crelle 658 (2011) and CFKS J. Algebraic Geom. 19 (2010) were
NOT fetched directly (paywalled); their content is known here only through Česnavičius's verbatim
citations (fetched from arXiv:1207.0431v3). (iii) The De Gruyter page for Crelle 719 returned 405.
(iv) No better-than-Annals citation for the p=3 parity theorem over Q was found — Thm 1.4 is
unconditional for all E/Q; the genuinely missing piece was the product formula, now located.

## 6. Proposed corrected wording for FAMILY_RESULT line 18 (for the owner; not applied)

Current (line 18, "Backing:" sentence):
  "Backing: the 3-parity conjecture is a theorem for all E/Q (T. and V. Dokchitser, Annals of Math.
  172 (2010) 567-596, arXiv math/0610290), with the Cassels-Fisher product formula for the local
  terms (as stated in T. and V. Dokchitser, J. Number Theory 128 (2008) 662-679, arXiv math/0604149;
  the Theorem 2 of that 2008 paper assumes semistability at p and is not used here). Root numbers
  from PARI `ellrootno`."

Proposed replacement (minimal, adds the product-formula source valid beyond semistability):
  "Backing: the 3-parity statement — w(E) = (-1)^{rk_3(E)}, rk_3 = Mordell-Weil rank plus the number
  of Q_3/Z_3 copies in Sha(E) (the 3^∞-Selmer rank) — is a theorem for all E/Q and all primes p, with
  no hypothesis on the reduction at 3 (T. and V. Dokchitser, Annals of Math. 172 (2010) 567-596,
  arXiv math/0610290, Theorem 1.4 = Theorem 4.19). The product formula (-1)^{rk_3(E)} =
  prod_v sigma_phi(E/Q_v), sigma_phi(E/Q_v) = (-1)^{v_3(#coker(#ker)} of phi: E(Q_v) -> E'(Q_v))
  (Cassels-Fisher), is stated without a reduction hypothesis in the introduction of T. and V.
  Dokchitser, J. Number Theory 128 (2008) 662-679, arXiv math/0604149; its validity beyond semistable
  reduction at p — needed here, since 1502 of the 3827 curves are additive at 3 — is due to Coates,
  Fukaya, Kato, Sujatha, J. Algebraic Geom. 19 (2010) 19-97, Theorem 2.3, as invoked in K.
  Cesnavicius, J. reine angew. Math. 719 (2016) 45-73, arXiv:1207.0431, section 1.13. The Theorem 2 of
  the 2008 paper assumes semistability at p and is not used here (nor is the semistable Prop. A.1 in
  the appendix by T. Fisher to V. Dokchitser, Proc. London Math. Soc. 91 (2005) 300-324, to which the
  2008 paper cites the product formula). Root numbers from PARI `ellrootno`."

(If the owner prefers the shorter alternative: cite only Cesnavicius Crelle 719 (2016) §1.13 + Thm
1.3 for both steps — Thm 1.3 gives p-parity for E with a p-isogeny when p ≤ 3 over any number field,
and §1.13 gives the product formula for p ≥ 3 — but the Annals citation already in the file is fine
for step 1 and stronger-looking, so keeping it plus adding the product-formula source is the minimal
fix.)

## 7. Integrity log

- Fetched 2026-12-27 (all verbatim quotes above trace to these): https://arxiv.org/abs/math/0610290;
  https://arxiv.org/html/math/0610290v3; https://arxiv.org/abs/math/0604149;
  https://arxiv.org/html/math/0604149v3; https://arxiv.org/abs/1207.0431;
  https://arxiv.org/html/1207.0431v3; https://doi.org/10.4007/annals.2010.172.567 (metadata; Annals
  PDF text via search result); https://doi.org/10.1016/j.jnt.2007.02.008 (metadata).
- NOT REACHED (paywall/bot-block, fell back to arXiv as instructed): ScienceDirect JNT full text;
  De Gruyter Crelle 719 (405); PLMS 91 full text (appendix text obtained via search preview —
  flagged in §5); Springer Math. Z. (Monsky, not needed); DD Crelle 658 and CFKS J. Algebraic Geom.
  (known only via Česnavičius's fetched citations — flagged in §5).
- Local files read (not modified): FAMILY_RESULT.md, summary.txt, family_list.gp,
  tooling/sha3_isogeny_descent.py, tooling/sha3_family_run.py, tooling/sha3_family_summary.py,
  results.jsonl (recount only). No files outside this memo were written. BSD remains OPEN; no #Sha
  claim made or implied here.

---

## Correction (2026-12-27, later same day; agent T1, memo 31)

This memo's proposed conclusion — that the unconditional p≥3 product formula requires the CFKS chain
(CFKS J. Algebraic Geom. 19 (2010) Thm 2.3, via Česnavičius Crelle 719 (2016), arXiv:1207.0431) —
is **wrong** and is superseded by memo 31. Verified fact: DD2011 (T.–V. Dokchitser, "Root numbers
and parity of ranks of elliptic curves", J. reine angew. Math. 658 (2011) 39–64, arXiv:0906.1815,
doi 10.1515/crelle.2011.060), **Thm 5.2 — titled "Cassels' formula"** — IS the product formula
(−1)^{rk_p} = ∏_v σ_φ, with NO reduction hypothesis (any number field, any prime-degree isogeny).
Verified via the arXiv HTML full text + Crossref + Česnavičius's cross-citations of Conjecture 5.3 /
Thm 5.7 / Cor 5.8. The CFKS chain is valid but redundant. This memo's JNT-2008 / Fisher-appendix
semistability analysis was correct; the "CFKS needed" conclusion was an artifact of DD2011 being
paywalled (NOT REACHED) at the time. The correct chain for the family parity check is
**DD2010 Thm 1.4 + DD2011 Thm 5.2** — self-sufficient for all 3,827 curves incl. the 1,502
additive-at-3. Memo 31 also motivated the tex L141 fix (DD2011 Thm 5.2 was misidentified there as
the source of the Selmer-dimension formula; WeissZou (1.1) alone carries it) — applied, PDF rebuilt.

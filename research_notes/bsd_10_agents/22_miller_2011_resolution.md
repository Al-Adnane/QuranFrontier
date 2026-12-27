# 22 — Miller 2011 resolved: Theorem 7.2 / 8.2 does NOT cover rank-2 curves; 1862a1 not covered

Agent: Q1 (TOP PRIORITY, BSD sprint). Date: 2026-12-27 (all web access and all local runs same day, UTC).
Task: resolve, exactly and with verbatim quotes, whether R. L. Miller's "Proving the BSD conjecture for
specific elliptic curves of analytic rank zero and one" covers rank-2 curves of conductor < 5000 — in
particular the sprint's E5 = 1862a1 — and therefore whether the sprint's conditional Ш(E5/Q)[3] = 0
result is already published.

Constraints honored: this file is the only file written; no other repo file modified; BSD remains OPEN;
no #Sha claim is made or implied; every quote below comes from a document actually fetched (log in §1,
URL + access time each); nothing is invented; gaps are marked NOT REACHED or UNKNOWN.

Notation: the paper writes X(Q, E) for the Shafarevich–Tate group (this memo/repo writes Ш);
#X(Q, E)an (rendered "#X(Q, E)an" in the PDF text) is the analytic order of Ш; ran(E) is the analytic
rank. Quotations preserve the source wording; pdftotext renders subscripts inline and ⩽ for ≤.

---

## 0. Headline verdict

1. **The published paper restricts every theorem to analytic rank ≤ 1.** The peer-reviewed version
   (LMS J. Comput. Math. 14 (2011) 327–350, doi:10.1112/S1461157011000180) states Theorem 8.2 (p. 342):
   "If E/Q has conductor N < 5000 **and ran(E) ⩽ 1**, then BSD(E, 3) is true." The arXiv v3 statement of
   the same theorem (Theorem 7.2, arXiv p. 16) lacks the rank clause — that is the entire source of the
   repo's earlier "Ambiguous; not resolved" flag. The published text resolves it: the rank restriction is
   in the theorem statement, not only in the proof.
2. **No rank-2 curve of conductor < 5000 is covered, so none of the 8 family curves is covered.** All
   8 family curves have rank 2 (locally verified, §4). Miller's theorems (1.2, 8.1, 8.2, 8.4, 9 in the
   published paper; 1.2, 7.1, 7.2, 7.4, 8 in arXiv v3) all require ran ≤ 1 (or rank 0). The string
   "1862" occurs **0 times** in both fetched texts (control greps for "2366"/"4675" return hits, so the
   extraction is sound). 1862a1 is not among the 31 curves of Table 2 (all rank 0, verified, §4).
3. **The sprint's conditional Ш(E5/Q)[3] = 0 result is NOT anticipated by Miller 2011.** Memo 17 §3's
   "only novel item" status survives this check — still conditional, still pending external review, and
   subject to the rest of the prior-art picture (§7, incl. Cremona–Mazur 2000, which carries BSD-
   conditional analytic-order data touching four family classes but proves nothing).
4. The repo's earlier reading of arXiv v3 was accurate; what was missing was the published version.
   Nothing in the repo was wrong; this memo documents the preprint→published difference with both
   texts fetched side by side (§2).

---

## 1. Access and run log (all 2026-12-27 UTC; scratch: /private/var/folders/7w/.../opencode/q1_miller/)

Fetches (tool, URL, result):

| # | Time (approx.) | Source | Result |
|---|---|---|---|
| 1 | 07:20 | https://arxiv.org/abs/1010.2431 (abstract page, v3) | OK. Title/authors confirmed; journal ref "LMS J. Comput. Math. 14 (2011) 327-350"; v3 dated 21 Dec 2011; abstract: algorithm for "analytic rank zero or one"; "16714 of the 16725 such curves of conductor less than 5000" |
| 2 | 07:26:13 | https://arxiv.org/pdf/1010.2431 → `miller_1010.2431.pdf` | OK, 322,037 bytes, 25 pp. Extracted with `pdftotext -layout` (present at /opt/homebrew/bin/pdftotext) → `miller.txt` (1258 lines; 26 form-feed chunks, last empty) |
| 3 | 07:33 | websearch: "Proving the Birch and Swinnerton-Dyer conjecture for specific elliptic curves" Miller LMS | OK. Found DOI 10.1112/s1461157011000180, Cambridge Core article page, rlmiller.org, Wikidata Q123359980 |
| 4 | 07:35 | https://rlmiller.org/ (author's page) | OK. Confirms: LMS J. Comput. Math. 14 (2011) 327–350; Miller–Stoll "Explicit isogeny descent" Math. Comp. 82 (2013) 513–529; Creutz–Miller J. Algebra 372 (2012) 673–701 |
| 5 | 07:39 | Cambridge Core fulltext URL (from rlmiller.org) → `miller_article.html` | Landing page only (no PDF body). Abstract on page contains "we **rigorously** prove the formula for 16714 of the 16725 such curves" (word "rigorously" absent from arXiv v3 abstract) |
| 6 | 07:39–07:40 | https://doi.org/10.1112/s1461157011000180 → article page A12F4BBC7DDB743A028986EA2C124786 → its PDF link → `miller_lms_pub.pdf` | OK, 537,504 bytes, 24 pp. = journal pp. 327–350. Extracted → `miller_pub.txt` (25 chunks, last empty). Header of p. 1: "LMS J. Comput. Math. 14 (2011) 327–350 ... doi:10.1112/S1461157011000180" |
| 7 | 07:41 | https://arxiv.org/abs/1010.3334 (Miller–Stoll abstract) | OK. "We assume that l > 3 is a prime." — 3-isogeny descent excluded |
| 8 | 07:42 | https://arxiv.org/abs/1105.4018 (Creutz–Miller abstract) | OK. "feasible for p = 5,7"; "complete the verification of the full Birch and Swinnerton-Dyer conjectural formula for all elliptic curves over Q of rank zero or one and conductor less than 5000" |
| 9 | 07:44–07:52 | 8 websearches, one per family label (§7.4) | OK. No published Ш statements found for any label; hits were LMFDB pages, the uam.es torsion-growth data table, and noise |
| 10 | 07:47 | uam.es `growth9sage.000000-399999.txt` (range request 0–3000 bytes) + directory listing | File OK (torsion-growth data, identified in §7.3); directory listing 403 |
| 11 | 07:53–07:58 | 8 more websearches (family-level: 3-isogeny descent + Ш rank 2; Cremona tables Ш rank 2; Miller rank two; Gonzalez-Jimenez growth tables) | OK. Found: Cremona–Mazur "Visualizing elements..." PDF; Schaefer–Stoll p-descent (Stoll's FTP); 2026 rank-2 CM papers; Groen–Top; Newton–Rouse; MO 150065; johncremona.github.io/ecdata |
| 12 | 08:00 | https://swc-math.github.io/notes/files/99MazurCremonaV.pdf → `cremona_mazur.pdf` | OK, 23 pp. (Cremona–Mazur, Experiment. Math. 9 (2000) 13–28) → `cremona_mazur.txt` |
| 13 | 08:05 | https://www.lmfdb.org/EllipticCurve/Q/1862a (isogeny class page) | OK, 40,637 bytes. 1862.a1 = Γ₀(N)-optimal, torsion [3], modular degree 432, j = −19061833/76; 1862.a2 not optimal (modular degree 1296, torsion []) |
| 14 | 08:08 | https://arxiv.org/abs/2611.29641 (Wan–Xiang–Xu abstract) | OK. "BSD formula for elliptic curves over Q with complex multiplication and analytic rank one" |
| 15 | 08:08 | https://arxiv.org/abs/2102.11737 (Groen–Top abstract) | OK. Constructs curves with elements of order 3 in Ш via 3-isogeny descent; INTEGERS 22 (2022) #108 |
| 16 | 08:08 | https://arxiv.org/abs/2101.09390 (Newton–Rouse abstract) | OK. "Integers that are sums of two rational sixth powers" — unrelated to our curves |
| 17 | 08:09 | http://ftp.mathe2.uni-bayreuth.de/stoll/papers/p-descent-long.pdf → `stoll_pdescent.pdf` | OK, 6 pp. = early draft (June 13, 2001) of Schaefer–Stoll "How to do a p-descent on an elliptic curve" (published: Trans. AMS 356 (2004) 1209–1231; published full text NOT REACHED) |
| 18 | 08:10 | https://math.stackexchange.com/questions/150065/database-for-size-of-Š | **403 — NOT REACHED.** Only the search-result snippet is on record (§7.3), unverified |
| 19 | 08:12 | https://johncremona.github.io/ecdata/ → `ecdata.html` | OK. Cremona's "Elliptic Curve Data" site (updated 2020-11-27); typeset book tables cover conductors up to 1000; Table 8 = optimality + Manin constant; **no Š[p] table exists** (Tables 1–11 listed; §7.3) |

Local runs (all reproducible from scripts in the scratch dir):

| # | Run | Result |
|---|---|---|
| L1 | `extract_labels.py` (python3.14, reads /opt/homebrew/share/pari/elldata/ell{0..4}.gz) | 42/42 labels found, 0 missing (31 Table-2 curves + 9 family curves incl. 1862a2 + 2601l1 + 3328d1) |
| L2 | `ranks.gp` (PARI/GP 2.19.1, /opt/homebrew/bin/gp, `ellrank`) | All 31 Table-2 curves: rank 0. All 9 family curves: rank 2 with 2 explicit generators, 2-descent upper bound 2. 2601l1, 3328d1: rank 2 (matches the paper's own rank-2 claim — pipeline validation) |
| L3 | `calibrate.gp` | 11a1 → [0,0,0,[]] (rank 0 ✓); 5077a1 → [3,3,0,[3 gens]] (rank 3 ✓, Buhler–Gross–Zagier curve) — ellrank output format calibrated |
| L4 | `eid.gp` (`ellidentify`) | E5 model [1,0,1,−75,242] → "1862a1", Cremona generators [[5,−4],[6,1]] — identical to repo memo 17 |
| L5 | j-invariants, exact fractions (python3.14; PARI `ellj` is broken in this build: "incorrect type in ellj (t_VEC)" despite correct input type — worked around) | All 8 family j-invariants are non-integers ⇒ no family curve is CM (§4). E5's j = −19061833/76 matches LMFDB exactly (validation) |
| L6 | Control greps | "2366": 5 hits in each text; "4675": 4 hits in published text; **"1862": 0 hits in both texts**; all pages of both PDFs extracted (no thin/empty pages) |

Tool-presence checks (per integrity rules): `pdftotext` present (/opt/homebrew/bin/pdftotext); `gp`
present (/opt/homebrew/bin/gp, PARI 2.19); python3.14 present; Sage not needed (per task note it is
installed off PATH at ~/Applications/SageMath-10-9.app/...; this memo uses neither Sage nor Magma).

---

## 2. The two texts differ at exactly the decisive point

| Item | arXiv:1010.2431v3 (21 Dec 2011) | Published: LMS J. Comput. Math. 14 (2011) 327–350 |
|---|---|---|
| p = 3 theorem | **Thm 7.2 (p. 16): "If E/Q has conductor N < 5000, then BSD(E, 3) is true."** — NO rank clause | **Thm 8.2 (p. 342): "If E/Q has conductor N < 5000 and ran(E) ⩽ 1, then BSD(E, 3) is true."** — rank clause present |
| p = 2 theorem | Thm 7.1 (p. 16): "If E/Q has conductor N < 5000, then BSD(E, 2) is true." — no rank clause | Thm 8.1 (p. 342): "...N < 5000 **and ran(E) ⩽ 1**, then BSD(E, 2) is true." |
| Rank-2 analytic Ш | p. 16: "Every rank 2 curve in this range has #X(Q, E)an = 1." (equals sign) | p. 342: "Every rank-two curve in this range has #X(Q, E)an **≈ 1.000000**." (approximation) |
| ord_p bounds, rank-2 range | p. 16: "For any curve E in this range, ordp(X(Q, E)an) ≤ 6..." | p. 342: "For any curve E **with ran(E) ⩽ 1** in this range, ordp(...) ⩽ 6..." |
| Reducible-rep section | §8 (p. 22): "This leaves 464 pairs... **There are also two cases with rank 2, namely (E, p) ∈ {(2601l, 5), (3328d, 5)}.** Of the 122 rank 0 and 1 cases remaining, 103 more..." | §9 (p. 347): "**Further, assume ran(E) ⩽ 1.** ... This leaves **462** pairs... Of the **123** rank-zero and rank-one cases remaining, **104** more..." — the two rank-2 pairs are REMOVED |
| Scope sentence | p. 3: "we will be mainly interested in curves of rank 0 and 1" | p. 329: "**Throughout, E will denote an elliptic curve defined over Q of analytic rank zero or one.**" |
| Abstract | "we have proved the formula for 16714 of the 16725 such curves" | "we **rigorously** prove the formula for 16714 of the 16725 such curves" |
| Def. 1.1 | (1)–(4), incl. "(3) The real number #X(Q, E)an is rational." | (i)–(iv), incl. "(iii) The positive real number #X(Q, E)an is rational." — same content |
| Rationality caveat | p. 1: "is not even known to be a rational number for a single curve such that ran(E/Q) > 1" | p. 328: same sentence ("It is worth noting that...") |
| Section numbering | §6 Examples, §7 irreducible, §8 reducible; Tables 1–9 | §7 Examples, §8 irreducible, §9 reducible; Tables 1–10 (old Table 9 → Table 10) |

Journal-page mapping for the published PDF: PDF page n = journal page 326 + n (p. 1 = 327, p. 16 = 342,
p. 17 = 343, p. 21 = 347, p. 22 = 348). arXiv v3 printed pages = PDF pages 1–25.

---

## 3. Verbatim extracts (source, page, theorem/section)

### 3.1 What BSD(E, p) means in this paper — Definition 1.1 (it DOES include rationality of #X_an)

arXiv v3, p. 2, Definition 1.1: "We denote by BSD(E/Q, p) the following assertions: (1) The rank r is
equal to the analytic rank ran(E/Q). (2) The p-primary part X(Q, E)(p) of the Shafarevich-Tate group is
finite. (3) The real number #X(Q, E)an is rational. (4) The conjectural formula holds at p, i.e.,
ordp(#X(Q, E)an) = ordp(#X(Q, E)(p))." Then: "If ran(E/Q) ≤ 1 then all but the last part of BSD(E/Q, p)
is known, so in this case BSD(E/Q, p) is equivalent to the last equality."

Published, p. 327, Definition 1.1: "(i) The rank r of E(Q) is equal to the analytic rank ran(E/Q).
(ii) The p-primary part X(Q, E)(p) of the Shafarevich–Tate group is finite. (iii) The positive real
number #X(Q, E)an is rational. (iv) The conjectural formula holds at p, that is,
ordp(#X(Q, E)an) = ordp(#X(Q, E)(p))." Published p. 328: "If ran(E/Q) ⩽ 1, then all but the last part
of BSD(E/Q, p) is known, so in this case BSD(E/Q, p) is equivalent to the last equality."

So: BSD(E, 3) per Def. 1.1 includes "#X_an is rational" at every rank; at rank ≤ 1 that part (and
parts (1), (2)) are theorems, so BSD(E, p) reduces to part (4). The paper says nothing that weakens
Def. 1.1 at rank 2.

### 3.2 The paper's own statement that #X_an is NOT known rational at rank > 1

arXiv v3, p. 1: "It is worthy to note that #X(Q, E)an, the value of #X(Q, E) for which the
conjectural formula holds, is not even known to be a rational number for a single curve such that
ran(E/Q) > 1."

Published, p. 328: "It is worth noting that #X(Q, E)an is not even known to be a rational number for a
single curve such that ran(E/Q) > 1."

This is part (iii)/(3) of the paper's own BSD(E, 3). A literal reading of arXiv Thm 7.2 at rank 2 would
assert something the paper states is unknown — an internal contradiction resolved only by reading the
theorem as rank-restricted (which the published version does explicitly).

### 3.3 The main theorem — Theorem 1.2 (rank ≤ 1 in BOTH versions)

arXiv v3, p. 2: "Theorem 1.2. Suppose E/Q is an elliptic curve of (analytic) rank at most 1 and
conductor N < 5000. If p is a prime such that E[p] is irreducible then BSD(E, p) holds. If E[p] is
reducible and the pair (E, p) is not one of the 11 pairs appearing in Table 9, then BSD(E, p) holds."
+ "Note that this gives the full Birch and Swinnerton-Dyer conjecture for 16714 curves of the 16725 of
rank at most one and conductor at most 5000. The remaining cases will be treated by a forthcoming paper
by Michael Stoll and the author– see Section 8 for more details."

Published, p. 328: "Theorem 1.2. Suppose that E/Q is an elliptic curve of conductor N < 5000 and
(analytic) rank at most one. If p is a prime such that E[p] is irreducible, then BSD(E, p) holds. If
E[p] is reducible and the pair (E, p) is not one of the eleven pairs appearing in Table 10, then BSD(E,
p) holds." + "Note that this gives the full Birch and Swinnerton-Dyer conjecture for 16714 curves of
the 16725 of analytic rank at most one and conductor at most 5000. The remaining cases will be treated
in forthcoming papers with Michael Stoll and with Brendan Creutz — see Section 9 for more details."

Arithmetic of the counts (both versions, §8/§9 header, arXiv p. 16 / published p. 342): "There are
17314 isogeny classes of elliptic curves of conductor up to 5000. There are 7914 of rank 0 [zero], 8811
of rank 1 [one], 589 of rank 2 [two], and none of higher rank." — 7914 + 8811 = 16725 = the "such
curves" of the abstract; the 589 rank-2 classes are excluded from the 16714/16725 achievement. The 11
unresolved pairs (Table 9 arXiv / Table 10 published: 546f, 570l, 858k, 870i, 1050o, 1230k, 1938j,
1950y, 2370m, 2550be, 3270h — all p = 5 or 7) were later completed by Creutz–Miller (arXiv 1105.4018
abstract, fetched: "we complete the verification of the full Birch and Swinnerton-Dyer conjectural
formula for all elliptic curves over Q of rank zero or one and conductor less than 5000").

### 3.4 The p = 3 theorem and its proof

arXiv v3, p. 16: "Theorem 7.2. If E/Q has conductor N < 5000, then BSD(E, 3) is true."
Published, p. 342: "Theorem 8.2. If E/Q has conductor N < 5000 and ran(E) ⩽ 1, then BSD(E, 3) is true."

Proof (identical content in both; arXiv pp. 16–17 / published pp. 342–343), verbatim: "For optimal
curves where ord3(#X(Q, E)an) is trivial, a 3-descent suffices. For the rest we have that ord3(#X(Q,
E)an) = 2, and in this case a 3-descent proves that X(Q, E)[3] ≅ (Z/3Z)2. These 31 remaining optimal
curves are shown in Table 1 [published: Table 2]. If E is in the set {681b1, 1913b1, 2006e1, 2429b1,
2534e1, 2534f1, 2541d1, 2674b1, 2710c1, 2768c1, 2849a1, 2955b1, 3054a1, 3306b1, 3536h1, 3712j1,
3954c1, 4229a1, 4592f1, 4606b1}, then the algorithm of Stein and Wuthrich [40 | published: 54] proves
the desired upper bound. For the rest of the curves except for 2366d1 and 4914n1, the mod-3
representations are surjective. Table 2 [published: Table 3] displays selected Heegner indexes in this
case, which together with Theorem 4.4 (and Theorem 5.4 for 4675j1 since c17(4675j1) = 3) proves the
desired upper bound. Finally we are left with 2366d1 and 4914n1. Each isogeny class contains a curve F
for which #X(Q, F)an = 1, so we replace these curves with 2366d2 and 4914n2. Then 3-descent shows that
X(Q, F)[3] = 0, and hence BSD(F, 3) for both curves."

Answers to the task's specific questions about the proof:
- **Does the proof use rank ≤ 1?** Yes, throughout, in both versions: Theorem 4.4 ("If ran(E) ≤ 1,
  then yK is nontorsion. In particular, r(E) = ran(E), X(Q, E) is finite, and ... ordp(#X(Q, E)) ≤
  2·ordp(IK)" — arXiv pp. 9–10 / published p. 336); Theorem 5.1 ("... If ran(E) = 0 then X(Q, E)
  is finite and ordp(#X(Q, E)) ≤ ordp(L(E/Q,1)/Ω(E))" — arXiv p. 12 / published p. 339); Theorems
  5.2, 5.3 ("If ran(E/Q) ≤ 1..." — arXiv p. 12 / published p. 339); Theorem 5.4 (inherits "the hypotheses of any of Theorems 4.4,
  5.2 or 5.3" — p. 13/340); and the Stein–Wuthrich non-erasure guarantee, arXiv p. 13 / published p.
  340: "In the case that ran(E) ≤ 1, an error only happens when the p-adic height pairing cannot be
  shown to be nondegenerate. For curves of conductor up to 5000 and of rank 0 or 1 [published: 'of rank
  zero or one'] this never happens for those p considered."
- **Does it run 3-descent on rank-2 curves?** The paper gives no evidence that it does. The 31 curves
  of Table 1/2 (the only curves handled by name in the proof) are ALL rank 0 (locally verified, §4 L2).
  The generic branch ("a 3-descent suffices") applies, by the theorem hypothesis, only to ran ≤ 1
  curves. The 589 rank-2 classes receive no descent treatment anywhere in the paper; they are mentioned
  only in the §7/§8 header count with #X_an ≈ 1.000000 (published — approximate) / "#X_an = 1"
  (arXiv v3, corrected to ≈ in the published version).
- **What does it actually establish for N < 5000?** (a) Thm 1.2: full BSD for 16714 of the 16725
  analytic-rank-≤-1 curves (11 pairs deferred; later completed by Creutz–Miller); (b) Thm 8.1/8.2:
  BSD(E, 2) and BSD(E, 3) for all curves with ran ≤ 1; (c) Cor. 8.3 (published p. 343): full BSD for
  rank-0 CM curves; (d) Thm 8.4 (published p. 343): BSD(E, p) for every p | #X_an for optimal curves
  with nontrivial analytic X; (e) Prop. 8.6 (published p. 345): BSD(1155k1, 7). Nothing at rank 2.
- **Is there a table of computed curves — does it include 1862a1?** There is NO table of the 16714
  computed curves in either version. The tables are: published Table 1 (surjective mod-p reps for CM
  curves, p. 341), Table 2 (the 31 ord_3 = 2 curves, p. 343), Table 3 (Heegner indexes, p. 343), Table
  4 (ord_5 = 2 curves, p. 343), Tables 5–7 (additive-reduction cases, pp. 344–345), Table 8 (larger
  discriminants, p. 347), Table 9 (CM rank-one Heegner indexes, p. 347), Table 10 (the 11 remaining
  pairs, p. 348). "1862" occurs 0 times in both texts (control greps passed, §1 L6). 1862a1 is in none
  of them.

### 3.5 The rank-2 mentions in the paper (complete list)

1. §7/§8 header count (arXiv p. 16 / published p. 342): "589 of rank 2 [two]" isogeny classes;
   "Every rank-two curve in this range has #X(Q, E)an ≈ 1.000000" (published; arXiv v3 had "= 1");
   the ord_p ≤ 6 / ≤ 4 bounds are restricted in the published version to "ran(E) ⩽ 1".
2. arXiv v3 only, §8 p. 22: "There are also two cases with rank 2, namely (E, p) ∈ {(2601l, 5),
   (3328d, 5)}." — mentioned as remaining cases within the reducible-representation analysis; the
   published version deletes these two pairs (464→462, 122→123, 103→104) and adds "Further, assume
   ran(E) ⩽ 1" to the section's opening (published p. 347).
3. The rank conjecture for N < 130,000 (arXiv p. 2 / published p. 328): "The rank conjecture has been
   verified for E/Q of conductor N < 130,000 [12 | published: 15]." Published adds the method: "This
   is possible because E is known to be modular and the analytic rank is at most three. We can compute
   the ratio L(E, 1)/Ω(E) ∈ Q exactly, use the Gross–Zagier–Zhang formula (Theorem 4.1) to provably
   determine whether L⁰(E, 1) = 0, numerically compute the second and third derivatives to desired
   precision and use parity to determine the exact analytic rank in this case." [15 = J. Cremona, 'The
   elliptic curve database for conductors to 130000', ANTS, LNCS 4076, Springer, 2006, 11–29 —
   verified in the published reference list.] This concerns part (i) (r = ran) by computation; it says
   nothing about parts (ii) finiteness of X(3) or (iii) rationality of #X_an at rank 2, which is what
   BSD(E, 3) additionally requires there.

That is the complete list — the paper proves nothing about BSD(E, 3) (or any BSD(E, p)) at rank 2.

---

## 4. Local verification (PARI/GP 2.19.1 + local Cremona elldata; 2026-12-27; scripts L1–L6)

- **All 31 curves of published Table 2 (arXiv Table 1) have rank 0** (`ellrank` → [0,0,0,[]] for
  681b1, 1913b1, 2006e1, 2366d1, 2429b1, 2534e1, 2534f1, 2541d1, 2601h1, 2674b1, 2710c1, 2718d1,
  2768c1, 2849a1, 2932a1, 2955b1, 3054a1, 3306b1, 3536h1, 3555e1, 3712j1, 3879e1, 3933a1, 3954c1,
  4229a1, 4343b1, 4592f1, 4606b1, 4675j1, 4914n1, 4963c1). The 2-descent upper bound being 0 makes
  rank 0 solid (the risk direction for descent is the lower bound, not this one). So the explicit
  machinery of the proof of 8.2 (Stein–Wuthrich; Heegner index + Thm 4.4, which requires ran ≤ 1) is
  applied only to rank-0 curves. The final replacements 2366d2, 4914n2 are isogenous to rank-0 curves
  (2366d1, 4914n1 rank 0) — consistent.
- **All 9 family curves have rank 2** (`ellrank` → [2,2,0, 2 generators] for 1862a1, 1862a2, 2366e1,
  2666e1, 4123c1, 4123c2, 4355c1, 4396c1, 4655c1; explicit independent generators found in each case,
  2-descent upper bound 2 ⇒ rank exactly 2). This matches the repo's recorded data (memo 17: E5 rank
  2; the family run: 3,811 rank 2 + 16 rank 3).
- **2601l1 and 3328d1 have rank 2** — independently reproducing the paper's own (arXiv v3) rank-2
  claim for the two reducible-representation pairs. Pipeline validation.
- **Calibration**: 11a1 → rank 0; 5077a1 → rank 3 with 3 generators (the Buhler–Gross–Zagier curve;
  matches repo memo 17). ellrank output format [rank, 2-descent bound, ·, generators] confirmed.
- **E5 identification**: `ellidentify([1,0,1,−75,242])` → "1862a1" with Cremona generators
  [[5,−4],[6,1]] — identical to repo memo 17's record.
- **Optimality of E5** (LMFDB isogeny class page 1862a, fetched §1 #13): 1862.a1 is the **Γ₀(N)-
  optimal** curve of the class (torsion [3], modular degree 432, j = −19061833/76); 1862.a2 is not
  (modular degree 1296, trivial torsion). This matters for reading Cremona–Mazur (§7.3): their "1862A"
  denotes the optimal curve of class 1862a = 1862a1 = E5 itself.
- **No family curve is CM**: exact j-invariants (python3.14, fractions; E5 validated against LMFDB):
  1862a1 −19061833/76; 2366e1 −1214950633/196; 2666e1 6411014266033/43679744; 4123c1
  −286451826688000/4123; 4123c2 −239251750912000/70087408867; 4355c1 −15152837487394816/176921875;
  4396c1 80494592/53851; 4655c1 −47109013504/475. A CM curve over Q has j ∈ Z (j is an algebraic
  integer and rational); all eight are non-integers ⇒ none is CM. This rigorously excludes the whole
  family from the 2026 CM papers (§7.5).
- Note: PARI `ellj` is broken in this build ("incorrect type in ellj (t_VEC)" on a valid t_VEC from
  ellinit); the j computation was done exactly in python3.14 and cross-validated against LMFDB for E5.

---

## 5. Resolution of the repo's "Ambiguous; not resolved" flag

The prior reading (evidence/m0_novelty_check_2026-12-27.md, "Wider novelty search", Miller row) left
three options. Resolution:

**(a) "7.2 implicitly restricts rank (via Thm 1.2 or the proof)" — THIS IS THE ANSWER, and the
published version makes it explicit.** Evidence, in order of strength:
1. The published Theorem 8.2 statement carries "and ran(E) ⩽ 1" (p. 342) — the peer-reviewed text does
   not have the ambiguity at all. (The arXiv v3 statement lacks it; the published version added it.
   No erratum was found — NOT REACHED/UNKNOWN whether one exists; the difference is documented here
   purely by comparing the two fetched texts.)
2. The proof machinery is rank ≤ 1 throughout in both versions: Thm 4.4 (ran ≤ 1), 5.1 (ran = 0),
   5.2/5.3 (ran ≤ 1), 5.4 (inherits), Stein–Wuthrich non-erasure (rank 0 or 1 only) — §3.4.
3. The paper's own page-1/p. 328 statement: rationality of #X_an (part (iii) of its own Def. 1.1) is
   "not even known ... for a single curve such that ran(E/Q) > 1" — so a literal rank-2 reading of
   arXiv 7.2 would assert the unknown.
4. The achievement count 16714/16725 excludes the 589 rank-2 classes by construction (7914 + 8811 =
   16725).
5. The published version deletes the two rank-2 pairs from §9 and adds "assume ran(E) ⩽ 1" to §9's
   opening — the authors tightened the rank scope between preprint and publication.
6. The published scope sentence: "Throughout, E will denote an elliptic curve defined over Q of
   analytic rank zero or one" (p. 329).
7. The companion completion (Creutz–Miller, abstract fetched): "all elliptic curves over Q of rank
   zero or one and conductor less than 5000" — the whole program is rank ≤ 1.

**(b) "Def 1.1's BSD(E,3) is weaker at rank 2" — REJECTED.** Def. 1.1 is the same conjunction of four
assertions in both versions (§3.1), including rationality of #X_an; nothing in the paper weakens it at
rank 2. The only rank-2 content is the approximate numerical observation #X_an ≈ 1.000000 (published
p. 342), which is not a theorem and not part of any theorem's conclusion.

**(c) "The paper proves more than expected" — REJECTED.** The paper proves nothing about BSD(E, 3) at
rank 2: no theorem, no table, no computation is recorded for the 589 rank-2 classes beyond the
approximate analytic-order observation. (And it could not: part (iii) of BSD(E,3) at rank 2 is
explicitly unknown per the paper's own p. 328 statement; the repo's own E5 experience — BSD quotient
1.000…00288 to 31 digits, ADDENDUM/sha_normalization.json — is a concrete demonstration that numerical
closeness to 1 does not establish #X_an = 1, let alone rationality.)

**Verdict: rank-2 curves of conductor < 5000 are NOT covered by Miller's theorem, as stated in the
published paper and as proved in both versions.** The arXiv v3 statement of Thm 7.2 (no rank clause)
is an artifact of the preprint; treat the published Thm 8.2 as authoritative.

---

## 6. Family verdict: which of the 8 curves does Miller cover? NONE.

| Curve | Conductor | Rank (local, §4) | Covered by Miller 8.2/7.2 (ran ≤ 1)? | In any Miller table? |
|---|---|---|---|---|
| 1862a1 (E5) | 1862 | 2 | NO | "1862" absent from both texts |
| 1862a2 | 1862 | 2 | NO | absent |
| 2366e1 | 2366 | 2 | NO | absent (2366d1/d2 appear in the proof — rank 0, different class) |
| 2666e1 | 2666 | 2 | NO | absent |
| 4123c1 | 4123 | 2 | NO | absent |
| 4123c2 | 4123 | 2 | NO | absent |
| 4355c1 | 4355 | 2 | NO | absent |
| 4396c1 | 4396 | 2 | NO | absent |
| 4655c1 | 4655 | 2 | NO | absent |

Consequences:
- The sprint's conditional result Ш(E5/Q)[3] = 0 (via φ/φ̂ 3-isogeny descent; Sel^{φ̂} = 1, Sel^φ = 2,
  Sel_3 = 3; ADDENDUM_2026-12-27.md, 11_sha3_e5_review.md, evidence/sha3_e5_selmer.json) is **not
  anticipated by Miller 2011**. The "only novel item" framing of memo 17 §3 survives this specific
  check.
- Standing caveats (unchanged from memo 17 §3): the repo result is CONDITIONAL (machine-bounded,
  pending external review); absence of evidence in the searches below is not proof of novelty; until
  review lands it must not be called a theorem.
- Also unchanged: E5's analytic rank 2 is recorded as rigorous by LMFDB's Reliability claim (r_an ≤ 3,
  N ≤ 500000; repo memo 17 §2.1) — that is tabulated data, not a p-primary Ш proof, and is a different
  kind of statement from Ш[3] = 0.

---

## 7. Prior-family search beyond LMFDB/arXiv (task 6) — full query log

All searches run 2026-12-27 via the session websearch tool; every query, date, and source recorded.
Verdict key: FOUND-PROVED = published proof of Ш[3] = 0 (or Š = 1) for a family curve; FOUND-COND =
BSD-conditional/numerical statement touching a family curve; NONE = nothing found.

### 7.1 Miller's other papers and direct descendants
- Miller–Stoll, "Explicit isogeny descent on elliptic curves", arXiv:1010.3334v2 (abstract fetched
  §1 #7; Math. Comp. 82 (2013) 513–529 per rlmiller.org): "We assume that l > 3 is a prime." — 3-
  isogeny descent explicitly excluded. Verdict: NONE for the family. (Full text NOT REACHED; abstract
  suffices for the l > 3 scope, consistent with the repo's earlier reading.)
- Creutz–Miller, "Second isogeny descents and the BSD conjectural formula", arXiv:1105.4018v2
  (abstract fetched §1 #8; J. Algebra 372 (2012) 673–701): p = 5, 7; "rank zero or one and conductor
  less than 5000". Verdict: NONE (no p = 3, no rank 2). (Full text NOT REACHED.)
- Miller 2011 itself (both versions, §2–§4 above). Verdict: NONE for rank 2.
- No other Miller paper on rank ≥ 2 curves surfaced in the searches (§7.6 queries). Verdict: NONE.

### 7.2 Cremona's tables / book / data sites
- Local Cremona `elldata` (PARI-shipped): format [label, [a1..a6], [generators]] — no rank/regulator/
  Tamagawa/Š/index fields (repo 14_saturation_e1e4.md §7; re-confirmed by this memo's extraction L1).
  Verdict: NONE (no Š data at all).
- Cremona, "Algorithms for modular elliptic curves" (CUP 1992/1997): per johncremona.github.io/ecdata
  (fetched §1 #19), the typeset tables cover conductors up to 1000 — outside the family's conductors
  (1862–4655); the ecdata site's tables (1–11: curves, isogeny matrices, integral points, optimality +
  Manin constant, mod-p and 2-adic Galois representations, torsion growth) contain **no Š[p] table**.
  Verdict: NONE.
- Large Cremona DB via Sage (`t_curve` schema with numerical `sha` field; repo memo 17 §2.3, Sage docs
  fetched by prior agent): analytic Š only, numerical. Verdict: NONE (no p-primary, no proof).
- MathOverflow 150065 "Database for size of Ш": **403 on fetch — NOT REACHED.** Search-result snippet
  only (unverified, recorded as snippet): "Cremona's table lists four curves of conductor up to 230000
  with rank 2 and with non-trivial sha, and the remaining of rank ≥2 (I believe, more than 98%) should
  have trivial Tate-Shafarevich group." If accurate, it implies the family curves are NOT among the
  four with nontrivial analytic Š — consistent with Ш_an = 1 — but this is a community comment, not a
  source, and the page itself was not reached. Verdict: NONE (snippet not citable).

### 7.3 Cremona–Mazur, "Visualizing elements in the Shafarevich-Tate group", Experiment. Math. 9
(2000) 13–28 — PDF fetched (§1 #12, 23 pp.). THIS IS THE CLOSEST PRIOR HIT FOR THE FAMILY, and it is
BSD-CONDITIONAL DATA, not proof. Verbatim (printed pages of the fetched PDF):
- p. 13: "The values of the orders of X given in [Cr1] and [Cr3] are in all cases the so-called
  'analytic order' of X, which is the order as predicted from the value of the L-series at s = 1 by
  the conjecture of Birch and Swinnerton-Dyer; hence this data, and the data that will be tabulated
  below should be taken as conditional on this conjecture. Let us therefore officially assume the
  truth of the Birch and Swinnerton-Dyer conjecture for the rest of this article."
- p. 14: "for optimal curves of positive rank r, our claim that the analytic order of X is trivial is
  based upon the assumption that the r independent points we have (as listed in [Cr1] and supplementary
  computer files in [Cr5]) do generate the full Mordell-Weil group modulo torsion, rather than a
  subgroup of index > 1. We have only checked this in some cases."
- p. 14 (method): "we find another optimal elliptic curve factor F which satisfies an m-congruence
  with E and such that F has trivial X but Mordell-Weil rank 2."
- Table 1 (p. 17, "Odd |X_E| > 1, all N ≤ 5500"), row: "2366D 3 [2⁴·3²·13] 2366E [2⁵·3²·5] E has
  rational 3-torsion" — i.e., 2366d1 has analytic order 3, "explained" by the optimal curve 2366e1
  (class E) with trivial analytic Ш, rank 2. Also: "2601H 3 [2⁸·3·17] 2601L [2⁸·3]" (2601h1 — one of
  Miller's 31 — explained by 2601l1, which Miller's own §8/§9 calls rank 2; consistent); "4229A 3 ...
  none −"; "4914N 3 ... none − E has rational 3-torsion".
- Table 2 (pp. 18–19, "Even |X_E|, no rational 2-torsion, all N ≤ 5500"), rows: "1862C 2 [2⁴·3³·7]
  1862A [2·3³]" — 1862c1 has analytic order 2, explained by **1862A = the optimal curve of class 1862a
  = 1862a1 = E5 itself** (optimality confirmed via LMFDB, §4); "4396A 2 [2³·3·97] 4396C [2³·3⁴]" —
  4396c1 appears as F; "4655G 2 [2·3·5·7·19] 4655F [2⁵·3·5] (cong. mod 4)" and "4655G 2 [2⁵·3·5·7·19]
  4655C [2⁵·3³·7]" — 4655c1 appears as F.
- Table caption (p. 16): "The 128 curves E occurring in these tables comprise all optimal elliptic
  curves E of conductor N ≤ 5500 with nontrivial X except for the ninety optimal curves which have X
  of even order and a rational point of order 2."
- Miller's own published paper cites this work as computations, not proofs (p. 340): "In [17], Cremona
  and Mazur established a method for visualizing pieces of X(Q, E) as pieces of Mordell–Weil groups via
  modular congruences... They have also carried out computations for curves of conductor up to 5500,
  which are listed in [17]." ([17] = Cremona–Mazur, verified in the published reference list.)
Verdict: **FOUND-COND** for 1862a1 (as F "1862A"), 2366e1 (as F "2366E"), 4396c1 (as F "4396C"),
4655c1 (as F "4655C"): published 2000 table data stating trivial ANALYTIC order of Š and rank 2 for
these optimal curves — explicitly conditional on BSD, explicitly based on an unchecked saturation
assumption, and saying nothing about the 3-primary GROUP Ш[3] unconditionally. It does NOT anticipate
a proof (or certified computation) of Ш(E5/Q)[3] = 0. The four remaining family curves (2666e1,
4123c1, 4123c2, 4355c1) do not appear in the fetched tables (their analytic Š is trivial per LMFDB
Ш_an ≈ 1 rounded, repo memo 17, so they would not be listed as E-curves; whether they appear as F's
elsewhere in the paper: not checked beyond label greps — "2666", "4123", "4355" not grepped; marked
UNKNOWN, low relevance since F-rows only arise for curves with nontrivial analytic Š nearby).
Note also: Cremona–Mazur's |X_E| values for the E-curves (e.g., 1862c1: 2; 2366d1: 3) are analytic
orders too — e.g., they imply analytic Š(2366d1) = 3 with "rational 3-torsion" on 2366d1 — again
BSD-conditional data about 2366d1 (not a sprint curve), recorded for completeness.

### 7.4 The 8 family curves individually (websearch, one query each, all 2026-12-27)
1. `"1862a1" elliptic curve Shafarevich-Tate 3-isogeny descent` → LMFDB curve page + isogeny class
   page (1862a: 2 curves, degree-3 isogeny — corroborates §4); uam.es growth9sage data row "1862a1
   [9][1,-9,27,25,-165,174,-46,-9,0,1]"; irrelevant noise. No Ш statement.
2. `"2366e1" elliptic curve Shafarevich-Tate group` → uam.es data rows ("2366d1 [9][...]", "2366d2
   [6][...]", "2366e1 [9][...]"); noise (hex colors, XRP ledgers). No Ш statement.
3. `"2666e1" elliptic curve Shafarevich-Tate group` → noise; uam.es. None.
4. `"4123c1" elliptic curve Shafarevich-Tate group` → noise only (label matches random hex strings).
   None.
5. `"4123c2" elliptic curve rank` → noise; uam.es. None.
6. `"4355c1" elliptic curve Shafarevich-Tate` → LMFDB page "Cremona label 4355c1 (LMFDB label
   4355.b1)" (label correspondence; no Š statement); Broadcom-chip noise. None.
7. `"4396c1" elliptic curve Shafarevich-Tate` → noise; uam.es. None.
8. `"4655c1" elliptic curve Shafarevich-Tate` → noise. None.
The uam.es table (`matematicas.uam.es/~enrique.gonzalez.jimenez/research/tables/algorithm/data/
growth9sage.000000-399999.txt`, range-fetched 0–3000 bytes) was identified via search: it is
**torsion-growth** data — González-Jiménez–Najman, "An algorithm for determining torsion growth of
elliptic curves" (arXiv:1904.07071; its algorithm page + LMFDB knowl dq.ec.source: "Torsion growth
data was computed by Enrique González Jiménez and Filip Najman"; directory listing itself 403). It is
NOT Š[3] data. Verdict for all 8: **NONE** (no published statement of Ш[3] = 0, Š = 1, or any
p-primary Ш fact for any family curve).

### 7.5 3-isogeny descent / rank-2 Š literature (family-level searches)
- Query `"3-isogeny descent" Shafarevich-Tate group rank 2 elliptic curves table` (2026-12-27) hits:
  - Groen–Top, "A parametrized set of explicit elements of Sha(E/Q)[3]", INTEGERS 22 (2022) #108
    (arXiv:2102.11737v2 abstract fetched §1 #15): CONSTRUCTS curves with elements of order 3 in Š via
    3-isogeny descent — the opposite direction; a curve with Ш[3] = 0 cannot be an example of their
    construction. Family curves not implicated (their examples are a parametrized family; full text
    NOT REACHED). Verdict: NONE (no conflict; method paper of the same tool the sprint uses).
  - Newton–Rouse, "Integers that are sums of two rational sixth powers" (arXiv:2101.09390v2 abstract
    fetched §1 #16): about x⁶+y⁶ = k; the "3-isogeny descent" table in the snippet belongs to their
    genus-3-curve machinery. Unrelated. Verdict: NONE.
  - Creutz, "Explicit Second p-Descent on Elliptic Curves" (PhD thesis, Canterbury; PDF link seen in
    search): method paper (second p-descent). Full text NOT REACHED. Verdict: NONE (no per-curve Š[3]
    table for the family surfaced).
  - Schaefer–Stoll, "How to do a p-descent on an elliptic curve" (Stoll's FTP copy fetched §1 #17:
    6-pp. June 2001 draft; published Trans. AMS 356 (2004) 1209–1231, full text NOT REACHED): the
    general p-descent method — abstract: "this provides a feasible algorithm for performing a full
    3-descent on an elliptic curve over Q"; "several worked examples are included". This is the method
    Miller's 3-descents use (his ref [37]/[46]). Method, not a family table. Verdict: NONE.
  - Cohen–Pazuki, "Elementary 3-descent with a 3-isogeny" (repo's earlier check: expository; examples
    y² = x³ + p²; none of the family conductors in the text) — not re-fetched this session; repo
    record stands.
- Query `Cremona tables elliptic curves Shafarevich-Tate group rank 2 computations` also surfaced:
  Wodzikowski, "Elliptic curves with large analytic order of the Tate-Shafarevich group" (specific
  other curves; analytic orders 2, 4, 8 — not the family); arXiv:1602.01894 "Databases of Elliptic
  Curves Ordered by Height and Distributions of Selmer Groups and Ranks" (statistical distributions,
  not per-curve proofs); Sage/Magma doc pages (numerical analytic Š from Cremona's tables). Verdict:
  NONE for proved family statements.
- Query `Robert Miller elliptic curve "rank two" Birch Swinnerton-Dyer Shafarevich-Tate 3` surfaced
  the 2026 rank-2 papers (abstracts/snippets fetched or seen 2026-12-27):
  - arXiv:2611.38422 "The p-primary Tate-Shafarevich groups of the rank-two CM elliptic curve
    y²=x³+39x for primes p<30000" — specific CM curve, not a family curve (repo's earlier memo already
    checked: "No (other curves)"; snippet re-confirms the curve is y²=x³+39x, rank 2, CM by Z[i]).
  - arXiv:2611.09192 "Elliptic units, derived Heegner classes and the p-adic BSD quotient of CM
    elliptic curves of rank two" — family y²=x³−Dx (D fourth-power-free), CM by Z[i]; p-adic BSD
    quotients in towers, not Ш[3] over Q for small-conductor curves.
  - arXiv:2611.29641 (Wan–Xiang–Xu; abstract fetched §1 #14): "BSD formula for elliptic curves over Q
    with complex multiplication and analytic rank one" — rank 1 + CM; out of scope twice over.
  - arXiv:2611.29541 "Rank-two twists of the Fermat cubic with 3-primary Tate–Shafarevich group
    (ℤ/3ℤ)^2m" — Fermat-cubic twists (repo's earlier memo: "No (other curves)").
  - **The family is disjoint from all CM papers**: §4 shows no family curve is CM (j non-integer).
    Verdict: NONE.
- Query `Gonzalez-Jimenez elliptic curves tables "growth" Shafarevich-Tate sage data conductor` also
  surfaced: "RANK JUMPS AND GROWTH OF SHAFAREVICH–TATE GROUPS FOR ELLIPTIC CURVES IN Z/pZ-EXTENSIONS"
  (J. Austral. Math. Soc./Cambridge; growth of Ш in cyclic degree-p extensions — a different topic;
  not a table of Ш[3] for our curves; full text NOT REACHED). Verdict: NONE.

### 7.6 Prior-family verdict
**No proved (or even BSD-conditional-on-saturation-free) statement of Ш[3] = 0, Š = 1, or any
p-primary Ш fact was found for any of the 8 family curves, in: Miller's three papers (2011, 2012,
2013), Cremona–Mazur 2000, Cremona's book/ecdata/large DB, Schaefer–Stoll, Stoll's p-descent papers,
Cohen–Pazuki, Groen–Top, the 2026 rank-2 CM/twist papers, per-curve web searches for all 8 labels, or
the family-level searches above.** The closest items are BSD-conditional analytic-order data
(Cremona–Mazur 2000 for 1862a1/2366e1/4396c1/4655c1; LMFDB Ш_an ≈ 1 rounded for all 8 — repo memo 17)
and the general observation that Magma's ThreeSelmerGroup/SelmerGroup would decide all three of the
repo's original curves routinely (repo evidence memo). Absence of evidence from these searches is NOT
proof of novelty: paywalled journals beyond the fetched items were not searched; MathSciNet proper was
not accessed (websearch only); Creutz's thesis and the 2026 papers' full texts were not read.

---

## 8. Citation paragraphs (ready to drop into the data note)

### 8.1 Miller 2011 (primary)

> Miller, R. L., "Proving the Birch and Swinnerton-Dyer conjecture for specific elliptic curves of
> analytic rank zero and one", LMS J. Comput. Math. 14 (2011) 327–350, doi:10.1112/S1461157011000180
> (arXiv:1010.2431v3). The published paper's main theorem restricts to analytic rank ≤ 1: Theorem 1.2
> (p. 328): "Suppose that E/Q is an elliptic curve of conductor N < 5000 and (analytic) rank at most
> one. If p is a prime such that E[p] is irreducible, then BSD(E, p) holds. If E[p] is reducible and
> the pair (E, p) is not one of the eleven pairs appearing in Table 10, then BSD(E, p) holds." The
> p = 3 case is Theorem 8.2 (p. 342): "If E/Q has conductor N < 5000 and ran(E) ⩽ 1, then BSD(E, 3) is
> true." The rank hypothesis appears in the published statement; it is absent from the corresponding
> arXiv v3 Theorem 7.2 (arXiv p. 16: "If E/Q has conductor N < 5000, then BSD(E, 3) is true."), but the
> published version's proof, the paper's scope sentence ("Throughout, E will denote an elliptic curve
> defined over Q of analytic rank zero or one.", p. 329), the abstract's count ("16714 of the 16725
> such curves", where 16725 = 7914 rank-0 + 8811 rank-1 isogeny classes with N < 5000, p. 342), and
> the explicit statement that "#X(Q, E)an is not even known to be a rational number for a single curve
> such that ran(E/Q) > 1" (p. 328) — part (iii) of the paper's own Definition 1.1 (p. 327) — all
> confirm that the proved scope is analytic rank ≤ 1. For the 589 rank-2 isogeny classes with N < 5000
> the paper records only that "Every rank-two curve in this range has #X(Q, E)an ≈ 1.000000" (p. 342)
> — an approximate numerical value — and proves nothing. The label "1862" occurs nowhere in either
> version (verified by text search of the fetched arXiv v3 and published PDFs, 2026-12-27); 1862a1 is
> not among the 31 curves of published Table 2 (all of rank 0, independently verified with PARI 2.19.1
> + Cremona elldata on 2026-12-27), and 1862a1 has rank 2 (same source). Consequently our conditional
> result Ш(1862a1/Q)[3] = 0 is not anticipated by Miller 2011. [Uncertainty: the arXiv v3 statement of
> Thm 7.2 lacks the rank clause; we treat the published version as authoritative (peer-reviewed; its
> proof machinery — Thms 4.4, 5.1–5.4, Stein–Wuthrich — is rank ≤ 1 throughout). No erratum explaining
> the preprint→published change was located (NOT REACHED); the difference is documented here solely by
> comparison of the two fetched texts.]

### 8.2 Cremona–Mazur 2000 (supplementary, for the same data note)

> Cremona, J. E., Mazur, B., "Visualizing elements in the Shafarevich-Tate group", Experiment. Math. 9
> (2000) no. 1, 13–28 (fetched PDF, 2026-12-27). Their Tables 1–2 list, for all optimal curves of
> conductor N ≤ 5500 with nontrivial analytic Š, "explanatory" congruent curves F; four F-entries
> involve our family: 1862A (= 1862a1, the Γ₀(N)-optimal curve of class 1862a, per LMFDB), 2366E
> (= 2366e1), 4396C (= 4396c1), 4655C (= 4655c1), each described as having "trivial X but Mordell-Weil
> rank 2" (p. 14). This data is explicitly conditional: "The values of the orders of X ... are in all
> cases the so-called 'analytic order' of X ... hence this data ... should be taken as conditional on
> this conjecture. Let us therefore officially assume the truth of the Birch and Swinnerton-Dyer
> conjecture for the rest of this article" (p. 13), and "for optimal curves of positive rank r, our
> claim that the analytic order of X is trivial is based upon the assumption that the r independent
> points we have ... do generate the full Mordell-Weil group modulo torsion ... We have only checked
> this in some cases" (p. 14). It therefore states BSD-conditional analytic-order data (Š_an = 1) for
> four family curves, not a proof or certified computation of Ш[3] = 0; our conditional Ш(E5/Q)[3] = 0
> result remains distinct in kind and status. [Uncertainty: whether the four remaining family curves
> (2666e1, 4123c1, 4123c2, 4355c1) appear anywhere in the paper as F-entries was not exhaustively
> checked beyond the tables and label greps; Miller's own paper cites Cremona–Mazur as "computations"
> (published p. 340).]

---

## 9. Integrity notes

- No quote in this memo is invented: every quotation is from `miller.txt` (arXiv:1010.2431v3 PDF),
  `miller_pub.txt` (published LMS PDF), `cremona_mazur.txt` (Cremona–Mazur PDF), or the fetched
  abstract pages, all logged in §1 with URL and access time. Page numbers: arXiv printed pages 1–25;
  journal pages 327–350 (PDF page n = 326 + n); Cremona–Mazur printed pages 1–23 of the fetched PDF
  (journal pagination 13–28 per the reference list entry).
- The repo's earlier evidence memo quoted arXiv v3 accurately (Thm 7.2 statement, "3-descent
  suffices", the 589 count — all verified verbatim here). The "Ambiguous; not resolved" flag arose from
  a genuine preprint→published difference, not from a repo error. Nothing previously alleged as
  fabricated is re-alleged here; the only tool anomaly found is PARI `ellj` failing on valid input in
  this build (worked around exactly, cross-validated against LMFDB for E5).
- NOT REACHED / not done (honest gaps): MathOverflow 150065 (403); uam.es directory listing (403);
  full texts of Miller–Stoll, Creutz–Miller, Creutz's thesis, Schaefer–Stoll (published), Groen–Top,
  the 2026 papers (abstracts/snippets only); MathSciNet proper (websearch only); whether an arXiv
  erratum/annotation for 1010.2431 exists; ecdata repository files inspected individually (site
  description only); whether 2666e1/4123c1/4123c2/4355c1 appear in Cremona–Mazur's tables beyond the
  greps done.
- BSD remains OPEN. No #Sha claim is made anywhere in this memo. The sprint's Ш(E5/Q)[3] = 0 result
  remains CONDITIONAL pending external review; this memo removes one specific prior-art threat
  (Miller 2011) and sharpens another (Cremona–Mazur 2000 is BSD-conditional data, not a proof).

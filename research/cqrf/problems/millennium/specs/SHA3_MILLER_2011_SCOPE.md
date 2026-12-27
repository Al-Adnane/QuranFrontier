# Miller 2011: what it covers for the Sha[3] family note (2026-12-27)

Owner: agent B (literature and outreach). Status: draft for the owner. Nothing sent. BSD remains OPEN.

Source read in full for the relevant parts: R. L. Miller, "Proving the Birch and Swinnerton-Dyer conjecture for specific elliptic curves of analytic rank zero and one", LMS J. Comput. Math. 14 (2011) 327-350, arXiv 1010.2431v3 (21 Dec 2011). Text extracted with pdftotext from the arXiv PDF (session scratchpad `papers/1010.2431.txt`). **All page numbers below are arXiv v3 page numbers, not journal pagination.** Parts read: abstract, Section 1 (incl. Definition 1.1, Theorem 1.2), all of Section 7 (Theorems 7.1, 7.2 with proof, Tables 1-2, Theorems 7.4, 7.5, 7.7), Section 8 and Table 9.

## Conflict with the current wording elsewhere (for the owner; not resolved silently)

`evidence/sha3_family_2026-12-27/FAMILY_RESULT.md` (owned by another agent) says "The paper does not say whether its 3-descents were also run on rank-2 curves below 5000" and concludes the family is "not covered as stated". Section 8 of the paper, which that reading did not use, gives indirect evidence that rank-2 curves *were* inside the pool to which Theorem 7.2 was applied at p = 3 (see (b) below). This memo's verdict is more cautious about priority than FAMILY_RESULT.md for the 8 curves below conductor 5000. FAMILY_RESULT.md's Miller sentence, and the corresponding line in `m0_novelty_check_2026-12-27.md`, should be updated to match once the owner accepts this reading.

## Verdict paragraph for the note (drop-in text)

> Miller [Mil11, Theorem 7.2] states that BSD(E,3) holds for every elliptic curve over Q of conductor N < 5000, with no rank hypothesis. Here BSD(E,3) is his Definition 1.1, which includes the rationality of the analytic order of Sha. Miller notes that this is not known for any curve of analytic rank > 1, so at rank 2 the statement cannot be established as literally formulated. His main theorem (Theorem 1.2) and his count of 16,725 curves are restricted to analytic rank at most 1. However, the proof of Theorem 7.2 ("a 3-descent suffices" when ord_3 of the analytic Sha is 0) does not exclude rank 2. Section 8 then dismisses all reducible pairs with p < 5 by appeal to the earlier sections, and the pairs it handles explicitly include two rank-2 curves. We therefore read [Mil11] as having very probably established Sha(E)[3] = 0, by 3-descent, for the rank-2 curves of conductor below 5000, although no per-curve record is published. Accordingly we claim no priority for the 8 curves of our family with N < 5000 (1862a1, 2366e1, 2666e1, 4123c1, 4123c2, 4355c1, 4396c1, 4655c1) and regard our computation for them as an independent reproduction. The remaining 3,819 curves (5,000 <= N < 500,000) lie outside the range of [Mil11]. We found no other source covering them (Section X).

The wording is true whatever Miller would answer: if he did not run the rank-2 cases, the reproduction is simply a first record; if he did, no priority is claimed.

## Answers to the four questions, with quotes

Every quote below was checked verbatim against the extracted text. In the extracted text, "X" stands for Sha.

**(a) Does Theorem 7.2's hypothesis include an analytic rank restriction?**
Not explicitly. The statement is "If E/Q has conductor N < 5000, then BSD(E, 3) is true." (Sec. 7, p. 16). A restriction enters only indirectly, in three places:
- Definition 1.1(3) (p. 2) makes BSD(E,p) include "The real number #X(Q, E)an is rational."
- The introduction (p. 1) says this quantity is "not even known to be a rational number for a single curve" of analytic rank > 1.
- Theorem 1.2 (p. 2), the theorem Section 7 is said to prove, begins "Suppose E/Q is an elliptic curve of (analytic) rank at most 1". The abstract's count "16714 of the 16725 such curves of conductor less than 5000" equals 7914 + 8811, the numbers of rank-0 and rank-1 classes.

So, read literally with Definition 1.1, Theorem 7.2 at rank 2 asserts something that cannot be proved by these methods: clause (3) is open. Confidence: high.

**(b) Does the proof of 7.2 treat rank-2 curves?**
Not by name. Three passages bear on the question:
- Section 7 opens (p. 16): "There are 7914 of rank 0, 8811 of rank 1, 589 of rank 2". It adds: "Every rank 2 curve in this range has #X(Q, E)an = 1."
- The proof of 7.2 begins: "For optimal curves where ord3 (#X(Q, E)an ) is trivial, a 3-descent suffices." All the exceptional curves (Table 1, 31 optimal curves with ord_3 = 2) are dealt with separately. Taken literally, the first sentence covers every optimal curve with trivial 3-part, which includes all 589 rank-2 optimal curves.
- Section 8 (p. 22) treats optimal curves with E[p] reducible, with no rank restriction. It says: "If p < 5 or E is a rank 0 curve with complex multiplication", then "results of the previous sections show that BSD(E, p) is true." Later, among the leftover pairs: "There are also two cases with rank 2," namely (2601l, 5) and (3328d, 5). Then: "Of the 122 rank 0 and 1 cases remaining," (124 - 2 = 122).

So rank-2 curves were in the pool when p < 5 was dismissed by reference to Theorems 7.1 and 7.2. Our 8 curves all have a rational 3-torsion point, so E[3] is reducible, and this applies to them. What the paper does with rank 2 is therefore to include it silently under "a 3-descent suffices". It publishes no list of rank-2 descents and does not comment on clause (3). Section 7's heading says "irreducible mod-p representations", but Section 8 relies on Theorem 7.2 for reducible p = 3 anyway. Confidence that the 3-descents were actually run on the rank-2 curves: moderate (inferred from the bookkeeping, not stated).

**(c) For p = 3 and a rank-2 curve, what does the method establish?**
If the 3-descent was run, with the rank known to be 2 (from Cremona's tables or a 2-descent; Miller cites [12] for the rank conjecture below conductor 130,000), then dim Sel^3 = 2 + dim E(Q)[3] gives Sha(E)[3] = 0. Since a group with no element of order 3 has trivial 3-primary part, this is the same as Sha(E)(3^inf) = 0, which also gives clause (2) of Definition 1.1 and clause (4) in the sense ord_3 = 0 = ord_3 of the (numerically computed) analytic Sha. It does **not** give clause (3), the rationality of the analytic Sha, so it does not give BSD(E,3) as Miller defines it. It is the same mathematical content as our claim for E itself: Sha(E)[3] = 0. Non-optimal curves are reached by isogeny invariance (p. 2: "by isogeny invariance of BSD(E, p) [6], focus on optimal curves", citing Cassels).

**(d) Which of our 8 curves below 5000 would be covered?**
Family curves with N < 5000, from `evidence/sha3_family_2026-12-27/family_list.tsv` (8 of 3,827; checked by script): 1862a1, 2366e1, 2666e1, 4123c1, 4123c2, 4355c1, 4396c1, 4655c1. All have rank 2 and a 3-torsion point.
- None appears in Table 1 (p. 17). Table 1 lists 2366**d**1, which is a different isogeny class from our 2366e1. So all 8 fall under the first sentence of the proof, "a 3-descent suffices".
- Under Cremona's convention, the curve numbered 1 in a class is the optimal one (the single known exception, class 990h, is not ours). That covers 1862a1, 2366e1, 2666e1, 4123c1, 4355c1, 4396c1 and 4655c1. 4123c2 is not optimal and is reached only through the isogeny-invariance step. Optimality was not re-verified by computation here.
- Reading: all 8 are within the scope Miller claims and probably within what he computed. Treat them as reproduced, not new. The other 3,819 family curves have N >= 5000 and are outside the paper.

## Overall confidence
- The literal scope ((a)): high.
- That rank-2 curves below 5000 were actually 3-descended ((b)): moderate.
- That the note's paragraph above is safe either way: high, because it claims no priority below 5000.

## Do we need to email Miller?
It is useful but **does not block the note**: the paragraph above is true whatever the answer. Send only if the owner wants the priority question settled before arXiv. Fallback contact: Michael Stoll, Miller's coauthor on the follow-up (Miller and Stoll, "Explicit isogeny descent on elliptic curves", arXiv 1010.3334). Miller's current affiliation and address were not looked up. Find them only after the owner approves contact.

### Draft email (not sent; for owner approval)

> Subject: Question on Theorem 7.2 of your LMS JCM 2011 paper (rank 2, p = 3)
>
> Dear Dr Miller,
>
> I am preparing a short computational note on 3-isogeny descent for the rank-2 and rank-3 curves in Cremona's tables with a rational 3-torsion point. I would like to cite your paper "Proving the Birch and Swinnerton-Dyer conjecture for specific elliptic curves of analytic rank zero and one" accurately.
>
> One precise question. In the proof of Theorem 7.2 (arXiv v3, p. 16), "a 3-descent suffices" for optimal curves with trivial 3-part of analytic Sha. Section 8 also lists two rank-2 pairs. Were the 3-descents also run on the 589 rank-2 isogeny classes of conductor below 5000, giving Sha(E)[3] = 0 for each? Eight of our curves (for example 1862a1 and 4123c1) lie in that range. I would credit them to you if so.
>
> Thank you for your time.
>
> With best regards,
> [the author]

## Later work citing 1010.2431 (search for rank 2 at p = 3)

Method:
- arXiv API (export.arxiv.org): author and full-text-field queries for Miller, and title/abstract queries combining "Birch and Swinnerton-Dyer" with rank two.
- OpenAlex `cites:` filter on the paper (work W2964273093; 35 citations reported, 32 citing records listed).
- Semantic Scholar returned HTTP 429 (not used).

The arXiv author query under-returns: it did not even return 1010.2431 or 1010.3334. So this search is **limited**, and "no later Miller paper" is not established. It only means none was found.

Findings:
- Later Miller papers found: Creutz and Miller, J. Algebra 372 (2012), arXiv 1105.4018 (rank 0 or 1, p = 5, 7), and Miller and Stoll (2012), arXiv 1010.3334 (l-isogenies with l > 3). Neither treats rank 2 at p = 3.
- Citing works (OpenAlex), abstracts scanned for "rank 2/two", "3-descent", "3-isogeny", "p = 3":
  - Refereed: none extends Miller's verification to rank 2 at p = 3. Kriz and Li (2019, Goldfeld's conjecture for curves with a 3-isogeny) is about quadratic twists of analytic rank 0 and 1. Keller and Stoll (2025) is about abelian surfaces.
  - 2026 Zenodo records (not refereed): Fugsukjit, "full BSD formula for ... rank at most one and conductor 5000-9999", is rank <= 1. Burke, "Exact Shafarevich-Tate Orders from Open Tools", mentions rank-two only in the part of the abstract read. Its full abstract could not be retrieved (OpenAlex HTTP 429), so it is **not fully checked**.
- Not checked: Miller's PhD thesis (University of Washington, if recalled correctly; not located), and journals not indexed by these APIs.

### New related work to cite (not in the m0 table)
A. Weiss and D. Zou, "Experiments on 3-isogeny Selmer groups of elliptic curves with a 3-torsion point", arXiv 2609.31330 (25 Sep 2026). For E_{A,B}: y^2 + Axy + By = x^3 **with good reduction at 3**, they build an explicit matrix over F_3 whose kernel gives the dual 3-isogeny Selmer group. They compute it for billions of curves and conjecture a random-matrix distribution. From the abstract and introduction, they make no per-curve claim that Sha[3] = 0 at known rank, and the good-reduction-at-3 hypothesis excludes our additive-at-3 strata. It does not pre-empt the family claim, but the note must cite it, and agent C should add it to the bibliography and the related-work paragraph. The m0 novelty table should gain this row.

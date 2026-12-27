# Sha[3] family note: reviewers, review request, venues, arXiv checklist (2026-12-27)

Owner: agent B. Status: drafts for the owner's decision (Week 4 to 5 of the plan). Nothing has been sent, posted or submitted. No contact details are recorded beyond public homepages. BSD remains OPEN.

## (i) Candidate external reviewers

Each paper was verified through the arXiv API (export.arxiv.org) on 2026-12-27. Homepages were fetched by script: "verified" means the page loaded and carries the person's name.

| # | Name | Public reason (verified paper) | Homepage |
|---|---|---|---|
| 1 | Tom Fisher (Cambridge, DPMMS) | M. van Beek and T. Fisher, "Computing the Cassels-Tate pairing on 3-isogeny Selmer groups via cubic norm equations", arXiv 1711.02432 (2017). Exactly our Selmer groups. Also coauthor of the Explicit n-descent series. | https://www.dpmms.cam.ac.uk/~taf1000/ (verified) |
| 2 | Ariel Weiss (Trinity College, Hartford, per the paper) | A. Weiss and D. Zou, "Experiments on 3-isogeny Selmer groups of elliptic curves with a 3-torsion point", arXiv 2609.31330 (2026). Our family's setting, at scale (good reduction at 3). | not verified (no homepage found; a Google Sites page under that name was unrelated and is excluded) |
| 3 | Michael Stoll (Bayreuth) | R. L. Miller and M. Stoll, "Explicit isogeny descent on elliptic curves", arXiv 1010.3334; J. Cremona, T. Fisher, M. Stoll, "Minimisation and reduction of 2-, 3- and 4-coverings of elliptic curves", arXiv 0908.1741 (2009). Also the natural fallback for the Miller question. | https://www.mathe2.uni-bayreuth.de/stoll/ (verified) |
| 4 | John Cremona (Warwick) | Source of the tables our family is drawn from (ecdata, allbigsha); coauthor of arXiv 0908.1741 (2009). Best placed to judge the rank and table provenance. | https://johncremona.github.io/ (verified) |
| 5 | Brendan Creutz (Canterbury) | B. Creutz, "Second p descents on elliptic curves", Math. Comp. 83 (2014), arXiv 1209.3085; with R. L. Miller, arXiv 1105.4018 (2011). | not verified (the department server returned HTTP 503) |
| 6 (optional) | Ari Shnidman | M. Bhargava, Z. Klagsbrun, R. J. Lemke Oliver, A. Shnidman, "Three-isogeny Selmer groups and ranks of abelian varieties in quadratic twist families over a number field", Duke Math. J. 168 (2019), arXiv 1709.09790; also Bhargava, Elkies, Shnidman, arXiv 1610.05759 (2016), where the Tamagawa ratio controls the 3-isogeny Selmer average. | not verified |

Recommendation (judgement): ask 2 or 3 people. Fisher covers the local-image formula and the exact-sequence step. Weiss is closest in setting. Stoll covers novelty relative to Miller and can also answer the Miller question. Cremona is a good fourth if the table-provenance questions remain.

## (ii) Review-request email (template; 150 words max; not sent)

> Subject: Request for a short technical check: Sha[3] = 0 for rank >= 2 curves with 3-torsion, N < 500,000
>
> Dear [name],
>
> I have written a short computational note (attached, [n] pages, with a one-command reproduction). For all 3,827 curves in Cremona's tables with conductor below 500,000, rank at least 2 and a rational 3-torsion point, the 3-isogeny descent leaves no excess. This gives Sha(E)[3] = Sha(E/<T>)[3] = 0, conditional on the cited local formula and machine computations. It does not claim BSD or finiteness of Sha.
>
> Given your work on [their paper], may I ask one question?
>
> Is there a fatal gap in the local-image formula, the exact-sequence step, or the novelty statement?
>
> A one-line answer would already help. Thank you.
>
> With best regards,
> [the author]

Rule: keep this request separate from any arXiv endorsement request (see (iv)).

## (iii) Venue comparison

Verification status: the AMS, Taylor and Francis and Springer pages refused automated fetches (HTTP 403/503), and OpenAlex and DOAJ lookups were rate-limited or returned nothing. Cells marked "not verified" must be checked by hand before submission. They are not filled from memory.

| Venue | Fit (judgement) | Typical length | Open access | Notes |
|---|---|---|---|---|
| Mathematics of Computation (AMS) | Good topic fit (computational number theory), but a harder sell: the method is standard and the contribution is a reproducible family computation | not verified | not verified | Most prestigious option; expect the referee to weigh novelty heavily |
| Experimental Mathematics (Taylor and Francis) | Strong fit: a systematic machine computation with calibration controls and explicit limitations | not verified | not verified | Suits the "boringly exact" framing |
| Research in Number Theory (Springer) | Good fit: publishes computational number theory | not verified | not verified (believed fully open access with an article fee; check) | Check the fee and any waiver |
| Journal de Théorie des Nombres de Bordeaux (Centre Mersenne) | Moderate fit: number theory generally, fewer pure computation papers | not verified | Hosted by Centre Mersenne (verified: the site loads under centre-mersenne.org); fee model not verified | French/English |
| LMS J. Comput. Math. | **Not possible** | (Miller 2011 there was 24 pp., 327-350) | n/a | **Ceased publication; final volume 20 (2017)** (verified on the Cambridge Core journal page). The owner's plan still lists it and should be corrected. |

Recommendation (judgement): **Experimental Mathematics** first, **Research in Number Theory** as fallback. Use Math. Comp. only if the external reviewers think the local analysis at 3 (41 types, Tamagawa ratio against scaling term) is of independent interest.

## (iv) arXiv checklist

Sources: info.arxiv.org help pages (endorsement, ancillary files, licence, moderation), fetched 2026-12-27.

1. **Category**: math.NT primary. A cross-list such as math.AG is optional and not needed.
2. **Endorsement (first-time submitter)**: arXiv requires users "be endorsed before submitting their first paper". An account may be endorsed automatically only if it has claimed ownership of a co-authored paper **and** uses an institutional email meeting arXiv's criteria. Even then some accounts "will still require personal endorsement". Otherwise:
   - start a submission in math.NT to get the endorsement-request email;
   - send that email to one qualified endorser, ideally someone who knows the author or the subject;
   - endorsers are found via "Which authors of this paper are endorsers?" on abstract pages.

   arXiv says it is inappropriate to email many potential endorsers at once. Endorsement is not peer review. Keep this request separate from the review request in (ii).
3. **Licence**: the choice is irrevocable per version. Options include CC BY 4.0 and the arXiv perpetual non-exclusive licence 1.0. Recommendation (judgement): the arXiv non-exclusive licence keeps every journal option open. Choose CC BY 4.0 only if the target journal's policy allows it; check before submitting.
4. **Ancillary files (data and code)**: supported only for TeX/LaTeX source submissions, not PDF-only. Place them in `anc/` at the root of the upload tarball. They are fixed per version, and their full text is not indexed. Suggested contents:
   - `family_list.tsv` and `results.jsonl` (or a compressed copy);
   - `summary.txt`;
   - the SHA256SUMS files;
   - the descent and reproduction scripts.

   The tagged repository snapshot (for example on Zenodo) remains the main reproduction entry point.
5. **Generative-AI disclosure**: arXiv's moderation policy requires authors to report significant use of sophisticated tools, "in particular text-to-text generative AI", consistent with methodology standards. Authors take full responsibility for all content. This work was largely produced with AI agents, so the note needs an explicit methodology or acknowledgement statement. The chosen journal's AI policy needs the same check (not yet done).
6. **Before upload**: run the number audit (every number in the prose matched to a JSON field and hash). Make sure no active document carries a stale claim. Cite Miller 2011 using the published-version resolution in `research_notes/bsd_10_agents/22_miller_2011_resolution.md` / paper §2 (published Theorem 8.2 restricts to ran <= 1; the arXiv v3 no-rank-clause reading is superseded), and cite Weiss and Zou (arXiv 2609.31330) using the full-text paragraph in T-010 (`research/ops/outbox/T-010.md`).

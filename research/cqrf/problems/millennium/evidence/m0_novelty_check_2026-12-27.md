# M0 novelty check (2026-12-27)

**[RETRACTED 2026-12-27: the "fabricated" finding below is wrong. Sage 10.9 is installed off PATH; timed reruns reproduced every output exactly (`research/cqrf/problems/millennium/evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`). The files are restored at `evidence/sage_crosscheck_2026-12-27/`; the quarantine folder no longer exists. Caveat that stands: mwrank saturation is numerical, not interval-certified.]**

> **Post-family update (2026-12-27):** this memo predates the completed 3-isogeny
> family run (3,827 curves; `sha3_family_2026-12-27/`). Its "only E5 candidate"
> verdict is superseded. See `bsd_novelty_assessment_update_2026-12-27.md` for
> the current verdict and provenance limits. [Corrected post-retraction 2026-12-27:
> the Sage cross-check was NOT quarantined — the fabrication allegation was a false
> positive, retracted; Sage 10.9 is installed off PATH and timed reruns reproduced
> the outputs byte-identically (`sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`).
> The restored cross-check remains a floating-point check, not an interval
> certificate; the `p3_check` is a genuine, rerun-verified software cross-check.]

Method: PARI/GP 2.19.1 `ellidentify(E)` against the local Cremona database (`elldata`, installed at `/opt/homebrew/share/pari/elldata`). Offline; no web lookup. Script: session scratchpad `m0.gp`, `m0reg2.gp`.

## Result: every curve is in Cremona's database, with generators

| Our name | Conductor | Cremona label | Tabulated generators |
|---|---|---|---|
| E1 y^2=x^3-16x+1 | 65428 | 65428d1 | (0,1), (-2,5), (4,1) |
| E2 y^2=x^3-13x+4 | 66848 | 66848j1 | (-1,4), (-3,4), (0,2) |
| E3 y^2=x^3+14x+1 | 88024 | 88024a1 | (0,1), (1,4), (4,11) |
| E4 y^2=x^3+19x+16 | 274784 | 274784a1 | (1,6), (3,10), (9/4,67/8) |
| E5 y^2-7xy+7y=x^3 | 1862 | 1862a1 (model [1,0,1,-75,242]; change of variables [1,-4,4,-17]) | (5,-4), (6,1) |
| second batch | 201042 | 201042o1 | (34,-14), (31,19), (35,-21) |
| second batch | 308691 | 308691b1 | (-3,34), (15,100), (21,133) |

## Regulator comparison (40 digits)

For E1–E4, the regulator of our generators equals the regulator of Cremona's tabulated generators, ratio 1.000… to 40 digits:
- 65428d1: 0.9309569259110690606551213699557806415061
- 66848j1: 1.360700467065147042122714744465108114089
- 88024a1: 1.981638427024949082455673380094847904281
- 274784a1: 4.566550034920585117226869071876112578856

So our bases span the same lattice as the tabulated ones.

## Reading

- The Mordell–Weil bases and regulators that M1 targets are already in Cremona's tables. Cremona's generators are produced by mwrank, which saturates them; to my knowledge that saturation is proved, but I have not checked the method documentation here (UNKNOWN in detail).
- So M1 would be an independent certified reproduction, not a new result.
- Not checked here: whether the tables (or LMFDB) record the analytic rank 3 as rigorously proved or only computed numerically, and whether Ш[3] for 1862a1 is recorded as proved. Both need the table documentation or LMFDB (UNKNOWN).
- BSD remains OPEN.

## LMFDB check (2026-12-27, web, via fetch agents; values partly from model-extracted page summaries)

Curve pages (all seven loaded): rank, analytic rank, generators and regulators match the Cremona data above. LMFDB labels: 65428.a1, 66848.a1, 88024.a1, 274784.a1, 1862.a1, 201042.a2, 308691.b2. Analytic Sha shown as 1 (rounded) for all seven. No curve page says Sha[3] or any p-primary part is proved.

Reliability page (https://www.lmfdb.org/EllipticCurve/Q/Reliability, read in full by the agent):
- Analytic rank "is computed using modular symbols and is rigorous for r_an<=3 and conductor N<=500000". All seven conductors are below 500000, so LMFDB already describes analytic rank 3 (and 2 for 1862a1) as rigorous for these curves.
- For r_an >= 2, "the Mordell-Weil rank and generators are obtained from mwrank"; the page does not say whether that is proved.
- Analytic Sha at positive rank "was computed approximately and rounded"; for rank > 1 it is not known to be rational.
- Heights, regulator, real period and L-value: "currently we do not guarantee the precision".
- Sha[p] / p-primary parts: not addressed. The Source page was blocked by a captcha (not read).

## Consequences
- Certified analytic rank 3 for E1-E4: already described as rigorous by LMFDB (modular symbols). Our Arb contour enclosure is an independent second method, not a new result.
- Exact bases/regulators (M1): tabulated via mwrank; LMFDB does not guarantee the precision of heights/regulators. An interval-certified regulator would be a modest reproducibility contribution, not new mathematics.
- Sha(1862a1)[3] = 0 via 3-isogeny descent (M4): not stated as proved on LMFDB. Still UNKNOWN whether it is proved elsewhere (literature, Cremona's own Sha tables for rank 2). Possibly the only item that is not already on record.

## Literature check for Sha(1862a1)[3] (2026-12-27, web fetch agent)

- Searched arXiv and the web for "1862a1" / "1862.a1" with Sha, 3-descent, 3-isogeny descent. No published statement found that Sha(1862a1)[3] = 0 or that Sha(1862a1) = 1.
- Found only general methods papers (3-descent, Sha[p] computations for other specific curves); none mention 1862a1.
- Not reached in this pass: LMFDB (captcha on this run; the earlier curve-page read showed no proved Sha[p] statement), Cremona's ecdata files (they record analytic Sha, which is not a proof of Sha[3]), and paywalled journals.
- Reading: no record found. This is absence of evidence from a limited search, not proof that the result is new.

## Wider novelty search for the Sha[3] results (2026-12-27)

Sources found through the arXiv API and read (PDFs in session scratchpad `papers/`, text extracted with pdftotext):

| Source | Scope stated | Covers our curves? |
|---|---|---|
| R. L. Miller, "Proving the BSD conjecture for specific elliptic curves of analytic rank zero and one", LMS J. Comput. Math. 14 (2011) 327-350, arXiv 1010.2431 | Title, abstract and Thm 1.2: rank <= 1, N < 5000. But Section 7 states "Theorem 7.2. If E/Q has conductor N < 5000, then BSD(E, 3) is true", proof: "For optimal curves where ord3(#Sha_an) is trivial, a 3-descent suffices." The same section counts 589 rank-2 isogeny classes in the range. | **1862a1: possibly.** The statement of Thm 7.2 has no rank restriction, and a 3-descent on 1862a1 would give Sha[3] = 0. But BSD(E,3) as defined (Def. 1.1) includes "#Sha_an is rational", which is not known at rank 2, so the paper's scope is most likely rank <= 1. Ambiguous; not resolved. 201042o1, 308691b1: no (N > 5000). |
| B. Creutz and R. L. Miller, "Second isogeny descents and the BSD conjectural formula", J. Algebra 372 (2012) 673-701, arXiv 1105.4018 | rank 0 or 1, N < 5000, p = 5, 7 | No |
| R. L. Miller and M. Stoll, "Explicit isogeny descent on elliptic curves", arXiv 1010.3334 | l-isogeny with l > 3, small conductor examples | No (l = 3 excluded) |
| H. Cohen and F. Pazuki, "Elementary 3-descent with a 3-isogeny", Acta Arith. 140.4 (2009) 369-404, arXiv 0903.4963 | Expository method; rank estimates; examples y^2 = x^3 + p^2 | No (none of our conductors appear in the text) |
| Cremona, Fisher, O'Neil, Simon, Stoll, "Explicit n-descent I-III" (III: Math. Comp. 84 (2015)) | Algorithms, implemented in Magma | Method only; no tables of our curves found |
| Stein–Wuthrich (Math. Comp. 2013; not on arXiv), as implemented in Sage 10.9 `sha().p_primary_bound` | For p = 3: good ordinary or split multiplicative reduction at 3 and rank 0; Sage also requires p >= 5 in this code path | No: run on our curves, it refuses (1862a1: "p (=3) must be at least 5"; 201042o1, 308691b1: "has to have semi-stable reduction at p") [Provenance note, RETRACTED 2026-12-27: an intermediate correction called this quote fabricated; that claim was a FALSE POSITIVE and is retracted — the probe is a real Sage run (`sage_rerun_2026-12-27/sha_bound/run.log`: genuine docstring conditions + logged ValueError refusal; Sage is installed at `~/Applications/SageMath-10-9.app/...`, not on PATH). The scope conclusion stands either way: the method's hypotheses exclude our curves (additive at 3, rank >= 2). See memo 19 retraction section.] |
| Balakrishnan–Müller–Stein, arXiv 1210.2739 | p-adic BSD for abelian varieties, good ordinary p | No |
| Recent arXiv (2026) rank-two Sha papers (2609.08431, 2611.29541, 2611.38422) | Specific CM curves / Fermat cubic twists | No (other curves) |
| LMFDB knowls (analytic Sha, Completeness, Reliability, Source) | No proved Sha[p] data at rank >= 2 | No |

### Verdict

- **201042o1 and 308691b1 (rank 3): no prior proof of Sha[3] = 0 found** in the sources checked. Their reduction at 3 is additive, which also puts them outside the Stein–Wuthrich method.
- **1862a1 (rank 2): possibly covered** by Miller 2011, Theorem 7.2, whose statement covers all conductors below 5000 and whose proof uses a 3-descent; the paper's overall scope is rank <= 1. Treat our 1862a1 result as an independent verification, not a new result, unless the author or a specialist confirms rank 2 was excluded. [SUPERSEDED 2026-12-27: by Definition 1.1, Theorem 7.2 as stated cannot cover rank 2 (BSD(E,3) requires #Sha_an rational); whether the 3-descents were run on rank-2 curves below 5000 is open. See bsd_novelty_assessment_update_2026-12-27.md, fact-check item 4, and SHA3_NOTE_README.md.] (Miller-scope resolution: PENDING memo 22, Q1.)
- Not checked: journals not on arXiv, unpublished Magma runs, Cremona's private data. The method is standard (Magma's ThreeSelmerGroup would decide all three curves).

> **Correction to the pointer at the top (2026-12-27):** the Sage cross-check was not fabricated; Sage 10.9 is installed off PATH and fresh reruns reproduced its outputs exactly (`sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`). The quoted `p_primary_bound(3)` refusals are genuine Sage output.


**[CORRECTION 2026-12-27, Miller 2011] The reading above is superseded.** Section 8 of Miller (arXiv 1010.2431v3, p. 22) treats every optimal curve of conductor < 5000 with no rank restriction, and states that for p < 5 "results of the previous sections show that BSD(E, p) is true"; rank-2 cases are singled out only among the remaining p = 5 pairs. So Miller very probably established the 3-part for our 8 family curves below 5000 (4123c2 through isogeny invariance), though no per-curve record is published. The note claims no priority for these 8 curves and presents them as a reproduction. The other 3,819 curves (5,000 <= N < 500,000) lie outside Miller's range. Details and quotes: `specs/SHA3_MILLER_2011_SCOPE.md`.

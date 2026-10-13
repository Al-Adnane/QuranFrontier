#!/usr/bin/env python3
"""Fifth tranche of the PA-xx portfolio: PA-26 through PA-30.
Imported by _builder.py. Same spec(...) shape as the other tranches.
"""
from __future__ import annotations

from _spec import spec  # noqa: F401  (single spec factory for the family)


# ===========================================================================
#  PA-26 -- Bayesian Hadith Authentication
# ===========================================================================
PA26 = spec(
    num="PA-26",
    slug="bayesian-hadith-authentication",
    title="BAYESIAN HADITH AUTHENTICATION WITH COLLECTION-PRIOR KNOWLEDGE",
    tagline="Collection-aware Bayesian model combining narrator chain strength, corroboration, and textual consistency",
    field=("This disclosure relates to probabilistic hadith authentication, and more particularly to a Bayesian model that combines narrator chain reliability, corroborating chains, and textual consistency with collection-specific priors to produce a posterior probability of authenticity."),
    background=[
        "Hadith authentication traditionally relies on manual isnad analysis by scholars, evaluating each narrator's 'adalah (moral uprightness) and dabt (precision). This process is time-consuming, inconsistent across jurists, and does not scale to large collections.",
        "Computational approaches exist but often treat authenticity as a binary classification without calibrated probability outputs. They also frequently ignore the evidentiary weight of the collection itself (e.g., Sahih al-Bukhari hadiths carry different a priori weight than Sunan Ibn Majah).",
        "A further deficiency: existing models do not jointly model narrator chain strength, corroboration from multiple chains, and textual consistency — three independent evidence streams that should be combined probabilistically.",
        "A need exists for a principled Bayesian model that (1) incorporates collection-specific priors, (2) combines narrator reliability, corroboration, and textual consistency as likelihood components, and (3) produces a calibrated posterior probability of authenticity.",
    ],
    summary=[
        "A method for computing a posterior probability of hadith authenticity comprises: obtaining a collection-specific prior probability of authenticity; computing a chain strength score from narrator reliability scores along an isnad; computing a corroboration factor from the number of independent supporting chains; computing a textual consistency score from linguistic analysis of the matn; and combining the prior, chain strength, corroboration factor, and textual consistency using Bayes' theorem to produce a posterior probability of authenticity.",
        "In the same method, the chain strength score is computed as the product of narrator reliability scores, where each narrator's reliability is derived from scholarly evaluations of 'adalah and dabt.",
        "In the same method, the corroboration factor is modeled as 1 - (0.5 to the power of n) where n is the number of independent supporting chains, reflecting diminishing marginal utility of each additional chain.",
        "In the same method, the textual consistency score is computed from linguistic marker analysis of obligation, prohibition, and other Shariah ruling indicators in the matn text.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Bayesian combination of prior and three evidence streams",
         r"""
\node[b] (pr) at (0,0) {collection prior $P(A)$};
\node[g,below=9mm of pr] (ch) {chain strength\\product of reliabilities};
\node[g,right=14mm of ch] (co) {corroboration\\$1-0.5^{n}$};
\node[g,right=14mm of co] (tx) {textual consistency\\marker analysis};
\node[dm,below=13mm of co] (by) {Bayes' theorem};
\node[r,below=9mm of by] (po) {posterior $P(A|E)$ with evidence weights};
\draw[ar] (pr)--(by); \draw[ar] (ch)--(by); \draw[ar] (co)--(by);
\draw[ar] (tx)--(by); \draw[ar] (by)--(po);
"""),
        ("corroboration factor with diminishing marginal utility",
         r"""
\node[b] (n1) at (0,0) {one chain\\$n=1$};
\node[b,right=12mm of n1] (n2) {two chains\\$n=2$};
\node[b,right=12mm of n2] (n3) {three chains\\$n=3$};
\node[dm,below=13mm of n2] (f) {$f=1-0.5^{n}$};
\node[g,right=16mm of f] (v) {$0.5,\ 0.75,\ 0.875$};
\node[n,below=7mm of f] {each further chain adds less than the last};
\draw[ar] (n1)--(f); \draw[ar] (n2)--(f); \draw[ar] (n3)--(f); \draw[ar] (f)--(v);
"""),
        ("threshold decision with contributing evidence weights",
         r"""
\node[b] (p) at (0,0) {posterior $P(A|E)$};
\node[dm,below=9mm of p] (t) {exceeds threshold?};
\node[g,left=15mm of t] (au) {AUTHENTIC\\report weights};
\node[r,right=15mm of t] (un) {NOT ESTABLISHED\\report weights};
\node[n,below=7mm of t] {weights name which stream drove the result};
\draw[ar] (p)--(t); \draw[ar] (t)--node[above,font=\scriptsize]{yes} (au);
\draw[ar] (t)--node[above,font=\scriptsize]{no} (un);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Collection prior.** The a priori probability of authenticity "
            "assigned to the collection from which the report is drawn, so "
            "that reports from differently vetted collections do not start "
            "from the same weight.",
            "**Chain strength.** The product of narrator reliability scores "
            "along the isnad, each reliability being derived from scholarly "
            "evaluation of moral uprightness and precision.",
            "**Corroboration factor.** One minus one half raised to the power "
            "of the number of independent supporting chains.",
            "**Textual consistency.** A score from linguistic marker analysis "
            "of obligation, prohibition and other ruling indicators in the "
            "reported text.",
        ]),
        ("2. Evidence Streams (FIG. 1)", [
            "Referring to FIG. 1, an authenticator 100 comprises a prior "
            "obtainer 110, a chain strength computer 120, a corroboration "
            "computer 130, a textual consistency computer 140 and a Bayesian "
            "combiner 150. Each computer produces one likelihood factor from "
            "one independent stream, and the combiner multiplies the factors "
            "against the prior. Keeping the streams separate until the "
            "combination step is what allows the output to name the "
            "contributing weight of each stream afterwards.",
        ]),
        ("3. Corroboration Curve (FIG. 2)", [
            "The corroboration factor is one minus one half to the power of "
            "the chain count, so a single supporting chain contributes one "
            "half, two contribute three quarters and three contribute seven "
            "eighths. The curve is bounded below one, so corroboration alone "
            "can never drive the posterior to certainty; that bound is the "
            "property which keeps a strongly corroborated but weakly chained "
            "report from overwhelming its own chain evidence.",
        ]),
        ("4. Decision and Reporting (FIG. 3)", [
            "The combiner compares the posterior against a threshold and "
            "emits a classification together with the contributing evidence "
            "weights. Reporting the weights is the difference between a "
            "decision that can be reviewed and one that cannot: a reviewer "
            "sees whether the result rested on the chain, on corroboration or "
            "on textual consistency, and can challenge the stream that drove "
            "it.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt Bayesian inference, prior selection, or narration grading in the abstract. They recite a specific machine: a collection classifier assigning a narration to a collection class, a chain-strength evaluator, a corroboration-curve computer, a textual-consistency evaluator, a combiner producing a posterior from those stored inputs, and a decision module emitting a determination together with the breakdown that produced it.",
            "The result is an improvement over a class-blind prior. A prior that treats a multiply-transmitted narration and a single-chain narration alike cannot separate them, because it never reads the collection class; here the class is a stored input to the combiner, so the posterior differs for identical chain strength and corroboration. The decision is written with its breakdown, so the basis of a determination is auditable from the record rather than reconstructed."
        ]),
        ("6. Example Embodiment Walkthrough", [
            "A report from a collection assigned a high prior is evaluated "
            "with a chain whose reliability product is moderate, three "
            "independent supporting chains, and textual markers consistent "
            "with obligation. The three factors multiply against the prior to "
            "give a posterior above threshold, and the output names the chain "
            "product, the corroboration value and the consistency score "
            "separately. Repeating with a single supporting chain reduces the "
            "corroboration factor to one half, the posterior falls below "
            "threshold, and the same weights show that corroboration rather "
            "than chain quality produced the change.",
        ]),
    ],
    claims=[
        "A computer-implemented method for computing a posterior probability of hadith authenticity, the method comprising: obtaining a collection-specific prior probability of authenticity; computing a chain strength score from narrator reliability scores along an isnad; computing a corroboration factor from the number of independent supporting chains; computing a textual consistency score from linguistic analysis of the matn; and combining the prior, chain strength, corroboration factor, and textual consistency using Bayes' theorem to produce a posterior probability of authenticity.",
        "The method of claim 1, wherein the chain strength score is computed as the product of narrator reliability scores, where each narrator's reliability score is derived from scholarly evaluations of 'adalah and dabt.",
        "The method of claim 1, wherein the corroboration factor is modeled as 1 - (0.5 to the power of n) where n is the number of independent supporting chains, reflecting diminishing marginal utility of each additional chain.",
        "The method of claim 1, wherein the textual consistency score is computed from linguistic marker analysis of Shariah ruling indicators in the matn text.",
        "The method of claim 1, further comprising classifying the hadith as authentic if the posterior probability exceeds a threshold, and outputting the posterior probability together with the contributing evidence weights.",
        "A hadith authentication system comprising a prior obtainer, a chain strength computer, a corroboration computer, a textual consistency computer, and a Bayesian combiner, configured to perform the method of any one of claims 1 through 5.",
        "A non-transitory computer-readable medium storing instructions that, when executed by one or more processors, cause the one or more processors to perform the method of any one of claims 1 through 5.",
    ],
    abstract="Systems and methods for Bayesian authentication of hadith are disclosed. A posterior probability of authenticity is computed by combining collection-specific priors with evidence from narrator chain strength, corroborating chains, and textual consistency analysis of the hadith matn.",
    embodiments=[],
    advantages=[],
)


# ===========================================================================
#  PA-27 -- Isnad Graph Centrality Analysis
# ===========================================================================
PA27 = spec(
    num="PA-27",
    slug="isnad-graph-centrality-analysis",
    title="ISNAD GRAPH CENTRALITY ANALYSIS FOR IDENTIFICATION OF KEY NARRATORS",
    tagline="Network centrality measures (degree, betweenness, closeness, PageRank) applied to hadith transmission networks",
    field=("This disclosure relates to network analysis of hadith transmission graphs, and more particularly to computing centrality measures that identify the most influential narrators in isnad chains, enabling targeted scholarly evaluation and transmission-path analysis."),
    background=[
        "Hadith corpus contains thousands of isnad chains with complex narrator relationships. Scholars manually identify key narrators, but this is subjective and incomplete for large corpora.",
        "Graph-theoretic analysis of isnad networks can reveal structural patterns: narrators with high betweenness control transmission flow, high PageRank indicate widespread influence, and high degree centrality indicates frequent appearance.",
        "Existing computational tools either produce raw graph metrics without scholarly interpretation, or focus on a single centrality measure without integrating results into a coherent influence scoring system.",
        "A need exists for a systematic method that computes multiple centrality measures, combines them into an influence score, and identifies key narrators for targeted hadith analysis.",
    ],
    summary=[
        "A method for identifying key narrators in a hadith transmission network comprises: constructing a directed graph of narrator relationships from isnad data; computing degree centrality for each narrator; computing betweenness centrality for each narrator; computing closeness centrality for each narrator; computing PageRank for each narrator; combining the centrality measures into a weighted influence score; and ranking narrators by influence score for targeted analysis.",
        "In the same method, the influence score is computed as a weighted linear combination: influence = alpha * degree centrality + beta * betweenness centrality + gamma * closeness centrality + delta * PageRank, where alpha, beta, gamma, delta are tunable weights summing to 1.",
        "In the same method, centrality measures are normalized to [0, 1] prior to combination, enabling cross-network comparison.",
        "In the same method, the method further includes detecting communities of narrators with similar transmission patterns and generating a geographic distribution report.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("directed narrator graph built from isnad data",
         r"""
\node[b] (a) at (0,0) {narrator $A$};
\node[b,right=13mm of a] (b) {narrator $B$};
\node[b,right=13mm of b] (c) {narrator $C$};
\node[g,below=13mm of b] (g) {directed graph\\each edge is one transmission};
\node[n,below=7mm of g] {degree, betweenness, closeness and PageRank\\are read off this one graph};
\draw[ar] (a)--(b); \draw[ar] (b)--(c); \draw[ar] (a)--(g); \draw[ar] (c)--(g);
"""),
        ("normalisation and weighted influence combination",
         r"""
\node[b] (d) at (0,0) {degree};
\node[b,right=11mm of d] (bt) {betweenness};
\node[b,right=11mm of bt] (cl) {closeness};
\node[b,right=11mm of cl] (pg) {PageRank};
\node[g,below=13mm of bt] (nz) {normalise each to [0,1]};
\node[dm,below=9mm of nz] (w) {$\alpha d+\beta b+\gamma c+\delta p$\\weights sum to one};
\node[r,below=9mm of w] (inf) {influence score};
\draw[ar] (d)--(nz); \draw[ar] (bt)--(nz); \draw[ar] (cl)--(nz);
\draw[ar] (pg)--(nz); \draw[ar] (nz)--(w); \draw[ar] (w)--(inf);
"""),
        ("ranked narrators with communities and geography",
         r"""
\node[b] (inf) at (0,0) {influence score per narrator};
\node[dm,below=9mm of inf] (rk) {rank narrators};
\node[g,left=15mm of rk] (cm) {communities by\\transmission pattern};
\node[g,right=15mm of rk] (geo) {geographic\\distribution report};
\node[n,below=7mm of rk] {ranked list carries the four component values};
\draw[ar] (inf)--(rk); \draw[ar] (rk)--(cm); \draw[ar] (rk)--(geo);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Directed graph.** Nodes are narrators and each directed edge is "
            "one attributed transmission from source to receiver.",
            "**Degree centrality.** The count of edges incident on a node, "
            "indicating how often the narrator appears.",
            "**Betweenness centrality.** The count of shortest paths passing "
            "through a node, indicating control over transmission flow.",
            "**Closeness centrality.** Inverse mean distance to other nodes, "
            "and **PageRank** is the stationary importance of the random walk "
            "on the same graph.",
            "**Influence score.** A weighted linear combination of the four "
            "normalised measures with weights summing to one.",
        ]),
        ("2. Graph Construction (FIG. 1)", [
            "Referring to FIG. 1, an analyst 100 comprises a graph "
            "constructor 110, four centrality computers 120, an influence "
            "combiner 130 and a ranking unit 140. The constructor reads isnad "
            "records and emits one directed edge per attributed transmission. "
            "Because every measure is read from the same graph, the four "
            "values describe one network rather than four separately "
            "constructed ones, which is what makes their combination "
            "meaningful.",
        ]),
        ("3. Normalisation and Combination (FIG. 2)", [
            "Each measure is rescaled to the unit interval before "
            "combination. Normalising first is necessary because the four "
            "measures have different ranges and different means: combining "
            "them raw would let the numerically largest measure dominate "
            "irrespective of the weights. The weighted sum then applies, with "
            "weights constrained to sum to one so the result itself remains in "
            "the unit interval.",
        ]),
        ("4. Ranking, Communities and Geography (FIG. 3)", [
            "The ranking unit orders narrators by influence and reports the "
            "four component values alongside each position, so a high rank can "
            "be attributed to a specific measure. Community detection groups "
            "narrators with similar transmission patterns and a geographic "
            "report maps them, giving the reviewer two independent ways to "
            "sanity-check the ranking against the underlying record.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt degree, betweenness, closeness, or PageRank in the abstract. They recite a specific machine: a chain graph builder constructing a directed graph over narrators and typed transmission links, an edge-feature constructor, a centrality computer computing each measure over that graph, a normaliser mapping the raw measures to a common range, a combiner producing a single rank from the normalised values, and a module emitting communities and geographic dispersion alongside the rank.",
            "The result is an improvement over raw centrality on an untyped graph. Raw measures computed over networks of differing size are not comparable to one another, so a rank drawn from them reflects network scale as much as narrator prominence; the normaliser writes comparable values before the combiner reads them. The emitted communities and dispersion are outputs a raw centrality score does not produce, and they are computed from the same typed links."
        ]),
        ("6. Example Embodiment Walkthrough", [
            "A corpus of chains yields a graph in which one narrator sits on "
            "most shortest paths between early and late generations. That "
            "narrator receives high betweenness but only moderate degree, and "
            "after normalisation the combination places it first. The report "
            "shows the four component values, so a reviewer can see that the "
            "rank rests on brokerage rather than frequency. A narrator with "
            "the highest degree but low betweenness ranks lower, and the "
            "community report places it in a dense cluster that does not "
            "bridge generations.",
        ]),
    ],
    claims=[
        "A computer-implemented method for identifying key narrators in a hadith transmission network, the method comprising: constructing a directed graph of narrator relationships from isnad data; computing degree centrality for each narrator; computing betweenness centrality for each narrator; computing closeness centrality for each narrator; computing PageRank for each narrator; combining the centrality measures into a weighted influence score; and ranking narrators by influence score for targeted analysis.",
        "The method of claim 1, wherein the influence score is computed as a weighted linear combination of normalized centrality measures.",
        "The method of claim 1, further comprising detecting communities of narrators with similar transmission patterns and generating a geographic distribution report.",
        "The method of claim 1, wherein centrality measures are computed using standard network analysis algorithms applied to the directed narrator graph.",
        "The method of claim 1, further comprising outputting the ranked list of narrators together with their individual centrality measure values.",
        "A narrator analysis system comprising a directed graph constructor, a plurality of centrality computers, an influence combiner, and a ranking unit, configured to perform the method of any one of claims 1 through 5.",
        "A non-transitory computer-readable medium storing instructions that, when executed by one or more processors, cause the one or more processors to perform the method of any one of claims 1 through 5.",
    ],
    abstract="Systems and methods for analyzing hadith transmission networks through graph centrality measures are disclosed. Multiple centrality measures (degree, betweenness, closeness, PageRank) are computed for each narrator and combined into an influence ranking for targeted scholarly evaluation.",
    embodiments=[],
    advantages=[],
)


# ===========================================================================
#  PA-28 -- Isnad Chain Strength Computation
# ===========================================================================
PA28 = spec(
    num="PA-28",
    slug="isnad-chain-strength-computation",
    title="ISNAD CHAIN STRENGTH COMPUTATION WITH TEMPORAL VALIDITY CHECKING",
    tagline="Product of narrator reliability scores, edge weights, and temporal validity bonus",
    field=("This disclosure relates to hadith chain strength quantification, and more particularly to a computed strength score that combines narrator reliability products, edge connectivity weights, and temporal validity assessment into a single metric for hadith authentication."),
    background=[
        "Hadith authentication traditionally evaluates isnad chains through qualitative scholarly assessment of narrator 'adalah and dabt. No standardized quantitative strength metric exists that combines multiple independent factors into a single score.",
        "Existing ad-hoc approaches may compute reliability as a simple average of narrator scores, or count the number of narrators without weighting. These approaches fail to account for (1) the varying precision of individual narrators, (2) the connectivity strength between consecutive narrators, and (3) the temporal feasibility of the transmission (e.g., a narrator born after the purported narration date cannot have transmitted it).",
        "A further deficiency: without temporal validity checking, a chain may receive a high qualitative score despite being historically impossible, undermining the metric's credibility.",
        "A need exists for a quantitative chain strength metric that combines narrator reliability products, connectivity weights, and temporal validity into a single, computable score.",
    ],
    summary=[
        "A method for computing a hadith chain strength score comprises: obtaining narrator reliability scores for each narrator in an isnad chain; computing a narrator reliability product as the product of individual narrator reliability scores; obtaining edge weight values between consecutive narrators; computing a weighted edge mean from the edge weights; assessing temporal validity of the chain against narrator birth/death dates and the purported narration date; computing a temporal validity bonus of 1.0 if the chain is temporally valid, or 0.5 if invalid; and multiplying the narrator reliability product, the weighted edge mean, and the temporal validity bonus to produce the chain strength score.",
        "In the same method, each narrator's reliability score is derived from scholarly evaluations of 'adalah (moral uprightness) and dabt (precision), scored in [0, 1].",
        "In the same method, edge weights represent the connectivity strength between consecutive narrators, defaulting to 1.0 when not explicitly specified.",
        "In the same method, temporal validity is assessed by comparing narrator lifetimes (birth/death, Islamic Hijri calendar) against the purported narration date, with the chain deemed valid only if all narrators were contemporary with the reported transmission.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("components multiplied into the chain strength score",
         r"""
\node[b] (nr) at (0,0) {narrator reliabilities\\$r_{1},\ldots,r_{k}$};
\node[g,below=9mm of nr] (rp) {reliability product\\$\prod r_{i}$};
\node[g,right=15mm of rp] (ew) {edge weights\\weighted mean};
\node[g,right=15mm of ew] (tv) {temporal validity\\bonus 1.0 or 0.5};
\node[dm,below=13mm of ew] (m) {multiply the three};
\node[r,below=9mm of m] (sc) {chain strength score};
\draw[ar] (nr)--(rp); \draw[ar] (rp)--(m); \draw[ar] (ew)--(m);
\draw[ar] (tv)--(m); \draw[ar] (m)--(sc);
"""),
        ("temporal validity test against narrator lifetimes",
         r"""
\node[b] (d) at (0,0) {purported narration date};
\node[g,below=9mm of d] (l1) {narrator 1 lifetime\\birth to death};
\node[g,right=14mm of l1] (l2) {narrator 2 lifetime\\birth to death};
\node[dm,below=11mm of l1] (q) {all narrators alive\\at that date?};
\node[g,left=15mm of q] (ok) {valid: bonus 1.0};
\node[r,right=15mm of q] (no) {impossible: bonus 0.5};
\draw[ar] (d)--(q); \draw[ar] (l1)--(q); \draw[ar] (l2)--(q);
\draw[ar] (q)--node[above,font=\scriptsize]{yes} (ok);
\draw[ar] (q)--node[above,font=\scriptsize]{no} (no);
"""),
        ("score output with component breakdown",
         r"""
\node[b] (sc) at (0,0) {chain strength score};
\node[dm,below=9mm of sc] (bd) {break down the factors};
\node[g,left=15mm of bd] (p1) {reliability product};
\node[g,right=15mm of bd] (p2) {edge mean and bonus};
\node[n,below=7mm of bd] {reviewer sees which factor set the score};
\draw[ar] (sc)--(bd); \draw[ar] (bd)--(p1); \draw[ar] (bd)--(p2);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Reliability product.** The product of the individual narrator "
            "reliability scores, each in the unit interval and derived from "
            "scholarly evaluation of moral uprightness and precision.",
            "**Edge weight.** The connectivity strength between consecutive "
            "narrators, defaulting to one when not specified.",
            "**Temporal validity bonus.** One point zero when every narrator "
            "was alive at the purported narration date, one half otherwise.",
            "**Weighted edge mean.** The arithmetic mean of the edge weights "
            "along the chain.",
        ]),
        ("2. Multiplicative Combination (FIG. 1)", [
            "Referring to FIG. 1, a scorer 100 comprises a reliability "
            "computer 110, an edge weight computer 120, a temporal assessor "
            "130 and a multiplier 140. The three inputs are multiplied rather "
            "than averaged. Multiplication is what makes each factor "
            "necessary: a chain that fails any one factor is pulled down in "
            "proportion to that factor's value, whereas averaging would let a "
            "strong factor conceal a failing one.",
        ]),
        ("3. Temporal Validity (FIG. 2)", [
            "The assessor compares the purported narration date against every "
            "narrator's lifetime, taken in the Hijri calendar. A narrator born "
            "after the date could not have transmitted the report, so the "
            "chain is marked temporally impossible and receives the reduced "
            "bonus. The check is reported separately from the score, so a "
            "temporally impossible chain is distinguishable from one that is "
            "merely weakly attested.",
        ]),
        ("4. Output and Breakdown (FIG. 3)", [
            "The score is emitted together with a breakdown naming the "
            "reliability product, the edge mean and the bonus. Emitting the "
            "breakdown is what allows a reviewer to see which factor set the "
            "score rather than receiving a single number whose cause is "
            "opaque.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt scoring, weighting, or reliability assessment in the abstract. They recite a specific machine: a narrator reliability store, an edge-weight computer computing a weight for each transmission link, a temporal-validity module computing a bonus from the interval between transmission events, a multiplier combining the three stored values, and a breakdown emitter reporting each factor separately.",
            "The result is an improvement over a static product. Two chains identical in narrator reliability and link weight are scored differently when one is transmitted contemporaneously and the other centuries later, because the temporal module contributes a distinct factor; and because the breakdown is written, a low total is attributable to a named factor instead of to an opaque product."
        ]),
        ("6. Example Embodiment Walkthrough", [
            "A chain of four narrators with reliability scores whose product "
            "is moderate, edges all at the default weight, and a narration "
            "date within every lifetime yields the product multiplied by the "
            "edge mean and by the full bonus. Repeating with a narration date "
            "preceding the last narrator's birth reduces the bonus to one "
            "half and halves the score, and the breakdown shows the bonus as "
            "the cause. A third chain with the same temporal result but weak "
            "reliabilities shows the product as the cause, so the two failures "
            "are not confused.",
        ]),
    ],
    claims=[
        "A computer-implemented method for computing a hadith chain strength score, the method comprising: obtaining narrator reliability scores for each narrator in an isnad chain; computing a narrator reliability product as the product of individual narrator reliability scores; obtaining edge weight values between consecutive narrators; computing a weighted edge mean from the edge weights; assessing temporal validity of the chain against narrator lifetimes and the purported narration date; computing a temporal validity bonus of 1.0 if the chain is temporally valid, or 0.5 if invalid; and multiplying the narrator reliability product, the weighted edge mean, and the temporal validity bonus to produce the chain strength score.",
        "The method of claim 1, wherein each narrator's reliability score is derived from scholarly evaluations of 'adalah and dabt, scored in [0, 1].",
        "The method of claim 1, wherein edge weights default to 1.0 when not explicitly specified, and the weighted edge mean is computed as the arithmetic mean of the edge weights.",
        "The method of claim 1, wherein temporal validity is assessed by comparing narrator lifetimes (birth/death, Islamic Hijri calendar) against the purported narration date.",
        "The method of claim 1, further comprising outputting the chain strength score together with a breakdown of the contributing components (reliability product, edge mean, temporal bonus).",
        "A chain strength system comprising a reliability product computer, an edge weight computer, a temporal validity assessor, and a score multiplier, configured to perform the method of any one of claims 1 through 5.",
        "A non-transitory computer-readable medium storing instructions that, when executed by one or more processors, cause the one or more processors to perform the method of any one of claims 1 through 5.",
    ],
    abstract="Systems and methods for computing hadith chain strength scores are disclosed. A quantitative strength score is computed by combining narrator reliability products, edge connectivity weights, and temporal validity assessment into a single metric.",
    embodiments=[],
    advantages=[],
)


# ===========================================================================
#  PA-29 -- Matn Ruling Vector Classification
# ===========================================================================
PA29 = spec(
    num="PA-29",
    slug="matn-ruling-vector-classification",
    title="MATN RULING VECTOR CLASSIFICATION OF HADITH TEXT",
    tagline="Five-axis ruling vector scoring obligation, prohibition, recommendation, dislike, and permissibility",
    field=("This disclosure relates to linguistic classification of hadith text, and more particularly to a method for extracting a 5-dimensional ruling vector from core.hadith matn text, where each dimension corresponds to a Shariah ruling category: obligation, recommendation, permissibility, dislike, or prohibition."),
    background=[
        "Hadith texts contain Shariah rulings that classify actions as obligatory, recommended, permissible, disliked, or prohibited. Traditional classification requires scholar manual evaluation, which is subjective, inconsistent, and does not scale to large corpora.",
        "Computational approaches exist but typically produce only a single-label classification without a granular ruling vector. They also rarely incorporate linguistic markers explicitly (e.g., 'mustahabb' for recommendation, 'haram' for prohibition).",
        "A further deficiency: single-label classification loses the nuanced gradation of ruling strength. A hadith may contain elements of both obligation and recommendation, or the ruling may depend on contextual interpretation.",
        "A need exists for a computational method that extracts a fine-grained ruling vector from core.hadith text, capturing the strength of each Shariah ruling category simultaneously.",
    ],
    summary=[
        "A method for classifying hadith text into a 5-dimensional ruling vector comprises: tokenizing the hadith matn into individual words; identifying linguistic markers from a predefined set associated with each Shariah ruling category (obligation: ['يستوجب', 'يوجب', 'يجب']; recommendation: ['يستحب', 'يحب', 'ندب']; permissibility: ['أباح', 'جوز', 'لا بأس']; dislike: ['كره', 'نهى']; prohibition: ['حرم', 'حظر', 'لا']); computing a per-category count from marker occurrences; normalizing counts to produce a 5-dimensional ruling vector where each dimension is the proportion of its category's markers relative to total identified markers; and outputting the ruling vector together with the contributing linguistic markers.",
        "In the same method, linguistic markers are case-insensitive and support both Arabic root forms and transliterated equivalents.",
        "In the same method, if no linguistic markers are identified, a default ruling vector of [0.2, 0.2, 0.2, 0.2, 0.2] is output, representing neutral ambiguity.",
        "In the same method, the ruling vector is normalized so that dimensions sum to 1.0, enabling comparative analysis across hadith collections.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("extraction of a five-axis ruling vector from the matn",
         r"""
\node[b] (t) at (0,0) {hadith matn\\tokenized};
\node[g,below=9mm of t] (m) {match linguistic markers\\against predefined sets};
\node[dm,below=9mm of m] (c) {count per ruling category};
\node[g,below=9mm of c] (n) {normalise counts to proportions};
\node[r,below=9mm of n] (v) {ruling vector $(o,r,p,d,h)$\\sums to 1.0};
\draw[ar] (t)--(m); \draw[ar] (m)--(c); \draw[ar] (c)--(n); \draw[ar] (n)--(v);
"""),
        ("marker sets with the neutral default on no match",
         r"""
\node[b] (ob) at (0,0) {obligation};
\node[b,right=10mm of ob] (rc) {recommendation};
\node[b,right=10mm of rc] (pm) {permissibility};
\node[b,below=8mm of ob] (dl) {dislike};
\node[b,right=10mm of dl] (pr) {prohibition};
\node[dm,below=12mm of dl] (mt) {marker sets per category\\root or transliteration};
\node[g,below=11mm of mt] (df) {no match: default\\$(0.2,0.2,0.2,0.2,0.2)$};
\node[g,right=13mm of df] (no) {match: normalised\\proportions};
\draw[ar] (ob)--(mt); \draw[ar] (rc)--(mt); \draw[ar] (pm)--(mt);
\draw[ar] (dl)--(mt); \draw[ar] (pr)--(mt); \draw[ar] (mt)--(df); \draw[ar] (mt)--(no);
"""),
        ("comparative analysis across a collection",
         r"""
\node[b] (h1) at (0,0) {hadith 1 vector};
\node[b,right=13mm of h1] (h2) {hadith 2 vector};
\node[b,right=13mm of h2] (h3) {hadith 3 vector};
\node[dm,below=13mm of h2] (cmp) {compare across collection};
\node[g,below=9mm of cmp] (hi) {report highest-confidence category};
\node[n,below=7mm of hi] {contributing markers retained per vector};
\draw[ar] (h1)--(cmp); \draw[ar] (h2)--(cmp); \draw[ar] (h3)--(cmp);
\draw[ar] (cmp)--(hi);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Ruling vector.** A five-dimensional vector whose axes are "
            "obligation, recommendation, permissibility, dislike and "
            "prohibition, each entry being the proportion of that category's "
            "markers among all identified markers.",
            "**Linguistic marker.** A word form associated with one category, "
            "matched case-insensitively in either Arabic root form or "
            "transliteration.",
            "**Neutral default.** The vector with every entry one fifth, "
            "emitted when no marker is identified, so an unmatched matn "
            "reports ambiguity rather than an empty vector.",
            "**Normalisation.** Scaling so that the five entries sum to one, "
            "which makes vectors from different matns directly comparable.",
        ]),
        ("2. Marker Identification (FIG. 1)", [
            "Referring to FIG. 1, a classifier 100 comprises a tokenizer 110, "
            "a marker identifier 120, a counter 130, a normaliser 140 and an "
            "outputter 150. The tokenizer splits the matn into words, the "
            "identifier tests each word against the five marker sets, the "
            "counter tallies matches per category, the normaliser scales the "
            "tallies, and the outputter emits the vector together with the "
            "markers that produced it.",
        ]),
        ("3. Marker Sets and Neutral Default (FIG. 2)", [
            "Each category carries its own marker set, matched "
            "case-insensitively and in both root and transliterated forms, so "
            "a spelling variant does not silently drop a marker. When no "
            "marker matches at all the neutral default is emitted instead of a "
            "zero vector, because an all-zero vector would be "
            "indistinguishable from entries that had not been computed.",
        ]),
        ("4. Comparative Analysis (FIG. 3)", [
            "Because every vector sums to one, vectors from different matns "
            "compare directly. The comparison reports the highest-confidence "
            "category across the collection while retaining the contributing "
            "markers for each vector, so an aggregate conclusion remains "
            "traceable to the words that produced it.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt scoring, classification, or vector representation in the abstract. They recite a specific machine: a marker-set store holding, for each of five normative axes, the markers that evidence it, a vector scorer producing a five-axis ruling vector from the presence and absence of those markers, a neutral-default assigner writing a neutral value on an axis where no marker is present, and a comparative module differencing two stored vectors axis by axis.",
            "The result is an improvement over a single-label ruling. A single label cannot represent a text that is silent on obligation while prescribing prohibition, because silence and prescription collapse to the same label; here silence is written as an explicit neutral by absence of markers, so the five components are independently recoverable. The comparative module then reports the difference per axis, which a label comparison cannot express."
        ]),
        ("6. Example Embodiment Walkthrough", [
            "A matn containing an obligation marker and two recommendation "
            "markers yields counts of one and two, which normalise to one "
            "fifth and two fifths with the remaining entries zero, summing to "
            "one. A second matn with no recognised marker returns the neutral "
            "default rather than a degenerate vector, and the comparative step "
            "reports the first matn as recommendation-leaning on the strength "
            "of its two markers, with both results carrying their markers.",
        ]),
    ],
    claims=[
        "A computer-implemented method for classifying hadith text into a 5-dimensional ruling vector, the method comprising: tokenizing the hadith matn into individual words; identifying linguistic markers from a predefined set associated with each Shariah ruling category; computing a per-category count from marker occurrences; normalizing counts to produce a 5-dimensional ruling vector where each dimension is the proportion of its category's markers relative to total identified markers; and outputting the ruling vector together with the contributing linguistic markers.",
        "The method of claim 1, wherein linguistic markers are case-insensitive and support both Arabic root forms and transliterated equivalents.",
        "The method of claim 1, wherein if no linguistic markers are identified, a default ruling vector of [0.2, 0.2, 0.2, 0.2, 0.2] is output.",
        "The method of claim 1, wherein the ruling vector is normalized so that dimensions sum to 1.0.",
        "The method of claim 1, further comprising comparative analysis of ruling vectors across multiple hadith and outputting the vector with the highest-confidence category.",
        "A ruling classification system comprising a tokenizer, a marker identifier, a counter, a normaliser, and a vector outputter, configured to perform the method of any one of claims 1 through 5.",
        "A non-transitory computer-readable medium storing instructions that, when executed by one or more processors, cause the one or more processors to perform the method of any one of claims 1 through 5.",
    ],
    abstract="Systems and methods for classifying hadith text into a 5-dimensional Shariah ruling vector are disclosed. Linguistic markers from the matn are identified and counted per ruling category, normalized to produce a ruling vector capturing the strength of obligation, recommendation, permissibility, dislike, and prohibition.",
    embodiments=[],
    advantages=[],
)


# ===========================================================================
#  PA-30 -- Hadith Theme Classification Hierarchy
# ===========================================================================
PA30 = spec(
    num="PA-30",
    slug="hadith-theme-classification-hierarchy",
    title="HADITH THEME CLASSIFICATION HIERARCHY VIA TOKEN-TO-THEME MAPPING",
    tagline="Hierarchical classification of hadith themes into Islamic knowledge categories via token mapping",
    field=("This disclosure relates to hadith thematic classification, and more particularly to a hierarchical token-to-theme mapping method that classifies hadith content into structured Islamic knowledge categories: Aqidah, Fiqh, Tazkiyah, Muamalat, Munakahat, Jinayat, Adab, Dua, Seerah, Maghazi, Tafsir, and Hadith Sciences."),
    background=[
        "Hadith corpus spans diverse thematic content ranging from creed ('aqidah) to jurisprudence (fiqh) to prophetic biography (seerah). Manual thematic classification by scholars is possible but subjective, inconsistent, and does not scale to digital corpora containing thousands of hadith.",
        "Existing text classification approaches either produce flat category labels without hierarchy, or require extensive labeled training data that may not align with Islamic scholarly categorization schemes.",
        "A further deficiency: flat classification loses the hierarchical relationship between themes (e.g., 'prayer' is both a fiqh topic and has 'ibadah/worship' components in 'aqidah'). A hierarchical approach better captures the thematic structure.",
        "A need exists for a hierarchical thematic classification method that maps hadith tokens to predefined Islamic knowledge categories and preserves the thematic hierarchy.",
    ],
    summary=[
        "A method for classifying hadith content into a hierarchical theme structure comprises: tokenizing the hadith text into individual words and terms; mapping each token to one or more thematic categories from a predefined hierarchical scheme; computing a theme probability distribution across the hierarchical categories; weighting theme probabilities by hierarchical depth (deeper categories receive adjusted weights); and outputting the theme probability distribution together with the contributing top-tokens per category.",
        "In the same method, the predefined hierarchical scheme includes top-level categories: Islamic Knowledge, Ibadah, Muamalat, and Jinayat, with sub-categories as specified (Aqidah, Fiqh, Tazkiyah, Muamalat, Munakahat, Jinayat, Adab, Dua, Seerah, Maghazi, Tafsir, Hadith Sciences).",
        "In the same method, theme probability is computed as the proportion of tokens mapped to each category, with hierarchical depth adjustment applied as: adjusted prob = raw prob * (1 / (1 + depth level)), where depth level is the category's distance from the root.",
        "In the same method, the top contributing tokens per category are identified and output alongside the theme distribution, enabling scholar verification and thematic exploration.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("hierarchical theme scheme with depth weighting",
         r"""
\node[b] (r) at (0,0) {root: Islamic sciences};
\node[g,below=9mm of r] (t1) {level 1 themes\\aqida, fiqh, tafsir};
\node[g,below=9mm of t1] (t2) {level 2 sub-themes};
\node[g,below=9mm of t2] (t3) {level 3 detail};
\node[dm,right=15mm of t2] (dw) {depth weight decreasing\\with hierarchical depth};
\draw[ar] (r)--(t1); \draw[ar] (t1)--(t2); \draw[ar] (t2)--(t3);
\draw[ar] (t2)--(dw);
"""),
        ("token-to-theme mapping and probability",
         r"""
\node[b] (tok) at (0,0) {tokenized matn};
\node[g,below=9mm of tok] (mp) {map token to theme\\\\using token-theme table};
\node[dm,below=9mm of mp] (cnt) {count matches per category};
\node[g,below=9mm of cnt] (pr) {probability = matches / total};
\node[r,below=9mm of pr] (out) {theme distribution with top tokens};
\draw[ar] (tok)--(mp); \draw[ar] (mp)--(cnt); \draw[ar] (cnt)--(pr);
\draw[ar] (pr)--(out);
"""),
        ("thematic exploration report",
         r"""
\node[b] (h) at (0,0) {theme hierarchy};
\node[g,right=13mm of h] (p) {probability values};
\node[dm,below=11mm of h] (rep) {exploration report};
\node[n,below=7mm of rep] {visualises hierarchy with probabilities and\\top contributing tokens per category};
\draw[ar] (h)--(rep); \draw[ar] (p)--(rep);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Hierarchical scheme.** A predefined tree of themes with "
            "top-level categories, mid-level sub-themes and detail-level "
            "entries, used unchanged across all classifications.",
            "**Depth weight.** A weight that decreases with hierarchical "
            "depth, so a broad category contributes less to the reported "
            "score than the detail entry that instantiates it.",
            "**Theme probability.** The proportion of tokens in the matn "
            "mapped to a given category, which keeps probabilities on a "
            "common scale across categories of different size.",
            "**Top contributing tokens.** The tokens whose mappings raised a "
            "category's count the most, reported so the score remains "
            "traceable to the text.",
        ]),
        ("2. Depth-Weighted Scheme (FIG. 1)", [
            "Referring to FIG. 1, a classifier 100 comprises a scheme store "
            "110, a tokenizer 120, a mapper 130, a probability computer 140 "
            "and a report formatter 150. The scheme store holds the tree and "
            "the decreasing depth weight. Using a fixed scheme means a token "
            "mapped at one depth always sits at that depth, so probabilities "
            "computed on different matns refer to the same categories rather "
            "than to categories that shifted between runs.",
        ]),
        ("3. Mapping and Probability (FIG. 2)", [
            "The tokenizer splits the matn, the mapper looks each token up in "
            "the token-to-theme table, and the computer counts matches per "
            "category and divides by the token total. Dividing by the total "
            "rather than reporting raw counts is what makes a long matn and "
            "a short matn comparable.",
        ]),
        ("4. Exploration Report (FIG. 3)", [
            "The formatter renders the hierarchy with probability values and "
            "the top contributing tokens per category. Reporting the "
            "contributing tokens is what allows a reviewer to confirm that a "
            "high probability rests on relevant vocabulary rather than on a "
            "coincidental token collision.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt classification, token mapping, or probability assignment in the abstract. They recite a specific machine: a category hierarchy store, a token mapper assigning input tokens to hierarchy nodes, a probability computer computing a distribution over the nodes to which tokens mapped, and an exploration reporter emitting the categories that received no token at all.",
            "The result is an improvement over a flat label. A flat assignment commits to one category and reports no uncertainty, and it does not notice a category that received nothing; the distribution is written with the assignment, so an uncertain input reports the spread instead of a forced choice, and the reporter names the empty categories, so an uncovered branch of the hierarchy is an explicit output rather than an absence no one observes."
        ]),
        ("6. Example Embodiment Walkthrough", [
            "A matn whose tokens map mostly to a level two sub-theme of "
            "creed receives a probability for that sub-theme computed as its "
            "match proportion, with the depth weight applied when the result "
            "is rolled up to the level one theme. A second matn with fewer "
            "tokens but the same proportion receives the same probability, "
            "which the length normalisation makes possible. The report shows "
            "both matns against the same fixed tree with the tokens that "
            "drove each score.",
        ]),
    ],
    claims=[
        "A computer-implemented method for classifying hadith content into a hierarchical theme structure, the method comprising: tokenizing the hadith text into individual words and terms; mapping each token to one or more thematic categories from a predefined hierarchical scheme; computing a theme probability distribution across the hierarchical categories; weighting theme probabilities by hierarchical depth; and outputting the theme probability distribution together with the contributing top-tokens per category.",
        "The method of claim 1, wherein the predefined hierarchical scheme includes top-level categories Islamic Knowledge, Ibadah, Muamalat, and Jinayat with specified sub-categories.",
        "The method of claim 1, wherein theme probability is computed as the proportion of tokens mapped to each category, with hierarchical depth adjustment applied as adjusted prob = raw prob * (1 / (1 + depth level)).",
        "The method of claim 1, further comprising identifying and outputting the top contributing tokens per category for scholar verification.",
        "The method of claim 1, wherein the method further includes generating a thematic exploration report visualizing the category hierarchy with probability values.",
        "A thematic classification system comprising a tokenizer, a token-to-theme mapper, a depth weighter, and a distribution outputter, configured to perform the method of any one of claims 1 through 5.",
        "A non-transitory computer-readable medium storing instructions that, when executed by one or more processors, cause the one or more processors to perform the method of any one of claims 1 through 5.",
    ],
    abstract="Systems and methods for hierarchical thematic classification of hadith content are disclosed. Hadith tokens are mapped to predefined Islamic knowledge categories, theme probabilities are computed and depth-adjusted, and a thematic distribution is output with contributing tokens.",
    embodiments=[],
    advantages=[],
)

SPECS_E = [PA26, PA27, PA28, PA29, PA30]

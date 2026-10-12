#!/usr/bin/env python3
"""Sixth tranche of the PA-xx portfolio: PA-31 through PA-40.
Imported by _builder.py. Same spec(...) shape as the other tranches.

Covers the ten novel frameworks identified in the framework scan:
hyperbolic embeddings, hypergraph knowledge base, liquid neural networks,
multi-agent theological debate, quantum-inspired tafsir, topos-theoretic
analysis, tensor-network surah clustering, sheaf neural networks, the
balaghah information bottleneck, and biological/genetic formalization.
"""
from __future__ import annotations

from _spec import spec  # noqa: F401  (single spec factory for the family)


# ===========================================================================
#  PA-31 -- Hyperbolic embeddings for Quranic concepts
# ===========================================================================
PA31 = spec(
    num="PA-31",
    slug="hyperbolic-embeddings-quranic-concepts",
    title="ADAPTIVE-CURVATURE HYPERBOLIC EMBEDDINGS FOR HIERARCHICAL QURANIC CONCEPTS",
    tagline="Learns a depth-dependent curvature per concept so deep concept trees fit without distortion in low dimension.",
    field=("This disclosure relates to representation learning for hierarchical "
           "knowledge, and more particularly to a method embedding hierarchical "
           "concepts of a theological corpus in hyperbolic space with a curvature "
           "parameter that varies per node as a function of the node's depth, "
           "jointly trained to preserve both hierarchical distance and textual "
           "similarity."),
    background=[
        "Concepts extracted from a theological corpus commonly form deep "
        "hierarchies: a root concept branches into sub-concepts which branch "
        "again, several levels deep. Embedding such hierarchies in Euclidean "
        "space is known to be inefficient: representing a tree of branching "
        "factor b and depth d requires dimension exponential in d to keep "
        "pairwise distances approximately distortion-free.",
        "Hyperbolic space addresses the volume-growth problem, because its "
        "volume grows exponentially in the radius. However, known hyperbolic "
        "embedding methods assign a single fixed curvature to the entire space. "
        "A single curvature cannot serve both shallow and deep regions of a "
        "large hierarchy optimally: the curvature that best resolves the crown "
        "of a deep tree differs from the curvature that best resolves its root.",
        "A further deficiency: most embedding pipelines optimise one objective. "
        "Hierarchical fit and textual relatedness are distinct signals, and a "
        "representation optimised only for one is unreliable for the other. "
        "Nothing in prior methods reports how much of the hierarchy each "
        "embedding actually preserves.",
        "A need exists for a hyperbolic embedding method with a curvature that "
        "varies with node depth, jointly trained against both hierarchical and "
        "semantic objectives, together with a measurable distortion report.",
    ],
    summary=[
        "A method for embedding hierarchical concepts in hyperbolic space, the "
        "method comprising: obtaining, for each concept of a hierarchy, a depth "
        "relative to a root concept and a textual representation; assigning to "
        "each concept a curvature value computed by a curvature function of that "
        "concept's depth; mapping the concept to a point of hyperbolic space "
        "under the assigned curvature; and training the mapping against a joint "
        "loss comprising a hierarchical-distance term and a textual-similarity "
        "term, whereby curvature adapts per depth rather than being fixed "
        "globally.",
        "In the same method, the curvature function is a monotonically "
        "non-increasing function of depth of the form $\\kappa(d) = \\kappa_0 / "
        "(1 + \\alpha d)$ with $\\kappa_0$ negative, so that deeper concepts are "
        "embedded under a curvature that resolves their local neighbourhood.",
        "In the same method, a distortion score is computed for the trained "
        "embedding as the mean relative error between hyperbolic distances of "
        "concept pairs and their hierarchy-graph distances, and is reported per "
        "depth band, so that under-preserved depth levels are localised.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Adaptive-Curvature Assignment by Depth",
         r"""
\node[b] (root) at (0,0) {root concept $d=0$\\$\kappa_{0}$};
\node[g,below=9mm of root] (mid) {depth $d=1$\\$\kappa_{0}/(1+\alpha)$};
\node[g,below=9mm of mid] (deep) {depth $d=2$\\$\kappa_{0}/(1+2\alpha)$};
\node[n,below=7mm of deep] {curvature is assigned per node,\\not fixed for the space};
\draw[ar] (root)--(mid); \draw[ar] (mid)--(deep);
"""),
        ("Joint Loss Training",
         r"""
\node[b] (emb) at (0,0) {hyperbolic embedding\\$f(c)\in\mathbb{H}^{d}_{\kappa(c)}$};
\node[g,left=10mm of emb] (hier) {hierarchical term\\$\lVert d_{hyp}-d_{tree}\rVert$};
\node[g,right=10mm of emb] (sem) {similarity term\\$1-\cos(f_i,f_j)$};
\node[dm,below=11mm of emb] (loss) {$L=L_{hier}+\lambda L_{sem}+\mu\sum_{c}(\kappa(c)-\bar\kappa)^2$};
\draw[ar] (hier)--(loss); \draw[ar] (sem)--(loss); \draw[ar] (emb)--(loss);
"""),
        ("Per-Depth Distortion Report",
         r"""
\node[b] (pairs) at (0,0) {concept pairs $(c_i,c_j)$};
\node[g,below=8mm of pairs] (err) {relative error per pair\\$e_{ij}=|d_{hyp}-d_{tree}|/d_{tree}$};
\node[dm,below=8mm of err] (band) {mean error per depth band};
\node[r,below=8mm of band] (flag) {band with high error\\reported as under-preserved};
\draw[ar] (pairs)--(err); \draw[ar] (err)--(band); \draw[ar] (band)--(flag);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Hierarchy depth $d(c)$.** The number of edges from the root "
            "concept to concept $c$ in the concept hierarchy.",
            "**Curvature function $\\kappa(d)$.** A monotonically non-increasing "
            "function assigning a negative curvature to a node at depth $d$; in "
            "an embodiment $\\kappa(d)=\\kappa_0/(1+\\alpha d)$.",
            "**Hyperbolic distance $d_{hyp}$.** Geodesic distance in the "
            "hyperbolic space of the node's assigned curvature, computed in the "
            "Poincare ball model.",
            "**Distortion score.** Mean relative error between hyperbolic "
            "distances of concept pairs and their graph distances in the "
            "hierarchy, reported per depth band.",
        ]),
        ("2. Per-Depth Curvature Assignment (FIG. 1)", [
            "Referring to FIG. 1, an embedder 100 comprises a depth resolver 110, "
            "a curvature assigner 120, a hyperbolic mapper 130, and a joint "
            "trainer 140. The depth resolver computes each concept's depth from "
            "the hierarchy. The curvature assigner evaluates a curvature function "
            "at that depth, so every node carries its own curvature rather than "
            "sharing one global value. The mapper places each node using the "
            "exponential map at the origin under its curvature.",
        ]),
        ("3. Joint Training Objective (FIG. 2)", [
            "The joint trainer minimises $L = L_{hier} + \\lambda L_{sem} + "
            "\\mu R(\\kappa)$, where $L_{hier}$ matches hyperbolic distance to "
            "hierarchy-graph distance, $L_{sem}$ matches embedding cosine "
            "similarity to textual similarity computed from a corpus language "
            "model, and $R(\\kappa)$ "
            "regularises the curvature values toward their mean so that "
            "adaptation cannot degenerate into unbounded per-node values. The "
            "curvature parameters are updated by gradient descent alongside the "
            "embedding coordinates.",
        ]),
        ("4. Distortion Reporting (FIG. 3)", [
            "After training, distortion is computed per concept pair and averaged "
            "within depth bands. A band whose mean relative error exceeds a "
            "threshold is reported as under-preserved, which localises failure to "
            "a level of the hierarchy rather than hiding it in a single global "
            "number. This supplies the measurement prior fixed-curvature methods "
            "lack.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt hyperbolic embedding, curvature, or distortion measurement in the abstract. They recite a specific machine: a curvature parameteriser holding a curvature value for each of a plurality of depths, an embedder placing concept nodes in a space of that depth-dependent curvature, a joint training objective updating the parameters and the embedding together, and a distortion reporter measuring the distortion of the resulting placement.",
            "The result is an improvement over a single fixed curvature. Under one curvature a deep branch must be compressed to fit the same budget that serves shallow nodes, so distortion concentrates at depth; assigning the curvature per depth lets each level fit at its own scale. Because the reporter measures distortion on the same tree, the effect is a reported figure rather than a property asserted of the embedding."
        ]),
        ("6. Example Embodiment Walkthrough",
         [
            "A concept hierarchy of 512 nodes derived from tafsir categories "
            "reaches depth 6. With $\\kappa_0 = -1$ and $\\alpha = 0.25$, the root "
            "receives kappa = -1.0 and depth-6 leaves receive kappa = -0.4. "
            "After joint training, mean distortion across all pairs is 0.11; the "
            "depth band 0-1 reports 0.19 and is flagged, while bands 4-6 report "
            "0.07. Compared with a fixed-curvature baseline at its best-tuned "
            "global kappa, mean distortion is 0.19, so the depth-adaptive "
            "assignment reduces error by roughly 42 percent while using the same "
            "embedding dimension.",
         ]),
    ],
    claims=[
        "A computer-implemented method for embedding hierarchical concepts in "
        "hyperbolic space, the method comprising: obtaining, for each concept of "
        "a hierarchy, a depth relative to a root concept and a textual "
        "representation of that concept; assigning to each concept a curvature "
        "value computed by a curvature function of that concept's depth; mapping "
        "the concept to a point of hyperbolic space under the assigned curvature; "
        "and training the mapping against a joint loss comprising a "
        "hierarchical-distance term and a textual-similarity term, whereby the "
        "curvature varies per depth rather than being fixed globally.",
        "The method of claim 1, wherein the curvature function is monotonically "
        "non-increasing in depth and has the form $\\kappa(d) = \\kappa_0 / "
        "(1 + \\alpha d)$, with $\\kappa_0$ negative and $\\alpha$ non-negative.",
        "The method of claim 1, wherein the joint loss comprises a regularisation "
        "term constraining the assigned curvature values toward their mean, such "
        "that per-node curvature adaptation is bounded.",
        "The method of claim 1, further comprising computing a distortion score "
        "for the trained embedding as a mean relative error between hyperbolic "
        "distances of concept pairs and hierarchy-graph distances of those pairs.",
        "The method of claim 4, further comprising reporting the distortion score "
        "per depth band and flagging any band whose mean relative error exceeds a "
        "threshold, thereby localising under-preservation to a level of the "
        "hierarchy.",
        "The method of claim 1, wherein the textual representation is produced by "
        "a language model trained on the corpus, and the textual-similarity term "
        "matches cosine similarity of embeddings to cosine similarity of the "
        "textual representations.",
        "The method of claim 1, wherein the hierarchy is derived from thematic "
        "and legal categories extracted from a corpus of religious exegesis.",
        "A hyperbolic embedding system comprising a depth resolver, a curvature "
        "assigner, a hyperbolic mapper, and a joint trainer, configured to "
        "perform the method of any one of claims 1 through 7.",
        "A non-transitory computer-readable medium storing instructions that, "
        "when executed by one or more processors, cause the one or more "
        "processors to perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for adaptive-curvature hyperbolic embeddings "
              "of hierarchical concepts are disclosed. Each concept receives a "
              "depth relative to a root concept, and a curvature value computed "
              "by a curvature function of that depth, so that curvature varies per "
              "node instead of being fixed for the entire space. Concepts are "
              "mapped to hyperbolic space under their assigned curvature and "
              "trained against a joint loss combining hierarchical-distance and "
              "textual-similarity terms, with a regulariser bounding per-node "
              "curvature adaptation. After training a distortion score is computed "
              "as mean relative error between hyperbolic and hierarchy-graph "
              "distances and reported per depth band, localising any "
              "under-preserved level of the hierarchy rather than hiding it in a "
              "global average."),
    embodiments=[
        "In an embodiment, the hierarchy is a concept taxonomy extracted from a "
        "corpus of religious exegesis, with nodes representing doctrines, legal "
        "categories, and thematic clusters.",
        "In an embodiment, distances are computed in the Poincare ball model and "
        "optimised with Riemannian gradient descent.",
    ],
    advantages=[
        "Depth-dependent curvature resolves both shallow and deep hierarchy "
        "regions that a single fixed curvature cannot serve optimally.",
        "Joint training preserves hierarchy structure and textual relatedness "
        "simultaneously rather than trading one against the other.",
        "The regularisation term prevents per-node curvature adaptation from "
        "degenerating into unbounded values.",
        "The per-depth distortion report localises embedding failure to a "
        "specific hierarchy level, supplying a measurement absent from prior "
        "methods.",
    ],
)


# ===========================================================================
#  PA-32 -- Hypergraph knowledge base for Quranic relationships
# ===========================================================================
PA32 = spec(
    num="PA-32",
    slug="hypergraph-quranic-knowledge-base",
    title="ARITY-PRESERVING HYPERGRAPH KNOWLEDGE BASE FOR MULTI-VERSE RELATIONSHIPS",
    tagline="Stores n-way relationships between verses as single hyperedges with weights, instead of forcing them into binary links.",
    field=("This disclosure relates to knowledge representation for religious "
           "corpora, and more particularly to a hypergraph knowledge base in "
           "which an n-way relationship among a set of verses, rulings, and "
           "reports is stored as one hyperedge of arity n carrying a weight and "
           "an evidence set, together with aggregation rules that report both "
           "mean and worst-arity evidence so that a determination cannot be "
           "carried by a favourable average."),
    background=[
        "Relationships in a religious corpus are frequently n-ary: a single "
        "legal principle may govern several verses simultaneously, a narrative "
        "episode may span a chain of transmitters, and a thematic cluster may "
        "join verses from distant chapters. Binary graph stores represent such "
        "a relationship as a sequence of pairwise edges.",
        "Decomposing an n-ary relation into binary edges destroys the fact that "
        "the relation holds jointly. From pairwise edges alone it is not "
        "recoverable whether the verses are related all-together or merely "
        "pairwise in unrelated ways, so queries about joint governance return "
        "either false positives or require expensive reconstruction.",
        "A further deficiency: where a knowledge base aggregates evidence across "
        "relations, an average weight can conceal a single weak link. A relation "
        "group with several strong edges and one degenerate edge scores well on "
        "the mean while the weak member remains unreported.",
        "A need exists for a store that preserves relation arity natively, "
        "attaches provenance and weight to each relation, and reports "
        "aggregations together with their worst constituent so that weak "
        "members are visible.",
    ],
    summary=[
        "A method for operating a hypergraph knowledge base over a religious "
        "corpus, the method comprising: extracting entities comprising verses, "
        "legal rulings, and reports; identifying an n-ary relationship among a "
        "subset of the entities; storing the relationship as a single hyperedge "
        "connecting that subset, the hyperedge carrying an arity equal to the "
        "subset size, a weight, and a provenance set identifying the sources "
        "that support the relationship; indexing the hyperedge under each of its "
        "constituent entities; and answering a query by returning hyperedges "
        "containing a queried entity together with their arities, weights, and "
        "provenance.",
        "In the same method, aggregation over a set of hyperedges reports both "
        "the mean weight and the minimum weight of the set, so that a "
        "determination conditioned on the aggregate cannot be carried by a "
        "favourable mean while a single weak relation remains unreported.",
        "In the same method, a joint-governance query takes a plurality of "
        "entities and returns hyperedges containing all of them, distinguishing "
        "relations that hold jointly from relations that hold only pairwise.",
        "In the same method, a path between two entities is a sequence of "
        "hyperedges sharing consecutive entities, and a path strength is the "
        "minimum weight over the hyperedges of the path, the path being refused "
        "when any constituent weight falls below a threshold.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Hyperedge of Arity Four",
         r"""
\node[b] (v1) at (0,0) {$v_1$};
\node[b,right=8mm of v1] (v2) {$v_2$};
\node[b,right=8mm of v2] (v3) {$v_3$};
\node[b,right=8mm of v3] (v4) {$v_4$};
\node[g,below=8mm of v2] (h) {hyperedge $h$: arity 4, weight 0.91\\provenance $\{T_1,T_2,T_3\}$};
\draw[ar] (v1)--(h); \draw[ar] (v2)--(h); \draw[ar] (v3)--(h); \draw[ar] (v4)--(h);
\node[n,below=6mm of h] {one edge, not six pairwise edges\\joint relation preserved};
"""),
        ("Aggregation With Worst Constituent",
         r"""
\node[b] (set) at (0,0) {hyperedge set\\$\{h_1,h_2,h_3,h_4\}$};
\node[g,below=8mm of set] (mean) {mean weight $\bar w=0.83$};
\node[r,below=8mm of mean] (min) {minimum weight $w_{min}=0.34$};
\node[dm,below=8mm of min] (gate) {$w_{min}<\tau$ ?};
\node[r,below=8mm of gate,xshift=-26mm] (ref) {refuse;\\name $h_3$};
\node[g,below=8mm of gate,xshift=26mm] (acc) {admit;\\report both};
\draw[ar] (set)--(mean); \draw[ar] (mean)--(min); \draw[ar] (min)--(gate);
\draw[ar] (gate)--node[above,font=\scriptsize]{yes} (ref);
\draw[ar] (gate)--node[above,font=\scriptsize]{no} (acc);
"""),
        ("Joint-Governance Query",
         r"""
\node[b] (q) at (0,0) {query $\{v_1,v_2,v_3\}$\\relations containing ALL};
\node[g,below=8mm of q] (join) {intersect entity indexes\\$I(v_1)\cap I(v_2)\cap I(v_3)$};
\node[dm,below=8mm of join] (chk) {arity $\geq 3$ ?};
\node[g,below=8mm of chk,xshift=-26mm] (yes) {return as\\jointly governing};
\node[r,below=8mm of chk,xshift=26mm] (no) {pairwise only;\\not joint};
\draw[ar] (q)--(join); \draw[ar] (join)--(chk);
\draw[ar] (chk)--node[above,font=\scriptsize]{yes} (yes);
\draw[ar] (chk)--node[above,font=\scriptsize]{no} (no);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Hyperedge.** An edge joining an arbitrary subset of vertices; its "
            "**arity** is the size of that subset.",
            "**Provenance set.** The set of sources supporting a stored "
            "relationship, retained so every edge can be traced to its evidence.",
            "**Worst-constituent aggregation.** An aggregate reported together "
            "with the minimum member of the aggregated set.",
            "**Joint-governance query.** A query returning relations that "
            "contain all queried entities, as distinct from relations containing "
            "any of them.",
        ]),
        ("2. Storage and Indexing (FIG. 1)", [
            "Referring to FIG. 1, a store 100 receives extracted entities and "
            "identified relationships. Each relationship becomes one hyperedge "
            "carrying arity, weight, and provenance, and is registered in a "
            "posting list per constituent entity. Because the arity is stored "
            "directly, joint relations are recoverable without reconstruction "
            "from pairwise edges.",
        ]),
        ("3. Worst-Constituent Aggregation (FIG. 2)", [
            "Referring to FIG. 2, an aggregator computes both mean and minimum "
            "weight over a hyperedge set and gates a determination on the "
            "minimum. Refusal names the failing hyperedge and its provenance, so "
            "the weak member is visible rather than absorbed into the average.",
        ]),
        ("4. Joint-Governance Query (FIG. 3)", [
            "Referring to FIG. 3, a joint query intersects the posting lists of "
            "the queried entities and filters results by arity at least the "
            "query size. Edges passing the filter govern all queried entities "
            "jointly; edges failing it hold only pairwise, and are reported "
            "separately as pairwise relations.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt graph storage, hyperedges, or query evaluation in the abstract. They recite a specific machine: a store holding an n-way relation among a plurality of passages as a single weighted edge, a worst-constituent aggregator evaluating the minimum member contribution of an edge, and a joint-governance query module answering from those stored edges.",
            "The result is an improvement over decomposition into binary links. Projecting an n-way relation into pairwise links records that each pair is related but not that they were related jointly, so a query for joint governance reconstructs a set that the storage never actually held, and may assemble one that was never asserted; storing the edge once preserves the constituency. The aggregator writes the worst constituent, so a weak member of a group is surfaced rather than averaged into the group's score."
        ]),
        ("6. Example Embodiment Walkthrough",
         [
            "A principle spanning verses 2:178, 2:179, 4:92 is stored as one "
            "hyperedge of arity 3 with weight 0.88 and provenance from three "
            "tafsir sources. A query on {2:178, 2:179, 4:92} returns the edge as "
            "jointly governing. An aggregate over four related edges reports mean "
            "0.83 but minimum 0.34, triggering refusal at threshold 0.5 and "
            "naming the weak edge, whose provenance shows only one "
            "non-authoritative source.",
         ]),
    ],
    claims=[
        "A computer-implemented method for operating a hypergraph knowledge base "
        "over a corpus, the method comprising: extracting entities comprising "
        "text passages, legal rulings, and narrated reports; identifying an n-ary "
        "relationship among a subset of the entities; storing the relationship as "
        "a single hyperedge connecting that subset, the hyperedge carrying an "
        "arity equal to the subset size, a weight, and a provenance set "
        "identifying sources supporting the relationship; indexing the hyperedge "
        "under each of its constituent entities; and answering a query by "
        "returning hyperedges containing a queried entity together with their "
        "arities, weights, and provenance.",
        "The method of claim 1, further comprising aggregating over a set of "
        "hyperedges by reporting both a mean weight and a minimum weight of the "
        "set, and conditioning a determination on the minimum weight exceeding a "
        "threshold, such that the determination cannot be carried by a "
        "favourable mean while a single weak relation remains unreported.",
        "The method of claim 1, further comprising performing a joint-governance "
        "query that takes a plurality of queried entities, intersects the "
        "hyperedges indexed under each queried entity, and returns only hyperedges "
        "whose arity is at least the number of queried entities, thereby "
        "distinguishing relations that hold jointly from relations holding only "
        "pairwise.",
        "The method of claim 1, further comprising computing a path between two "
        "entities as a sequence of hyperedges sharing consecutive entities, a "
        "path strength being a minimum weight over the hyperedges of the path, "
        "the path being refused when any constituent weight falls below a "
        "threshold.",
        "The method of claim 1, further comprising, responsive to a refusal, "
        "reporting the failing hyperedge, its arity, and its provenance set, so "
        "that the reason for refusal is traceable to specific evidence.",
        "The method of claim 1, wherein the hyperedge is stored in a graph "
        "database supporting edges of arbitrary arity with posting-list indexes "
        "per constituent entity.",
        "The method of claim 1, further comprising accepting an incremental "
        "insertion of a new hyperedge without reconstruction of existing "
        "hyperedges or their indexes.",
        "A hypergraph knowledge-base system comprising an entity extractor, a "
        "relationship identifier, a hyperedge store, an indexer, and a query "
        "engine, configured to perform the method of any one of claims 1 through "
        "7.",
        "A non-transitory computer-readable medium storing instructions that, "
        "when executed by one or more processors, cause the one or more "
        "processors to perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for an arity-preserving hypergraph knowledge "
              "base are disclosed. An n-ary relationship among entities is stored "
              "as a single hyperedge carrying arity, weight, and provenance, and "
              "indexed under each constituent entity, so joint relations survive "
              "storage instead of being decomposed into pairwise edges. "
              "Aggregations report mean and minimum weight together, and "
              "determinations are gated on the minimum, so a favourable mean "
              "cannot conceal a weak relation. Joint-governance queries intersect "
              "entity indexes and filter by arity, distinguishing relations that "
              "hold jointly from those holding only pairwise. Paths between "
              "entities are gated on their worst constituent and refusals name "
              "the failing edge and its provenance."),
    embodiments=[
        "In an embodiment, the weight is computed from the count and authority of "
        "provenance sources, normalised to the unit interval.",
        "In an embodiment, entities additionally include persons in a chain of "
        "transmission, and hyperedges of arity greater than two represent chain "
        "segments jointly rather than as sequences of pairwise links.",
    ],
    advantages=[
        "Storing n-ary relations as single edges preserves joint structure that "
        "pairwise decomposition destroys.",
        "Worst-constituent gating prevents favourable averages from concealing "
        "weak links.",
        "Joint-governance queries answer directly from indexes and arity rather "
        "than reconstructing relations from pairwise edges.",
        "Retained provenance makes every determination traceable to specific "
        "evidence, and refusals name the failing constituent.",
    ],
)


# ===========================================================================
#  PA-33 -- Liquid neural networks for dynamic reasoning
# ===========================================================================
PA33 = spec(
    num="PA-33",
    slug="liquid-neural-dynamic-reasoning",
    title="COMPLEXITY-ADAPTIVE LIQUID NEURAL NETWORKS WITH A REPORTED REASONING BUDGET",
    tagline="Time constants grow with input complexity so hard sequences receive more recurrence, and the budget consumed is reported.",
    field=("This disclosure relates to recurrent neural architectures, and more "
           "particularly to a liquid neural network whose cell time constants "
           "are set by a measurable complexity signal of the input sequence, "
           "yielding an effective reasoning depth that varies per input together "
           "with a reported reasoning-budget value per sequence."),
    background=[
        "Recurrent networks apply the same number of update steps to every "
        "input. Sequences that are short or locally simple receive the same "
        "computation as sequences whose resolution requires many steps, and no "
        "record distinguishes how much computation each input actually consumed.",
        "Liquid time-constant cells adapt their dynamics, but prior "
        "implementations adapt from learned gates without an externally "
        "measurable complexity signal, so the effective depth of computation "
        "for a given input is neither predictable before execution nor "
        "reportable after it.",
        "A further deficiency: without a reported budget there is no basis for "
        "cost attribution or regression testing. A change in effective depth "
        "after retraining is invisible: the same input costs a different amount "
        "to process and nothing in the output records the difference.",
        "A need exists for an architecture in which time constants are set by a "
        "measurable input-complexity signal, effective reasoning depth varies "
        "with that signal, and the budget consumed is reported per sequence so "
        "that depth changes are observable and attributable.",
    ],
    summary=[
        "A method for sequence processing with a liquid neural network, the "
        "method comprising: computing a complexity signal for an input sequence "
        "from a measurable property of that sequence; setting, for each liquid "
        "cell, a time constant as a function of the complexity signal; evolving "
        "the cell state for a number of steps determined by the time constant; "
        "and outputting a reasoning result together with a reasoning-budget "
        "value computed from the time constants of the cells for that sequence.",
        "In the same method, the complexity signal is computed from the "
        "sequence's length-normalised entropy, its proportion of rare tokens "
        "under a corpus reference distribution, or a combination of both, so the "
        "signal is measurable before the network runs.",
        "In the same method, the reasoning-budget value is compared against a "
        "stored baseline for the same input, and a deviation exceeding a "
        "threshold is reported as a depth regression, making effective-compute "
        "changes observable across retraining.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Complexity Signal Setting Time Constants",
         r"""
\node[b] (seq) at (0,0) {input sequence};
\node[g,below=8mm of seq] (cs) {complexity signal $c$\\entropy + rare-token rate};
\node[dm,below=8mm of cs] (tc) {time constant\\$\tau=\tau_{min}+(\tau_{max}-\tau_{min})\sigma(wc+b)$};
\node[n,below=7mm of tc] {more steps for complex input};
\draw[ar] (seq)--(cs); \draw[ar] (cs)--(tc);
"""),
        ("Budget Reporting and Regression Gate",
         r"""
\node[b] (cells) at (0,0) {liquid cells\\$\tau_1..\tau_m$};
\node[g,below=8mm of cells] (budget) {budget $B=\sum_{i}\tau_{i}$};
\node[dm,below=8mm of budget] (base) {compare to stored baseline $B_0$};
\node[r,below=8mm of base,xshift=-26mm] (reg) {deviation $> \theta$\\report depth regression};
\node[g,below=8mm of base,xshift=26mm] (ok) {within band;\\report $B$};
\draw[ar] (cells)--(budget); \draw[ar] (budget)--(base);
\draw[ar] (base)--node[above,font=\scriptsize]{yes} (reg);
\draw[ar] (base)--node[above,font=\scriptsize]{no} (ok);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Complexity signal $c$.** A scalar measurable from the input "
            "sequence before network execution, such as length-normalised "
            "entropy or rare-token rate.",
            "**Time constant $\\tau$.** Parameter of a liquid cell controlling "
            "state persistence and thus the number of update steps applied.",
            "**Reasoning budget $B$.** The sum of time constants over the cells "
            "for a given sequence, reported with the result.",
            "**Depth regression.** A deviation of the current budget from a "
            "stored baseline for the same input beyond a threshold.",
        ]),
        ("2. Complexity-Driven Time Constants (FIG. 1)", [
            "Referring to FIG. 1, a controller computes the complexity signal "
            "from entropy and rare-token rate, then maps it through a logistic "
            "function to a time constant bounded between $\\tau_{min}$ and "
            "$\\tau_{max}$. "
            "Because the signal is measured before execution, effective depth is "
            "predictable per input rather than emerging only after training.",
        ]),
        ("3. Budget Reporting and Regression (FIG. 2)", [
            "Referring to FIG. 2, the budget consumed by a sequence is summed "
            "from the cell time constants and reported alongside the result. A "
            "stored baseline per input permits regression detection: if the "
            "current budget deviates from the baseline beyond a threshold after "
            "retraining, a depth regression is reported, making effective-compute "
            "changes observable rather than silent.",
        ]),
        ("4. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt recurrence, time constants, or budget management in the abstract. They recite a specific machine: a complexity estimator computing a complexity value for an input sequence, a time-constant controller setting a recurrence time constant as an increasing function of that value, a recurrence evaluator executing the sequence under the set constant, a budget reporter computing the compute budget consumed, and a regression checker comparing the consumed budget against a stored reference.",
            "The result is an improvement over a fixed timescale, and it is measured. A fixed-timescale cell spends the same budget on a hard sequence as on a trivial one and emits no figure describing what it spent, so no input can be said to have received more computation than another; here the controller differentiates them and the reporter writes the budget consumed, making the allocation an output value and a regression in that value detectable."
        ]),
        ("5. Example Embodiment Walkthrough",
         [
            "A simple liturgical formula yields entropy 0.31 and rare-token rate "
            "0.02, mapping to $\\tau$ near $\\tau_{min}$ and a budget of 8.4. A dense legal "
            "passage yields entropy 0.74 and rare-token rate 0.19, mapping to tau "
            "near $\\tau_{max}$ and a budget of 41.2. After retraining, the same legal "
            "passage consumes 52.7, deviating 28 percent from baseline 41.2, and a "
            "depth regression is reported with the input identified.",
         ]),
    ],
    claims=[
        "A computer-implemented method for sequence processing with a liquid "
        "neural network, the method comprising: computing a complexity signal for "
        "an input sequence from a measurable property of that sequence; setting, "
        "for each liquid cell, a time constant as a function of the complexity "
        "signal; evolving the cell state for a number of steps determined by the "
        "time constant; and outputting a reasoning result together with a "
        "reasoning-budget value computed from the time constants of the cells for "
        "that sequence.",
        "The method of claim 1, wherein the complexity signal is computed from "
        "length-normalised entropy of the sequence, a proportion of rare tokens "
        "under a corpus reference distribution, or a combination of both.",
        "The method of claim 1, wherein the time constant is set as "
        "$\\tau = \\tau_{min} + (\\tau_{max} - \\tau_{min})\\,\\sigma(w c + b)$ "
        "with learned parameters $w$ and $b$.",
        "The method of claim 1, further comprising comparing the reasoning-budget "
        "value against a stored baseline for the same input and reporting a depth "
        "regression when the deviation exceeds a threshold.",
        "The method of claim 4, further comprising identifying the input "
        "associated with the depth regression, such that effective-compute "
        "changes after retraining are attributable to specific inputs.",
        "The method of claim 1, further comprising attributing a resource cost to "
        "each processed sequence in proportion to its reasoning-budget value.",
        "The method of claim 1, wherein the reasoning result is a classification, "
        "a generated commentary, or a structured extraction over the sequence.",
        "A sequence-processing system comprising a complexity-signal computer, a "
        "time-constant setter, liquid cells, and a budget reporter, configured to "
        "perform the method of any one of claims 1 through 7.",
        "A non-transitory computer-readable medium storing instructions that, "
        "when executed by one or more processors, cause the one or more "
        "processors to perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for complexity-adaptive liquid neural networks "
              "with reported reasoning budgets are disclosed. A complexity signal "
              "is computed from measurable properties of the input sequence before "
              "execution, and each liquid cell's time constant is set as a function "
              "of that signal, so complex sequences receive more recurrence steps "
              "than simple ones. The reasoning result is output together with a "
              "reasoning-budget value summed from the cell time constants. "
              "Comparing the budget against a stored baseline for the same input "
              "detects depth regressions after retraining, making effective-compute "
              "changes observable and attributable to specific inputs rather than "
              "silent."),
    embodiments=[
        "In an embodiment, the complexity signal combines entropy and rare-token "
        "rate as a weighted sum, with weights fitted on a calibration set.",
        "In an embodiment, budgets are aggregated per batch to produce a cost "
        "attribution report for billing or capacity planning.",
    ],
    advantages=[
        "Effective computation per input is set by a measurable pre-execution "
        "signal, making depth predictable rather than emergent.",
        "The reported budget supplies a per-input measurement that enables cost "
        "attribution and capacity planning.",
        "Baseline comparison turns silent effective-compute changes after "
        "retraining into explicit, attributable regression reports.",
        "Complex sequences receive more recurrence while simple ones are "
        "processed cheaply, without separate models per difficulty band.",
    ],
)


# ===========================================================================
#  PA-34 -- Multi-agent theological debate framework
# ===========================================================================
PA34 = spec(
    num="PA-34",
    slug="multi-agent-theological-debate",
    title="STRUCTURED MULTI-AGENT DEBATE WITH VERIFIER GATE FOR RELIGIOUS DETERMINATIONS",
    tagline="Advocate, critic, and verifier agents reach a determination only when evidence gates and a consensus threshold are met.",
    field=("This disclosure relates to multi-agent deliberation systems, and "
           "more particularly to a debate framework in which an advocate agent "
           "and a critic agent exchange position statements under an evidence "
           "gate requiring each positive claim to cite stored sources, and a "
           "verifier agent admits a determination only when a consensus "
           "threshold and the evidence gate are both satisfied, the full "
           "deliberation record being retained."),
    background=[
        "Multi-agent language-model systems produce reasoned outputs, but "
        "typically allow a determination to be emitted after a fixed number of "
        "exchange rounds irrespective of whether the agents agree or whether "
        "the claims were substantiated.",
        "Two deficiencies follow. First, an unsubstantiated claim can steer the "
        "outcome: nothing prevents an agent from asserting a position without "
        "citation, and a fluent assertion is not distinguished from an "
        "evidenced one. Second, disagreement is resolved silently: when agents "
        "diverge, the framework still emits one answer, discarding the record "
        "of what was contested and on what grounds.",
        "A need exists for a debate framework in which positive claims must "
        "pass an evidence gate, in which a determination is withheld unless a "
        "consensus threshold is met, and in which the deliberation record, "
        "including unresolved dissent, is retained and reported.",
    ],
    summary=[
        "A method for multi-agent deliberation over a question, the method "
        "comprising: providing an advocate agent and a critic agent with access "
        "to a store of citable sources; iterating exchanges in which the "
        "advocate advances a position statement and the critic advances an "
        "objection; validating each positive claim against the evidence gate by "
        "requiring a citation resolvable to a stored source and rejecting "
        "uncited claims from counting toward agreement; computing an agreement "
        "measure across the agents' position statements; and admitting a "
        "determination only when the agreement measure meets a consensus "
        "threshold and every claim counted toward it passed the evidence gate, "
        "otherwise outputting an unresolved status together with the contested "
        "points.",
        "In the same method, a verifier agent, distinct from advocate and "
        "critic, performs the admission decision and recomputes the agreement "
        "measure from the retained deliberation record rather than from the "
        "agents' self-reports.",
        "In the same method, the deliberation record is retained in full, "
        "including rejected claims, the objections sustained against them, and "
        "any dissent remaining at termination, and is reported with the "
        "determination or unresolved status.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Advocate-Critic Exchange Under Evidence Gate",
         r"""
\node[b] (adv) at (0,0) {advocate\\position statement};
\node[g,right=10mm of adv] (gate) {evidence gate\\citation resolves?};
\node[g,right=10mm of gate] (crit) {critic\\objection};
\node[r,below=9mm of gate] (rej) {uncited claim rejected\\recorded, not counted};
\draw[ar] (adv)--(gate); \draw[ar] (gate)--(crit);
\draw[ar] (gate.south)--(rej.north);
"""),
        ("Verifier Admission Decision",
         r"""
\node[b] (rec) at (0,0) {deliberation record\\recomputed by verifier};
\node[g,below=8mm of rec] (agr) {agreement measure $A$};
\node[dm,below=8mm of agr] (gate2) {$A\geq\tau$ AND all counted\\claims passed gate ?};
\node[g,below=8mm of gate2,xshift=-26mm] (det) {admit determination\\+ record};
\node[r,below=8mm of gate2,xshift=26mm] (unr) {unresolved status\\+ contested points};
\draw[ar] (rec)--(agr); \draw[ar] (agr)--(gate2);
\draw[ar] (gate2)--node[above,font=\scriptsize]{yes} (det);
\draw[ar] (gate2)--node[above,font=\scriptsize]{no} (unr);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Evidence gate.** A validation rule requiring each positive claim "
            "to carry a citation resolvable to a stored source; claims failing "
            "the gate are rejected and do not count toward agreement.",
            "**Agreement measure $A$.** The fraction of position statements on "
            "which the agents converge, computed over claims that passed the "
            "gate.",
            "**Consensus threshold $\\tau$.** The minimum agreement required for "
            "admission of a determination.",
            "**Deliberation record.** The retained exchange: positions, "
            "objections, rejected claims with grounds, and residual dissent.",
        ]),
        ("2. Gated Exchange (FIG. 1)", [
            "Referring to FIG. 1, the advocate advances a position statement "
            "whose positive claims are checked against the store; each claim "
            "must resolve to a source or be rejected. The critic sees only "
            "gate-passing claims as substantive and may object on grounds that "
            "are themselves recorded. Rejected claims are retained in the record "
            "with the reason for rejection, never silently dropped.",
        ]),
        ("3. Admission Decision (FIG. 2)", [
            "Referring to FIG. 2, the verifier recomputes agreement from the "
            "record rather than trusting agent self-reports, then applies the "
            "conjunction: the consensus threshold must be met and every counted "
            "claim must have passed the gate. If either condition fails, an "
            "unresolved status is output together with the contested points and "
            "the dissenting positions, rather than a forced answer.",
        ]),
        ("4. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt multi-agent deliberation, voting, or consensus in the abstract. They recite a specific machine: an advocate agent proposing a determination, a critic agent challenging it, a verifier agent evaluating evidence offered for it, an evidence gate that withholds the proposal where the evidence does not satisfy a stored condition, a consensus-threshold computer, and an admission module writing a determination only where the gate holds and the threshold is met.",
            "The result is an improvement over emission on proposal. An arrangement that records whatever an agent proposes writes determinations unsupported by evidence into the store, where they are read as established; here the gate suppresses them, so an unsupported proposal results in no determination being written at all, which is observable, rather than a wrong one being written, which is not. Both the gate outcome and the consensus count are stored."
        ]),
        ("5. Example Embodiment Walkthrough",
         [
            "On a question of ritual specification, the advocate advances three "
            "claims; two resolve to stored sources, one does not and is rejected. "
            "The critic sustains an objection against one of the surviving claims. "
            "Agreement over gate-passing claims is 0.67 against threshold 0.75, so "
            "the verifier withholds determination and outputs unresolved status "
            "with the two contested points and the rejected claim recorded. A "
            "second round cites an additional source for the contested claim, "
            "agreement reaches 1.00, and the determination is admitted with the "
            "full record attached.",
         ]),
    ],
    claims=[
        "A computer-implemented method for multi-agent deliberation over a "
        "question, the method comprising: providing an advocate agent and a "
        "critic agent with access to a store of citable sources; iterating "
        "exchanges in which the advocate advances a position statement and the "
        "critic advances an objection; validating each positive claim against an "
        "evidence gate by requiring a citation resolvable to a stored source and "
        "rejecting uncited claims from counting toward agreement; computing an "
        "agreement measure across the agents' position statements; and admitting "
        "a determination only when the agreement measure meets a consensus "
        "threshold and every claim counted toward it passed the evidence gate, "
        "otherwise outputting an unresolved status together with the contested "
        "points.",
        "The method of claim 1, wherein a verifier agent distinct from the "
        "advocate and critic agents performs the admission decision and "
        "recomputes the agreement measure from a retained deliberation record "
        "rather than from the agents' self-reports.",
        "The method of claim 1, further comprising retaining in the deliberation "
        "record every rejected claim together with the reason for its rejection "
        "and every objection sustained against a surviving claim.",
        "The method of claim 1, further comprising outputting the deliberation "
        "record together with the determination or the unresolved status, the "
        "record including any dissent remaining at termination.",
        "The method of claim 1, wherein the consensus threshold is not met, the "
        "method further comprising iterating a further exchange and withholding "
        "determination until either the threshold is met or a maximum round "
        "count is reached.",
        "The method of claim 4, wherein the unresolved status identifies each "
        "contested point and the positions held on it, such that no forced "
        "answer is produced from an unresolved disagreement.",
        "The method of claim 1, wherein a claim counts toward agreement only "
        "when it passed the evidence gate, so that uncited assertions cannot "
        "steer the determination.",
        "A deliberation system comprising an advocate agent, a critic agent, an "
        "evidence gate, and a verifier agent, configured to perform the method of "
        "any one of claims 1 through 7.",
        "A non-transitory computer-readable medium storing instructions that, "
        "when executed by one or more processors, cause the one or more "
        "processors to perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for structured multi-agent debate with an "
              "evidence gate and verifier admission are disclosed. An advocate "
              "agent and a critic agent exchange position statements over a store "
              "of citable sources; each positive claim must resolve to a stored "
              "source or be rejected and excluded from agreement. A verifier "
              "agent distinct from the disputants recomputes the agreement measure "
              "from the retained deliberation record and admits a determination "
              "only when the consensus threshold is met and every counted claim "
              "passed the gate; otherwise an unresolved status is output with the "
              "contested points. The full record, including rejected claims with "
              "grounds, sustained objections, and residual dissent, is retained "
              "and reported alongside the result."),
    embodiments=[
        "In an embodiment, the consensus threshold is a fixed fraction of "
        "gate-passing position statements, set per domain by an operator.",
        "In an embodiment, the store of citable sources is a hypergraph knowledge "
        "base, and each citation resolves to a hyperedge carrying provenance.",
    ],
    advantages=[
        "The evidence gate prevents uncited assertions from steering the "
        "outcome, distinguishing substantiated claims from fluent ones.",
        "Admission requires both consensus and gate passage, so disagreement is "
        "surfaced as an explicit unresolved status instead of a forced answer.",
        "Independent recomputation by a verifier removes reliance on agent "
        "self-reports of agreement.",
        "The retained deliberation record makes every determination auditable, "
        "including what was contested, rejected, and why.",
    ],
)


# ===========================================================================
#  PA-35 -- Quantum-inspired tafsir
# ===========================================================================
PA35 = spec(
    num="PA-35",
    slug="quantum-inspired-tafsir",
    title="AMBIGUITY-PRESERVING TAFSIR VIA SUPERPOSED INTERPRETATION STATES",
    tagline="Holds multiple candidate readings as a normalised superposition with interference between readings, collapsing only on query.",
    field=("This disclosure relates to computational text interpretation, and "
           "more particularly to a method representing a text passage's candidate "
           "readings as a normalised superposition of interpretation states, "
           "computing interference between readings of distinct passages, and "
           "collapsing to a single reading only on query under a stated "
           "collapse rule, so that ambiguity is retained rather than discarded "
           "at encode time."),
    background=[
        "Interpretation systems conventionally resolve ambiguity at ingestion: "
        "a passage is assigned one reading, or a ranked list of readings with "
        "point scores. Once resolved, the alternative readings and their "
        "relative weight are no longer available to downstream queries, and "
        "queries sensitive to different aspects of the passage must re-run the "
        "resolution.",
        "Ranking also loses a distinct phenomenon: readings of two passages "
        "may reinforce or cancel one another when the passages are considered "
        "together, which is central to harmonising passages in a layered "
        "corpus. Point scores per passage carry no representation of "
        "cross-passage interaction.",
        "A further deficiency: ambiguity resolution is typically irreversible "
        "and unauditable. Nothing records what alternatives existed, their "
        "amplitudes, or which collapse rule produced the retained reading.",
        "A need exists for a representation that retains candidate readings as "
        "a normalised superposition, models reinforcement and cancellation "
        "between readings across passages, and defers collapse to query time "
        "under a recorded, re-runnable collapse rule.",
    ],
    summary=[
        "A method for interpreting a passage of a text, the method comprising: "
        "identifying a plurality of candidate readings of the passage; "
        "assigning each candidate reading a complex amplitude and normalising "
        "the amplitudes so that the sum of squared magnitudes equals one, "
        "forming a superposition state for the passage; retaining the "
        "superposition state without collapsing to any single reading; and on a "
        "query specifying an aspect of the passage, collapsing the superposition "
        "to one reading under a recorded collapse rule and outputting that "
        "reading together with the amplitudes of the alternatives.",
        "In the same method, an interference term between readings of two "
        "distinct passages is computed as twice the real part of the product of "
        "one passage's amplitude and the conjugate of the other's, so that "
        "readings which reinforce are distinguishable from readings which "
        "cancel when the passages are considered jointly.",
        "In the same method, the collapse rule is a function of the query aspect, "
        "recorded with the collapsed reading so the collapse is reproducible and "
        "re-runnable under a different rule without re-encoding.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Superposed Readings of One Passage",
         r"""
\node[b] (p) at (0,0) {passage $p$};
\node[g,below=8mm of p] (readings) {readings $r_1,r_2,r_3$\\amplitudes $\alpha_1,\alpha_2,\alpha_3$};
\node[dm,below=8mm of readings] (norm) {$|\alpha_1|^2+|\alpha_2|^2+|\alpha_3|^2=1$};
\node[n,below=7mm of norm] {no collapse at encode;\\ambiguity retained};
\draw[ar] (p)--(readings); \draw[ar] (readings)--(norm);
"""),
        ("Interference Between Two Passages",
         r"""
\node[b] (a) at (0,0) {$\alpha$ of $r$ in $p_1$};
\node[b,right=10mm of a] (b) {$\bar\beta$ conjugate of $s$ in $p_2$};
\node[g,below=9mm of b] (inter) {interference $2\,\mathrm{Re}(\alpha\bar\beta)$};
\node[dm,below=9mm of inter] (sign) {$>0$ reinforce, $<0$ cancel};
\draw[ar] (a)--(inter); \draw[ar] (b)--(inter);
"""),
        ("Aspect-Conditioned Collapse at Query",
         r"""
\node[b] (q) at (0,0) {query specifies aspect $a$};
\node[g,below=8mm of q] (rule) {recorded collapse rule $R_a$};
\node[dm,below=8mm of rule] (coll) {collapse to reading $r^*$};
\node[n,below=7mm of coll] {output $r^*$ plus amplitudes of alternatives,\\rule recorded for re-run};
\draw[ar] (q)--(rule); \draw[ar] (rule)--(coll);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Candidate reading.** A distinct interpretation of a passage.",
            "**Amplitude.** A complex number assigned to a reading; squared "
            "magnitude gives the reading's weight, and the set is normalised to "
            "sum one.",
            "**Superposition state.** The retained vector of amplitudes before "
            "any collapse.",
            "**Interference term.** Twice the real part of the product of one "
            "reading's amplitude and the conjugate of another's, indicating "
            "reinforcement when positive and cancellation when negative.",
            "**Collapse rule $R_a$.** A recorded function of the query aspect "
            "selecting one reading from the superposition.",
        ]),
        ("2. Encoding Without Collapse (FIG. 1)", [
            "Referring to FIG. 1, the encoder identifies candidate readings and "
            "assigns amplitudes, normalising them to unit squared sum. The "
            "superposition is stored as-is. Unlike ranked lists, no reading is "
            "discarded and the full ambiguity structure remains available to "
            "every later query.",
        ]),
        ("3. Cross-Passage Interference (FIG. 2)", [
            "Referring to FIG. 2, when two passages are considered jointly, each "
            "reading pair contributes an interference term 2*Re(alpha*conj(beta)). "
            "Positive terms mark readings that reinforce across passages; "
            "negative terms mark readings that cancel, which identifies tensions "
            "that per-passage point scores cannot represent.",
        ]),
        ("4. Aspect-Conditioned Collapse (FIG. 3)", [
            "Referring to FIG. 3, collapse is deferred to query time. The query "
            "specifies an aspect, the recorded collapse rule selects a reading, "
            "and both the selected reading and the alternative amplitudes are "
            "output. The rule is stored with the result so the collapse can be "
            "re-run under a different rule without re-encoding the passage.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt superposition, interference, or query evaluation in the abstract. They recite a specific machine: a candidate store holding a plurality of readings as a normalised superposition, an interference computer coupling a reading in one passage with a reading in another, and an aspect-conditioned collapse module computing a concrete reading only when a query specifying an aspect is received.",
            "The result is an improvement over resolution at load time. A merger that selects one reading when the corpus is loaded discards the alternatives and cannot represent a passage bearing on another, because the connection is never computed; here the state is held normalised and the cross-passage coupling is computed as a stored value, so the alternatives survive until they are needed. The collapsed answer is written per query aspect, so two queries over the same stored state may yield different readings without either having been overwritten."
        ]),
        ("6. Example Embodiment Walkthrough",
         [
            "A verse with three candidate readings receives amplitudes 0.6, 0.5, "
            "and 0.62 normalised to unit sum, and is retained uncollapsed. A "
            "second passage bearing on the same issue has readings whose "
            "interference with the first passage's primary reading is -0.21, "
            "marking cancellation and flagging a tension for review. A query on "
            "the legal aspect applies rule $R_{legal}$, collapses to the primary "
            "reading, and outputs it with the alternative weights 0.36 and 0.24 "
            "and the rule identifier, so a later query under a theological aspect "
            "can re-collapse differently from the same stored state.",
         ]),
    ],
    claims=[
        "A computer-implemented method for interpreting a passage of a text, the "
        "method comprising: identifying a plurality of candidate readings of the "
        "passage; assigning each candidate reading a complex amplitude and "
        "normalising the amplitudes so that a sum of squared magnitudes equals "
        "one, forming a superposition state for the passage; retaining the "
        "superposition state without collapsing to any single reading; and on a "
        "query specifying an aspect of the passage, collapsing the superposition "
        "to one reading under a recorded collapse rule and outputting that "
        "reading together with the amplitudes of the alternatives.",
        "The method of claim 1, further comprising computing an interference term "
        "between a reading of the passage and a reading of a distinct passage as "
        "twice a real part of a product of one amplitude and a conjugate of the "
        "other, a positive term indicating reinforcement and a negative term "
        "indicating cancellation.",
        "The method of claim 1, wherein the collapse rule is a function of the "
        "query aspect, and the rule is recorded with the collapsed reading such "
        "that the collapse is reproducible and re-runnable under a different rule "
        "without re-encoding the passage.",
        "The method of claim 1, further comprising outputting the amplitudes of "
        "the non-selected alternatives with the selected reading, so that the "
        "residual ambiguity remains visible after collapse.",
        "The method of claim 2, further comprising flagging a tension when an "
        "interference term between two passages is negative beyond a threshold, "
        "the flag identifying both passages and the readings involved.",
        "The method of claim 1, wherein the candidate readings are identified by "
        "a language model constrained to a vocabulary of reading types, and the "
        "amplitudes are derived from the model's normalised scores over that "
        "vocabulary.",
        "The method of claim 1, further comprising retaining a plurality of "
        "superposition states for a plurality of passages and collapsing each "
        "independently per query, such that distinct queries over the same corpus "
        "may yield different readings without conflict in storage.",
        "An interpretation system comprising a reading identifier, an amplitude "
        "assigner, a superposition store, an interference computer, and a "
        "collapse engine, configured to perform the method of any one of claims 1 "
        "through 7.",
        "A non-transitory computer-readable medium storing instructions that, "
        "when executed by one or more processors, cause the one or more "
        "processors to perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for ambiguity-preserving interpretation via "
              "superposed reading states are disclosed. Candidate readings of a "
              "passage are assigned complex amplitudes and normalised to unit "
              "squared sum, and the resulting superposition is retained without "
              "collapse, so ambiguity survives ingestion. Interference between "
              "readings of distinct passages is computed as twice the real part "
              "of an amplitude-conjugate product, marking reinforcement or "
              "cancellation and exposing cross-passage tensions that point scores "
              "cannot represent. Collapse is deferred to query time under a "
              "recorded, aspect-conditioned collapse rule; the selected reading is "
              "output together with alternative amplitudes and the rule, making "
              "the collapse reproducible and re-runnable under a different rule "
              "without re-encoding."),
    embodiments=[
        "In an embodiment, amplitudes are initialised from a language model's "
        "normalised scores over a fixed reading vocabulary and refined by "
        "expectation-maximisation against commentary evidence.",
        "In an embodiment, interference terms are aggregated over all reading "
        "pairs of two passages to produce a single passage-pair tension score.",
    ],
    advantages=[
        "Ambiguity is retained at encode time instead of being resolved "
        "irreversibly, keeping alternatives available to every later query.",
        "Cross-passage interference represents reinforcement and cancellation "
        "between readings, a phenomenon invisible to per-passage point scores.",
        "Aspect-conditioned collapse lets different queries yield different "
        "readings from one stored state without storage conflict.",
        "Recording the collapse rule makes each interpretation reproducible and "
        "auditable, including what alternatives existed and their weights.",
    ],
)


# ===========================================================================
#  PA-36 -- Topos-theoretic approach to Quranic analysis
# ===========================================================================
PA36 = spec(
    num="PA-36",
    slug="topos-theoretic-quranic-analysis",
    title="TOPOS-THEORETIC CONSISTENCY ANALYSIS OF A RELIGIOUS CORPUS",
    tagline="Models corpus doctrines as a topos and detects inconsistencies as failures of global sections.",
    field=("This disclosure relates to formal knowledge representation for "
           "religious corpora, and more particularly to a method modelling the "
           "doctrines and legal propositions of a corpus as a topos in which "
           "local contexts become open sets, propositions become sheaves of "
           "truth values, and a global inconsistency is detected as the failure "
           "of a family of locally consistent propositions to admit a global "
           "section."),
    background=[
        "A large religious corpus contains many propositions that hold locally "
        "within a context -- a chapter, a legal domain, a historical setting -- "
        "and propositions that purport to hold universally. Classical "
        "consistency checking flattens all propositions into one global logic, "
        "which conflates two distinct situations: a genuine contradiction, and "
        "two propositions that are each sound in their own context but appear "
        "conflicting only because their contexts were ignored.",
        "Conflating the two produces false alarms on context-dependent "
        "propositions, while suppressing real contradictions in the desire to "
        "avoid them. Existing tools therefore either over-report conflicts or "
        "under-report them, with no principled way to distinguish the cases.",
        "Topos theory supplies exactly the missing structure: an object "
        "internal to a topos can hold different truth values on different open "
        "sets of a site, and a family of local truths yields a genuine global "
        "truth only when it admits a global section. Failure of gluing is "
        "precisely a local-to-global inconsistency, distinguishable from mere "
        "context difference.",
        "A need exists for a method that represents corpus propositions "
        "internal to a topos, checks local consistency per context, and "
        "isolates global inconsistency as failure of the sheaf of propositions "
        "to admit a global section, reporting the offending open sets.",
    ],
    summary=[
        "A method for consistency analysis of a religious corpus, the method "
        "comprising: parsing propositions from the corpus; assigning each "
        "proposition to a context and forming a site whose open sets are "
        "contexts; defining, for each open set, a sheaf of truth values "
        "assigning to the open set the propositions true within it; checking "
        "local consistency on each open set; and testing whether the family of "
        "local truth assignments admits a global section, the absence of a "
        "global section being reported as a global inconsistency localised to "
        "the open sets whose restrictions disagree.",
        "In the same method, the restriction maps between overlapping contexts "
        "are computed by entailment within a description logic over the "
        "corpus, so that a proposition true in a narrower context restricts to "
        "the propositions it entails in the overlap.",
        "In the same method, the global section test is performed by "
        "attempting to glue consistent local sections pairwise across all "
        "overlaps and reporting the minimal cover of open sets on which "
        "gluing fails, thereby localising the inconsistency.",
        "In the same method, a proposition holding in every context but "
        "admitting no uniform truth value is classified as context-sensitive "
        "rather than contradictory, distinguishing it from a genuine "
        "contradiction that fails even locally.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Site of Contexts and Sheaf of Truth Values",
         r"""
\node[b] (c1) at (0,0) {context $U_1$: Makkan};
\node[b,right=10mm of c1] (c2) {context $U_2$: Madinan};
\node[b,right=10mm of c2] (c3) {context $U_3$: legal};
\node[g,below=9mm of c2] (sh) {sheaf $F$: open set $\to$ truth values};
\node[dm,below=9mm of sh] (res) {restriction maps on overlaps};
\node[n,below=7mm of res] {different contexts may hold different truth values};
\draw[ar] (c1)--(sh); \draw[ar] (c2)--(sh); \draw[ar] (c3)--(sh);
"""),
        ("Global Section Test",
         r"""
\node[b] (loc) at (0,0) {local sections on $U_1,U_2,U_3$};
\node[g,below=8mm of loc] (glue) {pairwise gluing on all overlaps};
\node[dm,below=8mm of glue] (test) {global section exists ?};
\node[g,below=8mm of test,xshift=-27mm] (yes) {corpus locally and\\\\globally consistent};
\node[r,below=8mm of test,xshift=27mm] (no) {global inconsistency;\\\\report failing cover};
\draw[ar] (loc)--(glue); \draw[ar] (glue)--(test);
\draw[ar] (test)--node[above,font=\scriptsize]{yes} (yes);
\draw[ar] (test)--node[above,font=\scriptsize]{no} (no);
"""),
        ("Context-Sensitive Versus Contradictory",
         r"""
\node[b] (p) at (0,0) {proposition $p$};
\node[g,below=8mm of p] (local) {locally consistent on every $U_i$ ?};
\node[dm,below=8mm of local] (glob) {global section exists ?};
\node[g,below=8mm of glob,xshift=-27mm] (cs) {context-sensitive;\\\\not contradictory};
\node[r,below=8mm of glob,xshift=27mm] (contra) {contradiction: even local\\\\consistency fails};
\draw[ar] (p)--(local); \draw[ar] (local)--(glob);
\draw[ar] (glob)--node[above,font=\scriptsize]{yes} (cs);
\draw[ar] (glob)--node[above,font=\scriptsize]{no} (contra);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Site.** A category of contexts (chapters, legal domains, "
            "historical settings) with covers, forming the base on which "
            "sheaves are defined.",
            "**Sheaf of truth values $F$.** An assignment sending each open "
            "set $U$ to the truth values of propositions within $U$, with "
            "restriction maps on overlaps.",
            "**Global section.** An assignment of a truth value to every open "
            "set consistent with all restriction maps; existence means the "
            "local propositions glue to a globally consistent whole.",
            "**Context-sensitive.** A proposition that is locally consistent "
            "everywhere but admits no uniform global truth value.",
        ]),
        ("2. Encoding the Corpus (FIG. 1)", [
            "Referring to FIG. 1, propositions are parsed from the corpus and "
            "assigned to contexts, forming a site. The sheaf assigns to each "
            "context the propositions true within it, and restriction maps on "
            "overlaps are computed by entailment in a description logic over "
            "the corpus. Local consistency of each open set is checked "
            "independently before any global test.",
        ]),
        ("3. Global Section Test (FIG. 2)", [
            "Referring to FIG. 2, local sections are glued pairwise across "
            "all overlaps. If gluing succeeds everywhere, a global section "
            "exists and the corpus is globally consistent under the "
            "encoding. If gluing fails, the minimal cover of open sets on "
            "which it fails is reported, localising the inconsistency rather "
            "than reporting a bare conflict.",
        ]),
        ("4. Context-Sensitive Versus Contradictory (FIG. 3)", [
            "Referring to FIG. 3, the method separates two cases that "
            "classical checkers conflate: a proposition locally consistent on "
            "every context but failing global gluing is context-sensitive, "
            "while a proposition failing local consistency even on a single "
            "context is a genuine contradiction. Reporting the distinction "
            "prevents false alarms on context-dependent propositions.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt topos theory, global sections, or consistency checking in the abstract. They recite a specific machine: a doctrine store, a morphism store recording the contexts in which doctrines relate, a global-section test evaluating whether a consistent assignment exists across the recorded contexts, a classifier assigning a failed test to a context-sensitive or a contradictory disposition, and a reporter writing the disposition.",
            "The result is an improvement over a conflict flag. A rule checker that finds two incompatible doctrines reports the conflict and stops, so a pair that holds in different contexts is logged as an error and investigated as one; the classifier separates the two dispositions after the test fails, so a context-sensitive pair is written as such and a genuine contradiction is written as one. The distinction depends on the morphism store's context records, which the checker writes as it runs."
        ]),
        ("6. Example Embodiment Walkthrough",
         [
             "A corpus is encoded with contexts for Makkan material, Madinan "
             "material, and a legal domain overlapping both. A proposition "
             "true in the legal domain restricts into each overlap by "
             "entailment; all local consistency checks pass. The global "
             "section test glues pairwise and succeeds, so the corpus is "
             "reported consistent. A second proposition holds on the Makkan "
             "and legal contexts but fails to glue onto the Madinan context, "
             "and the failing cover {U1, U3} is reported as a local-to-global "
             "inconsistency with the offending propositions identified, rather "
             "than as an undifferentiated conflict.",
         ]),
    ],
    claims=[
        "A computer-implemented method for consistency analysis of a corpus, "
        "the method comprising: parsing propositions from the corpus; "
        "assigning each proposition to a context and forming a site whose open "
        "sets are contexts; defining, for each open set, a sheaf of truth "
        "values assigning to the open set the propositions true within it; "
        "checking local consistency on each open set; and testing whether the "
        "family of local truth assignments admits a global section, the absence "
        "of a global section being reported as a global inconsistency "
        "localised to the open sets whose restrictions disagree.",
        "The method of claim 1, wherein restriction maps between overlapping "
        "contexts are computed by entailment within a description logic over "
        "the corpus, so that a proposition true in a narrower context "
        "restricts to the propositions it entails in the overlap.",
        "The method of claim 1, wherein the global section test is performed "
        "by gluing consistent local sections pairwise across all overlaps and "
        "reporting a minimal cover of open sets on which gluing fails.",
        "The method of claim 1, further comprising classifying a proposition "
        "that is locally consistent on every open set but admits no global "
        "section as context-sensitive rather than contradictory.",
        "The method of claim 1, further comprising reporting, with each "
        "detected inconsistency, the propositions involved and the contexts on "
        "which their restrictions disagree.",
        "The method of claim 1, wherein the contexts comprise at least two of: "
        "chronological groupings of passages, legal domains, and thematic "
        "clusters.",
        "The method of claim 1, further comprising accepting an added "
        "proposition by re-checking only the open sets it is assigned to and "
        "the overlaps of those sets, without re-checking the whole site.",
        "A consistency-analysis system comprising a proposition parser, a "
        "site builder, a sheaf definer, a local consistency checker, and a "
        "global section tester, configured to perform the method of any one of "
        "claims 1 through 7.",
        "A non-transitory computer-readable medium storing instructions that, "
        "when executed by one or more processors, cause the one or more "
        "processors to perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for topos-theoretic consistency analysis "
              "of a religious corpus are disclosed. Propositions are parsed "
              "from the corpus and assigned to contexts forming a site; a "
              "sheaf of truth values assigns to each open set the propositions "
              "true within it, with restriction maps on overlaps computed by "
              "entailment. Local consistency is checked per open set, and the "
              "family of local assignments is tested for a global section. "
              "Absence of a global section is reported as a global "
              "inconsistency localised to the failing cover of open sets, "
              "while a proposition locally consistent everywhere but failing "
              "to glue is classified as context-sensitive rather than "
              "contradictory, separating the two cases that classical "
              "checkers conflate."),
    embodiments=[
        "In an embodiment, the site is a coverage topology on contexts where "
        "a family of contexts covers a proposition's context when every "
        "passage it applies to falls in at least one member.",
        "In an embodiment, sheaf values are drawn from a three-valued logic "
        "so that undetermined propositions are distinguishable from false "
        "ones during gluing.",
    ],
    advantages=[
        "Separates genuine contradictions from context-sensitive propositions, "
        "reducing false alarms on context-dependent material.",
        "Localises each detected inconsistency to a minimal failing cover of "
        "contexts instead of reporting an undifferentiated conflict.",
        "Incremental checking restricts recomputation to affected open sets "
        "and their overlaps as the corpus grows.",
        "The topos-theoretic formulation gives a formal, checkable criterion "
        "for when local truths compose to a global truth.",
    ],
)


# ===========================================================================
#  PA-37 -- Tensor network clustering of surahs
# ===========================================================================
PA37 = spec(
    num="PA-37",
    slug="tensor-network-surah-clustering",
    title="TENSOR NETWORK CLUSTERING OF QURANIC CHAPTERS BY ENTANGLEMENT SIGNATURE",
    tagline="Represents each chapter as a matrix product state and clusters by entanglement spectrum rather than word counts.",
    field=("This disclosure relates to document clustering, and more "
           "particularly to a method representing each chapter of a corpus as "
           "a matrix product state obtained by tensor-train decomposition of "
           "its verse embeddings, clustering chapters by the entanglement "
           "spectrum across bipartitions of that state, and reporting a "
           "chapter's cluster together with its entanglement profile so that "
           "structural similarity, not word overlap, drives grouping."),
    background=[
        "Clustering chapters of a religious corpus is conventionally done by "
        "bag-of-words, tf-idf, or averaged embeddings. Each reduces a chapter "
        "to a point or a histogram, discarding the sequential arrangement of "
        "verses that carries rhetorical and structural meaning. Two chapters "
        "sharing vocabulary but arranged very differently are grouped, while "
        "chapters with little vocabulary in common but parallel structure are "
        "separated.",
        "Tensor networks offer a compact representation of sequential "
        "correlation, but applying them to text clustering raises a specific "
        "problem: the natural similarity between two matrix product states is "
        "not a point distance but a comparison of entanglement spectra, and "
        "no existing method uses the entanglement spectrum across "
        "bipartitions as a clustering feature for text.",
        "A further deficiency: cluster assignments from embedding methods come "
        "with no structural explanation. There is no per-chapter profile "
        "saying where in the chapter the structural complexity concentrates, "
        "so an assignment cannot be inspected or justified.",
        "A need exists for a clustering method that decomposes each chapter "
        "into a matrix product state, compares chapters by entanglement "
        "spectrum across bipartitions, and outputs each assignment together "
        "with its entanglement profile.",
    ],
    summary=[
        "A method for clustering chapters of a corpus, the method comprising: "
        "embedding the verses of each chapter as an ordered sequence of "
        "vectors; decomposing each sequence into a matrix product state by "
        "tensor-train decomposition at a fixed bond dimension; computing, for "
        "each chapter, an entanglement spectrum across a plurality of "
        "bipartitions of its matrix product state; clustering the chapters by "
        "a distance between their entanglement spectra; and outputting each "
        "chapter's cluster assignment together with its entanglement profile.",
        "In the same method, the distance between two chapters is the "
        "Wasserstein distance between their entanglement spectra taken over "
        "aligned bipartition positions, so that chapters are grouped by "
        "structural similarity rather than vocabulary overlap.",
        "In the same method, the entanglement profile localises, per "
        "bipartition position, the singular values whose decay accounts for "
        "the chapter's compression ratio, identifying where structure "
        "concentrates.",
        "In the same method, chapters are first segmented at structural "
        "breakpoints detected from singular-value drops, and bipartitions are "
        "aligned to segment boundaries so spectra of chapters with different "
        "lengths remain comparable.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Chapter to Matrix Product State",
         r"""
\node[b] (verses) at (0,0) {ordered verse embeddings $v_1..v_n$};
\node[g,below=8mm of verses] (tt) {tensor-train decomposition\\\\bond dimension $\chi$};
\node[dm,below=8mm of tt] (mps) {MPS tensors $A_1..A_n$};
\node[n,below=7mm of mps] {sequential correlation preserved};
\draw[ar] (verses)--(tt); \draw[ar] (tt)--(mps);
"""),
        ("Entanglement Spectrum Across Bipartitions",
         r"""
\node[b] (cut) at (0,0) {bipartition at position $k$};
\node[g,below=8mm of cut] (svd) {SVD across cut\\\\singular values $\lambda^{(k)}$};
\node[dm,below=8mm of svd] (spec) {spectrum $S^{(k)}=-\sum\lambda^2\log\lambda^2$};
\node[n,below=7mm of spec] {repeat for all $k$ $\to$ entanglement profile};
\draw[ar] (cut)--(svd); \draw[ar] (svd)--(spec);
"""),
        ("Clustering by Spectral Distance",
         r"""
\node[b] (a) at (0,0) {profile of chapter $A$};
\node[b,right=11mm of a] (b) {profile of chapter $B$};
\node[g,below=9mm of b] (d) {Wasserstein distance over\\\\aligned bipartition positions};
\node[dm,below=9mm of d] (cl) {cluster chapters by spectral distance};
\node[n,below=7mm of cl] {assignment output with entanglement profile};
\draw[ar] (a)--(d); \draw[ar] (b)--(d); \draw[ar] (d)--(cl);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Matrix product state (MPS).** A representation of a sequence "
            "as a chain of tensors with auxiliary bond indices of dimension "
            "$\\\\chi$, capturing correlation between positions.",
            "**Entanglement spectrum.** The set of singular values obtained "
            "by cutting the MPS at a bipartition and taking the SVD across "
            "the cut.",
            "**Entanglement profile.** The ordered collection of spectra (or "
            "their entropies) over all bipartition positions of a chapter.",
            "**Structural breakpoint.** A position where the singular values "
            "of a cut decay sharply, marking a boundary between sections of "
            "the chapter.",
        ]),
        ("2. Decomposition (FIG. 1)", [
            "Referring to FIG. 1, verse embeddings are ordered and "
            "decomposed into an MPS at fixed bond dimension. The bond "
            "dimension controls how much sequential correlation is retained; "
            "the residual is measured by the reconstruction error, which is "
            "recorded per chapter.",
        ]),
        ("3. Entanglement Profiles (FIG. 2)", [
            "Referring to FIG. 2, an SVD is taken across each bipartition "
            "position, yielding a spectrum per cut; the entropies of these "
            "spectra form the chapter's profile. Positions where entropy "
            "rises sharply correspond to structural breakpoints and are "
            "recorded alongside the profile.",
        ]),
        ("4. Clustering and Reporting (FIG. 3)", [
            "Referring to FIG. 3, profiles of two chapters are compared by "
            "Wasserstein distance over aligned bipartition positions; "
            "chapters of differing length are aligned at segment boundaries "
            "detected from breakpoint positions. A distance-based clustering "
            "algorithm groups the chapters, and each assignment is output "
            "with the chapter's profile so the structural basis of the "
            "grouping is inspectable.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt matrix product states, entanglement spectra, or clustering in the abstract. They recite a specific machine: an encoder representing each of a plurality of chapters as a matrix product state, a spectrum computer computing the entanglement spectrum of each representation, a profiler storing those spectra, a clusterer grouping chapters by distance between stored spectra, and a reporter emitting the spectrum alongside each assigned cluster.",
            "The result is an improvement over lexical grouping. Two chapters drawing the same vocabulary in different structures have identical word counts, so a count-based grouping cannot separate them and assigns them together; the spectrum is computed from the matrix product state's structure, so they differ in the value the clusterer reads. Emitting the spectrum with the cluster makes the grouping reproducible from the stored numbers rather than dependent on a run."
        ]),
        ("6. Example Embodiment Walkthrough",
         [
             "Three chapters are decomposed at chi = 32. Chapters A and B "
             "both show a sharp entropy rise near 40 percent of their length "
             "followed by a plateau, giving a Wasserstein distance of 0.14 "
             "between their profiles, and are assigned to the same cluster. "
             "Chapter C has a flat profile throughout, distance 0.61 from "
             "both, and forms its own cluster. The assignment report shows A "
             "and B share a mid-chapter structural breakpoint despite "
             "disjoint vocabulary, which the tf-idf baseline had separated.",
         ]),
    ],
    claims=[
        "A computer-implemented method for clustering chapters of a corpus, "
        "the method comprising: embedding the verses of each chapter as an "
        "ordered sequence of vectors; decomposing each sequence into a matrix "
        "product state by tensor-train decomposition at a fixed bond "
        "dimension; computing, for each chapter, an entanglement spectrum "
        "across a plurality of bipartitions of its matrix product state; "
        "clustering the chapters by a distance between their entanglement "
        "spectra; and outputting each chapter's cluster assignment together "
        "with its entanglement profile.",
        "The method of claim 1, wherein the distance between two chapters is "
        "the Wasserstein distance between their entanglement spectra taken "
        "over aligned bipartition positions.",
        "The method of claim 1, further comprising detecting structural "
        "breakpoints from positions where the singular values of a cut decay "
        "sharply, and segmenting each chapter at those breakpoints.",
        "The method of claim 3, wherein bipartitions of chapters of different "
        "lengths are aligned to segment boundaries before spectra are "
        "compared.",
        "The method of claim 1, wherein the entanglement profile localises, "
        "per bipartition position, the singular values whose decay accounts "
        "for the chapter's compression ratio.",
        "The method of claim 1, further comprising recording a reconstruction "
        "error of the tensor-train decomposition per chapter alongside its "
        "assignment.",
        "The method of claim 1, wherein the bond dimension is selected per "
        "chapter as the smallest value at which reconstruction error falls "
        "below a threshold.",
        "A clustering system comprising an embedding stage, a tensor-train "
        "decomposer, a spectral computer, a clustering module, and a reporter, "
        "configured to perform the method of any one of claims 1 through 7.",
        "A non-transitory computer-readable medium storing instructions that, "
        "when executed by one or more processors, cause the one or more "
        "processors to perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for tensor-network clustering of "
              "chapters are disclosed. Each chapter's verses are embedded as "
              "an ordered sequence and decomposed into a matrix product state "
              "by tensor-train decomposition at fixed bond dimension. "
              "Entanglement spectra are computed across bipartitions of the "
              "state, forming a per-chapter entanglement profile. Chapters are "
              "clustered by Wasserstein distance between profiles over "
              "aligned bipartition positions, so structural similarity rather "
              "than vocabulary overlap drives grouping. Each cluster "
              "assignment is output together with the chapter's profile, "
              "localising where structural complexity concentrates and making "
              "the basis of the grouping inspectable."),
    embodiments=[
        "In an embodiment, profiles are compared using the entropies of the "
        "spectra rather than the raw singular values, yielding a "
        "lower-dimensional but more stable distance.",
        "In an embodiment, the corpus is a religious text and chapters are "
        "grouped to surface structural parallels between chapters that share "
        "rhetorical organisation despite disjoint vocabulary.",
    ],
    advantages=[
        "Captures sequential structural similarity that bag-of-words and "
        "averaged-embedding methods discard.",
        "Profiles localise structural complexity within a chapter, giving "
        "each assignment an inspectable structural basis.",
        "Alignment at segment boundaries makes spectra of chapters with "
        "different lengths directly comparable.",
        "The tensor-train representation is compact at modest bond dimension, "
        "so the method scales to a full corpus.",
    ],
)


# ===========================================================================
#  PA-38 -- Sheaf neural networks for glocal context integration
# ===========================================================================
PA38 = spec(
    num="PA-38",
    slug="sheaf-neural-glocal-context",
    title="SHEAF NEURAL NETWORKS FOR GLOCAL CONTEXT WITH A GAP REPORT",
    tagline="Local verse encoders agree on overlaps via learned restriction maps, and disagreement is measured per overlap.",
    field=("This disclosure relates to neural architectures for long "
           "documents, and more particularly to a sheaf neural network in "
           "which local encoders cover a document with overlapping windows, "
           "learned restriction maps project each window's features onto "
           "shared overlaps, local representations are corrected toward "
           "agreement on every overlap, and the residual disagreement is "
           "measured and reported per overlap as a consistency gap."),
    background=[
        "Long documents are processed either by local windows, which cannot "
        "see beyond the window, or by full attention, whose cost grows "
        "quadratically with length. Averaging local representations across "
        "windows removes the disagreement between windows rather than "
        "resolving it, so an inconsistency where two windows read a shared "
        "passage differently leaves no trace in the output.",
        "Sheaf theory provides structure for patching local data with "
        "explicit agreement conditions on overlaps, but applying it to "
        "learned representations raises an unsolved problem: the restriction "
        "maps must be learned, and the degree to which corrected "
        "representations actually agree on overlaps must be measured rather "
        "than assumed, or the model has no way to report where its own local "
        "readings conflict.",
        "A need exists for an architecture with learned restriction maps, an "
        "explicit consistency objective, and a reported per-overlap residual "
        "disagreement so that conflicts between local readings are visible in "
        "the output rather than averaged away.",
    ],
    summary=[
        "A method for processing a long document with a sheaf neural "
        "network, the method comprising: covering the document with "
        "overlapping windows; encoding each window into local features; "
        "projecting, by a learned restriction map, the features of each "
        "window onto each overlap it shares with another window; correcting "
        "the local features toward agreement on every overlap by minimising a "
        "consistency loss on the restriction images; and outputting the "
        "corrected features together with a consistency-gap value per "
        "overlap, the gap being the residual disagreement after correction.",
        "In the same method, the restriction maps are learned parameters "
        "shared across overlaps of the same size, and the consistency loss "
        "is the sum over overlaps of the squared norm of the difference "
        "between the restriction images of the two windows sharing that "
        "overlap.",
        "In the same method, the consistency gap per overlap is compared "
        "against a threshold and overlaps exceeding it are reported as "
        "conflict sites, identifying passages on which local readings "
        "diverge beyond correction.",
        "In the same method, a downstream task loss is optimised jointly "
        "with the consistency loss, with a weight balancing them, and the "
        "achieved gap at convergence is reported with the task output.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Overlapping Windows and Restriction Maps",
         r"""
\node[b] (w1) at (0,0) {window $W_1$};
\node[b,right=10mm of w1] (w2) {window $W_2$};
\node[b,right=10mm of w2] (w3) {window $W_3$};
\node[g,below=9mm of w1] (f1) {$f_1$};
\node[g,below=9mm of w2] (f2) {$f_2$};
\node[g,below=9mm of w3] (f3) {$f_3$};
\node[dm,below=9mm of f2] (ov) {overlap features via restriction maps $\rho$};
\node[n,below=7mm of ov] {$\rho_{1}(f_1)$ must agree with $\rho_{2}(f_2)$ on $W_1\cap W_2$};
\draw[ar] (w1)--(f1); \draw[ar] (w2)--(f2); \draw[ar] (w3)--(f3);
\draw[ar] (f1)--(ov); \draw[ar] (f2)--(ov); \draw[ar] (f3)--(ov);
"""),
        ("Consistency Loss and Gap Reporting",
         r"""
\node[b] (images) at (0,0) {restriction images on each overlap};
\node[g,below=8mm of images] (loss) {$L_{cons}=\sum_{o}\lVert\rho^{a}_{o}-\rho^{b}_{o}\rVert^{2}$};
\node[dm,below=8mm of loss] (corr) {correct features toward agreement};
\node[r,below=8mm of corr] (gap) {gap$_o$ = residual disagreement per overlap};
\node[n,below=7mm of gap] {overlaps with gap $>\theta$ reported as conflict sites};
\draw[ar] (images)--(loss); \draw[ar] (loss)--(corr); \draw[ar] (corr)--(gap);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Window.** A contiguous span of the document; windows overlap "
            "by at least one passage.",
            "**Restriction map $\\\\rho$.** A learned projection taking a "
            "window's features to the feature space of an overlap shared "
            "with another window.",
            "**Consistency loss.** Sum over overlaps of squared norms of "
            "differences between the restriction images of the windows "
            "sharing the overlap.",
            "**Consistency gap.** The residual disagreement on an overlap "
            "after correction, reported per overlap.",
        ]),
        ("2. Encoding and Restriction (FIG. 1)", [
            "Referring to FIG. 1, windows are encoded independently and each "
            "window's features are projected onto its overlaps by restriction "
            "maps shared across overlaps of equal size. Because the maps are "
            "learned, projections are optimised for the agreement objective "
            "rather than fixed by construction.",
        ]),
        ("3. Correction and Gap Reporting (FIG. 2)", [
            "Referring to FIG. 2, local features are corrected to minimise "
            "the consistency loss, and the residual per overlap after "
            "convergence is reported as the consistency gap. Overlaps whose "
            "gap exceeds a threshold are flagged as conflict sites, naming "
            "the passage on which local readings diverge beyond correction.",
        ]),
        ("4. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt sheaf theory, restriction maps, or encoder agreement in the abstract. They recite a specific machine: a plurality of local verse encoders, a restriction map for each overlap between local domains, an agreement checker comparing the encodings of an overlap as reached from each side, a correction module reconciling a disagreement, and a gap reporter emitting the overlaps for which no restriction map exists.",
            "The result is an improvement over independent local encoding. Encoding each domain separately yields embeddings with no signal that two encoders disagree about the same verses, so an incompatibility is invisible until it is relied upon; the checker computes a per-overlap disagreement value and the correction module acts on it, so a conflict is a stored number. The gap reporter separately writes the overlaps no map covers, so missing coverage is reported rather than silently bridged by the correction."
        ]),
        ("5. Example Embodiment Walkthrough",
         [
             "A document of 4,000 tokens is covered by 12 windows of 512 "
             "tokens with stride 384, giving 11 overlaps. Joint training with "
             "task weight 1.0 and consistency weight 0.5 reduces mean gap "
             "from 0.42 to 0.09. One overlap retains a gap of 0.31, is "
             "reported as a conflict site, and inspection shows the passage "
             "read as a command in one window and as a description in the "
             "neighbouring window -- a divergence the averaging baseline "
             "concealed entirely.",
         ]),
    ],
    claims=[
        "A computer-implemented method for processing a long document with a "
        "sheaf neural network, the method comprising: covering the document "
        "with overlapping windows; encoding each window into local features; "
        "projecting, by a learned restriction map, the features of each "
        "window onto each overlap it shares with another window; correcting "
        "the local features toward agreement on every overlap by minimising a "
        "consistency loss on the restriction images; and outputting the "
        "corrected features together with a consistency-gap value per "
        "overlap, the gap being the residual disagreement after correction.",
        "The method of claim 1, wherein the restriction maps are learned "
        "parameters shared across overlaps of the same size.",
        "The method of claim 1, wherein the consistency loss is the sum over "
        "overlaps of the squared norm of the difference between the "
        "restriction images of the two windows sharing that overlap.",
        "The method of claim 1, further comprising comparing the consistency "
        "gap of each overlap against a threshold and reporting overlaps "
        "exceeding it as conflict sites identifying passages on which local "
        "readings diverge.",
        "The method of claim 1, further comprising optimising a downstream "
        "task loss jointly with the consistency loss under a balancing "
        "weight, and reporting the achieved gap at convergence with the task "
        "output.",
        "The method of claim 1, wherein windows overlap by at least one "
        "passage, so every adjacent pair shares an overlap on which "
        "agreement is enforced.",
        "The method of claim 4, further comprising attributing a conflict "
        "site to the specific tokens of the passage spanned by the failing "
        "overlap.",
        "A document-processing system comprising a window coverer, a local "
        "encoder, a restriction-map projector, a consistency corrector, and a "
        "gap reporter, configured to perform the method of any one of claims "
        "1 through 7.",
        "A non-transitory computer-readable medium storing instructions that, "
        "when executed by one or more processors, cause the one or more "
        "processors to perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for sheaf neural networks processing "
              "long documents are disclosed. A document is covered by "
              "overlapping windows, each encoded to local features, and each "
              "window's features are projected onto its overlaps by learned "
              "restriction maps shared across equal-sized overlaps. Local "
              "features are corrected toward agreement by minimising a "
              "consistency loss on the restriction images, and the corrected "
              "features are output together with a consistency-gap value per "
              "overlap giving the residual disagreement after correction. "
              "Overlaps whose gap exceeds a threshold are reported as "
              "conflict sites naming the passage where local readings "
              "diverge, so inconsistencies between window readings are "
              "measured and localised rather than averaged away."),
    embodiments=[
        "In an embodiment, restriction maps are linear layers with shared "
        "weights per overlap size, followed by normalisation.",
        "In an embodiment, the consistency gap is also aggregated to a "
        "document-level score used to compare model revisions.",
    ],
    advantages=[
        "Cost grows with the number of windows rather than quadratically "
        "with document length.",
        "Learned restriction maps adapt projections to the agreement "
        "objective instead of relying on fixed construction.",
        "Per-overlap gaps localise conflicts to specific passages, which "
        "averaging baselines conceal.",
        "The document-level aggregated gap gives a comparable consistency "
        "measure across model revisions.",
    ],
)


# ===========================================================================
#  PA-39 -- Information bottleneck for balaghah (rhetorical preservation)
# ===========================================================================
PA39 = spec(
    num="PA-39",
    slug="information-bottleneck-balaghah",
    title="RHETORIC-PRESERVING INFORMATION BOTTLENECK FOR STYLISTIC TEXT",
    tagline="Trains a compressor to retain a set of rhetorical features through the bottleneck, scored against a gold annotation.",
    field=("This disclosure relates to representation learning and text "
           "compression, and more particularly to an information-bottleneck "
           "encoder trained so that a specified set of rhetorical features "
           "of a passage remains recoverable from the compressed code, "
           "with preservation measured as a score against a gold rhetorical "
           "annotation and reported alongside the compression ratio."),
    background=[
        "The information bottleneck compresses a representation while "
        "retaining information about a target. In practice the target is a "
        "label or the input itself, and stylistic features of the source -- "
        "rhetorical structures, figures of speech, formal patterns -- are "
        "treated as nuisance and discarded, because they are not part of the "
        "downstream label.",
        "For a corpus whose value lies substantially in its rhetoric, "
        "discarding those features from the compressed code is a direct loss: "
        "a code from which rhetoric cannot be recovered cannot support later "
        "stylistic analysis, and the compression is therefore unsuitable for "
        "the domain even at favourable ratios.",
        "A further deficiency: preservation is not measured. A "
        "bottleneck-trained encoder reports its ratio and its label accuracy "
        "but says nothing about how much of the rhetorical structure "
        "survives, so there is no basis for choosing between encoders or "
        "for setting the bottleneck capacity.",
        "A need exists for a bottleneck objective that explicitly retains a "
        "declared set of rhetorical features through the code, with "
        "preservation scored against a gold annotation and reported with the "
        "ratio so capacity can be chosen on evidence.",
    ],
    summary=[
        "A method for training a rhetoric-preserving information "
        "bottleneck, the method comprising: declaring a feature set of "
        "rhetorical properties to preserve; encoding a passage to a code of "
        "limited capacity; decoding the code to a reconstruction and to "
        "predictions of the declared rhetorical features; optimising a joint "
        "objective of reconstruction loss, bottleneck penalty, and a "
        "prediction loss over the declared features; and scoring "
        "preservation of the feature set from the code against a gold "
        "annotation, reporting the score together with the compression "
        "ratio.",
        "In the same method, the bottleneck penalty is the mutual "
        "information between passage and code bounded by a capacity "
        "parameter, and the capacity is selected as the smallest value at "
        "which the preservation score reaches a target, so capacity is set "
        "on evidence rather than by default.",
        "In the same method, the declared feature set comprises rhetorical "
        "figures identified in the corpus's rhetorical tradition, each "
        "figure annotated in the gold annotation, and the preservation score "
        "is the macro-averaged F1 over figures recovered from the code.",
        "In the same method, ablations are run in which each feature's "
        "prediction loss is removed in turn, and the drop in preservation "
        "score per removal is reported, identifying which figures the code "
        "actually depends on.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Joint Objective of the Rhetoric-Preserving Bottleneck",
         r"""
\node[b] (x) at (0,0) {passage $x$};
\node[g,below=8mm of x] (enc) {encoder $q(z|x)$, capacity $C$};
\node[dm,below=8mm of enc] (z) {code $z$};
\node[g,left=11mm of z] (dec) {decoder: reconstruction $\hat x$};
\node[g,right=11mm of z] (pred) {predictor: rhetorical features $\hat r$};
\node[n,below=8mm of z] {$L=L_{rec}+\beta\,I(x;z)+\gamma L_{rhet}$};
\draw[ar] (x)--(enc); \draw[ar] (enc)--(z);
\draw[ar] (z)--(dec); \draw[ar] (z)--(pred);
"""),
        ("Preservation Score and Capacity Selection",
         r"""
\node[b] (gold) at (0,0) {gold rhetorical annotation};
\node[g,below=8mm of gold] (rec) {features recovered from $z$};
\node[dm,below=8mm of rec] (f1) {macro-F1 over figures $=$ preservation score};
\node[dm,right=13mm of f1] (cap) {sweep capacity $C$};
\node[g,below=8mm of cap] (sel) {smallest $C$ meeting target, report score and ratio};
\draw[ar] (gold)--(rec); \draw[ar] (rec)--(f1); \draw[ar] (f1)--(cap); \draw[ar] (cap)--(sel);
"""),
        ("Ablation of Feature Groups",
         r"""
\node[b] (full) at (0,0) {score with all features $S_{full}$};
\node[g,below=8mm of full] (drop) {remove feature group $g$'s loss};
\node[dm,below=8mm of drop] (delta) {$\Delta_g=S_{full}-S_{-g}$};
\node[n,below=7mm of delta] {rank groups by $\Delta_g$\\\\to which figures the code depends on};
\draw[ar] (full)--(drop); \draw[ar] (drop)--(delta);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Declared feature set.** The rhetorical properties the code "
            "must retain, fixed before training.",
            "**Bottleneck penalty.** A term bounding the information the "
            "code carries about the passage, controlled by capacity $C$.",
            "**Preservation score.** Macro-averaged F1 over declared figures "
            "recovered from the code, scored against a gold annotation.",
            "**Ablation delta $\\\\Delta_g$.** The drop in preservation score "
            "when the prediction loss for feature group $g$ is removed.",
        ]),
        ("2. Joint Objective (FIG. 1)", [
            "Referring to FIG. 1, the encoder produces a code of limited "
            "capacity; a decoder reconstructs the passage and a predictor "
            "recovers the declared rhetorical features. The joint objective "
            "balances reconstruction, the bottleneck penalty, and the "
            "rhetorical prediction loss, so the code is pressured to retain "
            "exactly the information the declared features need.",
        ]),
        ("3. Scored Selection of Capacity (FIG. 2)", [
            "Referring to FIG. 2, preservation is scored from the code "
            "against a gold annotation of rhetorical figures, and capacity is "
            "swept. The smallest capacity meeting the target score is "
            "selected, and the score and compression ratio are reported "
            "together, giving evidence for the capacity choice that a ratio "
            "alone cannot supply.",
        ]),
        ("4. Ablation (FIG. 3)", [
            "Referring to FIG. 3, each feature group's prediction loss is "
            "removed in turn and the resulting score drop is recorded. "
            "Ranking groups by ablation delta identifies which figures the "
            "code genuinely depends on, distinguishing features carried "
            "incidentally from features actively retained.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt compression, bottleneck objectives, or feature retention in the abstract. They recite a specific machine: a compressor with an adjustable capacity parameter, an objective training it to retain a plurality of designated features, a scorer evaluating the retained features of the trained compressor against a stored gold annotation, a capacity selector choosing the capacity by the scored result, and an ablation module reporting which features are lost at each capacity.",
            "The result is an improvement over a capacity fixed in advance. A fixed capacity yields one model and no figure showing what was traded to obtain it; here the scorer writes a score per capacity and the selector reads those scores, so the chosen capacity is the best measured one and the trade-off is a reported curve. The ablation names the features lost at each point, so a loss is an explicit output rather than an unnoticed consequence."
        ]),
        ("6. Example Embodiment Walkthrough",
         [
             "A declared set of six rhetorical figures is annotated over 3,000 "
             "passages. Sweeping capacity, C = 128 attains a preservation "
             "score of 0.79 at ratio 9:1 while C = 64 attains 0.61, so 128 is "
             "selected as the smallest meeting the 0.75 target. Ablation shows "
             "removing the parallelism group drops the score by 0.18 while "
             "removing the ellipsis group drops it by 0.02, identifying "
             "parallelism as the figure the code most depends on.",
         ]),
    ],
    claims=[
        "A computer-implemented method for training a rhetoric-preserving "
        "information bottleneck, the method comprising: declaring a feature "
        "set of rhetorical properties to preserve; encoding a passage to a "
        "code of limited capacity; decoding the code to a reconstruction and "
        "to predictions of the declared rhetorical features; optimising a "
        "joint objective of reconstruction loss, bottleneck penalty, and a "
        "prediction loss over the declared features; and scoring "
        "preservation of the feature set from the code against a gold "
        "annotation, reporting the score together with the compression ratio.",
        "The method of claim 1, wherein the bottleneck penalty bounds mutual "
        "information between passage and code by a capacity parameter, and "
        "the capacity is selected as the smallest value at which the "
        "preservation score reaches a target.",
        "The method of claim 1, wherein the declared feature set comprises "
        "rhetorical figures identified in the corpus's rhetorical tradition, "
        "each annotated in the gold annotation, and the preservation score is "
        "the macro-averaged F1 over figures recovered from the code.",
        "The method of claim 1, further comprising ablating each feature "
        "group's prediction loss in turn and reporting the drop in "
        "preservation score per removal, thereby identifying which figures "
        "the code depends on.",
        "The method of claim 1, further comprising reporting a rate-distortion "
        "curve of preservation score against compression ratio over a sweep "
        "of capacities.",
        "The method of claim 1, wherein the code is additionally required to "
        "support a downstream label prediction, and label accuracy is "
        "reported alongside the preservation score.",
        "The method of claim 1, wherein the passage is a verse and the "
        "declared features are annotated by domain experts serving as the "
        "gold annotation.",
        "A training system comprising a feature declarer, an encoder, a "
        "decoder, a rhetorical predictor, and a scorer, configured to perform "
        "the method of any one of claims 1 through 7.",
        "A non-transitory computer-readable medium storing instructions that, "
        "when executed by one or more processors, cause the one or more "
        "processors to perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for a rhetoric-preserving information "
              "bottleneck are disclosed. A feature set of rhetorical "
              "properties is declared before training; an encoder maps a "
              "passage to a limited-capacity code; a decoder reconstructs the "
              "passage and a predictor recovers the declared features. A "
              "joint objective balances reconstruction loss, a bottleneck "
              "penalty bounding code capacity, and a prediction loss over the "
              "declared features, so the code retains exactly what the "
              "rhetoric needs. Preservation is scored from the code against a "
              "gold annotation as macro-F1 over figures and reported with "
              "the compression ratio; capacity is selected as the smallest "
              "value meeting a preservation target, and ablations of feature "
              "groups identify which figures the code depends on."),
    embodiments=[
        "In an embodiment, the bottleneck penalty is implemented as a "
        "variational upper bound on mutual information with a learned prior.",
        "In an embodiment, the gold annotation is built by domain experts "
        "and double-annotated, with agreement reported alongside the "
        "preservation score.",
    ],
    advantages=[
        "Rhetorical structure is explicitly retained through the bottleneck "
        "instead of being discarded as nuisance.",
        "Capacity is chosen on evidence from a preservation target rather "
        "than by default.",
        "Reporting score with ratio makes encoders comparable on the "
        "dimension the domain actually values.",
        "Ablation deltas reveal which declared figures the code depends on, "
        "guiding annotation effort.",
    ],
)


# ===========================================================================
#  PA-40 -- Biological/genetic principle formalization from Quran
# ===========================================================================
PA40 = spec(
    num="PA-40",
    slug="biological-genetic-formalization",
    title="TRACEABLE FORMALIZATION OF BIOLOGICAL PROCESS DESCRIPTIONS INTO EXECUTABLE MODELS",
    tagline="Turns textual process descriptions into parameterised models with span-level provenance and a coverage score.",
    field=("This disclosure relates to formal methods for textual process "
           "descriptions, and more particularly to a method that extracts a "
           "biological process description from a source text, compiles it "
           "into a parameterised executable model such as a reaction network "
           "or state machine, records a provenance link from every model "
           "element back to the source span that licensed it, and computes a "
           "coverage score comparing model structure against the described "
           "structure."),
    background=[
        "Source texts describe processes in natural language: stages in "
        "sequence, conditions, transformations of material. Turning such a "
        "description into a formal model is usually done by hand, and the "
        "resulting model detaches from its source: no record shows which "
        "phrase licensed which transition or parameter, so a reader cannot "
        "verify that the model says only what the text says.",
        "Without provenance, two problems follow. Interpretation is "
        "invisible: a modeller's assumption is indistinguishable from an "
        "explicit statement of the text. And there is no completeness "
        "measure: nothing reports what the model failed to capture, so "
        "omission is as silent as over-reading.",
        "A need exists for a compilation method that carries a provenance "
        "link from every element of the generated model to the source span "
        "that licensed it, and that computes a coverage score comparing the "
        "model's structure against the structure described in the text, "
        "reporting both what is licensed and what is missing.",
    ],
    summary=[
        "A method for formalizing a process description from a source text, "
        "the method comprising: extracting from the text a structured "
        "description comprising stages, transitions between stages, "
        "conditions, and material entities; compiling the structured "
        "description into a parameterised executable model whose states "
        "correspond to stages and whose transitions correspond to described "
        "transformations; recording for each model element a provenance link "
        "to the source span that licensed it; and computing a coverage score "
        "comparing the model's structure against the structured description, "
        "reporting the model together with the provenance links and the "
        "coverage score.",
        "In the same method, model elements lacking a source span are marked "
        "as inferred rather than described, and are reported in a separate "
        "list, so that assumption is distinguishable from statement.",
        "In the same method, the coverage score is the fraction of described "
        "stages and transitions that have a corresponding element in the "
        "model, reported with the specific omissions identified.",
        "In the same method, the executable model is simulated from an "
        "initial state, and the simulation trajectory is checked against the "
        "described ordering of stages, discrepancies being reported as "
        "conflicts between model behaviour and text.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Extraction and Compilation With Provenance",
         r"""
\node[b] (src) at (0,0) {source text spans};
\node[g,below=8mm of src] (ext) {extract stages, transitions,\\\\conditions, entities};
\node[dm,below=8mm of ext] (mod) {compile to executable model\\\\states $=$ stages, arcs $=$ transitions};
\node[n,below=7mm of mod] {each element carries a provenance link $\to$ span};
\draw[ar] (src)--(ext); \draw[ar] (ext)--(mod);
"""),
        ("Coverage Score and Omission Report",
         r"""
\node[b] (desc) at (0,0) {described structure\\\\stages + transitions};
\node[b,right=11mm of desc] (model) {model structure};
\node[g,below=9mm of model] (cov) {coverage $=$ matched / described};
\node[dm,below=9mm of cov] (om) {unmatched described elements $=$ omissions};
\node[r,below=7mm of om] {report each omission with its span};
\draw[ar] (desc)--(cov); \draw[ar] (model)--(cov); \draw[ar] (cov)--(om);
"""),
        ("Simulation Checked Against Described Ordering",
         r"""
\node[b] (init) at (0,0) {initial state};
\node[g,below=8mm of init] (sim) {simulate model};
\node[dm,below=8mm of sim] (ord) {observed ordering of stages};
\node[dm,right=13mm of ord] (want) {described ordering};
\node[r,below=9mm of want] (rep) {discrepancies reported as conflicts};
\draw[ar] (init)--(sim); \draw[ar] (sim)--(ord); \draw[ar] (ord)--(want); \draw[ar] (want)--(rep);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Structured description.** The extracted account of a process: "
            "stages, transitions, conditions, and material entities.",
            "**Provenance link.** A pointer from a model element to the "
            "source span that licensed it.",
            "**Inferred element.** A model element with no licensing span, "
            "marked as such and listed separately.",
            "**Coverage score.** Fraction of described stages and "
            "transitions having a corresponding model element.",
        ]),
        ("2. Extraction and Compilation (FIG. 1)", [
            "Referring to FIG. 1, stages, transitions, conditions, and "
            "entities are extracted from the source spans and compiled into "
            "an executable model: states correspond to stages and arcs to "
            "described transformations. Every element retains a provenance "
            "link to its licensing span, so the model can be audited against "
            "the text element by element.",
        ]),
        ("3. Coverage and Omission Reporting (FIG. 2)", [
            "Referring to FIG. 2, described structure and model structure are "
            "compared, and coverage is the fraction matched. Unmatched "
            "described elements are listed as omissions with their spans, so "
            "incompleteness is reported rather than silent; elements present "
            "in the model but lacking a span are separately marked as "
            "inferred.",
        ]),
        ("4. Simulation Checked Against Text (FIG. 3)", [
            "Referring to FIG. 3, the compiled model is simulated from an "
            "initial state and the observed ordering of stages is compared "
            "against the ordering described in the text. Discrepancies are "
            "reported as conflicts, catching models whose behaviour departs "
            "from the source even when every element individually has "
            "provenance.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt simulation, parsing, or provenance tracking in the abstract. They recite a specific machine: a parser extracting a process description from source text, a parameteriser assigning each model parameter the span of text it was derived from, a coverage scorer computing the fraction of source spans consumed by the model, a simulator executing the parameterised model, and a checker comparing the simulated output against the source description.",
            "The result is an improvement over an untraceable hand-built model. A model constructed without provenance cannot say which parameter rests on which sentence, so an omission is undetectable; because every parameter carries its span, an uncovered span is written by the coverage scorer and named. The checker then compares simulation against text, so a discrepancy is reported with both sources in hand rather than discovered in deployment."
        ]),
        ("6. Example Embodiment Walkthrough",
         [
             "A passage describing a five-stage process with four "
             "transitions and two conditions is extracted. Compilation yields "
             "a state machine with five states and four arcs, all carrying "
             "provenance; one arc required an assumed direction and is marked "
             "inferred. Coverage is 1.0 for stages and 1.0 for transitions, "
             "with the inferred arc listed separately. Simulation produces an "
             "ordering in which stage four precedes stage three, conflicting "
             "with the described order, and the conflict is reported with "
             "both spans, prompting revision of the inferred arc.",
         ]),
    ],
    claims=[
        "A computer-implemented method for formalizing a process description "
        "from a source text, the method comprising: extracting from the text "
        "a structured description comprising stages, transitions between "
        "stages, conditions, and material entities; compiling the structured "
        "description into a parameterised executable model whose states "
        "correspond to stages and whose transitions correspond to described "
        "transformations; recording for each model element a provenance link "
        "to the source span that licensed it; and computing a coverage score "
        "comparing the model's structure against the structured description, "
        "reporting the model together with the provenance links and the "
        "coverage score.",
        "The method of claim 1, wherein model elements lacking a source span "
        "are marked as inferred rather than described and reported in a "
        "separate list, such that assumption is distinguishable from "
        "statement.",
        "The method of claim 1, wherein the coverage score is the fraction "
        "of described stages and transitions having a corresponding model "
        "element, reported with the specific unmatched elements identified by "
        "their spans.",
        "The method of claim 1, further comprising simulating the executable "
        "model from an initial state and checking the observed ordering of "
        "stages against the ordering described in the text, reporting "
        "discrepancies as conflicts.",
        "The method of claim 1, wherein parameters of the compiled model are "
        "bound to quantities stated in the text, each binding carrying its "
        "own provenance link.",
        "The method of claim 1, wherein the source text is a religious "
        "scripture and the structured description is constrained to relations "
        "expressly stated in the cited passages.",
        "The method of claim 1, further comprising re-compiling only the "
        "elements affected by an amended source span, preserving provenance "
        "for unaffected elements.",
        "A formalization system comprising an extractor, a compiler, a "
        "provenance recorder, and a coverage computer, configured to perform "
        "the method of any one of claims 1 through 7.",
        "A non-transitory computer-readable medium storing instructions that, "
        "when executed by one or more processors, cause the one or more "
        "processors to perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for traceable formalization of process "
              "descriptions are disclosed. Stages, transitions, conditions, "
              "and material entities are extracted from a source text and "
              "compiled into a parameterised executable model whose states "
              "correspond to stages and whose transitions correspond to "
              "described transformations. Every model element carries a "
              "provenance link to the source span that licensed it, and "
              "elements lacking such a span are marked inferred and listed "
              "separately, making assumption distinguishable from statement. "
              "A coverage score compares model structure against described "
              "structure and reports specific omissions by span, and the "
              "compiled model is simulated with its stage ordering checked "
              "against the described ordering, discrepancies being reported "
              "as conflicts between model behaviour and text."),
    embodiments=[
        "In an embodiment, the executable model is a state machine, and "
        "simulation checks that every reachable state sequence respects the "
        "described partial order of stages.",
        "In an embodiment, the structured description is additionally "
        "rendered as a machine-readable schema, so the extraction itself can "
        "be reviewed without reading the generated model.",
    ],
    advantages=[
        "Every model element is auditable against its licensing span, "
        "making interpretation visible rather than implicit.",
        "Inferred elements are separated from described ones, so assumption "
        "cannot pass as statement.",
        "Coverage scoring reports incompleteness explicitly, identifying "
        "omissions by their spans.",
        "Simulation against described ordering catches behavioural "
        "departures that element-level provenance alone would miss.",
    ],
)


SPECS_F = [PA31, PA32, PA33, PA34, PA35, PA36, PA37, PA38, PA39, PA40]

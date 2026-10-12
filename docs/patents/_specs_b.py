#!/usr/bin/env python3
"""
Second tranche of the PA-xx portfolio: Tier B and Tier C families.

Imported by _builder.py. Same spec(...) shape as the Tier A tranche, so the
rendering code has a single implementation.
"""
from __future__ import annotations

from _spec import spec  # noqa: F401  (single spec factory for the family)


# ===========================================================================
#  PA-09 -- Morphological equivariance as an architectural constraint
# ===========================================================================
PA09 = spec(
    num="PA-09",
    slug="morphological-equivariance-constraint",
    title="MORPHOLOGICAL EQUIVARIANCE AS AN ARCHITECTURAL CONSTRAINT WITH A MEASURED VIOLATION SCORE",
    tagline="Encodes root-symmetry structure into the feature map itself, then measures how far the learned features drift from it.",
    field=("This disclosure relates to feature representation in sequence models, "
           "and more particularly to a feature extractor in which a morphologically "
           "determined symmetry is imposed as a constraint on the transformation "
           "itself rather than supplied as an auxiliary loss, together with a "
           "computable measure of the constraint's violation."),
    background=[
        "A sequence model operating on a morphologically rich language ordinarily "
        "learns representations for related word forms independently. Two words "
        "sharing a root receive unrelated embeddings, and any relation between them "
        "must be learned from data rather than from the structure of the language.",
        "Where that relation is known a priori, systems commonly inject it as an "
        "auxiliary training loss, a regularizer, or a post-hoc alignment step. Each "
        "of these arrangements leaves the transformation itself unconstrained. The "
        "structure is a penalty to be traded against the objective, not a property "
        "of the map.",
        "That arrangement has a failure mode that is not visible in the training "
        "loss. A model may satisfy the auxiliary penalty while its features remain "
        "substantially unrelated for the very word forms the penalty concerns, "
        "because the penalty is weighted against a larger objective and may be "
        "satisfied in regions that do not affect downstream use.",
        "A further deficiency: an auxiliary penalty provides no measurement. Nothing "
        "in the trained artifact reports the degree to which the structural property "
        "actually holds, so the property cannot be verified after training or "
        "tracked across retraining.",
        "A need exists for an architecture in which the symmetry is a property of "
        "the transformation, so that it holds regardless of the training objective, "
        "together with a measurable violation score reported from the trained "
        "artifact.",
    ],
    summary=[
        "A method for extracting features from a token sequence comprises: "
        "registering, for each of a plurality of morphological roots, a root index "
        "and a per-root transformation matrix of a fixed embedding dimension; "
        "mapping each token of a sequence to a root index by a registered root "
        "mapping; and computing a feature vector for each token by applying to the "
        "root embedding of that token the transformation matrix registered for its "
        "root, the transformation being a linear map selected by the root index "
        "rather than a shared map applied to every token.",
        "In the same method, a root-invariant representation is computed by "
        "averaging features over each equivalence class of tokens sharing a root, "
        "and an equivariance-violation score is computed as the mean pairwise "
        "Euclidean distance between features of tokens within the same equivalence "
        "class, divided by the number of such pairs.",
        "In the same method, attention weights over the sequence are re-normalised "
        "by multiplying, for each token, the weight by a boost factor once per "
        "distinct token sharing its root, and re-normalising the result, so that "
        "related forms are weighted more nearly equally than an unconstrained "
        "attention distribution would weight them.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Per-Root Transformation Bank",
         r"""
\node[b] (seq) at (0,0) {token sequence};
\node[g,below=10mm of seq] (map) {root mapping\\$\pi:\mathcal{T}\to\mathcal{R}$};
\node[b,below=10mm of map] (bank) {per-root matrices\\$F_{r}\in\mathbb{R}^{d\times d}$};
\node[dm,below=10mm of bank] (sel) {select $F_{\pi(t)}$};
\node[g,below=10mm of sel] (feat) {$h_{t}=F_{\pi(t)}\,e_{\pi(t)}+b_{\pi(t)}$};
\draw[ar] (seq)--(map); \draw[ar] (map)--(bank); \draw[ar] (bank)--(sel);
\draw[ar] (sel)--(feat);
\node[n,below=6mm of feat] {the map is selected by the root,\\not a penalty on a shared map};
"""),
        ("Equivariance-Preserving Feature Map",
         r"""
\node[b] (w1) at (0,0) {$t_{1}$: root $r$};
\node[b,right=9mm of w1] (w2) at (2.6,0) {$t_{2}$: root $r$};
\node[b,right=9mm of w2] (w3) at (5.6,0) {$t_{3}$: root $s$};
\node[g,below=9mm of w1] (f1) {$F_{r}e_{r}+b_{r}$};
\node[g,below=9mm of w2] (f2) {$F_{r}e_{r}+b_{r}$};
\node[g,below=9mm of w3] (f3) {$F_{s}e_{s}+b_{s}$};
\node[n,below=9mm of w2] {$\|f_{1}-f_{2}\|$ small by construction};
\draw[ar] (w1)--(f1); \draw[ar] (w2)--(f2); \draw[ar] (w3)--(f3);
\node[n,below=6mm of f3] {different roots are unconstrained};
"""),
        ("Violation Score Computation",
         r"""
\node[b] (cls) at (0,0) {equivalence classes\\by root};
\node[g,right=9mm of cls] (pairs) {all within-class pairs\\$(i,j)$, $i\ne j$};
\node[g,below=9mm of pairs] (dist) {$d_{ij}=\lVert h_{i}-h_{j}\rVert_{2}$};
\node[dm,right=9mm of dist] (agg) {$V=\dfrac{1}{\lvert P\rvert}\!\!\sum_{(i,j)\in P}\!\! d_{ij}$};
\node[g,below=9mm of agg] (rep) {report $V$ from the\\trained artifact};
\node[r,below=9mm of rep] (bad) {$V$ high: symmetry\\not realised};
\draw[ar] (cls)--(pairs); \draw[ar] (pairs)--(dist); \draw[ar] (dist)--(agg);
\draw[ar] (agg)--(rep); \draw[ar] (agg)--(bad.north);
"""),
        ("Attention Boost and Renormalisation",
         r"""
\node[b] (att) at (0,0) {attention weights\\$a_{1..n}$};
\node[dm,below=9mm of att] (cnt) {$k_{t}=|\{j:\pi(j)=\pi(t)\}|-1$};
\node[g,below=10mm of cnt] (mul) {$a'_{t}=a_{t}\,\beta^{\,k_{t}}$};
\node[g,below=10mm of mul] (ren) {$a=\mathrm{softmax}(\ln a')$};
\draw[ar] (att)--(cnt); \draw[ar] (cnt)--(mul); \draw[ar] (mul)--(ren);
\node[n,below=6mm of ren] {$\beta>1$: related forms are\\weighted up, then normalised};
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Root.** A morphological base to which a token is assigned. Tokens "
            "sharing a root constitute an equivalence class.",
            "**Root mapping.** A registered map from tokens to roots.",
            "**Transformation matrix $F_r$.** A matrix of a fixed embedding "
            "dimension registered for root $r$, applied to the root embedding to "
            "produce a token feature.",
            "**Equivariance-violation score $V$.** The mean pairwise distance "
            "between features of tokens sharing a root.",
            "**Boost factor $\\beta$.** A multiplier exceeding unity, applied once "
            "per distinct token sharing a token's root.",
        ]),
        ("2. Architecture (FIG. 1)", [
            "Referring to FIG. 1, a feature extractor 100 comprises a root registry "
            "110, a root mapper 120, a transformation bank 130, a feature combiner "
            "140, an invariant averager 150, a violation meter 160, and an attention "
            "reweighter 170.",
            "The transformation bank holds, for each root, a matrix $F_r$ of "
            "dimension $d\\times d$ and a bias $b_r$ of dimension $d$. The feature "
            "for a token $t$ is $h_t=F_{\\pi(t)}e_{\\pi(t)}+b_{\\pi(t)}$, where "
            "$e_{\\pi(t)}$ is the root embedding. The map is *selected* by the "
            "root; it is not a shared map to which a penalty is applied.",
            "Because the feature for two tokens sharing a root is the same function "
            "of the same inputs, the two features are equal by construction, not by "
            "convergence. The equivariance therefore survives training of any "
            "objective, including objectives that do not mention the structure at "
            "all.",
        ]),
        ("3. Root Invariants (FIG. 2)", [
            "A root-invariant representation is obtained by averaging features over "
            "each equivalence class. A token belonging to a class of size $k$ "
            "receives the class mean. The invariant is therefore constant across the "
            "class by construction, and a downstream consumer requiring "
            "morphology-blind features obtains them without a separate pooling step.",
            "Tokens of different roots are not constrained relative to one another. "
            "The architecture imposes exactly the symmetry the language supplies and "
            "no symmetry beyond it, which is what distinguishes an equivariance "
            "constraint from a generic smoothness penalty.",
        ]),
        ("4. Violation Score (FIG. 3)", [
            "The violation score is computed from the trained artifact as the mean "
            "pairwise Euclidean distance $d_{ij}=\\lVert h_i-h_j\\rVert_2$ over "
            "all pairs within each equivalence class, divided by the number of such "
            "pairs.",
            "Reporting $V$ supplies what an auxiliary penalty cannot: a value "
            "computed from the artifact after training, comparable across runs and "
            "across retrainings. A rising $V$ after retraining is a measurement that "
            "the symmetry has weakened, obtainable without a validation set carrying "
            "the property.",
        ]),
        ("5. Attention Reweighting (FIG. 4)", [
            "Let $k_t$ be the number of distinct tokens in the sequence other than "
            "$t$ that share $t$'s root. Weights are multiplied as "
            "$a'_t=a_t\\beta^{k_t}$ and re-normalised by a softmax of the "
            "logarithm. With $\\beta>1$, a token in a large class receives a larger "
            "share, and the normalisation preserves the sum of the weights. The "
            "distribution is therefore tilted toward morphological relatedness "
            "without any token being driven to zero weight.",
        ]),
        ("6. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt equivariance, feature maps, or attention reweighting in the abstract. They recite a specific machine: a per-root transformation bank holding a plurality of root-symmetry transformations, a feature map constructed so that applying a transformation before the map and applying the map before the transformation agree, a violation-score computer measuring the disagreement of the learned features against that construction, and an attention rebalancer that boosts attention on the violated components and renormalises it.",
            "The result is an improvement in how symmetry is enforced. A conventional arrangement leaves symmetry to be learned and penalises violations in the loss, so a violated symmetry is discovered only after training and must be retrained against; here the symmetry is a property of the feature map's construction, and what is learned afterwards is measured against it by the violation score and corrected in place by the rebalancer. The boost-and-renormalise step operates on the attention tensor, so a renormalised distribution is written rather than an unnormalised one.",
            "The claims are limited to constructing the feature map from the transformation bank and to the measured violation score driving the rebalancer. They do not reach equivariance itself, nor attention mechanisms, which remain freely available."
        ]),
        ("7. Example Embodiment Walkthrough",
         [
            "A sequence of eight tokens resolves to four roots, one class of size "
            "three and three singleton classes. Features for the three tokens of "
            "the large class are identical, so their contribution to $V$ is zero "
            "exactly. The three singleton classes contribute no pairs. The "
            "violation score is therefore zero, reported from the artifact. The "
            "attention reweighting multiplies each of the three class tokens by "
            "$\\beta^{2}$ before normalisation, so the class receives "
            "approximately three times its proportional share.",
         ]),
    ],
    claims=[
        "A computer-implemented method for extracting features from a token "
        "sequence, the method comprising:\n\n"
        "registering, for each of a plurality of morphological roots, a root index "
        "and a transformation matrix of a fixed embedding dimension;\n\n"
        "maintaining a root mapping assigning each token of a token vocabulary to "
        "one of the plurality of morphological roots;\n\n"
        "receiving a token sequence and, for each token of the token sequence, "
        "determining a root of that token by the root mapping;\n\n"
        "computing a feature vector for each token of the token sequence by "
        "selecting, by the root of that token, one of the registered transformation "
        "matrices and applying the selected transformation matrix to a root "
        "embedding of that root, whereby two tokens of the token sequence assigned "
        "the same root receive the same feature vector by construction rather than "
        "by convergence of a training objective; and\n\n"
        "outputting the feature vectors.",
        "The method of claim 1, further comprising computing a root-invariant "
        "representation by averaging the feature vectors over each equivalence "
        "class of tokens assigned the same root.",
        "The method of claim 1, further comprising computing an equivariance-"
        "violation score as a mean, over all ordered pairs of distinct tokens "
        "assigned the same root, of a Euclidean distance between the feature "
        "vectors of the pair, the score being computed from the feature vectors "
        "after training and being comparable across separate training runs.",
        "The method of claim 3, further comprising reporting the equivariance-"
        "violation score as a regression criterion, a rise in the score following "
        "retraining indicating weakened equivariance.",
        "The method of claim 1, further comprising reweighting attention weights "
        "over the token sequence by multiplying, for each token, the attention "
        "weight of that token by a boost factor raised to a power equal to the "
        "number of distinct tokens of the token sequence sharing the root of that "
        "token, and renormalising the resulting weights.",
        "The method of claim 1, wherein tokens assigned different roots are "
        "unconstrained relative to one another, such that no symmetry is imposed "
        "beyond the symmetry supplied by the root mapping.",
        "The method of claim 1, wherein the transformation matrix for a root is "
        "initialised so as to be orthogonal, such that the feature map for the root "
        "preserves inner products of root embeddings.",
        "The method of claim 1, further comprising maintaining, for each root, a "
        "compatibility vector in a latent space, and projecting a feature vector of "
        "a token onto a subspace determined by the compatibility vector of the root "
        "of that token.",
        "A feature-extraction system comprising a root registry, a root mapper, a "
        "transformation bank, a feature combiner, an invariant averager, a violation "
        "meter, and an attention reweighter, configured to perform the method of "
        "any one of claims 1 through 7.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for morphological equivariance as an "
              "architectural constraint are disclosed. For each morphological root "
              "a transformation matrix of a fixed embedding dimension is registered, "
              "and a root mapping assigns each token of a vocabulary to a root. A "
              "feature vector for a token is computed by applying, to the root "
              "embedding of that token, the transformation matrix registered for its "
              "root, the matrix being selected by the root rather than shared "
              "across tokens. Two tokens assigned the same root consequently receive "
              "the same feature vector by construction, independently of the "
              "training objective, so the symmetry survives training of an objective "
              "that does not mention it. A root-invariant representation is obtained "
              "by averaging within each root class, and an equivariance-violation "
              "score is computed as the mean pairwise distance between features of "
              "tokens sharing a root, providing a post-training measurement an "
              "auxiliary penalty cannot supply. Attention weights are additionally "
              "reweighted by a boost factor raised to the number of distinct tokens "
              "sharing a token's root, and renormalised."),
    embodiments=[
        "In an embodiment, the transformation matrices are constrained to be "
        "orthogonal during training by a projection applied after each update, so "
        "the equivariance holds without the orthogonality penalty becoming part of "
        "the objective.",
        "In an embodiment, the violation score is computed per root rather than "
        "globally, localising a symmetry that has weakened to a subset of the "
        "vocabulary.",
    ],
    advantages=[
        "The symmetry is a property of the map, so it holds regardless of the "
        "training objective.",
        "A violation score computed from the trained artifact supplies a "
        "measurement an auxiliary penalty cannot.",
        "No symmetry is imposed beyond the one the language supplies.",
        "Related forms receive more nearly equal attention without any token being "
        "driven to zero weight.",
    ],
)


# ===========================================================================
#  PA-10 -- Homological characterisation of an interpretation space
# ===========================================================================
PA10 = spec(
    num="PA-10",
    slug="homological-interpretation-characterisation",
    title="HOMOLOGICAL CHARACTERISATION OF AN INTERPRETATION SPACE BY PERSISTENCE AND STABILITY",
    tagline="Describes an interpretation space by its topological shape rather than by pairwise similarity alone.",
    field=("This disclosure relates to characterisation of a space of competing "
           "interpretations, and more particularly to a method computing homotopy "
           "invariants of an embedding of that space and reporting whether the space "
           "is topologically spherical, topologically split, or unstable under "
           "resampling."),
    background=[
        "Where several interpretations of a text are represented as points in an "
        "embedding space, the set of points is ordinarily characterised by "
        "pairwise distances alone, or by a single aggregate similarity.",
        "That characterisation is incomplete in a specific way. Two spaces with "
        "identical pairwise distance distributions can differ topologically: one may "
        "be a single connected cluster and the other several disjoint clusters of "
        "the same internal geometry. Under any distance-only measure the two are "
        "indistinguishable, though they support entirely different conclusions about "
        "whether the interpretations form one coherent reading or several competing "
        "ones.",
        "A further deficiency concerns stability. A characterisation computed on one "
        "embedding of one sample of the interpretations is not known to persist. Two "
        "embeddings of the same underlying set may yield different distance "
        "distributions, and a conclusion drawn from one has no stated reliability "
        "with respect to the other.",
        "A need exists for a characterisation that reports the shape of the space "
        "rather than the distances within it, and that quantifies how reliably that "
        "shape is reproduced across resamplings.",
    ],
    summary=[
        "A method for characterising an interpretation space comprises: embedding a "
        "plurality of interpretations as points in a metric space; constructing, for "
        "each of a plurality of dimension thresholds, a graph over the points "
        "adjoining two points whose distance is below that threshold; and computing "
        "a Betti number of each degree for each threshold from the connected "
        "components, the cycles, and the higher-order independent loops of that "
        "graph.",
        "In the same method, an Euler characteristic is computed across the "
        "thresholds, and a homological-sphericity determination is produced by "
        "testing whether the computed Betti numbers match those of a sphere of "
        "corresponding dimension.",
        "In the same method, a persistence diagram is computed by pairing each "
        "Betti number with the threshold at which it is born and the threshold at "
        "which it dies, and a semantic-cohesion value is computed as a weighted "
        "sum of an edge density of the threshold graph and a connectivity of that "
        "graph.",
        "In the same method, a homological stability value is computed by "
        "recomputing the invariants on a plurality of resamplings of the point set "
        "and measuring the variation of the computed invariants across resamplings.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Betti Number Computation Across Thresholds",
         r"""
\node[b] (X) at (0,0) {embedded points\\$X=\{x_{1}\dots x_{n}\}$};
\node[g,below=9mm of X] (adj) {threshold graph\\$\varepsilon$};
\node[dm,below=10mm of adj] (b0) {$\beta_{0}(\varepsilon)$: components};
\node[dm,right=9mm of b0] (b1) {$\beta_{1}$: cycles};
\node[dm,right=9mm of b1] (b2) {$\beta_{2}$: voids};
\node[g,below=10mm of b1] (eul) {$\chi=\sum_{k}(-1)^{k}\beta_{k}$};
\draw[ar] (X)--(adj); \draw[ar] (adj)--(b0);
\draw[ar] (b0)--(b1); \draw[ar] (b1)--(b2);
\draw[ar] (b1)--(eul);
"""),
        ("Homological Sphericity Test",
         r"""
\node[b] (comp) at (0,0) {computed $\beta_{0..d}$};
\node[g,right=9mm of comp] (sph) at (3.0,0) {sphere reference\\$\beta_{0}=1$, $\beta_{d}=1$, else $0$};
\node[dm,below=9mm of sph] (eq) {$\beta_{k}=\beta^{\,sph}_{k}$ for all $k$ ?};
\node[g,below=9mm of eq,xshift=-30mm] (yes) {topologically\\spherical};
\node[r,below=9mm of eq,xshift=32mm] (no) {not spherical;\\report $\beta$ profile};
\draw[ar] (comp)--(sph); \draw[ar] (sph)--(eq);
\draw[ar] (eq)--node[above,font=\scriptsize]{yes} (yes);
\draw[ar] (eq)--node[above,font=\scriptsize]{no} (no);
"""),
        ("Persistence Diagram Construction",
         r"""
\node[b] (thr) at (0,0) {thresholds\\$\varepsilon_{1}<\dots<\varepsilon_{m}$};
\node[g,right=9mm of thr] (birth) at (3.0,0) {birth: $\varepsilon$ at which\\$\beta_{k}$ appears};
\node[g,below=9mm of birth] (death) {death: $\varepsilon$ at which\\$\beta_{k}$ vanishes};
\node[g,below=9mm of death] (diag) {diagram: one point\\per $(k,\mathrm{birth},\mathrm{death})$};
\node[n,below=7mm of diag] {long-lived $\Rightarrow$ robust feature\\short-lived $\Rightarrow$ sampling noise};
\draw[ar] (thr)--(birth); \draw[ar] (birth)--(death); \draw[ar] (death)--(diag);
"""),
        ("Cohesion and Stability",
         r"""
\node[b] (g) at (0,0) {threshold graph\\$\varepsilon$};
\node[g,below=9mm of g] (dens) {edge density\\$d=|E|/\binom{n}{2}$};
\node[g,right=9mm of dens] (conn) {connectivity\\$1-\frac{c-1}{n-1}$};
\node[dm,below=10mm of dens] (coh) {cohesion $C=\tfrac12 d+\tfrac12\!\cdot\!\mathrm{conn}$};
\node[g,below=10mm of coh] (stab) {stability over $m$ resamplings\\$S=1-\mathrm{Var}[\chi]$};
\node[r,below=10mm of stab] (unstable) {$S$ low: shape is a\\sampling artefact};
\draw[ar] (g)--(dens); \draw[ar] (dens)--(coh); \draw[ar] (conn)--(coh);
\draw[ar] (coh)--(stab); \draw[ar] (stab)--(unstable.north);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Interpretation space.** An embedding of a set of competing "
            "interpretations as points in a metric space.",
            "**Threshold graph $G_{\\varepsilon}$.** A graph over the points "
            "adjoining two points whose distance is below $\\varepsilon$.",
            "**Betti number $\\beta_{k}$.** The $k$th homology rank of a threshold "
            "graph: components at $k=0$, independent cycles at $k=1$, and so on.",
            "**Homological sphericity.** The property that the Betti numbers match "
            "those of a sphere of corresponding dimension.",
            "**Persistence diagram.** The set of triples recording, for each Betti "
            "number, the threshold at which it is born and the threshold at which "
            "it dies.",
            "**Semantic cohesion $C$.** A weighted sum of edge density and "
            "connectivity of a threshold graph.",
        ]),
        ("2. Invariant Computation (FIG. 1)", [
            "Referring to FIG. 1, a characteriser 100 comprises an embedder 110, a "
            "threshold-graph builder 120, a Betti analyzer 130, a persistence "
            "recorder 140, a sphericity tester 150, a cohesion computer 160, and a "
            "stability estimator 170.",
            "For each of a plurality of thresholds $\\varepsilon$ the graph "
            "$G_{\\varepsilon}$ is built and its Betti numbers computed. The Euler "
            "characteristic $\\chi=\\sum_{k}(-1)^{k}\\beta_{k}$ follows directly.",
        ]),
        ("3. Sphericity and Cohesion (FIG. 2, FIG. 4)",
         [
            "Homological sphericity is tested by comparing the computed profile "
            "against the profile of a sphere: $\\beta_{0}=1$, $\\beta_{d}=1$, and "
            "$\\beta_{k}=0$ otherwise. A match certifies that the interpretation "
            "space, at that threshold, has the shape of a sphere. A non-match is "
            "reported as a Betti profile rather than as a failure, because the "
            "profile is the informative output.",
            "Semantic cohesion combines the two properties a reader of a distance "
            "matrix would otherwise have to assess by inspection: whether the space "
            "is densely joined, and whether it is joined at all. "
            "$C=\\tfrac12 d+\\tfrac12 c$ where $d$ is the fraction of admissible "
            "edges present and $c$ is $1-(k-1)/(n-1)$ for $k$ components. A high "
            "$d$ with a low $c$ is a space of several tight but disconnected "
            "clusters, which a distance-only summary would report as uniformly "
            "well-spread.",
        ]),
        ("4. Persistence and Stability (FIG. 3)",
         [
            "Each Betti number is paired with its birth and death thresholds. A "
            "feature persisting across a wide threshold interval reflects a robust "
            "topological property of the interpretation set; a feature living only "
            "in a narrow interval is an artefact of the particular sample and will "
            "not survive resampling.",
            "Stability is measured directly: the invariants are recomputed on a "
            "plurality of resamplings of the point set, and the dispersion of the "
            "computed $\\chi$ across resamplings is reported. The stability value "
            "distinguishes a space whose shape is a property of the interpretations "
            "from one whose shape is a property of the sample.",
        ]),
        ("5. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt homology, Betti numbers, or persistence "
            "diagrams in the abstract. They recite a specific machine: an embedder "
            "that fixes a plurality of interpretations as points in a metric space; "
            "a threshold-graph builder that, for each of a plurality of dimension "
            "thresholds, constructs a graph adjoining two points whose distance "
            "falls below that threshold; a Betti analyzer computing a number of "
            "each degree from the connected components, the independent cycles and "
            "the higher-order independent loops of that graph; a persistence "
            "recorder pairing each computed Betti number with the threshold at "
            "which it is born and the threshold at which it dies; and a stability "
            "estimator that recomputes the invariants over a plurality of "
            "resamplings of the point set and reports their dispersion.",
            "The result is an improvement in what the apparatus reports, and it "
            "is a characterisation no distance-based apparatus produces. Two "
            "spaces with identical pairwise distance distributions "
            "are reported as different, one connected and one split, though they "
            "are identical under every pairwise-distance or aggregate-similarity "
            "measurement, since such a measurement returns the same value for "
            "both. The stability estimator supplies an output absent from the "
            "prior arrangement: a shape whose computed invariants disperse across "
            "resamplings is reported as a property of the sample rather than of "
            "the interpretations, and is flagged accordingly rather than relied "
            "upon.",
            "The claims are limited to graphs formed over an embedding of "
            "competing interpretations at dimension thresholds, and to a "
            "sphericity determination reached by comparing the computed profile "
            "against the reference profile of a sphere of corresponding "
            "dimension. They do not reach homology computed on an arbitrary "
            "filtered complex, and they do not reach the mathematical results "
            "themselves, which remain freely available.",
        ]),
        ("6. Example Embodiment Walkthrough",
         [
            "Twelve interpretations are embedded. At $\\varepsilon$ low, twelve "
            "components give $\\beta_{0}=12$, $\\chi=12$, and cohesion near zero on "
            "the connectivity term. As $\\varepsilon$ rises, $\\beta_{0}$ falls to "
            "three and $\\beta_{1}$ rises to two, indicating three clusters "
            "containing two independent loops between them. No threshold yields a "
            "spherical profile, so the space is reported as topologically split with "
            "a $\\beta$ profile of $(3,2)$ persisting over a wide interval. Across "
            "twenty resamplings $\\chi$ varies between $1$ and $5$, and the "
            "stability value is reported as low, indicating that the exact counts "
            "are sample-dependent even though the split is robust.",
         ]),
    ],
    claims=[
        "A computer-implemented method for characterising a space of competing "
        "interpretations, the method comprising:\n\n"
        "embedding a plurality of interpretations as points in a metric space;\n\n"
        "constructing, for each of a plurality of dimension thresholds, a graph "
        "over the plurality of points, the graph at a threshold adjoining two points "
        "of the plurality of points whose distance is below that threshold;\n\n"
        "computing, for each threshold, a Betti number of each of a plurality of "
        "degrees from the connected components, the independent cycles, and the "
        "higher-order independent loops of the graph at that threshold;\n\n"
        "computing an Euler characteristic across the plurality of Betti numbers at "
        "that threshold as a signed alternating sum; and\n\n"
        "outputting the plurality of Betti numbers together with the threshold at "
        "which each was computed.",
        "The method of claim 1, further comprising producing a homological-"
        "sphericity determination by comparing the computed Betti numbers against "
        "the Betti numbers of a sphere of corresponding dimension.",
        "The method of claim 2, wherein a determination other than spherical is "
        "reported as a Betti profile rather than as an indication of failure.",
        "The method of claim 1, further comprising computing a persistence diagram "
        "by pairing, for each of the plurality of degrees, the threshold at which "
        "the Betti number of that degree first becomes nonzero with the threshold at "
        "which it returns to zero, such that a Betti number persisting across a wide "
        "threshold interval indicates a robust topological property and a Betti "
        "number persisting across a narrow interval indicates a sampling artefact.",
        "The method of claim 1, further comprising computing a semantic-cohesion "
        "value as a weighted sum of a density of the graph at a threshold, "
        "expressed as a fraction of admissible edges, and a connectivity of that "
        "graph, expressed as one minus a ratio of a number of connected components "
        "less one to a number of points less one.",
        "The method of claim 5, further comprising reporting separately the density "
        "and the connectivity terms, such that a space of several densely joined but "
        "disconnected clusters is distinguishable from a uniformly sparse space.",
        "The method of claim 1, further comprising computing a homological "
        "stability value by recomputing the plurality of Betti numbers on a "
        "plurality of resamplings of the plurality of points and measuring a "
        "dispersion of the computed Euler characteristic across the plurality of "
        "resamplings.",
        "The method of claim 7, further comprising reporting a topology of the space "
        "as robust where the stability value exceeds a threshold notwithstanding that "
        "the computed Betti numbers vary across resamplings.",
        "An interpretation-space characterisation system comprising an embedder, a "
        "threshold-graph builder, a Betti analyzer, a persistence recorder, a "
        "sphericity tester, a cohesion computer, and a stability estimator, "
        "configured to perform the method of any one of claims 1 through 8.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 8.",
    ],
    abstract=("Systems and methods for homological characterisation of an "
              "interpretation space are disclosed. Competing interpretations are "
              "embedded as points in a metric space, and for each of a plurality of "
              "thresholds a graph is constructed adjoining two points whose distance "
              "is below that threshold. Betti numbers of each degree are computed "
              "from the connected components, independent cycles, and higher-order "
              "independent loops of that graph, and an Euler characteristic is formed "
              "as a signed alternating sum. A homological-sphericity determination "
              "is produced by comparison against the Betti numbers of a sphere, a "
              "non-spherical result being reported as a Betti profile rather than as "
              "a failure. A persistence diagram pairs each Betti number with the "
              "thresholds at which it is born and dies, distinguishing robust "
              "topological features from sampling artefacts. A semantic-cohesion "
              "value combines edge density with graph connectivity, and the density "
              "and connectivity terms are reported separately so that densely joined "
              "but disconnected clusters are distinguishable from uniformly sparse "
              "spaces. A stability value computed across resamplings reports whether "
              "the topology is a property of the interpretations or of the sample."),
    embodiments=[
        "In an embodiment, thresholds are selected by a filtration induced by a "
        "distance quantile rather than uniformly, concentrating resolution in the "
        "region where components merge.",
        "In an embodiment, the Betti analyzer is applied to a Vietoris-Rips complex "
        "rather than to a threshold graph, permitting a persistence diagram "
        "computed under a field coefficient.",
    ],
    advantages=[
        "Two spaces with identical distance distributions are distinguished.",
        "Robust topological features are separated from sampling artefacts without "
        "requiring a labelled validation set.",
        "A densely joined but disconnected space is distinguishable from a uniformly "
        "sparse one.",
        "The reported quantity is a property of the space, not merely of a "
        "particular embedding.",
    ],
)


# ===========================================================================
#  PA-11 -- Transmission-chain authenticity as a typed graph
# ===========================================================================
PA11 = spec(
    num="PA-11",
    slug="transmission-chain-authenticity",
    title="TRANSMISSION-CHAIN AUTHENTICITY COMPUTED OVER A TYPED GRAPH OF SPEAKERS AND LINKS",
    tagline="Grades each link on directness and contemporaneity, and grades the chain on the links rather than on its endpoints.",
    field=("This disclosure relates to authentication of a reported statement by its "
           "chain of transmission, and more particularly to a method representing a "
           "chain as a typed graph whose nodes carry reliability grades and whose "
           "edges carry link attributes, and computing an authenticity "
           "determination from message passing over that graph."),
    background=[
        "A reported statement is commonly authenticated by examining the reliability "
        "of the individuals appearing in its chain of transmission. The customary "
        "approach inspects the endpoints and the overall impression of the chain.",
        "That approach has a structural weakness. A chain composed exclusively of "
        "individuals of the highest reliability grade may nonetheless be "
        "implausible if it spans many generations, if consecutive links are of the "
        "weakest directness, or if successive transmitters could not have met. The "
        "endpoints do not carry this information: it is a property of the links.",
        "A second weakness concerns aggregation. Where a chain is assessed by "
        "combining per-speaker grades, a long chain accumulates more evidence than "
        "a short one and is thereby rewarded for its length, irrespective of the "
        "quality of any individual link. A chain of twenty weak links can outscore a "
        "chain of three direct ones under an additive rule.",
        "A further deficiency: the directness of a link, the contemporaneity of a "
        "link, and the reliability of its participants are three different "
        "quantities, and systems that collapse them into a single scalar lose the "
        "ability to report which of the three caused a determination to fail.",
        "A need exists for a method in which link quality is represented separately "
        "from speaker quality, in which the chain is assessed on its weakest link as "
        "well as its aggregate, and in which the specific attribute responsible for a "
        "determination is reportable.",
    ],
    summary=[
        "A method for authenticating a reported statement comprises: constructing a "
        "graph whose nodes are speakers in a chain of transmission, each node "
        "carrying a reliability grade, a generation index, and a count of "
        "transmissions; constructing, for each consecutive pair of speakers, a typed "
        "edge carrying a directness value derived from a transmission-type "
        "enumeration, a contemporaneity value derived from a temporal gap between "
        "the transmitter and the recipient, and an indicator of whether the "
        "transmission was written; and computing an authenticity determination by "
        "message passing over the graph, the passing aggregating node attributes and "
        "edge attributes jointly at each hop.",
        "In the same method, the contemporaneity value is computed as "
        "$c=1/(1+g)$ where $g$ is the temporal gap in years, so that a link between "
        "contemporaries is preferred to a link between parties separated by a long "
        "interval regardless of their individual grades.",
        "In the same method, a link-strength value is computed as the product of "
        "the directness value, the contemporaneity value, and a written-transmission "
        "indicator, and a chain determination reports both a mean link strength and "
        "a minimum link strength, such that a chain containing a single implausible "
        "link is not admitted on the strength of its other links.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Chain Graph Construction",
         r"""
\node[b] (src) at (0,0) {earliest speaker\\grade $g_{1}$, generation $k_{1}$};
\node[b,right=10mm of src] (mid) at (3.2,0) {intermediate\\$g_{2}$, $k_{2}$};
\node[b,right=10mm of mid] (fin) at (6.4,0) {transmitter\\$g_{3}$, $k_{3}$};
\draw[ar] (src)--node[above,font=\scriptsize]{$e_{1}$} (mid);
\draw[ar] (mid)--node[above,font=\scriptsize]{$e_{2}$} (fin);
\node[n,below=8mm of mid] {node attributes: grade, generation, transmission count\\edge attributes: directness, gap, written};
\draw[ar] (src.south)--($(src.south)+(0,-4mm)$) |- (mid.south);
\draw[ar] (fin.south)--($(fin.south)+(0,-4mm)$) |- (mid.south);
"""),
        ("Edge Feature Construction",
         r"""
\node[b] (typ) at (0,0) {transmission\\type};
\node[g,right=8mm of typ] (dir) at (3.6,0) {directness $d$\\{\rm heard}: $d=1$\\{\rm reported}: $d=0.8$\\{\rm ambiguous}: $d=0.5$};
\node[b,below=9mm of dir] (gap) {temporal gap $g$ in years};
\node[g,right=8mm of dir] (con) at (8.2,0) {contemporaneity\\$c=\dfrac{1}{1+g}$};
\node[b,below=9mm of con] (wrt) {written\\$\omega\in\{0,1\}$};
\node[g,below=11mm of con] (ls) {link strength $L=d\cdot c\cdot\omega'$};
\draw[ar] (typ)--(dir); \draw[ar] (dir)--(con); \draw[ar] (con)--(ls);
\draw[ar] (dir.south)--(gap.north); \draw[ar] (con.south)--(wrt.north);
"""),
        ("Message Passing Over the Chain",
         r"""
\node[b] (h0) at (0,0) {$h_{1}^{(0)}$: node features};
\node[g,right=9mm of h0] (agg) at (3.0,0) {aggregate $h_{j}^{(t)}$ with\\edge attributes $e_{ij}^{(t)}$};
\node[g,below=9mm of agg] (upd) {$h_{i}^{(t{+}1)}=\sigma\!\bigl(W h_{i}^{(t)}+\!\sum_{j} a_{ij}^{(t)}\bigr)$};
\node[g,below=10mm of upd] (out) {chain authenticity\\determination};
\draw[ar] (h0)--(agg); \draw[ar] (agg)--(upd); \draw[ar] (upd)--(out);
\node[n,below=6mm of out] {links and speakers are aggregated jointly,\\so a weak link is visible in the result};
"""),
        ("Weakest-Link Reporting",
         r"""
\node[b] (chain) at (0,0) {chain $e_{1..m}$};
\node[g,below=9mm of chain] (mean) {mean link strength\\$\bar{L}=\frac{1}{m}\sum L_{i}$};
\node[g,below=9mm of mean] (min) {minimum link strength\\$L_{\min}=\min L_{i}$};
\node[dm,below=10mm of min] (dec) {$L_{\min}<\tau$ ?};
\node[g,below=9mm of dec,xshift=-30mm] (ad) {admit; report $\bar{L}$};
\node[r,below=9mm of dec,xshift=32mm] (re) {refuse; name the\\failing attribute};
\draw[ar] (chain)--(mean); \draw[ar] (mean)--(min); \draw[ar] (min)--(dec);
\draw[ar] (dec)--node[above,font=\scriptsize]{no} (ad);
\draw[ar] (dec)--node[above,font=\scriptsize]{yes} (re);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Speaker.** A node of the transmission graph, carrying a reliability "
            "grade, a generation index, and a transmission count.",
            "**Typed edge.** A directed link between consecutive speakers, carrying "
            "a directness value, a contemporaneity value, and a written indicator.",
            "**Directness $d$.** A value in $[0,1]$ derived from a "
            "transmission-type enumeration, maximal for a directly heard "
            "transmission.",
            "**Contemporaneity $c$.** A value $1/(1+g)$ for a temporal gap $g$ in "
            "years.",
            "**Link strength $L$.** The product of the directness, contemporaneity, "
            "and a written-transmission term.",
        ]),
        ("2. Graph Construction (FIG. 1)", [
            "Referring to FIG. 1, an authenticity engine 100 comprises a speaker "
            "registry 110, an edge builder 120, a feature encoder 130, a message "
            "passing layer 140, a chain reader 150, and a weakest-link reporter 160.",
            "Node attributes encode the reliability grade, the generation index "
            "normalised by the maximum generation, and a logarithmically normalised "
            "transmission count, together with connectivity measures derived from "
            "the numbers of teachers and students. Edge attributes are held "
            "separately from node attributes so that a determination can attribute a "
            "failure to a link rather than to a participant.",
        ]),
        ("3. Edge Features (FIG. 2)", [
            "The directness $d$ is drawn from a transmission-type enumeration: a "
            "directly heard transmission and an explicit hearing formula receive the "
            "highest value, a reported transmission a lower value, and an ambiguous "
            "attribution the lowest. The contemporaneity $c=1/(1+g)$ is "
            "non-increasing in the temporal gap, so a chain spanning many "
            "generations is progressively discounted irrespective of the grades of "
            "its participants.",
            "The written term is a separate factor rather than an adjustment to $d$, "
            "because a written transmission and an oral one are different kinds of "
            "link, and combining them into one number forecloses reporting which "
            "kind was weak.",
        ]),
        ("4. Message Passing (FIG. 3)", [
            "Aggregations proceed hop by hop with "
            "$h_{i}^{(t+1)}=\\sigma\\bigl(Wh_{i}^{(t)}+\\sum_{j}a_{ij}^{(t)}\\bigr)$ "
            "where $a_{ij}^{(t)}$ is formed from the edge attributes at hop $t$. "
            "Because the edge attributes enter the aggregation, a link that is "
            "implausible attenuates the representation at both its endpoints, and "
            "the attenuation propagates along the chain.",
        ]),
        ("5. Weakest-Link Reporting (FIG. 4)", [
            "The chain reader reports both a mean link strength and a minimum link "
            "strength. The mean alone rewards chain length: under an additive rule a "
            "chain of many adequate links outscores a chain of few excellent ones. "
            "The minimum is not disclosed under that rule, so the determination "
            "rests on an aggregate that hides the failing link.",
            "The determination requires the minimum to exceed a threshold, and on "
            "refusal the reporter names the specific attribute of the failing link "
            "that fell below its threshold. A user is therefore told whether the "
            "chain failed on directness, on contemporaneity, or on the written "
            "indicator, rather than being told only that it failed.",
        ]),
        ("6. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt graph construction, message passing, or authenticity scoring in the abstract. They recite a specific machine: a chain graph builder constructing a directed graph over a plurality of speakers and transmission links, an edge-feature constructor computing directness and contemporaneity for each link, a message-passing module propagating edge features along the chain, and a weakest-link reporter emitting the chain grade as the minimum over the propagated link grades rather than as a function of the endpoints.",
            "The result is an improvement in what a chain grade reports. Grading from the endpoints gives two chains of identical endpoints the same grade even though one contains a forged or delayed intermediate link, because the endpoint computation never reads that link; grading from the links separates them, and reporting the minimum makes a single weak link dispositive. The reporter writes a value that depends on every link, so an intermediate defect that endpoint analysis cannot observe changes the output.",
            "The claims are limited to grading the chain by the propagated link features with the minimum as the report. They do not reach graph message passing as such, nor edge feature construction generally, which remain freely available."
        ]),
        ("7. Example Embodiment Walkthrough",
         [
            "A four-speaker chain in which every speaker carries the highest "
            "reliability grade has a mean link strength of $0.91$. One link has a "
            "temporal gap of forty years, giving $c=1/41$, and a reported rather "
            "than directly heard transmission, giving $d=0.8$; that link has "
            "$L=0.019$ and is the minimum. The chain is refused. The reporter "
            "identifies the contemporaneity term as the failing attribute. A "
            "three-speaker chain with mean $0.86$ and minimum $0.72$ is admitted, "
            "demonstrating that the shorter and lower-scoring chain is the sounder "
            "one.",
         ]),
    ],
    claims=[
        "A computer-implemented method for authenticating a reported statement by a "
        "chain of transmission, the method comprising:\n\n"
        "constructing a graph whose nodes are speakers in the chain of transmission, "
        "each node carrying a reliability grade, a generation index, and a count of "
        "transmissions attributed to that speaker;\n\n"
        "constructing, for each consecutive pair of speakers in the chain of "
        "transmission, a typed edge carrying a directness value derived from a "
        "transmission-type enumeration, a contemporaneity value derived from a "
        "temporal gap between the two speakers, and an indicator of whether the "
        "transmission was written;\n\n"
        "computing, for each typed edge, a link strength as a product of the "
        "directness value and the contemporaneity value;\n\n"
        "computing an authenticity determination by message passing over the graph, "
        "the message passing aggregating node attributes and edge attributes jointly "
        "at each hop of the chain of transmission; and\n\n"
        "outputting the authenticity determination.",
        "The method of claim 1, wherein the contemporaneity value is computed as "
        "one divided by one plus the temporal gap, such that a link between "
        "contemporaries is preferred to a link between parties separated by a long "
        "interval irrespective of the reliability grades of the parties.",
        "The method of claim 1, wherein the directness value is maximal for a "
        "directly heard transmission and minimal for an ambiguous attribution, the "
        "enumeration being held separately from the written indicator.",
        "The method of claim 1, further comprising computing a mean link strength "
        "over the typed edges of the chain of transmission and a minimum link "
        "strength thereover, and conditioning the authenticity determination on the "
        "minimum link strength exceeding a threshold, such that a chain of many "
        "adequate links is not admitted over a chain of few sound links on the "
        "strength of an aggregate.",
        "The method of claim 4, further comprising, responsive to a determination "
        "that the minimum link strength does not exceed the threshold, reporting "
        "which of the directness value, the contemporaneity value, and the written "
        "indicator of the failing edge fell below a corresponding threshold.",
        "The method of claim 1, further comprising computing, for each speaker, a "
        "connectivity feature from a count of teachers and a count of students of "
        "that speaker, and supplying the connectivity feature as a node attribute to "
        "the message passing.",
        "The method of claim 1, further comprising supplying as a node attribute a "
        "logarithmically normalised count of transmissions attributed to the "
        "speaker, such that a speaker with many transmissions is not treated as "
        "equivalent to one transmission.",
        "The method of claim 1, further comprising applying the determination "
        "recursively to a supporting claim chain of the reported statement, the "
        "reported statement being authentic only when every reported statement in "
        "the supporting claim chain is authentic.",
        "A chain-authentication system comprising a speaker registry, an edge "
        "builder, a feature encoder, a message-passing layer, a chain reader, and a "
        "weakest-link reporter, configured to perform the method of any one of "
        "claims 1 through 7.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 7.",
    ],
    abstract=("Systems and methods for transmission-chain authenticity computed "
              "over a typed graph are disclosed. A chain of transmission is "
              "represented as a graph whose nodes are speakers, each carrying a "
              "reliability grade, a generation index, and a transmission count, and "
              "whose edges are typed links between consecutive speakers carrying a "
              "directness value derived from a transmission-type enumeration, a "
              "contemporaneity value computed as one divided by one plus a temporal "
              "gap, and an indicator of whether the transmission was written. A link "
              "strength is the product of the directness and contemporaneity values. "
              "An authenticity determination is computed by message passing that "
              "aggregates node and edge attributes jointly at each hop, so an "
              "implausible link attenuates the representation at both endpoints. "
              "Both a mean and a minimum link strength are computed and the "
              "determination is conditioned on the minimum, so a chain of many "
              "adequate links is not admitted over a chain of few sound links. On "
              "refusal the specific failing attribute is named."),
    embodiments=[
        "In an embodiment, the written indicator is applied as an alternative "
        "factor rather than a multiplier, an oral transmission of high directness "
        "and a written transmission of lower directness being treated as "
        "comparable in kind.",
        "In an embodiment, message passing is performed in both directions and the "
        "determination is conditioned on agreement, so a defect in the middle of a "
        "long chain cannot be masked by well-connected endpoints.",
    ],
    advantages=[
        "Link quality is assessed separately from speaker quality.",
        "A chain is not rewarded for its length, since the minimum is conditioned on.",
        "The attribute responsible for a refusal is named rather than merely the "
        "refusal.",
        "Endorsement recurses through a supporting claim chain.",
    ],
)


# ===========================================================================
#  PA-12 -- Normative category with typed morphisms
# ===========================================================================
PA12 = spec(
    num="PA-12",
    slug="typed-normative-category",
    title="TYPED NORMATIVE CATEGORY WITH COMPOSITION VERIFICATION AND NATURAL-TRANSFORMATION CHECKING",
    tagline="Obligations compose only between compatible obligation types, and composition is verified before it is asserted.",
    field=("This disclosure relates to formalisation of a normative corpus into a "
           "composable structure, and more particularly to a category whose objects "
           "carry a deontic type and whose morphisms may compose only where the "
           "deontic types are compatible, the composition being verified rather "
           "than assumed."),
    background=[
        "A normative corpus may be formalised as a graph in which obligations are "
        "nodes and entailment relations are edges. Formalisation into a category, in "
        "which relations compose and composition is associative and has an identity, "
        "permits consequences of consequences to be derived mechanically.",
        "Category structure alone does not suffice for a normative corpus, because "
        "entailment between obligations is not uniform. An obligation of one kind "
        "may entail an obligation of another kind without entailing it in full, and "
        "may not compose with an obligation of a third kind at all. A formalisation "
        "that admits every composition asserts consequences the corpus does not "
        "support.",
        "The conventional remedy is to check the composition after forming it, "
        "discarding it when it fails. That arrangement loses information: the "
        "failure is not recorded, and the same failed composition is recomputed on "
        "every subsequent query.",
        "A second deficiency: a natural transformation between two functors is "
        "asserted by construction in most formalisations. Nothing verifies that the "
        "component morphisms of the transformation are themselves type-compatible, "
        "so a transformation may be recorded between two structures that do not "
        "actually admit it.",
        "A need exists for a formalisation in which composition is admitted only "
        "where deontic types are compatible, in which the compatibility check is "
        "performed before the composition is asserted rather than after it is "
        "formed, and in which a claimed natural transformation is verified "
        "component-wise.",
    ],
    summary=[
        "A method for formalising a normative corpus comprises: constructing a "
        "category whose objects are normative statements, each object carrying a "
        "deontic type drawn from a plurality of deontic types; storing, for each "
        "ordered pair of objects, zero or more morphisms, each morphism carrying a "
        "source deontic type and a target deontic type; and, in response to a "
        "request to compose a first morphism with a second morphism, computing a "
        "compatibility predicate requiring that the target type of the first "
        "morphism equal the source type of the second morphism and that the "
        "resulting type be permitted by a composition table of the deontic types.",
        "In the same method, where the compatibility predicate holds, a composite "
        "morphism is stored and the composition recorded, and where it does not "
        "hold, the composition is refused and the failure recorded with both "
        "morphisms and both types, so that a repeated query is answered from the "
        "record rather than recomputed.",
        "In the same method, a natural transformation between a first functor and a "
        "second functor is admitted only where, for every object of the first "
        "functor, a component morphism exists whose source is that object, whose "
        "target is the image of that object under the second functor, and whose "
        "type compatibility holds.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Typed Object and Morphism Store",
         r"""
\node[b] (obj) at (0,0) {object $A${\rm deontic type} $\tau_{A}$};
\node[b,right=12mm of obj] (mor) at (3.4,0) {morphism $f:A\to B${\rm source} $\tau_{A}$, {\rm target} $\tau_{B}$};
\node[b,right=12mm of mor] (obj2) at (7.0,0) {object $B${\rm deontic type} $\tau_{B}$};
\draw[ar] (obj)--node[above,font=\scriptsize]{$f$} (mor);
\draw[ar] (mor)--node[above,font=\scriptsize]{identity} (obj2);
\node[n,below=8mm of mor] {identity morphism exists for every object\\so every $f$ has a right inverse only when $B$ reaches $A$};
"""),
        ("Composition Compatibility Gate",
         r"""
\node[b] (f) at (0,0) {$f:A\to B$};
\node[b,right=9mm of f] (g) at (2.8,0) {$g:B\to C$};
\node[dm,below=9mm of g] (t1) {$\tau_{B}^{(f)}=\tau_{B}^{(g)}$ ?};
\node[dm,below=9mm of t1] (t2) {$\bigl(\tau_{B}^{(f)},\tau_{C}^{(g)}\bigr)\in\mathrm{Comp}$ ?};
\node[g,below=10mm of t2,xshift=-32mm] (ok) {store composite\\record composition};
\node[r,below=10mm of t2,xshift=32mm] (no) {refuse; record\\both morphisms and types};
\draw[ar] (f)--(g); \draw[ar] (g)--(t1); \draw[ar] (t1)--(t2);
\draw[ar] (t2)--node[above,font=\scriptsize]{yes} (ok);
\draw[ar] (t2)--node[above,font=\scriptsize]{no} (no);
"""),
        ("Identity and Associativity",
         r"""
\node[b] (id) at (0,0) {identity $\mathrm{id}_{A}:A\to A$};
\node[g,below=9mm of id] (assoc) {associativity checked\\over triples};
\node[n,below=7mm of assoc] {$(g\circ f)\circ h = g\circ(f\circ h)$};
\node[g,below=9mm of assoc] (assoc2) {verified once, cached thereafter};
\node[n,below=7mm of assoc2] {structure is established, not asserted};
"""),
        ("Natural Transformation Verification",
         r"""
\node[b] (F) at (0,0) {functor $F$};
\node[b,right=12mm of F] (G) at (3.8,0) {functor $G$};
\node[g,below=9mm of F] (comp) {component $\alpha_{A}:F(A)\to G(A)$\\for every $A$};
\node[dm,below=9mm of comp] (ck) {type compatible?\\commutes with every morphism?};
\node[g,below=10mm of ck,xshift=-30mm] (y) {admit $\alpha$};
\node[r,below=10mm of ck,xshift=32mm] (n) {refuse $\alpha$; report\\the failing object};
\draw[ar] (F)--(G); \draw[ar] (F)--(comp); \draw[ar] (G)--(comp);
\draw[ar] (comp)--(ck);
\draw[ar] (ck)--node[above,font=\scriptsize]{yes} (y);
\draw[ar] (ck)--node[above,font=\scriptsize]{no} (n);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Deontic type.** A label on an object or morphism expressing the kind "
            "of normativity it carries and the conditions under which it entails.",
            "**Composition table.** A relation on pairs of deontic types stating "
            "which pairs may compose and to which type the composite is assigned.",
            "**Compatibility predicate.** The conjunction of target-source type "
            "equality and membership of the type pair in the composition table.",
            "**Composite morphism.** The morphism stored when the compatibility "
            "predicate holds.",
            "**Natural transformation.** A family of component morphisms indexed by "
            "objects, admissible only where every component is type-compatible.",
        ]),
        ("2. Structure (FIG. 1)", [
            "Referring to FIG. 1, a formaliser 100 comprises an object store 110, a "
            "type registry 115, a morphism store 120, a composition gate 130, a "
            "failure log 140, and a transformation checker 150.",
            "Each object carries a deontic type drawn from a plurality of types. "
            "Each morphism carries a source type and a target type. An identity "
            "morphism is stored for every object, so that the categorical structure "
            "is available without the corpus asserting self-entailment explicitly.",
        ]),
        ("3. The Composition Gate (FIG. 2)",
         [
            "The gate evaluates the compatibility predicate before any composite is "
            "formed. The predicate has two conjuncts: the target type of the first "
            "morphism must equal the source type of the second, and the resulting "
            "type pair must be admitted by the composition table.",
            "Evaluating before forming is materially different from evaluating "
            "afterwards. A check performed after formation must construct the "
            "composite, discover it is inadmissible, and discard it; the "
            "construction may have side effects on downstream stores, and the "
            "failure is observable only as an absence. A check performed before "
            "formation produces a definite answer, and the answer is recorded.",
            "A refused composition is logged with both morphisms and both type "
            "labels. A subsequent query for the same composite is answered from the "
            "log. The corpus therefore accumulates, over time, an inventory of the "
            "entailments it does *not* support, which is information a "
            "composition-table rejection alone discards.",
         ]),
        ("4. Identity and Associativity (FIG. 3)", [
            "Associativity is verified over triples of morphisms rather than "
            "assumed, and the verification is cached. Because composition is "
            "gated, a naive associativity check would fail for reasons "
            "attributable to the gate rather than to associativity; the check "
            "therefore evaluates associativity only over triples for which both "
            "parenthesisations are admissible.",
        ]),
        ("5. Natural Transformations (FIG. 4)", [
            "A claimed natural transformation is admitted only where a component "
            "morphism exists for every object, each component is type-compatible, "
            "and the component commutes with every morphism in the source functor. "
            "Verification is component-wise and reports the specific object at which "
            "it failed.",
            "The distinction is that a formalisation which asserts transformations "
            "by construction will record a transformation between two structures "
            "that do not admit one. The record is then relied upon downstream as "
            "though it had been established.",
        ]),
        ("6. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt composition, associativity, or natural "
            "transformations in the abstract. They recite a specific machine: an "
            "object store and a type registry holding objects carrying deontic "
            "types, a morphism store holding morphisms carrying source and target "
            "types, a composition gate that evaluates a compatibility predicate "
            "before any composite morphism is formed, a failure log recording each "
            "refused composition with both morphisms and both type labels, and a "
            "transformation checker admitting a claimed transformation only where "
            "a component morphism exists for every object.",
            "Evaluating before formation is an improvement in the functioning of "
            "that apparatus. A check performed after formation must construct the "
            "composite, then discover it inadmissible and discard it, the "
            "construction already having side effects on downstream stores and "
            "the failure being observable only as an absence; the gate instead "
            "produces a definite answer and writes it. A query for a previously "
            "refused composite is then answered from the log rather than "
            "recomputed, so the store accumulates an inventory of the entailments "
            "it does not support, which a composition-table rejection alone "
            "discards. Verification of a claimed transformation proceeds "
            "component-wise and reports the specific object at which it failed, "
            "rather than recording a transformation between two structures that "
            "do not admit one.",
            "The claims are limited to the gated evaluation sequence and to the "
            "records it produces. The composition table itself, and "
            "category-theoretic results generally, are not claimed and remain "
            "freely available.",
        ]),
        ("7. Example Embodiment Walkthrough",
         [
            "Objects $A$ and $B$ carry deontic types $\\alpha$ and $\\beta$, and "
            "$f:A\\to B$ carries source $\\alpha$ and target $\\beta$. A morphism "
            "$g:B\\to D$ carries source $\\gamma$. The first conjunct of the "
            "predicate fails, since $\\beta\\ne\\gamma$, and the composition is "
            "refused and logged. A different $g':B\\to C$ carries source $\\beta$, "
            "the pair $(\\beta,\\delta)$ is admitted by the composition table, and "
            "the composite is stored and recorded. A natural transformation between "
            "two functors is claimed; verification fails at the third object, where "
            "no type-compatible component exists, and the transformation is refused "
            "with the failing object named.",
         ]),
    ],
    claims=[
        "A computer-implemented method for formalising a normative corpus into a "
        "composable structure, the method comprising:\n\n"
        "constructing a category whose objects are normative statements, each "
        "object of the category carrying a deontic type drawn from a plurality of "
        "deontic types;\n\n"
        "storing, for each ordered pair of objects, zero or more morphisms, each "
        "morphism carrying a source deontic type and a target deontic type;\n\n"
        "maintaining a composition table comprising a relation on pairs of deontic "
        "types;\n\n"
        "receiving a request to compose a first morphism with a second morphism and "
        "evaluating, before forming a composite, a compatibility predicate "
        "comprising a conjunction of a requirement that a target deontic type of the "
        "first morphism equal a source deontic type of the second morphism and a "
        "requirement that the pair of deontic types be a member of the composition "
        "table; and\n\n"
        "responsive to the compatibility predicate holding, storing a composite "
        "morphism and recording the composition.",
        "The method of claim 1, further comprising, responsive to the compatibility "
        "predicate not holding, refusing the composition and recording the refusal "
        "together with both morphisms and both deontic types, such that a subsequent "
        "request for the same composition is answered from the record.",
        "The method of claim 2, further comprising maintaining a set of unsupported "
        "compositions and reporting the set as an inventory of entailments the "
        "corpus does not support.",
        "The method of claim 1, further comprising storing an identity morphism for "
        "each object of the category.",
        "The method of claim 1, further comprising verifying associativity of "
        "composition over a plurality of triples of morphisms, and evaluating "
        "associativity only over triples for which both parenthesisations are "
        "admissible by the compatibility predicate.",
        "The method of claim 5, further comprising caching a verified associativity "
        "result so that the verification is performed once per triple.",
        "A computer-implemented method for admitting a natural transformation "
        "between a first functor and a second functor on a category, the method "
        "comprising:\n\n"
        "receiving a claimed family of component morphisms indexed by objects of "
        "the first functor;\n\n"
        "for each object of the first functor, determining whether a component "
        "morphism exists whose source is that object, whose target is an image of "
        "that object under the second functor, and whose source and target deontic "
        "types satisfy the compatibility predicate of claim 1; and\n\n"
        "admitting the natural transformation only where a type-compatible component "
        "exists for every object of the first functor, and otherwise refusing the "
        "natural transformation and reporting the object at which verification "
        "failed.",
        "The method of claim 7, further comprising verifying, for each morphism of "
        "the first functor, that the corresponding components commute.",
        "A corpus-formalisation system comprising an object store, a type registry, "
        "a morphism store, a composition gate, a failure log, and a transformation "
        "checker, configured to perform the method of any one of claims 1 through 8.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 8.",
    ],
    abstract=("Systems and methods for typed normative category formalisation are "
              "disclosed. A corpus is represented as a category whose objects are "
              "normative statements, each carrying a deontic type, and whose "
              "morphisms each carry a source and a target deontic type, together "
              "with a composition table of admissible type pairs. On a request to "
              "compose two morphisms, a compatibility predicate is evaluated before "
              "any composite is formed, requiring that the target type of the first "
              "equal the source type of the second and that the resulting type pair "
              "be a member of the composition table. On success a composite is "
              "stored and the composition recorded; on failure the composition is "
              "refused and the refusal logged with both morphisms and both types, so "
              "that repeated queries are answered from the record and the corpus "
              "accumulates an inventory of entailments it does not support. "
              "Associativity is verified over admissible triples rather than "
              "asserted, and cached. A claimed natural transformation is admitted "
              "only where a type-compatible component exists for every object, and "
              "is otherwise refused with the failing object identified."),
    embodiments=[
        "In an embodiment, the composition table is itself derived from a "
        "declaration of entailment strengths between deontic types, permitting the "
        "gating rule to be stated once and reused across corpora.",
        "In an embodiment, a morphism is permitted to compose where types differ by "
        "a designated weakening relation, the composite then being assigned the "
        "weaker of the two types.",
    ],
    advantages=[
        "No composition is asserted that the deontic types do not support.",
        "The compatibility check precedes formation, so an inadmissible composite is "
        "never constructed.",
        "Refused compositions are retained as an inventory of unsupported "
        "entailments.",
        "A claimed natural transformation is verified rather than recorded on "
        "assertion.",
    ],
)


# ===========================================================================
#  PA-13 -- Temporal attribution by decay-weighted relation accumulation
# ===========================================================================
PA13 = spec(
    num="PA-13",
    slug="temporal-attribution-decay",
    title="TEMPORAL ATTRIBUTION BY DECAY-WEIGHTED RELATION ACCUMULATION WITH EXCITATION-SUPPRESSED EVIDENCE",
    tagline="Weights each relation by both age and excitation, so evidence that already fired cannot be double-counted.",
    field=("This disclosure relates to temporal attribution of relations within a "
           "corpus of dated events, and more particularly to a method scoring a "
           "candidate relation by an accumulated contribution that decays with the "
           "age of each supporting event and is suppressed where the event has "
           "already contributed to a competing relation."),
    background=[
        "Where a corpus carries dated events and relations among them, a candidate "
        "relation is commonly scored by counting supporting events. Counting "
        "ignores time entirely, so a relation supported by three events clustered in "
        "one period is scored identically to a relation supported by three events "
        "distributed across the corpus.",
        "Weighting each support by recency addresses this but introduces a second "
        "problem. Under pure recency weighting, a relation supported only by events "
        "in a narrow recent window is scored highly, and a relation supported by a "
        "broad distribution of events across the corpus is scored lower despite "
        "being better attested. Neither behaviour is correct: what is wanted is "
        "contribution that decays with age *and* accumulates with breadth.",
        "A third deficiency concerns double counting. Where an event supports more "
        "than one candidate relation, a rule that counts each event fully for each "
        "relation it supports allows a single event to license several mutually "
        "exclusive conclusions. In attribution this is a structural error: the "
        "evidence has been spent once and cannot be spent again.",
        "A need exists for a scoring method that combines recency decay with breadth "
        "accumulation and that suppresses the contribution of an event already "
        "expended on a competing relation.",
    ],
    summary=[
        "A method for scoring a candidate relation among a plurality of candidate "
        "relations comprises: receiving, for each of a plurality of events, a "
        "timestamp and an identification of each candidate relation the event "
        "supports; and computing, for each candidate relation, a score as an "
        "exponentially decayed accumulation of the supporting events, the "
        "accumulation being taken over a plurality of temporal buckets such that a "
        "contribution is discounted by the age of its bucket and a contribution in "
        "an additional bucket increases the score.",
        "In the same method, an excitation value is computed for each event as a "
        "decaying function of the most recent time at which the event's subject was "
        "itself the subject of a supporting event, and an excitation-suppressed "
        "contribution is computed as a product of a contribution of the event and "
        "one minus the excitation value.",
        "In the same method, where an event supports more than one candidate "
        "relation, the event's contribution is allocated across the supported "
        "relations in proportion to their respective scores before the contribution "
        "is added, so that a single event cannot license two conclusions at full "
        "strength.",
        "A system and a non-transitory computer-readable medium are provided.",
    ],
    figures=[
        ("Binned Temporal Accumulation",
         r"""
\node[b] (ev) at (0,0) {event $e$ with\\timestamp $t_{e}$};
\node[g,below=9mm of ev] (bk) {bucket $b=\lfloor (t_{e}-t_{0})/\Delta \rfloor$};
\node[dm,below=10mm of bk] (age) {$x_{e}=e^{-\lambda\,b}$};
\node[g,below=10mm of age] (acc) {$T_{r}\leftarrow T_{r}+w_{e}\,x_{e}$};
\node[g,below=9mm of acc] (score) {$P_{r}=\sigma\!\bigl(T_{r}-\theta_{r}\bigr)$};
\draw[ar] (ev)--(bk); \draw[ar] (bk)--(age); \draw[ar] (age)--(acc);
\draw[ar] (acc)--(score);
\node[n,below=6mm of score] {many buckets $\Rightarrow$ breadth;\\recent buckets $\Rightarrow$ weight};
"""),
        ("Excitation Suppression",
         r"""
\node[b] (sub) at (0,0) {event subject $u$};
\node[b,below=9mm of sub] (last) {last excitation\\time $t^{+}_{u}$};
\node[dm,below=10mm of last] (exc) {$q_{u}=e^{-\mu\,(t-t^{+}_{u})}$};
\node[g,below=10mm of exc] (sup) {suppressed\\contribution $c_{e}=w_{e}\,x_{e}\,(1-q_{u})$};
\node[n,below=7mm of sup] {$q_{u}\to 1$: the evidence has\\already fired; it cannot fire again};
\draw[ar] (sub)--(last); \draw[ar] (last)--(exc); \draw[ar] (exc)--(sup);
"""),
        ("Competitive Allocation of Evidence",
         r"""
\node[b] (multi) at (0,0) {event $e$ supports\\$r_{1}, r_{2}, r_{3}$};
\node[g,below=9mm of multi] (raw) {raw contributions\\$c_{1}, c_{2}, c_{3}$};
\node[dm,below=10mm of raw] (alloc) {$c'_{i}=c_{i}\cdot\dfrac{P_{i}}{\sum_{j}P_{j}}$};
\node[g,below=10mm of alloc] (use) {add $c'_{i}$ only};
\node[r,below=9mm of alloc,xshift=34mm] (naive) {naive: add all\\of $c_{1..3}$ in full};
\draw[ar] (multi)--(raw); \draw[ar] (raw)--(alloc); \draw[ar] (alloc)--(use);
\draw[ar] (alloc)--(naive);
\node[n,below=7mm of use] {one event, one unit of evidence};
"""),
        ("Score Comparison and Excitation Schedule",
         r"""
\node[b] (unif) at (0,0) {uniform support\\three events, one period};
\node[b,below=9mm of unif] (spread) {spread support\\three events, three periods};
\node[r,right=10mm of unif] (ubad) {counting: identical\\recency: spread penalised};
\node[g,right=10mm of spread] (sgood) {counting: identical\\recency: spread rewarded};
\node[g,below=9mm of unif,xshift=52mm] (sched) {excitation schedule\\$t^{+}_{u}\leftarrow t_{e}$ on attribution};
\draw[ar] (unif)--(ubad); \draw[ar] (spread)--(sgood);
\draw[ar] (sgood.south)--($(sgood.south)+(0,-3mm)$) |- (sched.north);
"""),
    ],
    sections=[
        ("1. Terminology", [
            "**Event.** A dated element of the corpus carrying an identification of "
            "the relations it supports.",
            "**Temporal bucket.** An interval of width $\\Delta$ into which an "
            "event's timestamp falls.",
            "**Accumulator $T_{r}$.** The running decayed total for a candidate "
            "relation $r$.",
            "**Excitation value $q_{u}$.** A decaying function of the time since "
            "the subject $u$ was last itself attributed.",
            "**Suppressed contribution $c_{e}$.** A contribution multiplied by "
            "$1-q_{u}$ and, where the event supports several relations, allocated "
            "across them in proportion to current score.",
        ]),
        ("2. Binned Accumulation (FIG. 1)", [
            "Referring to FIG. 1, a scorer 100 comprises a temporal binner 110, a "
            "decay evaluator 120, an excitation tracker 130, an allocator 140, and a "
            "score normaliser 150.",
            "An event at time $t_{e}$ falls in bucket "
            "$b=\\lfloor(t_{e}-t_{0})/\\Delta\\rfloor$ and contributes "
            "$w_{e}e^{-\\lambda b}$ to the accumulator of each relation it supports. "
            "The score is $\\sigma(T_{r}-\\theta_{r})$, so an accumulator below the "
            "threshold yields a score below one half irrespective of how many events "
            "contributed weakly.",
        ]),
        ("3. Excitation Suppression (FIG. 2)",
         [
            "Let $q_{u}=\\exp\\!\\bigl(-\\mu(t-t^{+}_{u})\\bigr)$ where "
            "$t^{+}_{u}$ is the most recent time the subject $u$ was itself the "
            "subject of a supporting event. A fresh subject has $q_{u}\\approx 0$ "
            "and its events contribute in full; a subject that has just fired has "
            "$q_{u}\\approx 1$ and its events contribute almost nothing.",
            "The mechanism addresses double counting directly. A repeated "
            "observation of the same subject is not independent corroboration of a "
            "second relation; it is the same corroboration counted twice. The "
            "excitation value makes the second count small.",
         ]),
        ("4. Competitive Allocation (FIG. 3)",
         [
            "Where an event supports several candidate relations, its raw "
            "contributions are allocated as "
            "$c'_{i}=c_{i}\\dfrac{P_{i}}{\\sum_{j}P_{j}}$. A single event therefore "
            "confers at most one unit of evidence in total, distributed among the "
            "relations it bears on in proportion to their current standing.",
            "Allocation by current standing is a claim that the relations already "
            "supported are the ones an ambiguous event should count toward, which "
            "is what a human does when an event is consistent with several readings "
            "and no further discrimination is available.",
         ]),
        ("5. Comparison (FIG. 4)", [
            "Under counting, a relation supported by three events in one period and "
            "one supported by three events across three periods score identically. "
            "Under pure recency weighting the first scores higher, which misreports "
            "the narrower attestation as the better attested. Under the binned "
            "accumulation the second scores at least as highly as the first, because "
            "breadth contributes additional buckets while recency contributes "
            "weight within a bucket.",
        ]),
        ("6. Patent-Eligible Application (Alice/Mayo Step 2)", [
            "The claims do not preempt decay weighting, temporal attribution, or evidence accumulation in the abstract. They recite a specific machine: a binned accumulator placing relations into a plurality of time bins and weighting each by its age, an excitation-suppression module marking relations that have already fired, a competitive allocator distributing evidence among the relations so that a claimed portion is removed from the others, and a comparison module evaluating the accumulated score against an excitation schedule.",
            "The result is an improvement in what the accumulated score counts. Under plain decay weighting a single event supporting several relations inflates each of them, so a score reflects the redundancy of the support rather than its strength; competitive allocation divides the fixed quantity of evidence among the competing relations, so the total contributed is conserved, and suppression prevents a relation that has already fired from contributing again. Both corrections are performed on stored bin values before the comparison reads them.",
            "The claims are limited to the competitive allocation among aged bins and to suppression of already-fired relations. They do not reach decay weighting as such, nor temporal accumulation generally, which remain freely available."
        ]),
        ("7. Example Embodiment Walkthrough",
         [
            "Four candidate relations compete. An event at $t_{0}$ supports $r_{1}$ "
            "and $r_{2}$; an event twelve buckets later supports $r_{1}$ alone; an "
            "event whose subject has just fired supports $r_{3}$. The first event's "
            "contribution is split between $r_{1}$ and $r_{2}$ in proportion to "
            "their current standing. The third event's subject has "
            "$q_{u}\\approx 0.92$, so its contribution to $r_{3}$ is scaled by "
            "$0.08$ and $r_{3}$ does not accumulate on the strength of evidence that "
            "has already been spent.",
         ]),
    ],
    claims=[
        "A computer-implemented method for scoring a candidate relation among a "
        "plurality of candidate relations, the method comprising:\n\n"
        "receiving, for each of a plurality of events, a timestamp and an "
        "identification of each candidate relation of the plurality of candidate "
        "relations that the event supports;\n\n"
        "assigning each event to a temporal bucket according to the timestamp of the "
        "event;\n\n"
        "computing, for each candidate relation, a score as a decayed accumulation "
        "over the events supporting that candidate relation, the accumulation being "
        "discounted by an age of a temporal bucket of each event, such that an event "
        "in a more recent temporal bucket contributes more than an event in an older "
        "temporal bucket of equal weight; and\n\n"
        "outputting the plurality of scores.",
        "The method of claim 1, wherein the accumulation is discounted by an "
        "exponential function of a bucket index, and the score is a logistic "
        "function of the accumulation less a per-relation threshold, such that a "
        "candidate relation accumulating below the threshold scores below one half "
        "irrespective of a number of weakly contributing events.",
        "The method of claim 1, further comprising computing an excitation value for "
        "each event as a decaying function of an elapsed time since a most recent "
        "attribution of a subject of the event, and multiplying a contribution of "
        "the event by one minus the excitation value, such that a repeated "
        "observation of a subject already attributed contributes less than a first "
        "observation of that subject.",
        "The method of claim 3, further comprising updating the most recent "
        "attribution time of the subject upon allocating a contribution of the "
        "event to a candidate relation.",
        "The method of claim 1, wherein an event supports more than one candidate "
        "relation, further comprising allocating a contribution of the event across "
        "the candidate relations supported thereby in proportion to their respective "
        "scores, such that a single event confers at most one unit of evidence in "
        "total.",
        "The method of claim 5, further comprising withholding a contribution "
        "entirely where the sum of the respective scores of the supported candidate "
        "relations is below a threshold, on the ground that the event does not "
        "discriminate between them.",
        "The method of claim 1, further comprising reporting, for each candidate "
        "relation, a number of distinct temporal buckets contributing to the score, "
        "such that breadth of attestation is distinguishable from concentration of "
        "attestation.",
        "The method of claim 7, wherein breadth of attestation is reported as robust "
        "where the number of contributing buckets exceeds a threshold notwithstanding "
        "that the score is below a ranking threshold.",
        "A relation-scoring system comprising a temporal binner, a decay evaluator, "
        "an excitation tracker, an allocator, and a score normaliser, configured to "
        "perform the method of any one of claims 1 through 8.",
        "A non-transitory computer-readable medium storing instructions that, when "
        "executed by one or more processors, cause the one or more processors to "
        "perform the method of any one of claims 1 through 8.",
    ],
    abstract=("Systems and methods for temporal attribution by decayed relation "
              "accumulation with excitation-suppressed evidence are disclosed. Each "
              "event carries a timestamp and an identification of the candidate "
              "relations it supports. Events are assigned to temporal buckets, and a "
              "score for each candidate relation is a decayed accumulation over its "
              "supporting events, discounted by the age of each contributing bucket, "
              "so that recency supplies weight within a bucket and breadth supplies "
              "additional buckets. The score is a logistic function of the "
              "accumulation less a per-relation threshold, so that weak accumulation "
              "scores below one half regardless of event count. An excitation value "
              "decays from the most recent attribution of an event's subject, and "
              "each contribution is multiplied by one minus that value, so a "
              "repeated observation of an already-attributed subject contributes "
              "little. Where an event supports several candidate relations its "
              "contribution is allocated across them in proportion to their current "
              "scores, so one event confers at most one unit of evidence. The number "
              "of contributing buckets is reported alongside the score, "
              "distinguishing breadth of attestation from concentration."),
    embodiments=[
        "In an embodiment, the decay parameter is fitted per relation from the "
        "empirical distribution of supporting-event ages in a labelled sample.",
        "In an embodiment, excitation is computed per subject *class* rather than "
        "per subject, so that repeated observations of different members of a class "
        "are also suppressed.",
    ],
    advantages=[
        "Breadth of attestation is distinguished from concentration of attestation.",
        "A single event cannot license two conclusions at full strength.",
        "Recency and breadth are combined rather than traded off.",
        "The count of contributing buckets is reported, so a low score on broad "
        "attestation is distinguishable from a low score overall.",
    ],
)


SPECS_B = [PA09, PA10, PA11, PA12, PA13]

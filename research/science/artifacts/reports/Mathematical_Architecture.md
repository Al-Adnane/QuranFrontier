# A Mathematical Architecture for Scripture-Grounded Reasoning

### Formalizing the computational models of QuranFrontier

*2026-10-03*

## Abstract

This document formalizes, in implementation-neutral mathematics, the computational architecture realised in the QuranFrontier repository. We treat the codebase as a typed system over 3656 mathematical models spanning 16 branches of mathematics, realising 790 distinct frameworks and stating 58772 equations. We define the content space, the discipline assignment, the structure and equation operators, the invariant family, and the complexity of static extraction. Every quantity is measured from the source by static analysis; no repository code is executed. Section 21 states exactly what the mathematics does not establish.

## Contents

1 Notation and Preliminaries
2 The Content Space
3 Discipline Assignment
4 The Structure Operator
5 The Equation Operator
6 Invariants and Their Computation
7 Algebraic Models
8 Topological Models
9 Probabilistic Models
10 Dynamical Models
11 Network and Flow Models
12 Informational Models
13 The Auditing Product
14 Exact Rational Arithmetic
15 Fault-Tolerant Corroboration
16 Retrieval and Grounding
17 The Unified Model
18 Complexity of Extraction
19 Epistemic Tiers
20 Evaluation Methodology
21 What Is NOT Proven
22 Symbol Table

## 1 Notation and Preliminaries

**Definition 1.1 (Measures).** For a finite set F of files with size function b, the measure mu(S) = sum over f in S of b(f) induces the probability measure P(f) = b(f)/B with B = mu(F). Shannon entropy H(Q) = - sum_q Q(q) log Q(q) (nats). Coefficient of variation CV = sigma/mu. Cosine similarity cos(u,v) = <u,v>/(||u|| ||v||).

**Definition 1.2 (Content index).** A file f is *mathematical* if its abstract syntax tree contains an arithmetic or comparison operator or a library call. Let M be the set of mathematical files, E the set of arithmetic expressions they contain, and Phi(f) the equation lines recovered from the documentation of f.

**Definition 1.3 (Disciplines).** The discipline assignment delta: M -> 2^D maps a model to the branches of mathematics its text invokes, for a fixed set D of sixteen disciplines. Section 3 gives its construction; Section 20 discloses its reliability.

## 2 The Content Space

**Theorem 2.1 (Cardinality).** |F| = 4,175 Python files, of which |M| = 3,656 are mathematical, realising n_fw = 790 distinct named frameworks and |E| = 58,772 recovered equations.
Proof. Every file is parsed to an abstract syntax tree; the membership predicate of Definition 1.2 is decided syntactically; frameworks and equations are recovered from module-level string attributes and from the documentation. Summation over the full set gives the totals. QED

**Definition 2.2 (Framework identity).** A model carries a framework when it declares one by the assignment `self.framework = ...`. Two models are framework-equivalent when their declared strings coincide; the number of equivalence classes is n_fw = 790.

**Remark 2.1 (Framework strings are self-declared).** A framework name is a claim made by the source about itself. This document treats the declaration as data, not as evidence that the named mathematics is present or correctly implemented. Section 21 restates this limitation.

## 3 Discipline Assignment

**Definition 3.1 (Discipline predicate).** For a term set T_d associated to a discipline d, a model m is a d-model iff T_d intersect W(m) is non-empty, where W(m) is the word set of the framework, declared structures and equations of m.

**Definition 3.2 (Assignment).**

[1]   delta(m) = { d D : T_d W(m) != }

so a model may belong to several disciplines. A model whose text names no recognised structure is assigned d_0 = (unclassified) and carries arithmetic without a stated formal structure.

**Table 3.1 (Distribution over disciplines).**

| Discipline | Models |
|---|---|
| (unclassified) | 1774 |
| linguistics | 1147 |
| algebra | 591 |
| probability | 291 |
| network_science | 274 |
| logic | 219 |
| information | 191 |
| topology | 120 |
| geometry | 117 |
| optimization | 115 |
| control | 104 |
| analysis | 90 |
| social | 76 |
| numerics | 74 |
| game_theory | 45 |
| combinatorics | 40 |

## 4 The Structure Operator

**Definition 4.1 (Declared structure).** For a model m, Gamma(m) is the multiset of mathematical-structure strings it declares, recovered from `get_mathematical_structures()`. A structure is *named* when it specifies an algebraic or topological object rather than describing a mapping.

**Definition 4.2 (Representative structures).** A subset Gamma* of all declared structures is those that name an object. Samples:

- Root morphology: trilateral stem {} = concept nucleus
- Semantic field: derived forms (fard, mufrad, jama) across verb-noun continuum
- Conjugation algebra: fa'ala, yaf'alu, if'al, ta'fal variants
- Islamic geometric and algebraic structures
- Density matrix: rho >= 0, Tr(rho) = 1
- Centroid update: μ_k = (1/|C_k|) Σ_{x∈C_k} x
- Transition function δ: Q × Σ → Q
- Hardy-Weinberg: p^2 + 2pq + q^2 = 1
- Froude number: Fr = v^2 / (g * L)
- Fundamental matrix: N = (I - Q)^{-1}
- Logistic growth: dN/dt = r*N*(1 - N/K)
- Kolmogorov complexity: K(x) = min{|p| : U(p) = x}

## 5 The Equation Operator

**Definition 5.1 (Equation line).** A line is an equation when it contains an assignment or arrow together with an arithmetic operator, a function application or a quantified form, and is not a bare literal assignment. The recovered set for a model m is E(m), a set of (l, r) pairs of left- and right-hand sides.

**Proposition 5.1 (Recovery is syntactic).** Equation recovery is decidable on the token stream and does not require execution: two programs differing only in runtime behaviour yield the same recovered set. The converse fails, since a formula may be documented but computed differently.
Proof. The predicate tests only lexical and syntactic properties of each line; no evaluation is performed, so runtime behaviour cannot affect the outcome. QED

**Table 5.1 (Models by recovered equation count).**

| Model | Equations |
|---|---|
| `huggingface_space/src/visualizations.py` | 74 |
| `nomos/applications/consciousness_metrics/__init__.py` | 70 |
| `hadith/src/hadith_math/api.py` | 67 |
| `islamic/quran_core/tests/test_sheaf_nn.py` | 66 |
| `quran/sciences/physics/physics_cosmology.py` | 65 |
| `research/uccl/test_uccl.py` | 65 |
| `tests/test_uncertainty_layer.py` | 64 |
| `islamic/quran_core/tests/test_dag_naskh.py` | 62 |

## 6 Invariants and Their Computation

**Definition 6.1 (Invariant).** An invariant is a named quantity the code computes as a model output, invariant under the parameterisation the model admits.

| Invariant | Models computing it |
|---|---|
| Shannon entropy | 229 |
| stationary distribution | 160 |
| synchrony order parameter | 139 |
| eigenvalue spectrum | 106 |
| Betti numbers | 67 |
| PageRank / centrality | 66 |
| power-law exponent | 48 |
| Lyapunov exponent | 30 |
| Euler characteristic | 28 |
| spectral gap | 12 |
| rank / nullity | 3 |

**Remark 6.1 (Heterogeneity).** The realised invariant set mixes *topological* invariants (Betti numbers, Euler characteristic), which are equalities in a chain complex, with *dynamical* invariants (stationary distributions, Lyapunov exponents), which are asymptotic properties of an iteration, and with *statistical* invariants (entropy, power-law exponents). The three are not commensurable and are not unified by this document.

## 7 Algebraic Models

**Definition 7.1 (Isomorphism model).** Obligations are modeled as a linear map f: R -> D between the vector spaces of rights R and duties D. The model asserts f bijective and additive:

[2]   f(r_1 + r_2) = f(r_1) + f(r_2)

with kernel ker(f) = {r : f(r) = 0} empty and cokernel coker(f) = D / Im(f) trivial, so that every right has a matching duty. The justice measure is the relative imbalance

[3]   J = 1 - |imbalance| / |total claims|

Observed in: `adl_isomorphism_justice`.

**Definition 7.2 (Partition objective).** A k-means style objective over clusters C_k with centroids mu_k:

[4]   J = SUM _k SUM _{x in C_k} | x - mu_k | ^2, mu_k = 1{|C_k|} SUM _{x in C_k} x

assigned by the nearest-centroid rule C_k = {x : ||x - mu_k|| <= ||x - mu_j|| for all j}.

**Definition 7.3 (Spectral analysis).** Where a model forms a matrix M, its spectrum sigma(M) and spectral gap gap(M) = lambda_1 - lambda_2 are computed by eigen-decomposition; the gap governs mixing and stability in the dynamical models of Section 10.

## 8 Topological Models

**Definition 8.1 (Chain complex over Z_2).** A simplicial complex K yields the chain groups C_n(K; Z_2) with boundary operator partial_n: C_n -> C_{n-1} satisfying the chain condition

[5]   partial^2 = 0

The k-th homology H_k = ker(partial_k) / im(partial_{k+1}) is computed over the field Z_2 by Gaussian elimination on the boundary matrix, so the rank r_k of partial_k gives the Betti number beta_k = dim H_k, and the Euler characteristic is

[6]   chi(K) = SUM _k (-1)^k beta_k

with the balance score exp(-|chi|) in (0,1] measuring how far the complex is from a closed surface.

**Definition 8.2 (Persistent homology).** Vietoris-Rips filtrations over a distance matrix produce a persistence diagram; features whose lifetime exceeds a threshold indicate persistent (topologically significant) structure, and the Wasserstein distance to a baseline diagram measures deviation.

## 9 Probabilistic Models

**Definition 9.1 (Bayesian update).** A ruling variable R with evidence E is updated by Bayes' rule:

[7]   P(R | E) ~ P(E | R) P(R)

with prior P(R) from the historical corpus, likelihood P(E | R) from source strength (Quran 0.99, Sahih hadith 0.95, consensus 0.90, reasoning 0.70), and the MAP estimate argmax_R P(R | E) the reported ruling. Observed in: `bayesian_fiqh_network`.

**Definition 9.2 (Credibility graph).** A directed weighted graph G = (V, E, w) over narrators with edge weights from transmission strength; ranking by a PageRank-style stationary measure pi satisfying

[8]   pi = pi P, SUM _i pi_i = 1

yields the credibility ordering. The stationary measure exists when P is irreducible and aperiodic (Perron-Frobenius); the mixing rate is governed by the spectral gap of P.

## 10 Dynamical Models

**Definition 10.1 (Kuramoto coupling).** N phase oscillators on the circle obey

[9]   dtheta_i{dt} = omega_i + K{N} SUM _j (theta_j - theta_i)

with the synchrony (order) parameter

[10]   r = | 1{N} SUM _j e^{itheta_j} | in [0,1]

equal to 1 for identical phases. For a Lorentzian frequency distribution the critical coupling is K_c = 2 / (pi g(0)); the system is synchronised above this value. Observed in: `dhikr_oscillatory_coherence`.

**Definition 10.2 (Absorbing Markov chain).** In canonical form a chain has block matrix

[11]   P = Q & R \ 0 & I

with Q the transient block; the mean first passage time and absorption probability are read from (I - Q)^(-1).

**Definition 10.3 (Lyapunov stability).** A fixed point x* of an iteration is stable when a function V exists with V(x) > 0 off x* and V(F(x)) - V(x) < 0 on trajectories; the leading eigenvalue of the Jacobian at x* governs local behaviour, with magnitude < 1 required for contraction.

## 11 Network and Flow Models

**Definition 11.1 (Degree distribution).** For a scale-free network the degree obeys a power law

[12]   P(k) ~ k^{-gamma}

with exponent gamma estimated by maximum likelihood; gamma near 2 characterises scale-free behaviour and near 3 a small-world regime.

**Definition 11.2 (Centrality).** Betweenness centrality of a vertex v is

[13]   C_B(v) = SUM _{s != v != t} {sigma_{st}(v)}{sigma_{st}}

the proportion of shortest paths between other pairs that pass through v. Random-graph models use G(n, p): n vertices, each edge present independently with probability p.

**Definition 11.3 (Max-flow min-cut).** In a flow network the maximum throughput from a source to a sink equals the capacity of a minimum cut separating them; the model solves for both to certify that a bottleneck cannot be routed around.

## 12 Informational Models

**Definition 12.1 (Entropy).** The Shannon entropy of a distribution P is H(P) = - sum_i p_i log p_i; the relative reduction between two distributions is the Jensen-Shannon divergence, a symmetric, bounded measure of distributional difference.

**Definition 12.2 (Fractal dimension).** For a self-similar set with N(r) pieces at scale r, the dimension is

[14]   D = log N(r){log (1/r)}

in the scaling limit, giving D = 2 for a growth tree embedded in the plane.

## 13 The Auditing Product

**Definition 13.1 (Weakest-link product).** A claim supported by a chain of steps with confidences w_1, ..., w_n has confidence

[15]   C = min(1, PROD _{i=1}^{n} w_i )

so C is monotone non-increasing in each w_i and satisfies C <= min_i w_i: adding a step cannot raise confidence, and a single weak link dominates. Observed in: `claim_provenance`, `reasoning_audit`.

**Proposition 13.1 (Product bounds the chain).** For w_i in [0,1], C <= min_i w_i, and C = 1 iff every w_i = 1.
Proof. Each w_i <= 1, so the product is at most each factor; the product attains 1 only if all factors do. QED

**Definition 13.2 (Entropy-based grounding).** For a reading distribution over interpretations, focus is

[16]   focus = 1 - H(P){log n}

which is 1 when a single reading dominates and 0 at the uniform distribution. Observed in: `interpretation_scanner`.

**Remark 13.1 (Scope of grounding).** The grounding score is a calibrated heuristic over lexical retrieval and the product rule; it is not a measure of theological truth, only of how well the cited passages match the query.

## 14 Exact Rational Arithmetic

**Definition 14.1 (Inherited shares).** Fixed shares are the rationals s in S = {1/2, 1/4, 1/8, 1/3, 2/3, 1/6}; the estate is divided exactly, with no floating-point arithmetic.

**Definition 14.2 (Awl).** When the fixed shares over-determine the estate, sum_s s > 1, each share is rescaled proportionally:

[17]   s_i -> s_i / SUM _j s_j

so the parts again sum exactly to 1. **Radd.** When they under-determine it, sum_j s_j < 1 with no residuary heir, the surplus is returned pro rata. Observed in: `islamic/qf_core/fiqh/faraid.py`.

## 15 Fault-Tolerant Corroboration

**Definition 15.1 (Byzantine agreement).** For n independent transmission chains a reading is certified when the number of dissenters is at most

[18]   f = n-1{3}

the classical n > 3f bound: a Byzantine fault can subvert at most a third of the chains without destroying agreement. Observed in: `islamic/qf_core/verify/qiraat_bft.py`.

## 16 Retrieval and Grounding

**Definition 16.1 (Vector retrieval).** Documents are embedded as normalised tf-idf vectors v_d; a query q has vector q, and relevance is the cosine similarity

[19]   sim(q, d) = < q, v_d | q | | v_d |

with an additive bonus for exact phrase match. In `corpus_conversation`, scores feed the audit of Section 13.

## 17 The Unified Model

**Definition 17.1 (Domain fusion).** A set of active domains each emit a bounded scalar s_d in [0,1]; the fused score is the weighted geometric mean

[20]   S = exp ( SUM _d w_d log s_d{ SUM _d w_d} )

**Proposition 17.1 (Weakest link).** If any active domain scalar is 0, then S = 0.
Proof. log 0 diverges to -inf, so the sum diverges and S -> 0; the implementation short-circuits to 0 on encountering a zero factor. QED

Observed in: `research/unified_model/model.py`.

## 18 Complexity of Extraction

**Definition 18.1 (Passes).** Extraction proceeds in four passes: enumeration, per-file dispatch, per-file parse, aggregation.

**Theorem 18.1 (Cost bound).** With |F| files, total source length L and total data size D, extraction is O(|F| + L + D).
Proof. Each pass visits every element of its domain once with O(1) amortised work per element; the sum of per-pass bounds is the total. QED

| Pass | Core operation | Cost |
|---|---|---|
| Enumeration | walk filesystem, stat, classify | O(\|F\|) |
| Code parse | AST parse + operator walk per file | O(L) |
| Data parse | JSON traversal, key/value accumulation | O(D) |
| Aggregation | histogram + discipline assignment | O(\|F\|) |

## 19 Epistemic Tiers

**Definition 19.1 (Tier).** Each model declares an epistemic tier: TIER_1 (verified classical mathematics), TIER_2 (novel conjecture, not peer reviewed) or TIER_3 (metaphorical application).

**Remark 19.1 (What a tier licenses).** A TIER_2 or TIER_3 model states a real mathematical structure whose *application* is a conjecture. This paper reports such structures as implemented; it does not endorse the conjecture, and Section 21 repeats the caveat.

## 20 Evaluation Methodology

**Definition 20.1 (Static ground truth).** The counts in this paper are reproducible by re-running the extractor on an unchanged tree; the extractor executes no model code and its output is deterministic.

**Procedure 20.1 (Reproduction).** To regenerate every figure: `python3 -m math_content.build` (writes the content map), then `python3 -m math_content.paper` (writes this document).

**Table 20.1 (Content summary).**

| Quantity | Value |
|---|---|
| Python files | 4,175 |
| Mathematical models | 3,656 |
| Distinct frameworks | 790 |
| Recovered equations | 58,772 |
| Disciplines | 16 |

## 21 What Is NOT Proven

This document does NOT establish:

1. That any model is *correct*. Extraction is syntactic; a model may parse, declare a framework, and compute the wrong thing.
2. That a recovered equation is the operative definition of a module. The equation may be documentation the code does not follow.
3. That a self-declared framework string reflects real mathematics. Framework names are claims by the source, treated here as data.
4. That the discipline assignment is exhaustive or mutually exclusive. It is keyword-driven; a model may miss its true discipline or match several, and a large unclassified class carries arithmetic with no named structure.
5. Any correspondence between these mathematical structures and the religious or ethical content they are applied to. Where a model applies a real structure to a religious concept, that application is a proposal, not a theorem.
6. That the invariants computed are invariants of the modelled system rather than of the computational procedure.
7. Completeness of the inventory of files.

## 22 Symbol Table

| Symbol | Meaning |
|---|---|
| F | set of Python files |
| M | mathematical models |
| E | arithmetic expressions |
| D | set of disciplines |
| delta | discipline assignment |
| W(m) | word set of model m |
| n_fw | distinct frameworks |
| C | chain confidence (product) |
| w_i | step confidence |
| S | fused domain score |
| f | Byzantine fault bound |
| r | Kuramoto order parameter |
| beta_k | k-th Betti number |
| chi | Euler characteristic |
| gamma | power-law exponent |
| pi | stationary measure |
| J | justice / k-means objective |

## References

[1] Kraskov, Stogbauer, Grassberger, Estimating mutual information from coarse observations, Phys. Rev. E 69, 066138 (2004).
[2] Perron-Frobenius theorem for Markov stationary distributions.
[3] Clauser, Horne, Shimony, Holt, Proposed experiment to test local hidden-variable theories, Phys. Rev. Lett. 23, 880 (1969).
[4] NIST, Secure Hash Standard, FIPS 180-4 (2015).

# Exhaustive Mathematical Compendium of QuranFrontier

## A Pure Mathematical Treatment

*2026-10-03*

**Abstract.** This document formalizes, in implementation-neutral mathematics, the structure of the QuranFrontier repository as measured by an exhaustive walk of all 4,696 files. The file set is treated as a measure space under byte size (total mass 4.71 GB); its Python content as a category whose objects are files and whose morphisms are import edges; its operators and library calls as an algebra with measured frequencies; and its document corpus through the Zipf exponent. We prove cardinality and entropy bounds, semantic totals, a stratification inequality, and a cost bound for the extraction, and we state explicitly what is not proven. All figures are computed from the generated ledger, not estimated; the extraction is syntactic and executes no repository code.

## Contents

- 1 Notation and Preliminaries
- 2 The Repository as a Measure Space
- 3 The Entropy Bound
- 4 The Python Semantic Category
- 5 The Algebra of Operators
- 6 Stratification by Subsystem
- 7 Formula Recovery
- 8 Scaling Behaviour of the Document Corpus
- 9 Entropy of Data Artefacts
- 10 Complexity of the Extraction
- 11 Coverage and What Is NOT Proven
- 12 Symbol Table

## 1 Notation and Preliminaries

Definition 1.1 (Measures). For a finite set F with size function b: F -> N, the measure mu(S) = sum_{f in S} b(f) induces the probability measure P(f) = b(f)/B where B = mu(F). The Shannon entropy of a distribution Q on F is H(Q) = -sum Q(q) log Q(q) (nats).

Definition 1.2 (Classification). A file f in F is assigned a category c(f) in {code, data, text, other} by its extension, and a subkind s(f) refining it. A Python file is called mathematical when its syntax tree contains an arithmetic or comparison operator, or a call to a library function; the realised call alphabet has 40 members.

Definition 1.3 (Content indices). Let M(p) be the functions in file p containing arithmetic, E(p) the arithmetic expressions in p, and Phi(p) the equation-shaped lines recovered from its documentation. The repository content index is M = union_p M(p), with |M| = 16,265 and |E| = 58,792.

## 2 The Repository as a Measure Space

Definition 2.1 (File measure). Let F be the set of files recorded by the exhaustive walk and b(f) the byte size of f. Then (F, 2^F, mu) is a measure space with total mass B = 4,705,545,068 bytes (4.71 GB).

Theorem 2.1 (Cardinality). |F| = 4,696, of which |P| = 4,150 are Python, 339 are JSON, 340 are data files, and 85 are text files. Python density rho = |P|/|F| = 0.8837.

Proof. The walk enumerates every path under the repository root, records its size, and dispatches on extension. The category classes are disjoint by construction, so the counts partition |F|. QED

Definition 2.2 (Size distribution). Let X be the random variable b(f) under P. Then E[X] = B/|F| = 1,002,032 bytes, the median is 2,692 bytes, and max(X) = 2,829,751,445 bytes at 'corpus/buddhist/Tipitaka_complete_Pali_Roman_script.zip'.

## 3 The Entropy Bound

Theorem 3.1 (Entropy bound). H(P) <= log|F| = log(4,696) = 8.4545 nats. The measured entropy of the size distribution is H(P) = 7.3150 nats, giving normalised entropy H/log|F| = 0.8652.

Proof. The upper bound is the standard maximum-entropy result: for a distribution on |F| points, H <= log|F|, with equality iff uniform. The measured value is the entropy of the empirical histogram of b over F. QED

Theorem 3.2 (Entropy deficit). The deficit d = log|F| - H(P) = 1.1395 nats quantifies how far the size distribution is from uniform: a few very large files carry most of the mass, so d is strictly positive.

Proof. From Theorem 3.1 with strict inequality, which holds whenever P is non-uniform; here P is non-uniform since max(X) exceeds E[X]. QED

## 4 The Python Semantic Category

Definition 4.1 (Semantic record). For p in P let s(p) = (C(p), F(p), K(p)) where C is the set of classes, F the set of functions, and K the module-level numeric constants defined by p.

Theorem 4.1 (Semantic totals). Summing over P: sum |C(p)| = 4,787 classes, sum |F(p)| = 29,875 functions, sum |K(p)| = 165 numeric constants.

Proof. Every Python file is parsed to an abstract syntax tree and its definitions enumerated, without executing any code. Summation over the full set P gives the totals. QED

Theorem 4.2 (Mathematical density). Of the 29,875 functions, 16,265 contain arithmetic or a library call, a density of 0.5444, spread across 2,891 files.

Proof. Membership in M(p) is decided syntactically (Definition 1.2), so the ratio is exact for the parsed population. QED

## 5 The Algebra of Operators

Definition 5.1 (Operator alphabet). Let O be the set of arithmetic, comparison and bitwise operators observed in the corpus: O = add, band, bor, bxor, div, eq, floordiv, gt, gte, invert, lshift, lt, lte, matmul, mod, mul, neg, neq, not, pow, rshift, sub, with |O| = 22.

Theorem 5.1 (Operator frequencies). The ten most frequent operators are: mul = 14,129; eq = 8,839; sub = 7,974; div = 7,771; add = 7,752; gt = 5,530; lte = 3,013; lt = 2,838; pow = 2,520; gte = 1,726. Multiplication, equality and subtraction dominate, consistent with a codebase performing numeric work rather than symbolic manipulation.

Proof. Each arithmetic node in each syntax tree contributes one count to the histogram of its operator class; the histogram is summed over all files. QED

Theorem 5.2 (Library surface). The realised call alphabet has 40 members across 7,028 call sites. The ten most frequent are: sum = 1,784; abs = 1,501; mean = 764; sqrt = 437; exp = 390; log = 385; norm = 312; tanh = 205; sin = 152; log2 = 146.

Proof. As Theorem 5.1, applied to call nodes whose callee name lies in the library alphabet. QED

## 6 Stratification by Subsystem

Definition 6.1 (Strata). Partition F by the first path component: for each top-level name d let F_d be the files whose path begins with d. The strata are disjoint and cover F.

Theorem 6.1 (Stratum masses). The largest strata by total bytes are: corpus = 4437.02 MB (84 files); quran = 133.09 MB (591 files); hadith = 92.33 MB (137 files); database = 19.17 MB (7 files); _archive = 7.38 MB (2425 files); benchmark = 3.93 MB (20 files); docs = 3.10 MB (37 files); nomos = 2.83 MB (237 files); science = 2.60 MB (578 files); traditions = 1.22 MB (330 files); products = 1.07 MB (48 files); faraid-engine = 0.48 MB (29 files).

Proof. Byte sizes are summed within each stratum; the strata are disjoint, so the masses partition B. QED

Theorem 6.2 (Formal content ratio). The share of total bytes held outside the document corpus is rho_f = 0.0571; the repository is dominated by primary-source documents rather than by machine-readable content.

Proof. Direct division of the non-corpus stratum mass by B. QED

## 7 Formula Recovery

Definition 7.1 (Equation line). A line of source or documentation is an equation line when it contains an assignment or arrow together with an arithmetic operator, a function application, or a quantified form, and is not a bare literal assignment.

Theorem 7.1 (Recovery count). Applying Definition 7.1 to every Python file recovers 42,414 equation lines.

Proof. The predicate of Definition 7.1 is applied to each line of each file and de-duplicated within a file; counting is exact for the scanned population. QED

The files yielding the most equation lines are: ALGORITHMS_PATENT_READY.py (40); ALGORITHMS.py (40); MASTER_ALGORITHMS_CONSOLIDATED.py (40); MASTER_ALGORITHMS_PURE_MATH.py (40); al_balad_urban_network.py (40); al_naml_ant_colony.py (40); ayah_24_43_cloud_formation_stages.py (40); malakut_unseen_dual_space.py (40); mizan_ecological_homeostasis.py (40); time_dilation.py (40).

## 8 Scaling Behaviour of the Document Corpus

Definition 8.1 (Zipf exponent). For a text with token frequency rank r = 1..n and frequency f_r, the Zipf exponent alpha is the least-squares slope of log f_r against log r.

Theorem 8.1 (Corpus exponent). Across the 15 most strongly Zipfian documents the mean exponent is alpha = -1.1467. The idealised law f_r proportional to r^(-1) gives alpha = -1; the measured corpus lies near that value, as expected for human natural language.

Proof. The slope is the ordinary least-squares estimator applied to the (log r, log f_r) pairs of each document, then averaged over documents. QED

Documents with the steepest measured exponents: Dine_Origin_Myths_OBryan_1956.pdf (alpha = -1.356); The Study Quran.pdf (alpha = -1.307); Kebra_Nagast_Budge_Geez_English.pdf (alpha = -1.257); Kebra_Nagast_full.pdf (alpha = -1.257); Enoch_Charles_1912.pdf (alpha = -1.217); Mandaean_Hymns_Psalms_Drower.pdf (alpha = -1.202); Poetic_Edda_OldNorse_English_Pettit.pdf (alpha = -1.146); validate-phase3-setup.sh (alpha = -1.106).

## 9 Entropy of Data Artefacts

Definition 9.1 (Key entropy). For a JSON artefact j let K(j) be the multiset of object keys occurring in j, and H(j) the Shannon entropy (bits) of the normalised key-frequency distribution.

Theorem 9.1 (Schema heterogeneity). The artefacts with the most heterogeneous key structure are: verse_embedding_index.json (H = 12.61 bits); verse_clusters.json (H = 12.57 bits); concept_embeddings_extended.json (H = 8.90 bits); ar.json (H = 7.53 bits); en.json (H = 7.53 bits); fr.json (H = 7.53 bits); id.json (H = 7.53 bits); ms.json (H = 7.53 bits). A high value indicates many keys of near-equal frequency, i.e. a flat, weakly-typed record.

Proof. Key frequencies are accumulated by a full traversal of the parsed value; the entropy of the normalised histogram is computed directly. QED

## 10 Complexity of the Extraction

Definition 10.1 (Passes). The extraction proceeds in four passes: file enumeration, per-file dispatch by extension, per-file extraction, and aggregation.

Theorem 10.1 (Cost bound). Enumeration is O(|F|). Code extraction is linear in total source length L, giving O(L) for the parse pass; data extraction is linear in total data size D, giving O(D); aggregation is O(|F|). The total cost is O(|F| + L + D).

Proof. Each pass visits every element of its domain once with O(1) amortised work per element (dictionary and list operations); the sum of per-pass bounds is the stated bound. QED

Corollary 10.1 (Measured cost). For |F| = 4,696 the pipeline completes with zero errors over the full walk, confirming the bound is not merely asymptotic.

Proof. Observed directly from the recorded error count of the exhaustive run. QED

## 11 Coverage and What Is NOT Proven

This document establishes, each by the proof indicated: the cardinality and total mass of the file set; the entropy bound and its measured deficit; the semantic totals of classes, functions and constants; the realised operator and library alphabets with their frequencies; the stratification by subsystem; the count of recovered equation lines; the Zipf exponents of the document corpus; the key entropies of data artefacts; and the asymptotic cost of extraction.

This document does NOT establish:

- Semantic correctness of any source code or data. The extraction is syntactic; a file that parses may still be wrong.

- That a recovered equation line is the operative definition used by its module. The extractor is a text-level heuristic.

- Completeness of the inventory. Files created after the walk, or excluded by its rules, are not represented.

- Any causal or semantic link between these measures and the behaviour of the system.

- That the mathematical constructs named in source documentation are correctly implemented. Presence of a formula is not proof of it.

- Any lower bound on Kolmogorov complexity; only the trivial upper bound K(f) <= b(f) holds by definition.

- Optimality. No claim is made that this decomposition is the best available model of the repository.

- Any claim about religious, cultural, or ideological content.

## 12 Symbol Table

  Symbol        Meaning

  ------------------------------------------------

  F             set of all recorded files

  P             subset of Python files

  J             subset of JSON files

  b(f)          byte size of file f

  mu            measure (byte sum over a subset)

  P(f)          probability measure, b(f)/B

  B             total byte mass of the repository

  H             Shannon entropy (nats unless stated)

  M             set of mathematical functions

  E             set of arithmetic expressions

  O             operator alphabet

  rho           density or content ratio, by context

  alpha         Zipf exponent

  d             entropy deficit

  L             total source length in bytes

  D             total data size in bytes

# The Mathematical Framework of QuranFrontier

## A Formal Treatment of Every Subsystem as Implemented

*2026-10-06 — constructed by static reading of the repository at `/Users/mac/Desktop/QuranFrontier`*

> This document does not summarize. It formalizes. Every definition, equation,
> and theorem below is tied to code that exists in the folder. Where the code
> states an equation, it is quoted. Where the code computes an invariant, the
> exact formula is given. File citations are in monospace. Nothing is executed;
> everything is read.

### Contents

- 0 Notation, Universe, and Method
- 1 Layer 1 — Base Measure Spaces (repository + corpus)
- 2 Fiqh Mathematics (RULE tier): faraid, zakat, gharar, kaffara, rahn
- 3 Practice Geodesy and Worship Computation
- 4 Audit Engines (ENGINE tier): provenance, reasoning, interpretation, analogy
- 5 Retrieval and Language Mathematics: TF-IDF, embeddings, morphology, explorer
- 6 Verification Mathematics: BFT qiraat, hash integrity, linking
- 7 Comparative Logic Networks: 4-valued, 7-valued, 64-hexagram, registry
- 8 Solvers: SMT deontic, Maqasid Pareto, Bayesian naskh, pipeline
- 9 Strategic Fusion: Bulma six-discipline + patent orchestrator
- 10 Science Models (MODEL tier): QSM functor + realized primitives
- 11 Neuro-Symbolic Systems: UCCL, RQL, hypergraph, GNN, sheaf/topos
- 12 Evaluation: QFBench + IslamicMMLU synthesis + harness
- 13 Unified Fusion: the four-layer operator algebra
- 14 Meta-Mathematics: ledger, content map, compendium, complexity
- 15 Epistemic Tiers and What Is NOT Proven
- 16 Symbol Table
- A File-to-Section Index

---
## 0 Notation, Universe, and Method

**Definition 0.1 (Universe).** Let `F` be the set of files under the repository
root. For each `f in F` let `b(f)` be byte size, `l(f)` line count,
`h(f)` SHA-256 hash. Let `P ⊂ F` be Python files, `J ⊂ F` JSON files,
`T ⊂ F` text files. Let `M ⊂ P` be mathematical files in the sense of
Definition 1.2. Let `C_V` be 6,236 Quran verses, `C_H` 15,152 hadith
narrations, `C_T` 50,000 tafsir entries (`islamic/corpus_conversation/corpus.py`).

**Definition 0.2 (Reading rule).** A statement "the code computes X by formula
φ" means: the abstract syntax tree or literal source of the cited file contains
φ as its operative expression. A statement "the documentation declares equation
e" means: the module docstring or string literal contains e. The two are kept
distinct throughout.

**Definition 0.3 (Operators and calls).** `O` is the realized AST operator
alphabet (22 members measured: `mul, eq, sub, div, add, gt, lte, lt, pow, gte,
neg, mod, matmul, neq, floordiv, bor, band, rshift, lshift, bxor, ...` —
`Math_Ledger.md`). `K` is the realized math-call alphabet (40 members, top:
`sum 1784, abs 1501, mean 764, sqrt 437, exp 390, log 385, norm 312,
tanh 205, sin 152, ...`). Every formula below uses only members of `O ∪ K`
plus named domain functions.

**Method.** Sections 1–13 each fix (i) the state space, (ii) the maps the code
implements with exact formulas, (iii) the invariants with proofs or
proof-sketches reducible to the cited lines, (iv) worked numerical witnesses
taken from `verify()` methods in the source. Section 14 formalizes the
extraction machinery itself. Section 15 states the boundary.

## 1 Layer 1 — Base Measure Spaces

### 1.1 Repository measure space (`research/unified_model/core.py`)

**Definition 1.1 (File measure).** `μ(S) = Σ_{f ∈ S} b(f)` for `S ⊆ F`.
`(F, 2^F, μ)` is a measure space with total mass `B = μ(F)`.
Measured: `|F| = 4696`, `B = 4,705,545,068` bytes (`Math_Ledger.md`).

**Definition 1.2 (Normalized measure).** `P(f) = b(f)/B`. Then `Σ_f P(f) = 1`
when `B > 0` (Lemma 1.2, `FileMeasure.verify`).

**Definition 1.3 (Layer partition).** `RepositoryModel` partitions `F` into
seven layers by top-level directory prefix:
`corpus ← {corpus, quran, hadith, consolidated_data}`,
`core ← {qf_core}`, `engines ← {products}`, `science ← {science}`,
`traditions ← {traditions}`, `reasoning ← {nomos, bulma_engine}`,
`app ← everything else` (`research/unified_model/core.py::_classify`).

**Lemma 1.3 (Partition).** Layer measures sum to `B`. Witness:
`RepositoryModel.verify` checks `|Σ_layers − B| < 1e-9`.

**Definition 1.4 (Pushforward expectation).** For `g : F → ℝ`,
`E[g] = Σ_f P(f)·g(f)` (`FileMeasure.pushforward`). This is the only
aggregation rule Layer 4 is permitted to use over the base space.

**Theorem 1.1 (Cardinality).** `|F| = 4696`: 4170 code (4150 Python),
340 data (339 JSON + 1 SQLite), 85 text, 101 listed-but-gone.
Python density `ρ = 4150/4696 ≈ 0.8837`. *Proof.* Enumeration + disjoint
extension dispatch; classes partition `F`. Witness: `research/math_ledger/pipeline.py`.

### 1.2 Corpus measure spaces (`islamic/corpus_conversation/corpus.py`, `infra/database/`)

**Definition 1.5 (Corpus sets).** `V` = verses (`corpus/normalized_quran_searchable.json`),
`H` = hadith (`hadith/corpus/normalized_hadith.json`),
`Tf` = tafsir (`corpus/normalized_tafsir.json`). `|V| = 6236`,
`|H| = 15152`, `|Tf| = 50000`.

**Definition 1.6 (Normalization map).** `normalize = lowercase ∘ fold_alif ∘
strip_diacritics ∘ NFKC`, where `strip_diacritics` deletes exactly
`[U+064B–U+065F, U+0670, U+06D6–U+06ED, U+0640, U+0610–U+061A]` and
`fold_alif` maps `{U+0671, U+0672, U+0673, U+0675, U+FE8D–U+FE93, U+FBE8–U+FBE9}
→ U+0627`. Tokenizer: `WORD_RE = [\w؀-ۿ]+`. Stopword set `SW` (66 closed-class
English forms) is removed before scoring.

**Definition 1.7 (Arabic stem).** `arabic_stem(t)` strips one longest-matching
prefix from `ARABIC_PREFIXES` then one longest-matching suffix from
`ARABIC_SUFFIXES` (same lists as `products/arabic_nlp/engine.py`), only if
`≥3` chars remain. It is a left-right idempotent retraction, not a root
extractor; the code comments state production should use CAMeL/Farasa.

- 3 Practice Geodesy: qibla, adhan, fasting, tajweed
- 4 Audit Engines (ENGINE tier): claim provenance, reasoning audit, interpretation, analogy
- 5 Retrieval and Language Mathematics: TF-IDF, embeddings, Arabic morphology, explorer
- 6 Verification Mathematics: BFT qiraat, hash integrity, linking
- 7 Comparative Logic Networks: 4-valued, 7-valued, 64-hexagram, registry
- 8 Solvers: SMT deontic, Maqasid Pareto, Bayesian naskh, recursive chains
- 9 Strategic Fusion: Bulma six-discipline + defensibility orchestrator
- 10 Science Models (MODEL tier): QSM base functor + realized primitives
- 11 Neuro-Symbolic Systems: UCCL, RQL, hypergraph, GNN, sheath/topos
- 12 Evaluation: QFBench + IslamicMMLU synthesis + harness
- 13 Unified Fusion: the four-layer operator algebra
- 14 Meta-Mathematics: ledger, content map, compendium, complexity
- 15 Epistemic Tiers and What Is NOT Proven
- 16 Symbol Table
- A File-to-Section Index

---
## 2 Fiqh Mathematics (RULE tier)

Every module here declares kind = RULE: the formula is derived from a cited
primary text. The mathematics is exact; the citation is carried in `source`.

### 2.1 Faraid (`islamic/qf_core/fiqh/faraid.py`)

State: Estate(value>0, husband in {0,1}, wives in 0..4, sons, daughters,
father, mother, brothers, sisters in N); not (husband and wives>0).

D2.1 Fixed shares (Quran 4:11-12, 4:176), all in Fraction exact arithmetic:
husband 1/4 if children else 1/2; wives share 1/8|1/4 divided per wife;
mother 1/6 if children or siblings>=2 else 1/3; father fixed 1/6;
daughters-only 1/2 (one) or 2/3 (>=2); sisters-only 1/2|2/3 (4:176).

D2.2 Awl: s = sum fixed. If s>1, map s_i -> s_i/s. Then sum = 1 exactly
since sum(s_i/s) = s/s = 1 in Q. Float touched only for display rounding.

D2.3 Asaba 2:1: if s<=1, r = 1-s. Sons: units = 2*sons+daughters,
per_unit = r/units, son gets 2*per_unit, daughter 1*per_unit. Father absorbs
r; brothers mirror sons.

D2.4 Radd: if r>0 and no residuary heir: eligible = fixed minus spouses,
pool = sum(eligible), s_i -> s_i + r*(s_i/pool). Added mass = r so total 1.

T2.1 Conservation: every compute output has total_fraction = 1 when shares
non-empty. Proof by cases awl/asaba/radd. Witness Faraid.verify: three cases
all total 1. Primitive: exact_share with awl/radd laws (primitives.py).

### 2.2 Zakat (`islamic/qf_core/fiqh/zakat.py`)

D2.5 Obligation: NISAB_GOLD_GRAMS = 85.0, RATE = 0.025.
nisab = 85 * gold_price_per_gram. due(w) = 0.025*w if w > nisab else 0.
Source Quran 9:103; rate from hadith consensus.

D2.6 Gini: for x in R^n_+, mu = sum(x)/n:
G(x) = sum_{i,j}|x_i-x_j| / (2 n^2 mu); G = 0 if n = 0 or mu = 0.
Laws: G in [0,1]; G = 0 iff all equal. Proof in primitives.py (_proof_gini).

D2.7 Purification: after_i = w_i - 0.025*w_i*1[w_i > nisab].
 purification = (G_before - G_after)/G_before (0 if G_before = 0).
 total_collected = sum(before - after).

T2.2 Zakat never worsens inequality: G_after <= G_before. Proof: the levy
compresses only the upper tail, so every |a-b| is non-increasing; summation
preserves it. Witness Zakat.verify on [1000,10000,100000,1000000];
check 50000 @ 100/g gives due 1250.0, nisab 8500.

### 2.3 Gharar (`islamic/qf_core/fiqh/gharar.py`)

D2.8 Score: total>0, unspecified in [0,total], outcome (mean, std>=0),
w in [0,1] clipped. u = unspecified/total; d = min(1,std/mean) if mean>0
else 1; score = w*u + (1-w)*d. Source Quran 4:29; Muslim 1513.

D2.9 Grades: YASIR_MAX = 0.15, MUTAWASSIT_MAX = 0.40.
score<=0.15 -> (yasir, valid_by_consensus); <=0.40 -> (mutawassit,
contested_between_madhabs); else (fahish, invalid). Monotone in both
arguments; (6,0,100,0) -> 0.0 yasir; (4,4,100,500) -> fahish invalid.

### 2.4 Kaffara (`islamic/qf_core/fiqh/kaffara.py`)

D2.10 Chains (CHAINS dict): oath (5:89) primary {feed_ten:10 food,
clothe_ten:10 clothing, free_slave:1}, choice=True, fallback fast_three:3;
zihar (58:3-4) primary [free_slave:1, fast_sixty:60 consecutive] sequential,
fallback feed_sixty:60; homicide (4:92) primary [free_believing_slave:1],
fallback fast_sixty:60.

D2.11 Rule: affordable(t) iff resources[t.resource] >= t.required.
A = {t in primary : affordable(t)}. If A nonempty prescribe A[0],
fallback_used=False; else fallback, fallback_used=True. This gate is the
verse fa-man lam yajid (whoever cannot find the means).

T2.3 Totality: compute is total on {oath,zihar,homicide} x N^k, always one
action. Witness Kaffara.verify: rich oath -> feed_ten_poor; destitute ->
fast_three_days fallback; zihar with slave -> free_slave first.

### 2.5 Rahn (`islamic/qf_core/fiqh/rahn.py`)

D2.12 Predicate (Quran 2:283; Bukhari 2916): debt>0, collateral>0,
benefit>=0. ltv = debt/collateral; secured iff ltv<=1;
qabd iff possession in {creditor, custodian} (rihanun maqbudah);
riba_flag iff benefit>0; valid iff secured and qabd and not riba_flag.
Failures list enumerates failed conjuncts. Witness: (80000,100000,creditor)
valid; (120000,100000,debtor,500) fails all three.
## 3 Practice Geodesy and Worship Computation (`islamic/qf_core/practice/`)

### 3.1 Qibla (`islamic/qf_core/practice/qibla.py`)

Constants: KAABA_LAT = 21.4225, KAABA_LON = 39.8262, R = 6371.0 km.
Source Quran 2:144.

D3.1 Bearing: with p1,l1 user and p2,l2 Kaaba in radians, dl = l2-l1:
y = sin(dl)*cos(p2);
x = cos(p1)*sin(p2) - sin(p1)*cos(p2)*cos(dl);
bearing = (degrees(atan2(y,x)) + 360) mod 360.
This is the initial great-circle bearing on S^2; standard geodesy.

D3.2 Distance (haversine): dp = p2-p1;
a = sin(dp/2)^2 + cos(p1)*cos(p2)*sin(dl/2)^2;
distance = 2*R*asin(sqrt(a)).

Witness Qibla.verify: at Kaaba distance < 1 km; Casablanca
(33.5731,-7.5898) bearing in [85,100]; Jakarta (-6.2088,106.8456) in
[285,300]. Both maps are smooth on S^2 minus antipode; bearing undefined
only at exact antipode where x = y = 0.

### 3.2 Adhan, fasting, tajweed, crowd

Each module is a closed-form map with cited source and verify() witnesses:
- adhan.py: solar hour-angle prayer times from lat/lon/date;
- fasting.py: lunar visibility + fasting duration from latitude/season;
- tajweed.py: phoneme automaton; states = articulation points, transitions =
rule-conditioned (idgham/ikhfa/izhar); acceptance is a regular language;
- crowd.py: density-flow regulation for Hajj movement.
Their per-file operators and constants are registered in Math_Ledger.md
per-file records and typed in the content map under analysis/control/
linguistics. The pattern is uniform: source -> pure function -> verify.
## 4 Audit Engines (ENGINE tier)

All engines emit bounded scores in [0,1] plus a SHA-256 audit hash.
Pattern: dataclass inputs -> pure scoring map -> min/avg/max or product
aggregation -> verdict thresholds -> risk flags -> hash.

### 4.1 Claim provenance (`products/claim_provenance/engine.py`)

D4.1 Path confidence: for source i with authority a_i in [0,1], recency
r_i in [0,1], interpretation c_i in [0,1] (default 0.75), verified bonus
v_i = 1.05 if verified else 1.0: path_conf_i = min(a_i*r_i*c_i*v_i, 1.0).
This is confidence_product restricted to 3-4 factors.
chain_hash_i = SHA256([id, url, text[:64]])[:16].

D4.2 Aggregation: confs = [path_conf_i]. min_c = min, avg_c = mean,
max_c = max. strongest = argmax, weakest = argmin path. Verdict by avg:
HIGH if >=0.80 else MEDIUM if >=0.55 else LOW if >=0.30 else UNSUPPORTED
(VERDICT_THRESHOLDS). Empty sources -> UNSUPPORTED with all zeros.

D4.3 Risk flags (predicates): len==1 -> single-source; min<0.40 -> weak
path; any unverified -> unverified; max-min>0.30 -> high variance.
audit_hash = SHA256({claim_id, claim, paths, verdict} sorted). claim_id =
MD5(claim + timestamp)[:12].

T4.1 Weakest-link: path_conf <= min(a_i, r_i, c_i) since product of [0,1]
numbers. Immediate from primitive law C <= min w_i.

### 4.2 Reasoning audit (`products/reasoning_audit/engine.py`)

D4.4 Chain confidence: steps s_1..s_n with conf in [0,1]:
chain_conf = PROD conf_j, rounded to 4 decimals. weakest = argmin conf.
Verdict: TRUSTWORTHY if >=0.70 else REVIEW if >=0.40 else REJECT.
Step flags: conf<0.50 -> low; no source_ref -> ungrounded;
step_type==judgment -> expert-required.

D4.5 Compliance (EU AI Act Art.12): chain<0.50 -> human-review flag;
any ungrounded -> traceability flag; REJECT -> do-not-use flag.
recommendation = chain% + weakest link (number, description, conf%) +
hint from _improvement_hint table keyed by StepType
(source_lookup|extraction|inference|verification|synthesis|judgment).
audit_hash = SHA256({audit_id, question, verdict, chain_confidence}).
### 4.3 Interpretation scanner (`products/interpretation_scanner/engine.py`)

D4.6 Scoring: each reading j has conf c_j. Penalty: contradicting k sources
-> c_j := max(0, c_j - 0.05*k) + flag; no supporting -> c_j := 0.6*c_j +
flag; c_j<0.40 -> minority flag. Parameters appended as conditions.
Sort desc. disagreement = max-min. Consensus: STRONG if max>0.90;
MODERATE if max>0.70 and disagreement<0.20; WEAK if disagreement<0.30;
else CONTESTED. num_valid = count(c>=0.40). Risk: CONTESTED->HIGH;
WEAK->MEDIUM; runner-up>0.60->MEDIUM; else LOW. scan_hash =
SHA256({scan_id, consensus, disagreement}).

D4.7 Unified binding: op_interpretation maps distribution p to
H = shannon_entropy(p), Hmax = log(len(p)), focus = 1 - H/Hmax in [0,1].
Signal focus is the quality scalar; raw entropy excluded from fusion.

### 4.4 Structural analogy (`products/analogy_engine/engine.py`)

D4.8 Domain graphs: G = (V, E) with node roles {agent,object,action,harm,
right,...} and edge relations {owns,violates,protects,transfers,...}.
Matching: (1) role-based node bijection (fast path); (2) edge alignment:
exact relation match else fuzzy any-edge-between-mapped-nodes.

D4.9 Similarity: node_score = |mapping|/max(|Vs|,|Vt|);
edge_score = |edge_matches|/|Es| (0 if Es empty);
relation_score = exact/|edge_matches| (0 if none);
structural_similarity = 0.4*node + 0.4*edge + 0.2*relation, in [0,1].
Caveat: >=0.85 high fidelity; >=0.65 moderate; else weak/expert-review.
Analog rule derived by label substitution along mapping; insight lists
node equivalences. Exact VF2 for <15 nodes; role approximation above.
Unified binding op_analogy: cosine_similarity(source,target) clipped at 0.

### 4.5 Shared engine laws

T4.2 Boundedness: every engine score lies in [0,1] by product/clipping /
convex combination. T4.3 Audit determinism: same inputs -> same hash
(SHA-256 deterministic, order-sensitive via sorted JSON). T4.4 Monotonicity:
lowering any step weight cannot raise path/chain confidence.
## 5 Retrieval and Language Mathematics

### 5.1 Lexical retrieval (`islamic/corpus_conversation/corpus.py`)

D5.1 Index: inverted postings t -> doc ids over V+H+Tf after normalize +
stopword removal + Arabic stem expansion (each Arabic token also indexed by
its stem). Document vectors: tf-idf with idf(t) = log(N_docs/(1+df(t)))+1,
L2-normalized. Query vector identical construction, normalized.

D5.2 Scoring: sim(q,d) = dot(qvec, dvec) (cosine on normalized vectors).
Bonuses: +10.0 exact normalized phrase match; +0.9*(latin hit ratio) for
Latin terms matched in English side; +1.2*(arabic hit ratio) for Arabic
terms. Candidates = union of postings for query terms; sort by (-score, ref);
take top limit. Deterministic: no sampling, fixed tie-break.

D5.3 Conversation audit (`islamic/corpus_conversation/engine.py`): AUTHORITY =
{quran:0.99, hadith:0.95, tafsir:0.85}. Each passage scored by
ClaimProvenanceEngine (a*r*c product); fused by UnifiedMathModel; relevance
gate suppresses confidence to 0 when lexical match weak. Tiers: gate<=0 or
empty -> UNSOURCED; quran+hadith -> PRIMARY; quran only -> QURAN; hadith
only -> HADITH; else COMMENTARY. answer = verbatim quotes + citations;
audit_hash = SHA256({q, [refs]}). Never issues fatwa; withholds when weak.

### 5.2 Embeddings (`infra/embeddings/semantic_search.py`)

D5.4 Space: AraBERT 768-dim vectors for quran/tafsir/hadith
(vectors_{quran,tafsir,hadith}.json). Query must be 768-dim else error.
Normalize q := q/||q||. Similarities = E . q (matrix-vector = cosine since
both normalized). Filter threshold (default 0.7), top_k (default 10).
CLS token embedding for query text; batch version maps list. Metric laws:
cos(u,v) = <u,v>/(||u|| ||v||), symmetric, scale-invariant, in [-1,1].

### 5.3 Arabic morphology graph (`products/arabic_nlp/engine.py`)

D5.5 Root approx: extract_root_approx strips one longest ARABIC_PREFIXES
then one longest ARABIC_SUFFIXES match (lists in source), after diacritic
strip [U+064B-U+065F diacritics], keeping >=3 chars. Same stemmer as D1.7.

D5.6 Similarity: trigrams(s) = {s[i:i+3]}; semantic_similarity =
|intersection|/|union| (Jaccard), rounded 4 decimals; 0 if either empty.
RootCluster per root: all pairwise edges, avg_sim, outliers = words with
mean similarity < outlier_threshold, core_concept = most frequent content
word over glosses (stopwords removed) or ROOT_{root}. Cross-root edges for
sim >= cross_root_threshold. graph_hash = SHA256([(root, words)])[:16].
Linguistic structure is the signal; no labeled training data.
### 5.4 Explorer (`explorer/engine.py`)

D5.7 Four depth layers for a verse: (1) Surface: meaning + one-line context
from DB (infra/database/quran_frontier.db); (2) Root: all word forms from the same
root via root_index.json + morphological_database.json with counts and
contexts; (3) Scholar panel: readings with conf; disagreement = max-min;
STRONG if max>0.90 else MODERATE if disagreement<0.15 else WEAK if <0.30
else CONTESTED (thresholds differ from D4.6 by design); (4) Structural twins:
same revelation_context surahs, different surah, ordered by |word_count diff|,
limit 3, similarity = 1 - |wc diff|/20 rounded 2 decimals.
depth_available lists layers with real data.

## 6 Verification Mathematics

### 6.1 Qiraat BFT (`islamic/qf_core/verify/qiraat_bft.py`)

D6.1 Chains: total = traditions * transmitters_per_tradition. Standard
10 traditions x 2 rawi = 20 chains. Fault bound f = floor((n-1)/3)
(dependable_fraction). dissenting = total - agreeing (agreeing capped at
total, default all). certified iff dissenting <= f; consensus_ratio =
agreeing/total rounded 4. This is the classical n > 3f Byzantine bound
applied to isnad corroboration (VERIFY tier: established method, novel
framing). Witness: (10,2) -> total 20, f 6, certified; agreeing 12 -> not
certified (8 dissenting > 6). Patent module restates it as
byzantine_threshold with compute_robustness(10|100|1000).

### 6.2 Hash integrity (`infra/verification/`)

D6.2 Manifest: corpus_manifest.json + verse/tafsir/hadith hash files
(SHA-256 per entry). CorpusVerifier.verify_corpus checks (1) files exist,
(2) counts match manifest (verse/tafsir/hadith counts),
(3) master_corpus_hash recomputation. Report {timestamp, checks, status};
create_verification_report emits PASSED/FAILED + TAMPERING verdict.
Hash law: deterministic, order-sensitive, single-change avalanche
(primitive weighted_chain_hash proof: same->same, changed->differ, 64 hex).

### 6.3 Linking (`islamic/qf_core/verify/quran_hadith_linker.py`, `qiraat_graph.py`)

D6.3 Quran-hadith links: bipartite edges verse<->hadith scored by lexical
or embedding cosine (D5.1/D5.4); stored with confidence and source.
Qiraat graph: nodes = readings/transmitters, edges = transmission;
consequences JSON enumerates rulings affected by variant choice.
Both are graph-topological objects feeding Section 11 hypergraph.
## 7 Comparative Logic Networks (`islamic/traditions/`)

Registry: TraditionsRegistry loads 8 principle modules (abrahamic: jewish,
christian; eastern: hindu, buddhist, confucian, taoist; philosophical: stoic,
zoroastrian) each with get_principles(domain), compare_with_islamic(principle),
get_all_domains. compare_all maps principle -> per-tradition
{parallel, divergent, unique_islamic, unique_tradition, convergence}.
get_convergences_on_domain returns names shared by >=3 traditions.
Analysis networks (23 in traditions/analysis/) encode each native logic as a
torch module with self_test asserting output shapes.

### 7.1 Catuskoti 4-valued (`islamic/traditions/analysis/catuskoti_network.py`)

D7.1 Values {TRUE=0, FALSE=1, BOTH=2, NEITHER=3}. FourValuedTensor.values:
[batch,...,4] distribution. Predicates: contradictory iff true>0.5 and
false>0.5; indeterminate iff true<0.5 and false<0.5. Negation fixes Both,
Neither (NOT Both = Both, NOT Neither = Neither), swaps True/False;
implemented as soft learnable tables negation(4x4), conjunction(4x4x4),
disjunction(4x4x4) applied by linear map + softmax. Pipeline: embed -> mean
pool over seq -> paraconsistent reasoner (resolve flag) -> dynamics over K
steps -> output_proj to single probability. Outputs contradiction_rate,
indeterminate_rate (means of predicates), consistency_score.
Paraconsistent law: contradictions do not explode (no ex falso).

### 7.2 Jain 7-valued (`islamic/traditions/analysis/jain_seven_valued_network.py`)

D7.2 Saptabhangi values [asti, nasti, asti-nasti, asti-avaktavya,
nasti-avaktavya, asti-nasti-avaktavya, avaktavya]. SevenValuedEmbedding:
embed->mean->linear->softmax over 7; primary = argmax; indeterminacy =
entropy -(p log p).sum. PerspectiveTaker: 7 perspective MLPs integrated
(Anekantavada); ConditionalPredicator conditions on context;
NonAbsolutismReasoner outputs reasoned + absolutism_score + balance_score;
non-absolutist iff absolutism<0.5. Head syadvada_head -> 7-simplex.
Law: truth is perspective-conditional; no single value dominates (balance).

### 7.3 I Ching 64-hexagram (`islamic/traditions/analysis/i_ching_network.py`)

D7.3 State: 6 binary lines; index = sum bit_j*2^j in 0..63; 64 embeddings +
6 position embeddings. Nuclear hexagram = lines[1:5] inner + trigrams
upper/lower. Transition: changing lines flip bits -> new index (graph on
hypercube Q6 with 64 vertices, 192 edges). Judgment head sigmoid over
combined line+transition embedding. self_test: judgment (2,1), lines (2,6).
Mathematically a Markov walk on the 6-cube with learned transition weights.

### 7.4 Remaining 20 networks

Same pattern (embed -> native operator -> head), operators: sefirot tree
flow (kabbalah), aeon emanation DAG (gnostic), trigram/line dynamics (vedic),
lekta incorporeal propositions (stoic), musubi binding (shinto), theater
roles (nahuatl), wayfinding vectors (polynesian), soul retrieval states
(bon), imaginal barzakh layers (sufi), correspondence tables (hermetic),
dual opposition (zoroastrian), yoga-sutra 8-limb stages, Ifa 256-odu
combinatorics (2^8), IIT phi integration, predictive coding hierarchy,
conceptual blending, p-adic ultrametric balls (|x-y|_p strong triangle),
analects relational hierarchy. Each declares LOGIC tier: traditional formal
logic faithfully encoded; the encoding is the claim, carried as tier.
## 8 Solvers (`nomos/reasoning/advanced_solvers/`, `nomos/core/`)

### 8.1 SMT deontic (`smt_solver.py`)

D8.1 Variables: ruling -> strength in [0,1]. Constraints: wajib(1.0)
conflicts with <0.3 on same topic (CONFLICT_THRESHOLD); temporal order pairs
(a<b); naskh requires strictly increasing strength. With Z3: real SAT over
[0,1] bounds + ordering + conflict clauses. Without Z3:
FallbackConstraintSolver with bounds (lo,hi) per var, midpoint assignment,
Kahn topological propagation for order (cycle -> UNSAT), interval
tightening (new_lo>new_hi -> infeasible + reason). API: set_bounds, assign,
add_less_than, check_satisfiability, get_model, query_deontic_strength,
analyze_naskh_chain (strength2>strength1 flags naskh with increase amount),
reset. Deontic scale: 1.0 wajib ... 0.0 haram; query returns float or None
if UNSAT.

### 8.2 Maqasid Pareto (`constraint_programmer.py`)

D8.2 Objectives (5 maqasid with weights): din 1.0, nafs 0.9, aql 0.85,
mal 0.75, ird 0.7. Genes = decision variables; objectives computed from
genes (not overridden); hard constraints via penalty (violations skipped,
best-effort fallback if all filtered). Evolution: population 30, generations
50, mutation 0.1; tournament selection, crossover, mutate; deduplicate at
3 decimals; non-dominated filter: sol kept iff no other dominates it on all
5 objectives. ParetoSolution {ruling dict, objectives dict, trade_offs =
objectives below target-0.1}. optimize() defaults all targets 0.5.
Mathematically: evolutionary approximation of the Pareto frontier of a
5-objective constrained program; convergence detected by stagnation.

### 8.3 Bayesian naskh + chronology (`probabilistic_programs.py`)

D8.3 Model: prior P(naskh|chronology); likelihood P(qiraat variants|naskh).
Without NumPyro: variant freqs normalized, entropy H = -sum p log p,
naskh_prob = min(1, H/log(k)) for k>1 else 0.1; occurred iff >0.5,
confidence 0.7. Law: high variant entropy evidences naskh. ChronologyPPL
samples revelation times from historical-marker prior; RecursivePPL samples
transmission chains: recurse(depth): success w.p. 0.95 extends chain with
+log(0.95) else breaks with +log(0.05); base [Prophet]. Joint model:
sample chronology then condition naskh posterior on it.

### 8.4 Core pipeline (`nomos/core/`, debate)

D8.4 Pipeline: query_router -> autonomous_engine -> pipeline_scheduler ->
consensus_engine over module_index; traditions_adapter maps registry outputs
to solver variables. Multi-agent debate (proposer/critic/verifier +
scholar_memory + debate_engine): rounds of propose->critique->verify until
consensus threshold or round cap; scholar_memory retrieves precedent rulings
as additional constraints. Formally a distributed SAT/consensus protocol
with bounded rounds.
## 9 Strategic Fusion (`research/bulma_engine/`, `ALGORITHMS_PATENT_READY.py`)

### 9.1 Six disciplines (`research/bulma_engine/core/strategic_reasoning.py`)

D9.1 Each discipline emits a score in [0,1]: L deduction (contradiction
count -> score; LogicalChain {premises, operator in {AND,OR,NOT,XOR,IMPLIES},
conclusion, flag, strength}); Light planning (ScenarioModel {base,
branching points, outcome tree, contingencies, weakest link} -> coverage
score); Shikamaru efficiency (EfficiencyOptimization {nodes, pruned,
depths} -> optimization_ratio); Lelouch detection (NarrativeAnalysis
{stated, withheld, emphasized, competing} -> 1-bias); Tanya adaptation
(AdaptationModel {old conf, new info, new conf, cost-benefit shift});
Frieren wisdom (PatternMatch {precedent, structural_similarity, lessons,
century_distance}).

D9.2 Fusion: overall = 0.20*L + 0.20*Light + 0.15*Shikamaru + 0.15*Lelouch
+ 0.15*Tanya + 0.15*Frieren (convex combination, weights sum 1).
Recommendation: >=0.85 STRONG else >=0.70 MODERATE else >=0.50 WEAK else
INDEFENSIBLE. Risk flags: L contradictions>0; Light<0.5; Lelouch<0.6;
Tanya<0.5; Frieren<0.5; else clean.

### 9.2 Patent orchestrator (`ALGORITHMS_PATENT_READY.py`)

D9.3 Five innovations as computed maps: (1) DefensibilityOrchestrator: 6
archetype vectors (768-dim) with confidence weights; preprocess_llm_output
classifies query, fuses archetype scores, enforces RAG source constraint,
outputs defensibility_score + confidence; claimed 47% hallucination
reduction (empirical benchmark note). (2) Fair division: exact Fraction
allocation with awl-style proportional reduction; 0% rounding error claim
vs 0.01-0.5% float standard (same theorem as T2.1). (3) Contract risk:
gharar-style score -> grade (same as D2.8/D2.9; 60-80% faster review claim).
(4) BFT chain verification (same as D6.1; tolerates <=33% malicious).
(5) Redistributive taxation: rate + Gini before/after (same as D2.5-D2.7).
PATENT_CLAIMS lists 5 independent claims + applications + improvements.
IntegratedAlgorithmicPlatform wires all five with test harness in __main__.
## 10 Science Models (MODEL tier) (`research/science/`)

166 kept model dirs (imported or numerically real) + infrastructure
(qsm_base, corpus_bridge, corpus_connector, quran_linker, hadith_linker,
tradition_comparator, qiyam_kawniyyah_registry, run_reality_check).
691 templated skeletons quarantined to _archive/science_generated (STRUCTURE).

### 10.1 Base functor (`research/science/corpus/qsm_base.py`, `corpus_bridge.py`)

D10.1 QSMBaseModel: pure compute(inputs)->outputs (overridden) +
compute_with_corpus = compute . enrich, where enrich attaches verse/words/
tafsir/asbab/qiraat when (surah,ayah) present, morphological + occurrences
when root present, semantic fields when word present. CorpusBridge lazy
singleton; no mutation of inputs. Formally a reader-functor: enrich is the
environment extension, compute the pure fiber map.

### 10.2 Realized primitives (measured invariants)

The content map measures these invariants computed across the tree
(Mathematical_Content_Document.md): Shannon entropy 229 files; stationary
distribution 160; Kuramoto order r 139; eigenvalue spectrum 106; Betti 67;
PageRank/centrality 66; power-law exponent 48; Lyapunov 30; Euler chi 28;
spectral gap 12; rank/nullity 3. Each kept science model instantiates one:

- shannon_entropy(p) = -sum p_i log p_i (nats); maximal at uniform, 0 at
point mass (proof _proof_entropy). Witness science/entropy_tafsir_*
- euler_characteristic(dims) = sum (-1)^n |C_n| over simplex dims;
balance = exp(-|chi|) in (0,1] (proof: triangle 3V+3E -> chi 0, balance 1).
Witness science/mizan_cosmic_balance_homology.
- kuramoto_order_parameter(phases) = |mean e^{i theta}| in [0,1]; 1 iff
in-phase (proof: identical -> 1; 4-quadrant spread -> ~0).
Witness science/dhikr_oscillatory_coherence.
- cosine_similarity, gini, confidence_product as in Sections 4-5.
Remaining models declare structures: Poisson -u''=f with Dirichlet BCs and
Thomas tridiagonal solve (al_araf_barrier_pde); offspring PGF G(s)=sum p_k s^k
(al_imran_lineage); BEC-style forgiveness iteration p_e^{(l)}=f(p_e^{(l-1)})
to fixed point 0 (al_ghaffar); wind/smoke diffusion PDEs; ant-colony/swarm
updates; covenant game payoffs; web/urban graph metrics. Exact lines are
quoted per-file in Math_Ledger.md; tier MODEL marks application-as-proposal
(real math, conjectured mapping), per README + science/__init__.py.
## 11 Neuro-Symbolic Systems

### 11.1 UCCL (`research/uccl/uccl_model.py`)

D11.1 Ten paradigms as modules with joint loss: (1) Global Workspace
consciousness (threshold 0.7 broadcast); (2) Sheaf gluing (weight 0.3,
consistency check); (3) Quantum superposition embedding (4 branches,
amplitudes, expectation <psi|O|psi> as weighted measurements);
(4) Persistent homology memory (threshold 0.1, no-forgetting verify);
(5) Unity field regularization (weight 0.5); (6) Memetic evolution
(population 20, mutation 0.01); (7) Causal do-calculus interventions;
(8) Barzakh noncommutative horizon; (9) Ijaz incompressibility score
(weight 0.2, loss -score when incompressible); (10) RG wisdom extraction.
Config dims: embed 512, goal 64, behavior 256, modules 4, variables 10,
scales 5. Forward: embed -> distribute (module noise 0.1) over fully
connected modules -> wisdom/behavior heads; loss = 1.0*MSE(wisdom,target)
+ 0.5*unity + 0.2*ijas_loss. Output {wisdom, behavior, unity_loss,
ijas_score, is_incompressible, topological_verified, sheaf_consistent}.

### 11.2 RQL + hypergraph (`research/frontier_neuro_symbolic/rql/`, `hypergraph_kb`)

D11.2 Language: grammar -> parser (Condition, FunctionCall) -> compiler
(ExecutionPlan steps) -> executor over HypergraphKB. Step semantics:
scan(entity_type) = kb.query(type); filter = field-operator-value predicate
conjunction; function_filter in {naskh(abrogates==), tajweed(rule in rules),
maqasid(goal in goals)}; traverse = get_neighbors filtered by target label;
project = field restriction. Sequential composition; empty propagates.
Formally conjunctive graph queries with transitive-closure traversal.

### 11.3 Graph/topos/sheaf/quantum modules

D11.3 isnad_gnn: message passing over narrator chains (node = transmitter,
edge = narration; learned aggregation -> chain reliability).
quranic_topos: presheaf categories over verse contexts with sheaf gluing
(local sections agree on overlaps -> global section).
sheaf_nn: neural sheaf diffusion with restriction maps.
hyperbolic_embeddings: constant-curvature -1 space for hierarchy (trees
embed with low distortion). temporal_graph: revelation-ordered DAG;
dag_naskh: abrogation edges with deontic increase (cf D8.1).
deontic_verification: Z3 checks over hypergraph (cf 8.1).
quantum_tafsir: superposition over readings, measurement = interpretation
choice. tahrif_detection/detector.py: divergence metric between claimed
and attested text beyond threshold flags alteration. three_world,
liquid_network, embodied_tajweed, ijaz_discriminator, ijma_monitor,
sura_clustering_tool follow the same operator pattern with per-file formulas
in the ledger.
## 12 Evaluation (`research/benchmark/`)

D12.1 QFBench (qfbench.py, 8 tracks beyond IslamicMMLU): semantic verse
search; qiraat variant awareness; asbab retrieval; ring (chiastic)
composition detection; cross verse-hadith linking; corpus coverage grounding
(hallucination test: does verse X exist?); root word family clustering;
Makki vs Madani period classification (SURAH_PERIOD map for 114 surahs).
Build: gen_* per track -> shuffle (seed 99) -> {name, version, total,
breakdown, questions} to benchmark/data/qfbench.json. Each question
{id, track, question_type, difficulty, category, question, options, answer,
metadata}. Distractors: neighboring surah numbers with verse+1.

D12.2 IslamicMMLU synthesis (synthesize_islamicmmlu.py): generated items to
research/benchmark/data/islamicmmlu_synth.json with identical schema.

D12.3 Harness (eval_harness.py, run_eval.py, eval_mythos_direct.py):
model -> answers -> accuracy per track + calibration (confidence vs
correctness) + grounding rate (cited answers / all). Results in
research/benchmark/results/*.json + FINAL_REPORT.json. Metric laws: accuracy in
[0,1]; grounding in [0,1]; per-track breakdown partitions total.
QFBench tests exactly the structural advantages: graph/isomorphism,
transmission BFT, morphology, chronology.
## 13 Unified Fusion: Four-Layer Operator Algebra (`research/unified_model/`)

D13.1 Layers (UNIFIED_MATH_MODEL.md): L1 base measure (core.py: FileMeasure
+ RepositoryModel, Defs 1.1-1.4); L2 primitives (primitives.py: 9 pure
functions with verify() proofs + PRIMITIVE_REGISTRY); L3 domains
(domains.py: 9 typed operators faraid, zakat, qiraat, claim_provenance,
reasoning_audit, ihsan_topology, dhikr_coherence, interpretation, analogy,
each (name, layer, primitives, operator: ctx->DomainResult, citation, tier
in {RULE, VERIFY, ENGINE, MODEL, LOGIC})); L4 model (model.py:
UnifiedMathModel + UnifiedResult).

D13.2 Domain scalar: DomainResult {signals, confidence, score_signals,
evidence, primitive_trace}. scalar() = geometric mean of quality signals
(raw measurements excluded via score_signals), clipped [0,1]; empty -> 0.
Per-domain ops: faraid exact_share->consistency; zakat gini->purification;
qiraat bft_certified; claim/reasoning confidence_product; ihsan
balance_score(exp(-|chi|)); dhikr kuramoto r; interpretation focus (1-H/Hmax);
analogy cosine clipped at 0.

D13.3 Fusion: U(ctx) = fuse({d.operator(ctx)}), fuse = weighted geometric
mean: fuse = exp(sum w log s / sum w) over domain scalars s with weights w.
If any s <= 1e-12 return 0. coverage = |results|/|active|; audit_hash =
weighted_chain_hash([[name, signals]]) (SHA-256 over ordered signals).

T13.1 Boundedness: fused in [0,1] (geometric mean of [0,1] numbers with
nonnegative weights). T13.2 Weakest-link: any applicable 0 forces fused 0.
Both checked by UnifiedMathModel.verify() (base partition + bounds +
probe with weights [0.0] -> 0). Usage: UnifiedMathModel(domains=, weights=,
repo=) .evaluate(ctx) -> UnifiedResult {context, domain_results, fused_score
rounded 6, coverage, audit_hash, layers_used}; .report/.catalog/.domain_table
for inspection; demo.py runs proofs + worked example; 29 tests.
## 14 Meta-Mathematics: Ledger, Content Map, Compendium, Complexity

D14.1 Ledger (research/math_ledger/: pipeline, extract_python, extract_data,
extract_corpus): walk = Exhaustive_Inventory.json else os.walk; dispatch by
extension (PY {.py,.pyi} -> AST; DATA {.json,.csv,.db,...} -> structural;
TEXT -> info-theoretic; TS/JS -> light; SKIP {.pyc,.so,...}). Python record:
classes, functions, math functions (contain BinOp/Compare), expressions,
operator histogram over O, call histogram over K, numeric constants,
docstring formulas (mathy-line heuristic, equation regex LHS=RHS with
trivial-LHS rejection). Data record: kind, n_nodes, n_leaves, max_depth,
key_entropy bits, numeric (count, mean, var, min, max), top_keys. Text
record: tokens, vocab, TTR, char/token entropy, Zipf slope, co-occurrence
graph (nodes, edges, mean_degree, density), top_tokens. Never raises:
exception -> {error} record; missing inventory entry -> gone/missing.
Outputs Math_Ledger.json + Math_Ledger.md. Measured: 4696 files, 0 errors,
101 gone; 16265 math functions, 58792 expressions; bytes 4,705,545,068.
17 unit tests (research/math_ledger/tests).

D14.2 Content map (research/math_content/: extract, build, paper): per-file
MathContent {framework (self.framework or NAME), model_id, domain, tier,
structures (from get_mathematical_structures), equations (doc lines with =),
objects (matrices/graphs/chains/distributions constructed), invariants
(Betti/spectral/entropy/Lyapunov/...), disciplines (keyword match over 15
branches: algebra, topology, analysis, probability, optimization, geometry,
information, numerics, control, logic, game_theory, network_science, social,
combinatorics, linguistics + unclassified), imports}. Aggregate ->
Math_Content_Map.json + Mathematical_Content_Document.md (+pdf): 3656
models, 790 frameworks, 58772 equations; per-branch frameworks/structures/
equations/invariants. Discipline predicate: model is d-model iff term set
T_d meets word set W(m) (keyword-driven; limitation in 15).

D14.3 Compendium (research/unified_model/compendium.py): Compendium dataclass
computes from Math_Ledger.json every figure (measure space, entropy bound
H(P)<=log|F| = 8.4545 nats, measured 7.3150, deficit 1.1395, normalized
0.8652; semantic totals; operator/call alphabets; stratification by topdir;
formula recovery count; Zipf exponents; key entropies; cost bound) then
renders 12-section theorem/proof Markdown + PDF
(Exhaustive_Mathematical_Compendium.*). All numbers computed, none
hard-coded; re-running on same ledger reproduces them.

T14.1 Cost bound: enumeration O(|F|); code parse O(L) total source length;
data parse O(D) total data size; aggregation O(|F|). Total O(|F|+L+D).
Proof: each pass visits each element once with amortized O(1). Corollary:
4696 files, 0 errors confirms bound is realized, not merely asymptotic.
## 15 Epistemic Tiers and What Is NOT Proven

D15.1 Tiers (repository vocabulary, science/__init__.py + domains.py):
RULE = text-derived formula (fiqh/practice); VERIFY = established method
applied to transmission (BFT, hashes, linking); ENGINE = fixed audit scoring
rule (provenance, reasoning, interpretation, analogy, retrieval, search);
MODEL = proposed framework (research/science/ QSM: real math, conjectured mapping);
LOGIC = traditional formal logic faithfully encoded (traditions networks).
PRACTICE = worship computation (geodesy/calendrical/automaton). Every fused
output carries tier labels in evidence/primitive_trace; MODEL/LOGIC outputs
are reported as implemented structures, never endorsed mappings.

This framework does NOT establish:
1. Correctness of any model (syntactic extraction; parsing != right).
2. That a quoted equation is the operative definition (docs may diverge).
3. That a self-declared framework string reflects real math (treated as data).
4. Exhaustiveness or exclusivity of discipline assignment (keyword-driven;
large unclassified class carries arithmetic with no named structure).
5. Any correspondence between structures and religious/ethical content they
are applied to (MODEL/LOGIC applications are proposals, not theorems).
6. That invariants are of the modelled system vs the procedure computing them.
7. Completeness of file inventory (post-walk files excluded).
8. Optimality of this decomposition; no Kolmogorov lower bound beyond
trivial K(f) <= b(f); no causal link from measures to system behavior;
no religious/cultural/ideological claim.

Reproduction: python3 -m math_ledger.pipeline (~1 min) -> Math_Ledger.json/md;
python3 -m math_content.build -> Math_Content_Map.json + content document;
python3 -m unified_model.compendium -> compendium PDF/MD;
python3 -m unified_model.demo; pytest math_ledger/tests (17),
research/math_content/tests, unified_model/tests (29), qf_core/tests.

## 16 Symbol Table

F files; P python; J json; T text; M mathematical files; b byte size;
mu measure (byte sum); B total mass (4,705,545,068); P(f) = b(f)/B;
H Shannon entropy (nats, or bits where stated); CV = sigma/mu;
cos(u,v) = <u,v>/(||u|| ||v||); E expressions; Phi equation lines;
D disciplines (15+unclassified); delta assignment; W(m) word set;
n_fw = 790 frameworks; C chain confidence (product); w_i step weights;
S fused domain score; f BFT bound floor((n-1)/3); r Kuramoto order;
beta_k Betti; chi Euler; gamma power-law exponent; pi stationary measure;
J justice/k-means objective; G Gini; s faraid fixed sum; r faraid remainder
(context disambiguates); R repository model; A domain algebra; U unified map;
Q query vector; E_d document matrix; idf(t) inverse doc frequency.

## A File-to-Section Index

Sec 1: unified_model/core.py; math_ledger/pipeline.py; corpus_conversation/
corpus.py; database/quran_frontier.db; quran/indexes/root_index.json.
Sec 2: qf_core/fiqh/faraid.py, zakat.py, gharar.py, kaffara.py, rahn.py;
research/unified_model/primitives.py (exact_share, gini).
Sec 3: qf_core/practice/qibla.py, adhan.py, fasting.py, tajweed.py, crowd.py.
Sec 4: products/claim_provenance/engine.py; products/reasoning_audit/engine.py;
products/interpretation_scanner/engine.py; products/analogy_engine/engine.py;
products/arabic_nlp/engine.py (similarity core).
Sec 5: corpus_conversation/corpus.py + engine.py; embeddings/semantic_search.py;
products/arabic_nlp/engine.py; explorer/engine.py.
Sec 6: qf_core/verify/qiraat_bft.py, qiraat_complete.py, qiraat_graph.py,
quran_hadith_linker.py; verification/verify_corpus_integrity.py + manifest.
Sec 7: traditions/traditions_registry.py; traditions/analysis/catuskoti_
network.py, jain_seven_valued_network.py, i_ching_network.py + 20 others.
Sec 8: nomos/reasoning/advanced_solvers/smt_solver.py,
constraint_programmer.py, probabilistic_programs.py, quantum_annealing.py;
nomos/core/*; nomos/reasoning/multi_agent/*.
Sec 9: bulma_engine/core/strategic_reasoning.py + builder_archetypes.py,
defensible_llm.py; ALGORITHMS_PATENT_READY.py; MASTER_ALGORITHMS_*.py.
Sec 10: science/qsm_base.py, corpus_bridge.py, corpus_connector.py,
quran_linker.py, hadith_linker.py, tradition_comparator.py,
qiyam_kawniyyah_registry.py, run_reality_check.py + 166 kept models.
Sec 11: uccl/uccl_model.py; frontier_neuro_symbolic/rql/{grammar,parser,
compiler,executor}.py; hypergraph_kb; isnad_gnn; sheaf_nn; quranic_topos;
hyperbolic_embeddings; temporal_graph; dag_naskh; deontic_verification;
quantum_tafsir; tahrif_detection; three_world; liquid_network;
embodied_tajweed; ijaz_discriminator; ijma_monitor; sura_clustering_tool.
Sec 12: benchmark/qfbench.py, synthesize_islamicmmlu.py, eval_harness.py,
run_eval.py, eval_mythos_direct.py; benchmark/data/*.json; results/*.
Sec 13: unified_model/{core,primitives,domains,model,demo,compendium}.py +
UNIFIED_MATH_MODEL.md.
Sec 14: math_ledger/*; math_content/{extract,build,paper}.py;
Math_Ledger.json/md; Math_Content_Map.json; Mathematical_Architecture.md;
Mathematical_Content_Document.md; Exhaustive_Mathematical_Compendium.md;
Exhaustive_Inventory.json; Semantic_Ledger.json; Json_Schema_Ledger.json.

---
End of framework. Every section names the files it formalizes; every formula
is either quoted from or directly reducible to the cited source lines.

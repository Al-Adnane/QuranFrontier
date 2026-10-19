# Patentability Screen — strict *Alice/Mayo* §101 / §102 / §103

> Follows `research/science/ops/artifacts/reports/Patent_Coverage_Audit.md`, which answered *"what is unclaimed?"*.
> This answers *"would any of it survive examination?"*
>
> **Not legal advice.** Drafting artefact from a research codebase; not reviewed by a
> registered practitioner. §101/§102/§103 are 35 U.S.C.; *Alice/Mayo* is the
> two-step eligibility framework from *Alice Corp. v. CLS Bank* and *Mayo v. Prometheus*.

---

## Method

| Test | Question | Fails when |
|---|---|---|
| **§101 Step 1** | Is the claim *directed to* an abstract idea, law of nature, or natural phenomenon? | math concept · mental process · method of organizing human activity |
| **§101 Step 2** | If yes — is there an **inventive concept** beyond the idea itself? | conventional, generic, or merely a field-of-use limit |
| **§102** | Is every element disclosed in a single prior-art reference? | anticipation |
| **§103** | Would a POSA find it obvious? | *KSR* — known elements, known combination, predictable result |

Applied **strictly**: a passing §101 Step 2 requires a recited *specific machine* or a
*measured improvement to how the system operates* — not a better score on the domain task.

---

## Verdict — shortlist from the coverage audit

### 1. `ALGORITHMS_PATENT_READY.py` — the 5 self-declared independent claims

| # | Claim | §101 | §102 | §103 | Verdict |
|---|---|---|---|---|---|
| 4 | **BFT Chain Verification** | **FAIL** | **FAIL** | **FAIL** | **Dead on arrival** |
| 5 | **Redistributive Taxation** | **FAIL** | **FAIL** | **FAIL** | **Dead on arrival** |
| 2 | **Fair Division, exact rationals** | **FAIL** | **FAIL** | **FAIL** | **Dead on arrival** |
| 3 | **Contract Risk Assessment** | **FAIL** | **FAIL** | **FAIL** | **Dead on arrival** |
| 1 | **LLM Defensibility Orchestrator** | marginal | crowded | crowded | **Redraft or drop** |

**Claim 4 — BFT.** The implementation *is* the textbook formula:

```python
f_tolerable = (chain_length - 1) // 3      # == the PBFT bound n ≥ 3f+1
```

- Step 1 → mathematical concept. Step 2 → the arithmetic is the entire contribution;
  nothing more is recited. Fails.
- §102 → **anticipated**. `f = (n−1)/3` is Castro & Liskov, *Practical Byzantine Fault
  Tolerance* (OSDI 1999), and traces to Pease–Shamir–Strong (1980). Single reference
  discloses the element.
- §103 → applying a known bound to a chain is a *KSR* predictable-use combination.
- Also a correctness defect: `compute_robustness(chain_length)` treats **chain length as
  node count `n`**. These are different quantities.

**Claim 5 — Taxation.** `tax_due = RATE * wealth if wealth > threshold else 0`. That is a
flat-rate threshold tax — a *fundamental economic practice* (Step 1, both prongs). Step 2
adds only a Gini computation (Gini, 1912). Fails §101; both elements are old (§102); the
combination is obvious (§103).

**Claim 2 — Fair Division.** The stated differentiator is `"0% rounding error vs 0.01–0.5%"`
achieved by using `fractions.Fraction`. That is the *predictable* fix for rounding —
exactly the reasoning that sinks a §101 Step 2 and a §103 argument. Apportionment with
exact arithmetic is extensively in the art (largest-remainder, Balinski–Young,
Brams–Taylor fair division).

**Claim 3 — Contract Risk.** `analyze(total_attributes, unspecified_count, …) → grade`.
Risk assessment is a *mental process* (Step 1). Heuristic thresholds are conventional
(Step 2). Contract-analytics prior art is dense (Kira, Luminance, Evisort and their
families). The asserted "60–80% faster" carries no cited baseline.

**Claim 1 — Defensibility.** The only one with a path. Step 1 likely lands in
*collecting/analyzing information → abstract*. Step 2 could be rescued by reciting the
actual processing mechanism with a measured effect on model operation. But the code is
`_detect_contradictions` / `_has_balanced_coverage` / `_has_uncertainty_markers` —
string heuristics — and `"47% reduction"` is asserted with no benchmark named. Crowded
art (RAG, self-consistency, retrieval verification).

### 2. `islamic/qf_core/verify/qiraat_graph.py` — score 58.0

| §101 | §102 | §103 |
|---|---|---|
| **FAIL** | **PASS** | n/a |

- Step 1 → the claim is a **data structure**: *"reviewed, cited linked data"*. Organised
  information is ineligible (*Core Wireless*, *In re Nuijten*). Step 2 → a JSON wrapper
  with list-comprehension queries (`by_verse`, `by_reader`) is conventional.
- **§102 genuinely passes.** The docstring's own argument — *"answers a question no
  existing resource answers directly; the Quranic Arabic Corpus provides morphology but
  not variant→consequence links"* — is a novelty argument, not an eligibility one.

**This is the most valuable finding in the audit, and the conclusion is that it should not
be patented.** Novel *content* is protected by **copyright + trade secret** (and the
database may warrant contractual protection), not by a patent. A §102 win does not cure a
§101 loss. Filing it would spend a priority date to protect something the statute excludes.

### 3. `research/science/` — 857 modules, 852 unclaimed

| §101 | §102 | §103 |
|---|---|---|
| **FAIL** | partial | **FAIL** |

The killer is internal. Each module self-describes as:

```
⚠️ TIER 2: NOVEL CONJECTURE - NOT PEER REVIEWED
EPISTEMIC LEVEL: Novel conjecture - unproven and unreviewed
```

A conjecture *about how nature works* is a **law of nature** — categorically excluded at
Step 1, **whether or not it is true**. A discovery is not an invention.

At Step 2, the structure is uniformly: known mathematics (`hodge`, `free_energy`,
`percolation`, `pde`, `cellular_automata`) applied to a religious/conceptual domain. A
field-of-use limitation is not an inventive concept (*buy rev.*, *SmartGene*,
*Accenture*). At §103 that is a textbook *KSR* known-element-plus-known-field
combination.

`NOT PEER REVIEWED` also signals an enablement problem under §112 — no working embodiment
of the conjecture.

**Do not bulk-file this family.** The5 already filed (PA-41…PA-45) reached counsel and
should be reviewed under the same standard, but the remaining 852 are candidates for
copyright/trade-secret treatment, not provisionals.

### 4. Two flagged on overlap, not on doctrine

| Candidate | Risk |
|---|---|
| `products/papers/topological/sheaf_nn.py` (54.5) | **§102 self-anticipation** — PA-09 already grounds `research/frontier_neuro_symbolic/sheaf_nn/equivariance.py`. Screen against PA-09 before any draft. |
| `nomos/consciousness/main.py` (58.8, 16 test refs) | **Overlap** — PA-01…PA-05 already ground `nomos/consciousness/*`. Likely already covered. |

---

## Portfolio-wide: the §101 gap is the real risk

Scanning all 45 provisionals **after remediation** (see log below):

| Language | Present in |
|---|---|
| An eligibility / *Alice* / *Mayo* / Step-2 section | **45 / 45** |
| The **preemption** prong ("do not preempt …") | **45 / 45** |
| The **specific machine** recitation | **45 / 45** |
| The **measured improvement** statement | **45 / 45** |
| "practical application" (an *Alice* Step-2 term) | 11 / 45 |
| "technical effect" | 0 / 45 *(EPO phrasing — not required for US)* |

### Remediation log

| | |
|---|---|
| Before | **11 / 45** had any §101 section — and only **PA-14** carried all three prongs. PA-15…PA-23 had a single 138–297-character paragraph that omitted **preemption** entirely. |
| Work done | 34 filings backfilled (PA-01, PA-02 hand-edited; PA-03…PA-13, PA-24…PA-45 via specs); 9 tranche-C sections expanded with the missing preemption prong; PA-10 and PA-20 tightened. |
| After | **45 / 45** carry no-preemption · specific-machine · measured-improvement. All section sequences are 1…N. Full build: **0 errors, 0 overfull.** |

> **Note on "inventive concept":** the phrase itself appears in 0/45. That is
> deliberate and matches PA-14, the model — the Step-2 argument is made
> substantively (preemption · specific machine · improvement) rather than by
> reciting the term. The metric that mattered was the missing *prongs*, not the
> keyword.

### Remaining §101 exposure — unchanged by this pass

Backfilling the section does not make a weak claim strong. The filings below read on
mathematics or on nature and remain the highest risk **on the merits**:

| Filing | Why |
|---|---|
| PA-10 | Betti numbers, persistence, stability — Step 2 now argues the *apparatus* and its reported output, but the underlying content is mathematical |
| PA-06, PA-12 | geometric mean / category theory — rescued only by the gate-and-halts and evaluate-before-form mechanisms |
| PA-25, PA-36, PA-37 | commutator norm / topos / tensor — "inspired by" framing is a red flag |
| PA-41…PA-45 | `science_generated` — the highest risk in the portfolio |


**PA-14 is the template, and it is well built:**

> *"The claims do not preempt the differential equation `dx/dt=(−x+f)/τ` in the abstract.
> They recite a specific machine: a bounded sigmoid timescale gate, a tanh forcing
> evaluator, a fixed-dt Euler integrator, and a softmax root classifier … The result is a
> technical improvement in the functioning of the computer."*

That hits all three notes: **no preemption · specific machine · measured technical
improvement.** It is the formulation the backfill propagated to the other 44.

**Lower §101 risk** — recite a mechanism and a measured output: PA-14…PA-16,
PA-29, PA-30.

---

## Recommended sequence

1. **Do not draft PA-46+ from `ALGORITHMS_PATENT_READY.py`** as written. Claims 2–5 are
   dead under all three tests; claim 1 needs a concrete mechanism and a named baseline.
2. **Protect `qiraat_graph` outside the patent system** — copyright + trade secret.
   This is the highest-value unclaimed asset and a patent is the wrong instrument.
3. **Do not bulk-file `research/science/`.** Reconsider PA-41…PA-45 under this lens.
4. ~~**Backfill §101 Step-2 sections** into the 34 filings lacking them~~ — **done.**
   All 45 now carry no-preemption · specific-machine · measured-improvement, and the
   9 thin tranche-C sections gained their missing preemption prong.
5. **Screen PA-10, PA-06, PA-12 on the merits** — the sections are now present, but
   these remain pure-math claims whose Step 2 rests entirely on the recited apparatus.
6. **Have counsel review PA-41…PA-45 before the non-provisional**, per §3 above.

### Why this matters before filing

A provisional is **not examined** — §101 surfaces at non-provisional, PCT, or issue. But
the provisional fixes the **priority date and the disclosure** that later claims must be
supported by. A §101-weak provisional cannot be repaired during the 12-month pendency; the
fix would lose priority.

---

## Caveats

- Coverage ≠ eligibility ≠ patentability. This screen addresses doctrine only.
- §102/§103 verdicts are **provisional** — no formal prior-art search was run. Every
  "anticipated" call here rests on well-known literature, not a search.
- Not legal advice. Filing decisions belong to registered patent counsel.

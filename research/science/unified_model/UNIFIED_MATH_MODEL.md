# Unified Mathematical Model of QuranFrontier

One formal object that spans every subsystem of the repository.

The repository grew as many independent subsystems — `qf_core` (fiqh rules and
verification), `products/*` (audit and reasoning engines), the 166 models in
`research/science/`, the comparative formal-logic networks in `islamic/traditions/`, the
solvers in `nomos/`, and the hadith mathematics. Each brought its own
mathematics. This package defines a **single layered operator algebra over a
weighted measure space** into which every subsystem embeds as a typed
*primitive* and a typed *domain operator*.

It is implementation-neutral and reproducible: it depends only on pure Python
(the stdlib), reads the shipped `Exhaustive_Inventory.json` when present, and
degrades to an empty model otherwise.

## The four layers

```
Layer 4  UnifiedMathModel      U(ctx) = fuse( {domain(ctx)} )      model.py
Layer 3  Domain operator algebra   subsystem -> DomainResult        domains.py
Layer 2  Primitives            pure functions with proofs           primitives.py
Layer 1  Base measure space    (F, mu, P) over repository files     core.py
```

### Layer 1 — base measure space (`research/unified_model/core.py`)

**Definition 1.1.** Let `F` be the set of files and `b(f)` their byte sizes.
**Definition 1.2.** `mu(S) = sum_{f in S} b(f)` makes `(F, 2^F, mu)` a measure
space of total mass `B = mu(F)`. **Definition 1.3.** `P(f) = b(f)/B` is a
probability measure. `RepositoryModel` partitions `F` into named **layers**
(`corpus`, `core`, `engines`, `science`, `traditions`, `reasoning`, `app`).

**Lemma 1.2 (normalisation).** `sum_f P(f) = 1` when `B > 0`.
**Lemma 1.3 (partition).** The layer measures sum to `B`.

### Layer 2 — primitives (`research/unified_model/primitives.py`)

The recurring mathematical operators discovered by scanning the repository,
each defined once as a pure function with its laws and a `verify()` proof:

| Primitive | Law | Witness in the repo |
|---|---|---|
| `confidence_product` | `C = prod w_i`; `C <= min w_i` | `products/claim_provenance`, `reasoning_audit` |
| `dependable_fraction` | `f = floor((n-1)/3)`; certified iff `faults <= f` | `islamic/qf_core/verify/qiraat_bft` |
| `exact_share` | exact rationals; awl rescales by `1/s`; radd returns surplus | `islamic/qf_core/fiqh/faraid` |
| `gini` | `G in [0,1]`; `G = 0` iff equal | `islamic/qf_core/fiqh/zakat` |
| `shannon_entropy` | `H >= 0`; maximal at uniform | `research/science/entropy_tafsir_compression` |
| `cosine_similarity` | symmetric; scale-invariant | embeddings, `arabic_nlp` |
| `euler_characteristic` | `chi = sum (-1)^n |C_n|`; `balance = exp(-|chi|)` | `research/science/mizan_cosmic_balance_homology` |
| `kuramoto_order_parameter` | `r in [0,1]`; `r = 1` iff in phase | `research/science/dhikr_oscillatory_coherence` |
| `weighted_chain_hash` | deterministic; order-sensitive | audit hashes across engines |

`verify_all()` runs every proof and returns `name -> passed`.

### Layer 3 — domain operator algebra (`research/unified_model/domains.py`)

**Definition 3.1.** A domain is `(name, layer, primitives, operator, citation,
tier)` where the operator is a pure map `context -> DomainResult`. The `tier`
follows the repository's own epistemic vocabulary: `RULE` (text-derived),
`VERIFY` (established method), `ENGINE` (fixed scoring rule), `MODEL`
(proposed framework), `LOGIC` (traditional formal logic).

`DomainResult.scalar()` fuses a domain's **declared quality signals** with a
geometric mean (weakest-link), excluding raw measurements such as a Gini value
or an entropy. Registered domains: `faraid`, `zakat`, `qiraat`,
`claim_provenance`, `reasoning_audit`, `ihsan_topology`, `dhikr_coherence`,
`interpretation`, `analogy`.

### Layer 4 — the unified model (`research/unified_model/model.py`)

**Definition 4.1.** `U(ctx) = fuse( { d.operator(ctx) : d in A } )` where
`fuse` is the weighted geometric mean of domain scalars.

**Theorem 4.1 (boundedness).** Every fused score lies in `[0, 1]`.
**Theorem 4.2 (weakest-link).** If any applicable domain scalar is `0`, the
fused score is `0`. Both are checked by `UnifiedMathModel.verify()`.

Each `UnifiedResult` records the per-domain signals, the primitives used, and
a SHA-256 `audit_hash`, so any fused number traces back to layer-2 mathematics
and layer-1 measure.

## Usage

```python
from fractions import Fraction
from unified_model import UnifiedMathModel

model = UnifiedMathModel()
print(model.report())          # base-space inventory + domain catalog

result = model.evaluate({
    "shares": [Fraction(1, 2), Fraction(2, 3), Fraction(1, 6)],  # faraid awl
    "before": [1_000, 10_000, 100_000, 1_000_000],               # zakat
    "n": 20, "faults": 3,                                        # qiraat BFT
    "weights": [0.95, 0.85, 0.80],                               # provenance
    "steps": [0.95, 0.90, 0.85, 0.80],                           # audit
    "simplex_dims": [0, 0, 0, 1, 1, 1],                          # homology
    "phases": [0.0, 0.05, 0.10, 0.15, 0.07],                     # dhikr
    "probabilities": [0.85, 0.10, 0.05],                         # interpretation
    "source": [1.0, 0.0, 1.0], "target": [1.0, 1.0, 0.0],        # analogy
})
print(result.fused_score)
print("\n".join(result.trace()))
```

Select a subset, weight domains, or supply your own repository model:

```python
m = UnifiedMathModel(domains=["faraid", "qiraat"], weights={"faraid": 2.0})
m.evaluate({"shares": [Fraction(1, 2), Fraction(1, 2)], "n": 10, "faults": 0})
```

## Run it

```bash
python3 -m unified_model.demo                      # proofs + worked example
python3 -m pytest unified_model/tests -q           # 29 unit tests
```

## What this model does and does not establish

**Does.** It gives one comparable, bounded, audited scalar for a request
touching any combination of subsystems, derived entirely from named,
individually-proved primitives over one base measure.

**Does not.** The `MODEL`-tier domains (`ihsan_topology`, `dhikr_coherence`)
inherit the repository's own caveat: their underlying mathematics (Euler
characteristic, the Kuramoto order parameter) is real and correctly
implemented, but the application to a religious concept is a *proposed*
framework, not established science. `RULE`-tier domains are text-derived; the
tier label is always carried in the audit trail. This mirrors the epistemic
discipline stated in `README.md` and `research/science/__init__.py`.

## Files

| File | Purpose |
|---|---|
| `research/unified_model/core.py` | Layer 1: measure space and layer partition |
| `research/unified_model/primitives.py` | Layer 2: primitives + registry + proofs |
| `research/unified_model/domains.py` | Layer 3: domain operators and registry |
| `research/unified_model/model.py` | Layer 4: `UnifiedMathModel`, `UnifiedResult` |
| `research/unified_model/demo.py` | Runnable demonstration / verifier |
| `research/unified_model/tests/test_unified_model.py` | 29 pytest tests |
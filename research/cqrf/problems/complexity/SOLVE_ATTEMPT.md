# Attack #1 — P versus NP (2026-12-26)

**Question.** Is every language whose membership proofs are checkable in polynomial time
decidable in polynomial time?

**Where the framework was said to connect.** First in the ranking: the two-stage
admission/defeat architecture (`ml/fatiha_master.py:1252-1346`) and ARS confluence
(`:1957-2035`), plus the Dung dispute graph (`qmath/dispute.py`).

**What was run.** `attack.py` (registered as two probes in `pnp.py`):

| Experiment | Result |
|---|---|
| `proof_strategy_dispute` | Dung graph with diagonalisation (`DIAG`) and natural circuit bounds (`CIRCUIT`) as strategies, relativization (`BGS`), natural proofs (`RR`) and algebrization (`AW`) as admitted undercutters, Cook–Levin (`CL`) and Parity∉AC⁰ (`PARITY`) as established results. Grounded = preferred = stable = `{AW, BGS, CL, PARITY, RR}` — **no strategy survives**. With the three barriers left `unmodeled` (not admitted), grounded = all seven nodes: the strategies reappear. |
| `ars_confluence` | All static rule systems over a 3-element universe (72: 8 with one rule, 64 with two): **0 non-confluent**, one normal form under every rule order. The model's own state-dependent counterexample gives **2 normal forms** (`STATE_DEPENDENT_NOT_CONFLUENT`). |

## What this means

1. **The admission gate is real and load-bearing.** Changing the barrier statuses from
   `admitted` to `unmodeled` alone changes the outcome. That is the two-stage architecture
   working as specified: stage 1 (is the undercutter consulted at all?) decides whether
   stage 2 (defeat) happens.

2. **But it is bookkeeping over published theorems, not a method.** The edge reasons are
   the barrier theorems themselves (Baker–Gill–Solovay 1975; Razborov–Rudich 1997;
   Aaronson–Wigderson 2008). The graph adds no premise and proves no new statement: it
   records that, *given* those theorems, the standard techniques are undercut and the
   established results survive. No node says anything about the truth of the two
   positions "P = NP" or "P ≠ NP", and none could — barriers refute proof techniques, not
   statements.

3. **ARS saturation cannot express the quantity the question is about.** In the model,
   a static rule removes a subset of the universe; `saturate_static` processes each rule
   once in the given order, so the normal form is `universe − ⋃ scopes` for *every* order.
   Confluence is true by construction, the cost is one pass per rule, and there is no
   notion of derivation length, time, or asymptotic growth. Order-dependence appears only
   when rule admission depends on the already-applied set (`DynamicRule`) — that is
   non-monotonicity, not nondeterministic time. The exhaustive check (72/72) measures a
   property of the fixture, not a fact about computation.

## Why the question resists the framework's structures

A solution has to be one of two things:

- **P ≠ NP**: exhibit a language in NP with no polynomial-time decider; equivalently a
  super-polynomial lower bound for SAT, or (Cook–Reckhow) a proof that no polynomially
  bounded proof system exists for tautologies. This quantifies over **all** algorithms and
  **all** polynomials: there is no finite counterexample to search for, so no bounded
  probe can witness it.
- **P = NP**: exhibit a polynomial-time algorithm for SAT (or an NP-complete problem). A
  single explicit algorithm would settle it; none is known, and every finite test is
  consistent with both positions.

Any proof must also evade the three barriers the dispute graph encodes: it must be
non-relativizing (BGS), non-natural (RR) and non-algebrizing (AW). A finite set-saturation
system with no resource measure is, on its face, in the relativizing/order-free class
those theorems rule out.

## What a serious attack would look like, and what the repo can honestly do

Real programmes, none implementable as a bounded probe:

- **Circuit lower bounds** beyond natural proofs (non-natural properties; geometric
  complexity theory).
- **Proof complexity**: strong lower bounds for proof systems (resolution is known
  exponential; Frege/Extended Frege open), tied to P vs NP by Cook–Reckhow.
- **Structural / fine-grained complexity**: consequences of ETH, SETH, UGC — they sit
  *upstream* of P≠NP in the map and are open themselves.
- **De-/non-relativization techniques**: diagonalization requires an extra ingredient
  (e.g. the interactive-proofs/arithmetization methods of IP = PSPACE, which are
  non-relativizing) — that is where modern technique building looks.

What this repository can contribute *mechanically*:

- **A small sharp fact already in the framework**: exact Dung semantics in
  `qmath/dispute.py` exhibits the very boundary in miniature — `grounded()` is iterative
  and polynomial, while `preferred()`/`stable()` enumerate subsets (`MAX_ARGS = 18`); in
  the literature grounded semantics is in P and preferred/stable semantics are NP-hard
  (Dimopoulos–Torres 1996; Dunne–Eiter 2003). That is a real complexity fact *about the
  framework's own tool*, not about the Millennium problem.
- **Probes for ingredients** (`pnp.py`): a solver, a reduction, witnesses, the classical
  half of Shor. They verify proved machinery; they are not evidence for either side.
- **A formal statement** would need Turing machines, complexity classes and asymptotics;
  core Lean 4.34.1 has none of these, so the folder keeps `formalStatement: null` and
  states the gap rather than faking a toy model (`domain.py`, `README.md`).

## Verdict

**Not solved, and the framework's closest link is not a route to solving it.** The
experiments say precisely *why*: the admission/defeat graph is a theorem-bookkeeping
device, and the ARS saturation is confluent by construction with no resource measure.
Both are honest results to keep on the record: they close the specific proposed route and
leave the actual proof problem untouched. The next useful move on this folder is not
another probe of the same machinery but a specific, checkable theorem candidate from one
of the real programmes above — which is research, not a build step.

# Problem #3 — P versus NP, and the complexity folder

**Status:** `OPEN`. Clay lists it unsolved; five of the seven Millennium problems remain open.

**Statement:** is every language with a polynomial-time verifier decidable in polynomial time?

**Why there is no formal statement here.** Core Lean 4.34.1 carries no Turing machine, no
complexity classes and no asymptotics over languages. The statement is not a proxy candidate —
stating "P ≠ NP" for a toy model and calling it the problem is precisely the autoformalisation
error that arXiv:2610.08144 documents. The gap is recorded rather than papered over.

## The map

Twelve nodes, fourteen edges. Nine are `implies`, one is `equivalent` (Ladner), two are
`shares_methods`, and two are `no_known_relation` — the two most over-read results in the field.

```
   ETH ──implies──▶ PNP ◀──implies── UGC
                    │
      ┌─────────────┼──────────────┬───────────────┐
      ▼             ▼              ▼               ▼
   LADNER        PH collapse     CO_NP          GI / FACTORING
 (equivalent)   (if P=NP)        (if P=NP)       (if P=NP)

   CIRCUIT_LB ──implies──▶ PNP          GI ──implies──▶ PH collapse (Boole–Schöning)
   PARITY_AC0 ──shares_methods──▶ CIRCUIT_LB
   PARITY_AC0 ──no_known_relation──▶ PNP
   BQP_BPP    ──no_known_relation──▶ PNP
```

The direction of every arrow is part of the datum. ETH and UGC sit *upstream* of P≠NP: they are
hypotheses strong enough to imply it, not consequences of it. `CIRCUIT_LB` is upstream too — a
super-polynomial general-circuit bound would give NP ⊄ P/poly, hence P≠NP, but not conversely.

## What this folder executes

| Probe | Checks | Control that makes it meaningful |
|---|---|---|
| `sat_vs_bruteforce` | DPLL agrees with exhaustive search on random 3-CNF (n=5, m=6) | exhaustive search is the ground truth |
| `cook_levin` | the 3-SAT → CLIQUE reduction preserves satisfiability on instances | both sides solved exhaustively |
| `gi_certificates` | a permutation witness is accepted; a swapped-one is rejected | the corrupted witness must fail |
| `shor_reduction` | the classical order-finding reduction factors 15, 21, 33, 35, 77, 143, 323, 899 | factors must divide n |
| `proof_strategy_dispute` | the barrier theorems (relativization, natural proofs, algebrization) as admitted undercutters in the Dung attack graph: no proof-strategy node survives the grounded/preferred/stable semantics | the same graph with the barriers left `unmodeled`: both strategies reappear, so the admission gate alone moves the outcome |
| `ars_confluence` | every static rule system over a 3-element universe (72: 8 with one rule, 64 with two) reaches one normal form under every rule order | the master model's own state-dependent counterexample yields two normal forms — the only route to order-dependence |

Measured: 40/40 SAT agreements, 15/15 reduction agreements, 10/10 valid witnesses accepted and
10/10 corrupted rejected, 8/8 semiprimes factored; 0/72 non-confluent static systems; 2 normal
forms for the state-dependent counterexample; grounded = `{AW, BGS, CL, PARITY, RR}` with the
barriers admitted, `{AW, BGS, CIRCUIT, CL, DIAG, PARITY, RR}` with them unmodeled.

**Attack #1 (2026-12-26) — the framework's own links, measured.** The ranking put P vs NP
first on the strength of two-stage admission/defeat and ARS confluence. `attack.py` runs
both. Outcome: the admission gate is real and load-bearing (it decides whether the barriers
count), the ARS saturation is order-independent *by construction* (one pass per rule; no
resource bound), and neither gives a step toward a separation. See `SOLVE_ATTEMPT.md`.

**What none of them establishes.** There is no finite counterexample to P vs NP to search for:
the statement quantifies over every language and every polynomial. The probes verify *proved
ingredients* — a solver, a reduction, a witness relation, the classical half of Shor — and a
correct ingredient is not evidence about the separation. `FACTORING ∈ BQP` in particular says
nothing about BQP vs BPP or about P vs NP, which is why the map marks it as such.

## Reproduce

```bash
python3.14 -m research.cqrf.problems.complexity.pnp --write
python3.14 -m research.cqrf.problems.complexity.pnp --check
pytest research/cqrf/tests/test_problem_pnp.py -q
```

(The probes are pure Python; no quantum simulator, no external solver.)

## Files

| File | What it is |
|---|---|
| `domain.py` | the typed map: 12 nodes, 14 edges with sources |
| `pnp.py` | the four ingredient probes + receipt writer (`attack.py` probes registered here) |
| `attack.py` | attack #1: proof-strategy dispute graph and ARS confluence enumeration |
| `SOLVE_ATTEMPT.md` | what a solution would need, what the attack reached, what is blocked |
| `../../../data/problem_PNP.json` | the receipt |
| `../../../tests/test_problem_pnp.py` | solver agreement, reduction, witnesses, factors, disputes |

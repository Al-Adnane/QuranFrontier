# Problem #1 — Riemann hypothesis, and the number-theory folder

**Status:** `CLAIMED_UNVERIFIED`. Alpöge announced a Lean proof on 2026-11-20; the independent
replay reports its source build, axiom audit and fresh-kernel check as pending, and no
verification receipt exists. Nothing in this folder treats RH as proved.

**Statement:** every non-trivial zero of ζ(s) has real part 1/2.

**Why there is no formal statement here.** Core Lean 4.34.1 has no ℂ and no Riemann zeta
function, so `research/math/formal/OpenProblems.lean` carries Collatz, Goldbach and twin primes
and deliberately omits RH. Writing a proxy and calling it "RH" is the autoformalisation failure
documented in arXiv:2610.08144 for the Navier–Stokes claim, and is refused rather than
approximated.

## The map

Fifteen nodes, fifteen typed edges. An arrow is drawn only where a theorem exists; the kind is
part of the datum.

```
                    GRH ──implies──▶ RH
                                     │
        ┌──────────equivalent────────┤
        ▼                            ▼
    MERTENS                    LINDELÖF (implies)
        │                            │
        └── equivalent ──▶ DBN       │
                                     ├──implies──▶ PNT (proved 1896, so historical)
                                     └──implies──▶ PRIME_GAPS

  shares_methods to RH: BSD · GOLDBACH · TWIN
  no_known_relation:    ABC · ERDOS_STRAUS · ODD_PERFECT · COLLATZ
  GOLDBACH ──shares_methods── TWIN      WEAK_GOLDBACH ──shares_methods── GOLDBACH
```

`research/cqrf/problems/number_theory/domain.py` holds the nodes and edges as data, with the
source of every `implies`/`equivalent` edge. Four edges are `no_known_relation` on purpose:
a picture with only connections invites the reader to infer the missing ones.

## What this folder executes

| Probe | Checks | Control that makes it meaningful |
|---|---|---|
| `zeta_identities` | ζ(0)=−1/2, ζ(−1)=−1/12, ζ(2)=π²/6, trivial zeros | values independent of the hypothesis |
| `zeros` | first 10 zeros on Re=1/2; agreement with the tables; \|ζ\| residual | published 15-digit ordinates |
| `mertens` | M(10ᵏ) for k=1..6; largest \|M(x)\|/√x below 10⁶ | known Mertens values (A002321) |
| `prime_counting` | π(10ᵏ); sign of li(x)−π(x) | known counts (A006880) |

Measured: M(10⁶)=212 (matches), π(10⁶)=78,498 (matches), first ten zeros on the line with
max table deviation 7.9×10⁻¹⁶ (the tables' own precision) and \|ζ\| ≤ 5×10⁻³⁰ after root
refinement.

**What none of them establishes.** A zero search finds zeros; it does not exclude zeros off the
line. The Mertens equivalence is asymptotic, so a finite prefix is a sample. π(10⁶) matching
li is an instance; Skewes' number shows the sign eventually changes. Every probe carries
`establishes` and `doesNotEstablish` in the receipt, and the receipt is checked like any other.

## Reproduce

```bash
python3.14 -m research.cqrf.problems.number_theory.rh --write
python3.14 -m research.cqrf.problems.number_theory.rh --check
pytest research/cqrf/tests/test_problem_rh.py -q
```

(`python3.14` is the interpreter that carries `mpmath`; the pure-integer probes run anywhere.)

## Files

| File | What it is |
|---|---|
| `domain.py` | the typed map: 15 nodes, 14 edges with sources |
| `rh.py` | four probes, each with `establishes` / `doesNotEstablish`, plus receipt writer |
| `../../../data/problem_RH.json` | the receipt |
| `../../../tests/test_problem_rh.py` | controls, negatives, and the map's invariants |

# The Millennium folder — seven Clay problems, seven dossier specs

The seven Millennium Prize problems get their own folder, one dossier per problem, so that
each can carry its own spec: the exact statement, the status of record, the formalisation
gap, the domain map, the probes and receipts — and nothing beyond what the evidence
supports.

The ledger `research/cqrf/core/open_problem_ledger.py` stays the **single source of truth**
for every statement and status. Nothing here copies or upgrades a status: `millennium.py`
derives each dossier from the ledger and the files on disk, validates the set against
`SPEC.md`, and pins it in `research/cqrf/data/millennium_specs.json`.

## The seven

| id | Problem | Ledger status | Domain folder | Receipt | Spec |
|---|---|---|---|---|---|
| `PNP` | P versus NP | `OPEN` | `complexity/` | `problem_PNP.json` (6 probes) | [`specs/PNP.md`](specs/PNP.md) |
| `HODGE` | Hodge conjecture | `OPEN` | none (node in `mathematical_physics/`) | none | [`specs/HODGE.md`](specs/HODGE.md) |
| `RH` | Riemann hypothesis | `CLAIMED_UNVERIFIED` | `number_theory/` | `problem_RH.json` (4 probes) | [`specs/RH.md`](specs/RH.md) |
| `BSD` | Birch and Swinnerton-Dyer | `OPEN` | `number_theory/` | `problem_BSD.json` (4 probes) | [`specs/BSD.md`](specs/BSD.md) |
| `YM` | Yang–Mills existence and mass gap | `OPEN` | `mathematical_physics/` | `problem_YM.json` (4 probes) | [`specs/YM.md`](specs/YM.md) |
| `NS` | Navier–Stokes existence and smoothness | `ACTIVE_AT_CLAY` | none (node `NS_REGULARITY` in `mathematical_physics/`) | none | [`specs/NS.md`](specs/NS.md) |
| `POINCARE` | Poincaré conjecture | `RESOLVED_LITERATURE` | none | none | [`specs/POINCARE.md`](specs/POINCARE.md) |

Order is the Clay listing order. `POINCARE` is the resolved contrast case; the ledger's
`SMOOTH_POINCARE4` (smooth 4-dimensional Poincaré) is a separate `OPEN` row and is not one
of the seven.

## Layout

```
research/cqrf/problems/millennium/
  README.md          this index
  SPEC.md            the dossier specification (what every spec must state; M-1.0)
  TOOLING.md         what research instruments each problem needs (present vs missing)
  millennium.py      SEVEN, dossier(), validate(), build(), check(); CLI
  specs/
    PNP.md HODGE.md RH.md BSD.md YM.md NS.md POINCARE.md
  (the receipt lives in research/cqrf/data/millennium_specs.json)
```

## Run

```bash
python3.14 -m research.cqrf.problems.millennium.millennium --write   # pin the receipt
python3.14 -m research.cqrf.problems.millennium.millennium --check   # drift + validation
pytest research/cqrf/tests/test_millennium_specs.py -q
```

`--check` compares the live dossier set with the stored receipt and reports any validation
error from `validate()`. Exit code 0 only when there is no drift and no error.

## Rules of the folder

1. **The ledger wins.** Statements and statuses are read from `open_problem_ledger.PROBLEMS`.
   If a status changes, it changes there first; the receipt is then re-written.
2. **A dossier is a record, not a solution.** `OPEN`, `ACTIVE_AT_CLAY`, `CLAIMED_UNVERIFIED`,
   `RESOLVED_LITERATURE` are copied verbatim. No spec claims more.
3. **Probes are ingredients.** A probe checks proved machinery with its scope stated
   (`establishes` / `doesNotEstablish`); it is never evidence about the open statement.
4. **Missing is named, not hidden.** `HODGE` and `NS` have no domain folder and no probes;
   `POINCARE` has no probes because it is resolved. Each spec says so under Open items.
5. **A spec is validated, not trusted.** `validate()` checks the required headings, that
   the ledger statement appears verbatim, that a listed domain folder exists and maps the
   id, and that a receipt's problem id and status agree with the ledger.

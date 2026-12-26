# SPEC — Millennium dossier format (`M-1.0`)

A specification for the seven dossier specs in `research/cqrf/problems/millennium/specs/`
and for the machine-readable receipt `research/cqrf/data/millennium_specs.json`.
Enforced by `millennium.py:validate()` and pinned by its digest.

## 1. Scope

- Covers exactly the seven Clay Millennium Prize problems named in
  `millennium.SEVEN = ("PNP", "HODGE", "RH", "BSD", "YM", "NS", "POINCARE")`.
- Does **not** restate or replace `core/open_problem_ledger.py`: the ledger owns the
  statement (`statement`), the status and its basis, the formalisation gap and the
  sources. A dossier copies them by derivation; it never edits them.
- Does not own the domain maps, probes or problem receipts. Those stay in
  `problems/<domain>/` and `data/problem_<ID>.json`; the dossier only points to them.

## 2. Dossier fields (receipt `M-1.0`)

`millennium.py:build()` writes `schemaVersion`, `generatedAt`, `producer`, `problems[7]`,
`validation`, `note` and `digest`. Each entry of `problems` has exactly the fields below.

| Field | Type | Source | Rule |
|---|---|---|---|
| `id` | string | `SEVEN` | one of the seven, ordered as `SEVEN` |
| `name` | string | ledger `name` | non-empty |
| `field` | string | ledger `field` | non-empty; key into `DOMAIN_FOLDERS` used for the map |
| `statement` | string | ledger `statement` | non-empty; must appear verbatim in the spec file |
| `status` | string | ledger `status` | one of the ledger's status vocabulary (`OPEN`, `ACTIVE_AT_CLAY`, `CLAIMED_UNVERIFIED`, `RESOLVED_LITERATURE`, …) |
| `statusBasis` | string | ledger `statusBasis` | non-empty |
| `sources` | list[str] | ledger `sources` | non-empty |
| `formalStatement` | null \| string | ledger | `null` ⇒ `formalisationGap` required |
| `formalisationGap` | string | ledger | why no formal statement is entered |
| `domainFolder` | string \| null | `DOMAIN_FOLDERS[field]` | `null` is honest and recorded |
| `domainMap` | object | derived | `{folder, nodes, edges, nodeInMap}`; `id` must be a node of the map when `domainFolder` is set |
| `receipt` | string \| null | `data/problem_<ID>.json` | path if a receipt exists, else `null` |
| `receiptDigest` | string \| null | receipt `digest` | present iff `receipt` is set |
| `probes` | list[str] | receipt `probes` keys | sorted; empty when no receipt |
| `specFile` | string \| null | `specs/<ID>.md` | path when present |
| `specPresent` | bool | filesystem | must be `true` |

`digest` is sha256 over the canonical JSON (sorted keys, `ensure_ascii=False`) of the body
**excluding** `digest` and `generatedAt`; a re-write with no changes yields the same
digest.

## 3. Spec file requirements (`specs/<ID>.md`)

Every spec file is one markdown document with exactly these section headings, in order:

```
## Statement
## Status
## Status basis
## Formalisation
## Domain map
## Probes
## Receipts
## What would count as a solution
## Open items
```

Content rules:

- **Statement** carries the ledger statement verbatim (the validator checks it is a
  substring).
- **Status** names the ledger status; no stronger claim is allowed. For
  `CLAIMED_UNVERIFIED` and `ACTIVE_AT_CLAY` the pending verification is named; for
  `RESOLVED_LITERATURE` the dossier is marked as the contrast case.
- **Status basis** reproduces the ledger's `statusBasis`.
- **Formalisation** records `formalStatement: null`, the gap, and that a proxy statement
  is refused (autoformalisation error, arXiv:2610.08144).
- **Domain map** names the folder and its node/edge counts, or says "No dedicated folder"
  and names the node that exists elsewhere (if any).
- **Probes** lists the probe names and what each checks, and states that none is evidence
  about the open statement; "None" when there is no folder/receipt, with the reason.
- **Receipts** gives the path and digest (first 12 hex characters) and the `--check`
  command; "None" when absent.
- **What would count as a solution** states the mathematical resolution conditions for
  the exact statement, and that known partial results are not the statement.
- **Open items** lists what is missing (formal statement, folder, probes, receipt) and
  what would change the status.

## 4. Validation rules (machine-checked by `validate()`)

`validate()` returns a list of error strings; empty means the folder meets this spec.

1. `SEVEN` has seven distinct ids.
2. Every id is present in `open_problem_ledger.PROBLEMS`.
3. For each id: `name`, `statement`, `status`, `statusBasis`, `sources` are non-empty;
   `formalStatement` null implies `formalisationGap` is non-empty.
4. `specs/<ID>.md` exists, contains every required heading, and contains the ledger
   statement (trailing period ignored).
5. If `domainFolder` is set: the folder exists and the id is a node
   (`NODES[i]["id"]`) of that folder's `domain.py`.
6. If a receipt `data/problem_<ID>.json` exists: its `problem` equals the id and its
   `status` equals the ledger `status`.

## 5. Change procedure

1. Edit the ledger (`core/open_problem_ledger.py`) for a status/statement change, and/or
   the domain folder for map/probes, and/or `specs/<ID>.md` for the dossier text.
2. Run `python3.14 -m research.cqrf.problems.millennium.millennium --write`.
3. Run `--check` (must be `ok: true`) and
   `pytest research/cqrf/tests/test_millennium_specs.py -q`.
4. Never edit `data/millennium_specs.json` by hand; it is generated.

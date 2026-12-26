# NS — Navier–Stokes existence and smoothness

## Statement

For 3D incompressible Navier–Stokes: either global smooth solutions exist for all smooth data, or there is a finite-time blow-up (statements C/D).

## Status

`ACTIVE_AT_CLAY` — Clay lists the problem as Active, not solved. Nothing in this repository
upgrades it.

## Status basis

OpenAI announced a Lean-formalised forced blow-up on 2026-09-08; the Clay Institute lists
the problem as Active, not solved. Bastounis–Circelli–Hansen (arXiv:2610.08144) argue the
Lean statement does not correspond to the natural-language claim.

## Formalisation

`formalStatement: null`. Core Lean 4.34.1 has no PDE, no Sobolev spaces and no ℝ⁴ measure
theory needed for the statement; a proxy would be the autoformalisation error of
arXiv:2610.08144 — the same error this ledger records for the 2026-09-08 announcement.
No formal statement is entered.

## Domain map

No dedicated folder (`PDE` is not in `open_problem_ledger.DOMAIN_FOLDERS`). The id
`NS_REGULARITY` exists as one node of `research/cqrf/problems/mathematical_physics/domain.py`
(next to `YM`), with no dedicated typed map.

## Probes

None. No probe, no receipt: the statement quantifies over all smooth data and all time,
and the only "proof" on record is the disputed Lean formalisation named under Status basis.

## Receipts

None. There is no `research/cqrf/data/problem_NS.json`.

## What would count as a solution

- **Statement C**: a proof of global existence and smoothness for all smooth, compactly
  supported initial data (with suitable decay at infinity).
- **Statement D**: a proof that some smooth data develops a finite-time singularity.
- A machine-checked proof would need a formal statement that matches the Clay
  natural-language claim — the point on which arXiv:2610.08144 disputes the 2026 claim.

## Open items

- No domain folder and no typed map.
- No probes and no formal statement.
- The status stays `ACTIVE_AT_CLAY` until an independent verification receipt exists.

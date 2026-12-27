# Q4/Q15 Immediate next steps (2026-12-27)

Date: 2026-12-27
Status: DRAFT SPECIFICATION — not executed, no claims made.
Track: V (bounded verification).
Scope: two bounded mechanical tasks implementing Q4 (counterexample search) and Q15
(E5 PARI proof=1 audit). Additive only; no edits to existing evidence/grid/status/receipt
files; no committing/pushing. BSD remains OPEN.

## Task A: E5 PARI proof=1 audit (Q15 bottom-of-chain)

**Objective.** Verify that the E5 Selmer computation (`evidence/sha3_e5_selmer.json`) was
computed unconditionally under `default(proof, 1)` in PARI/GP, so that any class-group or
unit-group computation used in the descent does not rely on GRH shortcuts.

**Bounded scope.** One curve (E5, N = 1862), one PARI invocation, ≤ 5 min wall time.

**Mechanical procedure:**

1. Run PARI/GP 2.19.1 with `default(proof, 1)` on the E5 3-descent inputs:
   - `bnfcertify(bnfinit(...))` for the cubic étale algebra (class group bound unconditional)
   - Reproduce the local image dimensions at p = 2, 3, 7, 19
   - Reproduce dim Sel^{φ̂} = 1, dim Sel^φ = 2

2. Compare against `evidence/sha3_e5_selmer.json` (digest `38b6cfe02fe9b1e2a51f37dd70849ec54083769022e4ea08449a3620d30302de`).

**Acceptance tests:**

| Test | Pass condition |
|---|---|
| A.1 | PARI runs with `default(proof, 1)` and exits 0 |
| A.2 | Reproduced dim Sel^{φ̂} = 1 matches the JSON |
| A.3 | Reproduced dim Sel^φ = 2 matches the JSON |
| A.4 | Reproduced dim Sel_3 = 3 matches the JSON |
| A.5 | No GRH-dependent shortcut used (proof=1 confirmed in the script) |

**Output (additive only):** `evidence/sha3_e5_selmer_proof1_audit.json` + run log.

**What this does not establish:** Does not prove Sha[3] = 0; does not certify PARI; does not
upgrade E5's `sha_3` cell from CONDITIONAL to PROVED.

---

## Task B: Q4 Weiss–Zou counterexample sieve (Q4)

**Objective.** Search for a rank-2, rational-3-torsion curve with Sha[3] ≠ 0 in the conductor
range [500,000, 10,000,000] using the Weiss–Zou family filter.

**Bounded scope.** Top 100 candidates from LMFDB, each descent ≤ 5 min wall time, total ≤ 500 min.

**Rank certification (read before running Task B):** Rank is certified by exhibiting explicit
rational points P1, ..., Pr ∈ E(Q) and verifying linear independence in a fixed finite
quotient (verified descent/division map, or explicit group orders/relations for reductions
modulo chosen primes). Never use "reduction determinants" — E(F_p) is a finite abelian group,
not an F_p-vector space with a canonical determinant. Record the height/bit-length caveat:
polynomial-time verification assumes certificate size is polynomial in the input, but rational
points can have exponential canonical height. NP ∩ co-NP is an auditing/certificate-model
analogy for bounded-size witnesses, not a proved complexity-class theorem for general
rank/Sha decision problems.

**Mechanical procedure:**

1. Query LMFDB elliptic curve API with filters:
   - rank = 2
   - E(Q)_tors contains Z/3Z
   - Tamagawa product ∏ c_p ≥ 9
   - conductor in [500,000, 10,000,000]
   - Order by conductor ascending
   - Limit: 100 candidates

2. For each candidate, run `tooling/sha3_isogeny_descent.py` (or `sel_phi_direct.py`)
   unchanged, recording: label, model, T, rank, Sha_an, local data at 3,
   dim Sel^phi, dim Sel^{phi_hat}, dim Sel_3, excess, plus a `provenance` block:
   - `direct_script_sha256`: sha256 of the descent script used
   - `ratio_script_sha256`: sha256 of any Cassels-ratio script used (if invoked)
   - `pari_version`: PARI/GP version string (e.g. "2.19.1")
   - `certificate_gap_bytes`: byte size of the rank certificate (explicit points + height matrix)

3. Stop early if any curve yields Sha[3] ≠ 0 (dim Sel_3 > rank + dim E(Q)[3]).

**Acceptance tests:**

| Test | Pass condition |
|---|---|
| B.1 | LMFDB query returns ≤ 100 candidates with all filters applied |
| B.2 | Each candidate descent runs with exit code 0 or a recorded error |
| B.3 | JSONL table written with one record per candidate |
| B.4 | If a witness found: full evidence (label, model, Selmer dims, excess) recorded |
| B.5 | If no witness: report "no Sha[3] ≠ 0 witness in top 100 Weiss–Zou candidates, N ∈ [500K, 10M]" |

**Output (additive only):** `evidence/q4_weiss_zou_sieve.jsonl` + run log.

**What this does not establish:** A null result does not confirm H0; it only bounds the
search space. Does not prove Sha finiteness at rank ≥ 2.

---

## Task C: Type-checker layer audit (Q15 structural)

**Objective.** Audit `evidence/bsd_obligation_grid.json` for type-conflation: any cell marked
PROVED that relies on software output must be re-typed COMPUTED / CONDITIONAL.

**Bounded scope.** Read-only audit of the grid (51 cells); no edits to the grid.

**Mechanical procedure:**

1. Parse `evidence/bsd_obligation_grid.json`.
2. For each cell with `"provenance": "machine_bounded"` and `"status": "PROVED"`,
   flag it as type-conflation (software-derived claim marked PROVED).
3. For each cell with `"provenance": "theoretical"` and `"status": "PROVED"`,
   verify it cites a theorem with zero software dependency.
4. Report: count of PROVED cells, count flagged for conflation, list of flagged cell IDs.

**Acceptance tests:**

| Test | Pass condition |
|---|---|
| C.1 | Grid parses as valid JSON |
| C.2 | Every PROVED cell has a provenance field |
| C.3 | Every machine_bounded PROVED cell is flagged in the report |
| C.4 | Report lists flagged cell IDs with source scripts |

**Output (additive only):** `evidence/grid_type_audit.json` + run log.

**What this does not establish:** Does not edit the grid; does not prove any cell;
does not change any status.

---

## Acceptance summary

| Task | Artifact | Status after completion |
|---|---|---|
| A | `evidence/sha3_e5_selmer_proof1_audit.json` | E5 class-group computation verified unconditional or flagged GRH-dependent |
| B | `evidence/q4_weiss_zou_sieve.jsonl` | Q4 witness found or bounded null result recorded |
| C | `evidence/grid_type_audit.json` | Type-conflation count in grid documented |

No task modifies `evidence/bsd_obligation_grid.json`, any receipt, any epoch file, or any
tracked test. Nothing is committed or pushed.

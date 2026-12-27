# Preregistration — forced controls probe (2026-12-27)

**Status:** PREREGISTERED before any rank/oracle/descent computation. BSD remains OPEN.
**Label:** Bounded calibration/probe — strictly separate from the audited N < 500,000 Cremona family.
**Hard cap:** 4 h wall time, 2 GB disk, 6 workers. No automatic promotion into the frozen paper note without owner sign-off.

## Input hashes (pinned before run)

| Hash ID | File | SHA-256 | Role |
|---------|------|---------|------|
| H₁ | `run/candidates.tsv` (copy of `pairs_all.tsv`) | `cff2f18e7f8b8b3ac24b577858b302965f53f2ce1ddfabcaf74e809742bafd8d` | 118 candidate pairs (a1, a3), t = -5, w = +1 |
| H₂ | `run/frozen_code/sha3_family_run.py` | `775ba9baad3a3769da94bb35b88e71cfbba243615b5fd4245eb0b9809cc76fc6` | Frozen descent runner |
| H₃ | `run/frozen_code/sha3_isogeny_descent.py` | `6d8b48e0cc42cf2b979e718b74379c74ec6ac5c179255d86cff0d739a85b43b0` | Frozen 3-isogeny descent |

## Arms (as approved in spec section 7, decision 1)

- **R0:** analytic rank 0 (L(E,1) != 0 → rank 0 by Kolyvagin)
- **R2:** lower = upper = 2 (PARI ellrank), second implementation by Sage mwrank
- **R4/uncertified:** reported, excluded from forcing claims

**Decision 2 (not taken):** pairs with |t| = 5 and N < 500,000 NOT added as extra arm.
**Decision 3 (default):** forced controls NOT mentioned in the note until owner decides after result.
**Decision 4:** budget cap 4 h, 2 GB.

## Pipeline (spec section 3, steps 1–6)

1. Candidates: 118 pairs from `candidates.tsv` (sha256 = H₁), remove duplicates by minimal model/j-invariant
2. Rank: PARI ellrank, 300 s limit per curve, record rank_lo, rank_hi, generators
3. Oracle: BSD-conditional analytic Sha of E and E' (oracle_worker.gp), saturation at 3
4. Freeze: candidate list (no Sha field) + oracle.jsonl with sha256 in ORACLE_SHA256, BEFORE descent
5. Blind descent: sha3_family_run.py (hash H₂) + sha3_isogeny_descent.py (hash H₃), 6 workers, python3.14 without -I
6. Compare: compare.py extended to label forced curves (|t| > r + 1), compare e with v3(Sha_an(E) * Sha_an(E'))

## Success criteria (spec section 4, fixed before run)

- **C1:** every certified R0 or R2 curve classed forced; descent runs without error; excess e >= |t| - (r + 1) (>= 4 at rank 0, >= 2 at rank 2)
- **C2:** for every curve with resolved oracle, v3(Sha_an(E) * Sha_an(E')) = e
- **C3:** parity, rank-parity, local-span checks hold on every curve; no frozen-code hash changes

## Reporting

- Counts per arm; list of every curve with t, rank certificate, e, oracle values
- Forced controls in separate table; none enters "detection" statistics
- If fewer than 5 certified forced curves, reported as too small for any statement beyond listed curves

## Timestamps

- Preregistration written: $(date -u)
- First rank computation: NOT YET STARTED

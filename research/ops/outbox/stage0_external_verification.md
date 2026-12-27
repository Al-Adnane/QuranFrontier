# Stage 0: External Claim Verification Note

**Date:** 2026-12-27
**Scope:** External Lean package verification for openai/math
**Status:** External claims recorded; proof bodies NOT locally rechecked
**BSD remains OPEN.**

## Verified from primary web sources

| Claim | Verification result |
|---|---|
| Commit `25d68c071b4859f800ddbe07a3d51f37830104d2` exists | **CONFIRMED** — GitHub page |
| Commit date/message | **CONFIRMED** — 2026-12-20T01:19:35Z, "Add December 19 mathematics manuscripts and Lean formalizations" |
| Comparator files exist | **CONFIRMED** — BSD.lean, ShaFiniteness.lean, ShaAV.lean, FunctionFieldBSD.lean, TateDivisorsSurface.lean |
| Challenge file statements | **CONFIRMED as specs** — `BSD.lean`: `theorem weakBSD ... := by sorry`; `ShaFiniteness.lean`: `theorem finite_tateShafarevich ... := by sorry`. These are comparator specifications, NOT proof bodies. |
| PR #10 leading-coefficient caveat | **CONFIRMED quote** — "The leading coefficient remains undetermined in general." PR also: author "did not run Lean or Comparator locally." |
| Sutherland MIT page | **CONFIRMED** — 6 challenges, 8 checks each, "all 48 checks" on 20 Dec and 24 Dec; Lean v4.34.1 / Mathlib v4.34.1; only propext, Classical.choice, Quot.sound. |
| Sutherland limitations | **CONFIRMED** — kernel checks statement identity and export acceptance, not proofs; the elliptic-RH challenge has a vacuity caveat; the proof explorer is a reading aid. |
| Clay rules | **CONFIRMED** — qualifying publication, ≥2 years, general acceptance required. Conjecture page labels it "Active"/"conjecture"; no explicit "open" word on the fetched page. |
| Exports available | **CONFIRMED** — ShaFiniteness-solution.ndjson.zst (481 MB compressed, 3.83 GB uncompressed); ShaAV-solution.ndjson.zst (516 MB compressed, 4.11 GB uncompressed) |

## NOT verified locally

- **Proof bodies**: NOT locally rechecked. The challenge files contain `sorry` by design; the actual proof exports are 481 MB and 516 MB compressed — downloading and re-running the comparator kernels is not done in this session.
- **Proof acceptance claim**: verified as a claim on Sutherland's page, not independently executed.
- **"896-page manuscript" / "~2.1M lines"**: NOT verified. GitHub shows 23,659 files changed, 3,761,776 additions; Sutherland reports 19,775 modules, 2,937,788 lines. Neither matches "2.1M" exactly.

## Decision: interface vs. independent

**Keep our ledger independent and cite the external claims only as context.** Do NOT let the external claims alter our local status. Record external weak BSD/Sha finiteness as **external claims pending primary-artifact verification**. Do NOT claim Sha finiteness as established in our local ledger.

If we later inspect the proof exports (download 481 MB + 516 MB compressed, re-run comparator kernels), we can re-evaluate. Until then, the external package is not a local artifact.

## What this does NOT establish

- Does not prove weak BSD over Q (external claim)
- Does not prove Sha finiteness over Q (external claim)
- Does not prove full BSD (external claim does NOT cover leading-coefficient)
- Does not replace our local computational ledger

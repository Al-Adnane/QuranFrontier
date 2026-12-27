# Rank 2 Certification for Two Rank-2 Excess-2 Candidates

**Date:** 2026-12-27
**Scope:** Independent rank-2 certification for r2_11_630 and r2_124_239
**Status:** VERIFIED via ellrank + height matrix (numeric, not Arb-rigorous)
**BSD remains OPEN.**

## r2_11_630

| Quantity | Value |
|---|---|
| Model | y² + 11xy + 630y = x³ (Tate form) |
| T | (0,0), order 3 |
| Conductor | 3,292,590 |
| Rank | 2 (ellrank r1=r2=2) |
| Torsion | Z/3 (generator [0,0]) |
| Free generators | (-28,-98), (-105/4,-525/8) |
| Height matrix diag | 2.4179, 2.2827 |
| Height matrix det | 5.401... |
| Independence | YES (det > 0) |

## r2_124_239

| Quantity | Value |
|---|---|
| Model | y² + 124xy + 239y = x³ (Tate form) |
| T | (0,0), order 3 |
| Conductor | 64,877,267 |
| Rank | 2 (ellrank r1=r2=2) |
| Torsion | Z/3 (generator [0,0]) |
| Free generators | (-478,57121), (2868,57121) |
| Height matrix diag | 1.9727, 3.4829 |
| Height matrix det | 6.478... |
| Independence | YES (det > 0) |

## What this does NOT establish

- Does not prove Sha[3] ≠ 0 for either curve (conditional on Selmer computation and global completeness)
- Does not prove index = 1 (saturation not computed for these curves)
- Does not prove Sha finiteness
- The height matrix determinant is a numerical check, not an Arb-rigorous bound

## Context (external benchmark)

r2_11_630 at N=3,292,590 is far below the N=53,295,337 analytic benchmark for rank-2 Sha[3] ≠ 0. This comparison should wait for full certification of the Sha[3] ≠ 0 claim (ternary cubic torsor + Cassels–Tate pairing).

## Certification status

| Item | r2_11_630 | r2_124_239 |
|---|---|---|
| Rank 2 | ✓ (ellrank r1=r2=2) | ✓ (ellrank r1=r2=2) |
| Independence | ✓ (det > 0) | ✓ (det > 0) |
| Torsion Z/3 | ✓ (elltors) | ✓ (elltors) |
| Saturation | NOT computed | NOT computed |
| Cassels pairing | NOT computed | NOT computed |

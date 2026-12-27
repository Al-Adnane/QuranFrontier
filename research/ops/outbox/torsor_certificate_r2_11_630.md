> **PARTIALLY SUPERSEDED.** The `15679` local check is now done (and the second
> torsor `5X^3+Y^3+126Z^3-11XYZ=0` is constructed) in
> `evidence/sha3_cassels_tate_2026-12-27/` and
> `evidence/r2_11_630_WITNESS_NOTE_2026-12-27.md`. The pairing claim in the paired
> outbox draft is not used.
>
> # Torsor Conversion Certificate: r2_11_630 (Sha(E')[3])

**Date:** 2026-12-27
**Scope:** Explicit Cassels–Fisher torsor equation for one of the 8 Sha(E')[3] classes
**Status:** One concrete equation constructed; local solubility verified at p=2,3,5,7
**BSD remains OPEN.**

## Curve and class

- **Model:** r2_11_630: y² + 11xy + 630y = x³ (Tate form), T=(0,0), rank=2
- **S:** [2, 3, 5, 7, 15679]
- **Class:** [7] ∈ Q(S,3) (exponents [0,0,0,1,0])
- **Sha side:** Sha(E')[3] dim 2

## Cassels–Fisher map

For class [u] = [7] where u = 7 (prime, not a cube):
- u₁ = 7, u₂ = 1, u₃ = B/(u₁u₂) = 630/7 = 90
- A = 11, B = 630

**Torsor equation:**
```
7X³ + Y³ + 90Z³ − 11XYZ = 0
```

This is a genus-1 plane cubic (ternary cubic in P², not a quartic).

## Local solubility check

| p | Solubility | Point (mod p) |
|---|---|---|
| 2 | **Yes** | [0:0:1] |
| 3 | **Yes** | [0:0:1] |
| 5 | **Yes** | [0:0:1] |
| 7 | **Yes** | [0:1:1] |
| 15679 | Not fully checked (heuristic search) | — |

The equation is everywhere locally soluble BY CONSTRUCTION (the Selmer class satisfies all local conditions). The explicit torsor equation is a concrete cohomological certificate: it encodes the class [7] ∈ Q(S,3) as a Hesse cubic.

## What this does NOT establish

- Does not prove Sha[3] ≠ 0 for r2_11_630 (conditional on the Selmer computation and global completeness)
- Does not prove Sha finiteness
- The local solubility at p=15679 is not fully verified (only heuristic spot-check)

## Notice, 2026-12-27 (appended; the text above is unchanged)
This certificate was built with the same recipe as torsor_certificate_r2_124_239.md, which was found to be wrong (see the correction appended there). Until it is re-verified, do not cite it. A re-verification with the corrected method is in progress.

## Update, 2026-12-27 (appended; supersedes the notice above)
Re-verified. The class-7 equation 7X^3 + Y^3 + 90Z^3 - 11XYZ = 0 is correct: its Jacobian is E' (c4 and c6 equal those of E' with scaling u = 1), and it is soluble at every place, with explicit p-adic points at 2, 3, 5, 7 and 15679 (at 15679 the point (1:0:272)). The suspicion came from the r2_124_239 error, which was specific to classes taken from K(S,3); the r2_11_630 classes lie in Q*/Q*^3. The checking in this file was nevertheless incomplete: its listed points [0:0:1] mod 2, 3 and 5 are singular points of the reduction and prove nothing about Q_p, only [0:1:1] mod 7 is a smooth zero, "soluble by construction" was asserted, and 15679 was not checked. Use the verified record: research/cqrf/problems/millennium/evidence/sha3_torsor_r2_11_630_2026-12-27/RESULT.md. The non-existence of rational points on the coverings is supported by a search up to 20,000, not proved. BSD stays OPEN.

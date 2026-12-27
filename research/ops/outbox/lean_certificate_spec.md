# Lean 4 Certificate Spec: Finite ZMod 3 Linear-Map Certificate

**Date:** 2026-12-27
**Scope:** Exact ZMod 3 linear-map / exact-sequence certificate on E0 = E5
**Status:** SPECIFICATION — not yet Lean 4 code
**BSD remains OPEN.**

## What this is

A Lean 4 certificate that proves the following on E0 = E5 (y²−7xy+7y=x³, N=1862, T=(0,0)):

```
dim_{F_3} Sel_phi(E0) - dim_{F_3} E0'(Q)/phi(E0(Q)) = 0
⟹ Sha(E0)[phi] = 0
```

This is a finite ZMod 3 linear-map check: compute the F_3-linear Kummer map on a fixed curve and verify its kernel/excess.

## Architecture

1. **Input:** `E0` = E5 model, `T` = (0,0), `S` = bad primes ∪ {3} ∪ {∞}
2. **Kernel check:** `ZMod 3` linear algebra for the Kummer map
   - For each p in S: compute the local image span (exact F_3 span)
   - Verify local spans equal Schaefer formula size
   - Compute global Selmer via annihilator of local conditions
3. **Exact sequence check:**
   - dim Sel^φ = dim Sel^φ̂ + 1 (torsion contribution)
   - excess = dim Sel^φ + dim Sel^φ̂ − (rank + 1)
   - Excess = 0 ⟹ Sha[phi] = 0
4. **Cohomological bridge:** documented interface — NOT proved
   - The F_3 linear algebra is kernel-checked (Lean 4 kernel verification)
   - The connection to cohomological Sha is documented, not proved
   - The bridge is a documented interface: "the exact sequence holds"

## Scope

- **E0 = E5 only** (not the full family)
- **Sha(E0)[phi] = 0** — NOT Sha[3^∞] = 0, NOT Sha[5] = 0
- **Cohomological bridge:** documented interface, NOT a proved theorem

## What this does NOT establish

- Does not prove Sha finiteness at rank ≥ 2
- Does not prove Sha[3^∞] = 0 (the divisible part is excluded)
- Does not prove BSD
- Does not cover other curves

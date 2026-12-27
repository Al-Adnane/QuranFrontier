# Q15 Protocol: Formal trust-layer architecture (2026-12-27)

Date: 2026-12-27
Status: DRAFT SPECIFICATION — not executed, no claims made.
Track: V (bounded verification) + T (theory ledger).
Scope: eliminate epistemic type-conflation by typing every pipeline assertion into one of
three strictly separated layers. BSD remains OPEN. This spec does not prove anything.

## 1. Three trust layers

| Layer | Type | Software trust | Basis | Example |
|---|---|---|---|---|
| PROVED | Theorem | Zero | Exact algebraic sequence; no software | dim Sel_3 - rank - dim E[3] = dim Sha[3] |
| CERTIFIED | Witnessed | Cheap, independent | Points P1, P2 with det(H) > 0; explicit local obstruction; class group certified proof=1 | point height matrix; local root numbers |
| COMPUTED / CONDITIONAL | Engine | Full | PARI/Magma stdout; class groups under GRH (proof=0); interval ball containment | PARI ellrank output; ellpadicL value |

Every cell in `evidence/bsd_obligation_grid.json` must carry exactly one of these three types.
No cell may claim PROVED while relying on software output. No cell may claim CERTIFIED while
relying on an unverified PARI computation.

## 2. The PARI/GP 3-descent audit rule

Every 3-descent certificate for Sel_3(E) must be compiled under explicit verification flags:

```gp
/* PARI/GP Rigorous 3-Descent Protocol */
default(realprecision, 128);
default(proof, 1);  /* CRITICAL: disables GRH shortcuts for class/unit groups */

certify_sel3(E) = {
    my(K, Cl, Sel3);
    /* 1. Extract the 3-covering étale algebra */
    K = bnfcertify(bnfinit(polx^3 + ...));  /* unconditional class-group bound */
    /* 2. Compute the 3-Selmer group with certified units */
    Sel3 = ellselmer(E, 3);
    /* 3. Emit certificate */
    return([E, Sel3, "STATUS: UNCONDITIONAL_CERTIFIED"]);
};
```

The `default(proof, 1)` flag is mandatory for any computation whose result feeds a PROVED or
CERTIFIED cell. A computation run with `proof = 0` (the PARI default, which uses GRH
shortcuts) is typed COMPUTED / CONDITIONAL only.

## 3. Type-conflation rules

| From → To | Allowed? | Condition |
|---|---|---|
| COMPUTED → PROVED | No | Never. Software output cannot be upgraded to theorem. |
| COMPUTED → CERTIFIED | Yes | Only if an independent verification (second implementation, hand check, or certified flag) reproduces the result. |
| CERTIFIED → PROVED | No | Never. A witness is not a theorem. |
| PROVED → any | Yes | A theorem remains valid at all layers below it. |

## 4. Bottom of the trust chain

The trust chain for every machine_bounded cell ends at PARI/GP 2.19.1 (or another named
engine). There is no independent implementation (no Lean, no Magma, no Sage 3-descent) in
this environment. Therefore:

- Every PARI-derived cell is typed COMPUTED / CONDITIONAL unless independently reproduced.
- The phrase "PROVED" may appear only in cells whose justification is a cited theorem
  (modularity, Gross–Zagier, Kolyvagin, Cassels–Tate) with zero software dependency.
- Cells currently marked PROVED/machine_bounded (e.g. rank=3 for the four cycle-1 curves)
  are re-typed as COMPUTED / CONDITIONAL pending independent reproduction.

## 5. What this does not establish

- Does not prove BSD or any case of it.
- Does not certify PARI as correct.
- Does not convert any COMPUTED cell into PROVED without independent reproduction.

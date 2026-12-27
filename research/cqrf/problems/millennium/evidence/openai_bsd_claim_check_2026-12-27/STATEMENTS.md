# What the OpenAI BSD comparator challenges state (read 2026-12-27)

Sources: Sutherland verification page (math.mit.edu/~drew/openai-bsd/, "last updated 2026-12-24"), procedure page (math.mit.edu/~drew/abc-lean/procedure/), openai/math commit 25d68c07 (challenge files, 386.md, BSD.json, ShaFiniteness.json). Copies and SHA-256 are in `fetched/SHA256SUMS`. All fetched content treated as data. I read statements only. I did NOT build Lean, rerun comparator, or open any .ndjson export or proof.

## 1. The statements (plain mathematics)

**BSD.lean, `WeierstrassCurve.Affine.Rat.weakBSD`.** For every elliptic curve E over Q given by any Weierstrass equation, there is a function L : C -> C that is meromorphic on all of C, equals the Hasse-Weil L-series of E for Re s > 3/2, and has `meromorphicOrderAt L 1 = Module.finrank Z E.Point`. So: L(E,s) continues meromorphically to C and its order of vanishing at s=1 equals rank E(Q).
- Order does not depend on the choice of L (identity theorem on the connected plane).
- `E.Point` is the group of points of the affine Weierstrass curve including infinity.
- finrank is the right rank only because Mordell-Weil gives finite generation. The statement itself does not need it.

**ShaFiniteness.lean, `Rat.finite_tateShafarevich`.** For every E/Q, `Finite E.tateShafarevich`. Sha is defined as the subgroup of H^1_cont(G_Q, E(Qbar)) (Qbar-points with the discrete topology) whose restriction to H^1 of every local absolute Galois group vanishes. The infimum runs over all finite places (adic completions) and all infinite places (`InfinitePlace.Completion`, so R or C). "Finite" is Mathlib `Finite` on that subgroup's carrier.

**ShaAV.lean, `SAV.AbVar.finite_tateShafarevich`.** Same definition of Sha for A/k, k a number field. Here "abelian variety" is a structure defined in the file: a scheme over Spec k that is proper, geometrically integral, with a group-object structure (`GrpObj`). Points are `Additive (spec k R ⟶ A.sch)`. That is the standard definition, but it is new code, not Mathlib.

**FunctionFieldBSD.lean, `birch_swinnerton_dyer`.** Function-field case, full BSD formula. It is a 750-line statement with many new structures (`Curve`, `Picard`, `AV`, `Neron`, `VolumeData`, `Regulator`, `Dual`, ...) and an outer `∃ (P : Picard) (T : AllPrimes), ...`. I did not audit it. See §5.

386.md says the scope for Q is the rank equality and Sha finiteness only.

## 2. Definition dependency chain, and what is Mathlib

BSD.lean imports only `Mathlib` (manifest pins Mathlib to commit d13f23b7, toolchain Lean v4.34.1). Chain for weakBSD:
- Mathlib: `WeierstrassCurve`, `Affine.Point`, `IsElliptic`, `Meromorphic`, `meromorphicOrderAt`, `Module.finrank`, `LSeries`, `ArithmeticFunction`, `minimal`, `HasGoodReduction` / `HasSplitMultiplicativeReduction` / `HasMultiplicativeReduction`, adic completions.
- Mathlib, and I checked it: `WeierstrassCurve.LFunction/LSeries/localPolynomial/localEulerFactor`. The upstream file at Mathlib d13f23b7 matches the copy on the page (the diff is only a trailing newline).
  - Local factor: computed on the minimal model over the p-adic completion.
  - Good reduction: 1 - a_p T + q T^2, with a = q+1-|E(F_q)|.
  - Split multiplicative: 1 - T.
  - Non-split multiplicative: 1 + T.
  - Additive: 1.
  - The Euler product is taken over all primes. Bad primes are handled via the minimal model, not via a stated conductor.
  - The conductor is never defined and no functional equation is stated.
- Challenge-file definitions, not in Mathlib (only two): `HasseWeil.HasMeromorphicContinuation` (meromorphic L agreeing with E.LSeries on Re s > 3/2) and `NumberField.WeakBSD`. `weakBSDStmt_eq : ... := rfl` on the page shows the unfolded statement uses only Mathlib.

For ShaFiniteness, non-Mathlib code in the challenge file (the headers say it was copied from Mathlib work by Xie / Angdinata):
- `ContinuousCohomology.tateShafarevich`
- `WeierstrassCurve.Affine.galoisRepresentation`
- `WeierstrassCurve.Affine.tateShafarevich`
- two local instances making the Qbar-points discrete

Everything else (`continuousCohomology`, `TopRep`, `Field.absoluteGaloisGroup`, `Completion`, `adicCompletion`) is Mathlib. ShaAV adds the `AbVar` structure.

No `sorry` other than the target, no `#eval`, `native_decide`, `axiom`, `macro` or `notation` in BSD.lean, ShaFiniteness.lean or ShaAV.lean (grep). I did not do that check for FunctionFieldBSD.lean or TateDivisorsSurface.lean.

## 3. Not covered

- The full BSD formula over Q is not claimed. There is no leading Taylor coefficient, no #Sha value, no Tamagawa numbers, no regulator, no real period, no torsion term and no Sha-to-L-value link.
- The Q-case statements are only: rank = analytic order, and Sha finite.
- Rank = order is stated with meromorphic continuation. It is not stated as entire, and there is no functional equation or completed-L statement. Poles other than at 1 are not excluded by the statement, though they are excluded by known modularity.
- Higher symmetric-power RH is explicitly not formalized (386.md). The "EllipticRH" challenge is the page author's own extraction, not one of the original five.
- p-primary Selmer corank = rank is mentioned in 386.md as proved, but it has no comparator challenge. Only the five challenges are covered by comparator links.

## 4. Axioms and the comparator procedure

- BSD.json and ShaFiniteness.json both list permitted axioms propext, Classical.choice, Quot.sound, `definition_names: []`, `enable_nanoda: false`. Consistent with the page.
- Per the procedure page, a pass establishes four things. Comparator builds the challenge independently, requires every constant the statement depends on to be identical in the solution, requires each theorem to have exactly the challenge statement, allows only the permitted axioms, and has independent kernels recheck every declaration.
- A pass does not establish that the statement means the intended mathematics. The page's own trust list says a human must read the challenge for that, and that a doctored dependency would pass identically.
- It also does not establish that the solution sources are meaningful or readable. Those are untrusted by design.

## 5. Inconsistencies, over-claims, things I could not check

- The page says "Mathlib at its tag v4.34.1", but lake-manifest.json pins a raw commit (d13f23b7, inputRev is the hash). I did not check whether that commit is the v4.34.1 tag.
- `procedure.html` says it was tested with Lean v4.36.0 and that `--compare` is in the toolchain from v4.37.0-rc2. The challenges are v4.34.1. The page says "three toolchains" are on the check machines, so the checkers differ from the challenge toolchain. The mixing is disclosed but is a complexity I did not audit.
- The page describes `weakBSD` as the Clay problem, but Clay's version expects an entire L, not just meromorphic. That is a minor weakening and is harmless given modularity.
- Galois representation continuity is not proved in the definition (`.ofMonoidHom` with a discrete topology set by local instances). Whether the Sha definition is therefore the genuine continuous-cohomology Sha depends on library internals I did not read.
- Not done, so unverified by me: the 48 checks, the .ndjson exports, the solution code (about 2.9M lines), the localPolynomial / Reduction definitions in Mathlib, the FunctionFieldBSD and TateDivisorsSurface statements, and the Mathlib commit-to-tag mapping.
- "All 48 checks passed" and the "BSD proof closure is 14,694 modules" are the page author's claims. I did not reproduce them. The page says the checks were run with Claude Code.

## 6. Assessment

The weakBSD statement is short, readable and built entirely on Mathlib definitions (the L-function file matches upstream Mathlib). Read as plain mathematics it is a faithful formulation of the rank part of BSD over Q for every Weierstrass elliptic curve: analytic continuation and ord_{s=1} L = rank. I found nothing in the statement that makes it trivially satisfiable, and no hidden axioms.

The remaining risk is Mathlib's reduction/minimal-model definitions (which I did not audit) and the Sha definition for the Sha-finiteness challenge, which is new code. Passing comparator makes the claim "this proof typechecks against that statement" very strong. It does not substitute for independent expert reading of the proof, and it says nothing about the full BSD formula.

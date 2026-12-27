# OpenAI/math fetched interfaces vs standard arithmetic-geometry objects (2026-12-27)

Status: static source audit of the fetched files only. No claim about OpenAI's proof
bodies or the 48/48 page claim; those are not reproduced here. Fetched-file checksums:
19/19 match `fetched/SHA256SUMS` (see `TASK_LOG` below).

## 1. What the fetched definitions say

| Fetched definition | Statement-level content | What is absent |
|---|---|---|
| `ShaAV.lean:37-42` `ContinuousCohomology.tateShafarevich` | kernel of restriction maps on `continuousCohomology n A` for all places/completions | no definition of `continuousCohomology`/`TopRep` in fetched set; no Selmer local conditions; no `n`-torsion interface |
| `ShaAV.lean:62-110` `SAV.AbVar`, `Point`, `galoisRepresentation` | proper geometrically integral group scheme over a field; points over algebraic closure with discrete topology; `H¹` Galois representation | no smoothness/abelian-variety dimension hypothesis explicit; no comparison theorem with standard étale/continuous Galois cohomology |
| `ShaAV.lean:119-128` `tateShafarevich` | intersection of infinite/finite-place restriction kernels in `continuousCohomology 1` | theorem `finite_tateShafarevich ... := by sorry` |
| `ShaFiniteness.lean:37-75` `WeierstrassCurve.Affine.tateShafarevich` | same local-kernel definition for the elliptic curve point group | no `E[3]`, `Sel_3`, `Sel_phi`, `Sha(E)[3]`, isogeny φ, local Kummer conditions, local Tate pairing, CT pairing; theorem `finite_tateShafarevich ... := by sorry` |
| `BSD.lean:31-57` `HasMeromorphicContinuation`, `WeakBSD` | existence of a meromorphic continuation agreeing with `E.LSeries` for `Re s > 3/2`, and `meromorphicOrderAt L 1 = finrank ℤ E.Point` | no leading coefficient, `#Sha`, Tamagawa/period/regulator, torsion factor, no analytic rank–algebraic rank relation beyond order at 1; `weakBSD ... := by sorry` |
| `WeakBSD-expansion.lean` | unfolds `weakBSDStmt` to the two definitions above | no `#Sha` or Selmer assertion |
| `Mathlib-LFunction.lean` | formal local Euler factors and L-function | formal series; no meromorphic continuation theorem |

Grep over all nine fetched `.lean` files returns **zero occurrences of `Selmer`/`selmer`**.
The fetched files define full `Sha(A/K)` as a locally trivial subgroup of `H¹(K,A(\bar K))`;
they do not define the 3-torsion or isogeny-Selmer quotients needed for our descent
certificates.

## 2. Semantic seam

The gap is not a hidden mismatch inside one definition; it is the **absence of the
intermediate interface** needed to connect our computations to the formal object:

1. `E[3]` as a finite Galois module and the Kummer sequence
   `0 → E[3] → E --3→ E → 0`, with the resulting injection/identification of
   `H¹(K,E[3])` classes with `Sha(E)[3]`.
2. A definition of `Sel_3(E)` / `Sel^φ(E)` as a subgroup of `H¹(K,E[3])` (or
   `H¹(K,E[φ])`) defined by local Kummer images, plus the exact sequences
   `0 → E(Q)/3E(Q) → Sel_3(E) → Sha(E)[3] → 0` and the isogeny version.
3. Local Tate duality and the Cassels–Tate pairing on `Sha(E)[3]` (including alternating
   property and kernel), and the identification of the paired spaces in the isogeny
   formulation.
4. A comparison between `ContinuousCohomology.tateShafarevich` (custom `TopRep`
   coefficient with discrete point group) and the standard Galois-cohomology
   `Sha(E)[n]` formulation.

Without (1)–(4), our finite combinatorial Lean certificates (`E5Certificate.lean`,
`E5FiniteCertificate.lean`) and the 3,827-curve arithmetic checks cannot be
kernel-linked to `SAV.AbVar.tateShafarevich` or `WeakBSD`. Adding an axiom that
asserts the bridge would not be a verification; it would only package an unproved
assumption.

## 3. Boundary verdict

- **Keep our Lean work arithmetic-only.** The finite E5/local-pairing certificates
  check integer matrices, F3 dimensions and the stated finite hypotheses. They should
  not be presented as formalizing cohomological descent.
- **If an interface stub is needed**, make it a single explicitly named axiom/file
  (`ExternalInterface.lean` or a paper-level assumption box) that states exactly what
  is imported from `openai/math`; never present it as kernel-checked cohomology.
- **No semantic mismatch was found in the fetched definitions themselves** at the
  level they are stated; the more accurate verdict is **underspecified / missing
  interface**, not incorrect arithmetic-geometry definition.
- **The 48/48 MIT kernel checks and solution exports remain unverified locally.**
  `fetched/exports-SHA256SUMS` lists `.ndjson`/`.zst` exports not present in the
  fetched directory; only the 19 source/checksum files were verified.

## 4. Ledger lock and repro pins

- Fetched OpenAI source pin: commit `25d68c071b48` as recorded in the audit context;
  local `fetched/SHA256SUMS`: 19/19 verified on 2026-12-27; paper PDFs: 6/6 match
  `papers_fetched/SOURCES.txt`.
- Local family/evidence pins: `SHA3_NOTE_MANIFEST.json` (refresh after edits).
- Do not merge these pin sets: an external Lean claim cannot supply authority to local
  arithmetic evidence, and local computed Sha[3] data cannot validate an unverified
  external proof body.

## 5. TASK_LOG (mechanical checks run)

```
fetched/: 19/19 SHA-256 match fetched/SHA256SUMS
papers_fetched/: 6/6 PDFs match papers_fetched/SOURCES.txt
local Lean: 4.34.1, commit 5045d0056413266e57c625dcd7c365b10e377c52
fetched lean-toolchain: leanprover/lean4:v4.34.1
grep Selmer fetched/*.lean: no matches
```

## 6. Bottom line for the 0.1% question

This spec-diff is a useful **ecosystem audit note** and gives a clean boundary:
the fetched `openai/math` interfaces are standard-level `Sha`/weak-BSD statements
with `sorry` theorem bodies and no Selmer/torsion/pairing API. It does not create a
new theorem or a formal bridge. The local 0.1% asset remains the rank-2
`r2_11_630` witness + explicit torsors + CT pairing + the family/control data,
with the OpenAI material kept as an external-claim note only.

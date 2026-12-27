# Memo 43 — External Lean package: primary artifact verified (P1 resolved)

**Date:** 2026-12-27, ~16:35 local. **Lane:** this session (owner handed over the URL).

## What landed

Owner supplied the primary artifact for the external claims held pending since the
retraction discipline (memo 19): Sutherland's verification page
<https://math.mit.edu/~drew/openai-bsd/> ("Verification files for Lean proofs of the
weak Birch and Swinnerton-Dyer conjecture and related results", A. V. Sutherland, MIT,
page last updated 2026-12-24 04:33 UTC). Fetched in full (both markdown and text
renderings, identical content) this session.

## What the page attests

- OpenAI's repository `openai/math` at commit `25d68c071b4859f800ddbe07a3d51f37830104d2`
  contains Lean proofs of its scope-document results, stated as **five comparator
  challenges**, Lean v4.34.1, Mathlib at tag v4.34.1 (commit `d13f23b7`), permitted
  axioms exactly `propext`, `Classical.choice`, `Quot.sound`.
- A **sixth challenge extracted by Sutherland** from the BSD proof: the elliptic curve
  Riemann hypothesis (`OAI.NumberTheory.EllipticRank.arithmetic`, giving RankBound +
  EllipticRH + Radial for every elliptic curve over Q).
- **48 of 48 checks passed** (6 challenges × 8 checks: challenge export, comparator,
  con-leche/con-ron `--compare`, and four kernels — Lean paranoid, nanoda, con-leche,
  con-ron), on isolated AWS check machines with network cut, Mathlib compiled from
  source with no cache. **All 48 repeated 2026-12-24** under a stricter protocol
  (fresh check machines created only after every build machine deleted, different AWS
  zones); identical results, byte-for-byte same exports.
- Six results covered:
  1. **Weak BSD over Q** (`WeierstrassCurve.Affine.Rat.weakBSD`): L-series has a
     meromorphic continuation whose order of vanishing at s=1 equals the Mordell–Weil
     rank. *The rank part only — see scope note below.*
  2. **Finiteness of Ш(E/Q)** for every elliptic curve over Q
     (`WeierstrassCurve.Affine.Rat.finite_tateShafarevich`).
  3. **Finiteness of Ш** for every abelian variety over a number field (`ShaAV`).
  4. **Full BSD formula + Ш finiteness** for abelian varieties over global *function*
     fields (`OAI.ArithmeticGeometry.FunctionField.Comparator.birch_swinnerton_dyer`).
  5. **Tate conjecture for divisors** on smooth projective schemes of dim ≤ 2 over
     finite fields (Q_ℓ and Z_ℓ coefficients).
  6. **Elliptic curve RH** (the extracted challenge).
- Proof size: 19,775 modules, 2,937,788 lines (2,266,284 code) on top of Mathlib, all
  six together; solution exports in self-contained ndjson format (BSD solution 1,152 MB
  compressed / 9.33 GB uncompressed) with published sha256 hashes, checkable by any
  bundled kernel without rebuilding.
- The weak-BSD statement is **word-for-word** Formal Conjectures'
  `FormalConjectures/Millennium/BSD.lean` (commit `6d4b1f31`, last changed 2026-12-15).
- Explicitly **not covered**: RH for symmetric powers of elliptic curves (claimed in the
  paper, not formalized); ζ-RH and Dirichlet GRH are separate verifications (Nov 2026
  page; ERH page Dec 12 at commit `0a7d702b`), not part of this run.

## What we verified ourselves (this session)

1. **The page**: fetched in full, twice (markdown + text), content identical. All 48
   check rows, timestamps, hashes, and the record/recheck record links are present in
   the fetched text.
2. **The pinned commit's challenge file**: raw-fetched
   `openai/math@25d68c071b48.../lean/ComparatorChallenges/BSD.lean` and compared with
   the page's quotation: **verbatim match** (definitions `HasMeromorphicContinuation`,
   `WeakBSD`, theorem `weakBSD : NumberField.WeakBSD E := by sorry` — `sorry` is the
   normal comparator-spec placeholder, as already established in this lane).
   Header "This file was modified" matches the page's account (Formal Conjectures
   origin, stripped to Mathlib-only imports).
3. **NOT verified by us**: the solution exports themselves. Downloading/rechecking the
   9.33 GB BSD export requires the Lean v4.36 toolchain and hours of kernel time; we
   have not done it. The page's design (self-contained exports + comparator configs +
   full machine record) exists precisely so any third party can do this; Sutherland's
   team ran it twice on isolated machines. We record the exports as
   *attested-and-hash-published by the verifier*, not *independently rechecked by us*.

## Status of the previously-pending external claims

| Claim | Before | Now |
|---|---|---|
| openai/math commit `25d68c071b48` contains the proofs | pending verification | **challenge file at commit verified verbatim**; proof bodies = exports, verifier-attested |
| Sutherland verification of the package | pending | **primary artifact fetched and read in full; 48/48 twice** |
| December-2026 BSD-related Lean results | pending | **resolvable as stated above, citing the page** |

The standing rule "external claims = pending primary-artifact verification; never cited
as established" is **discharged for these items**: they may now be cited, with the
Sutherland page as the citation, with the export-recheck layer honestly labeled as
verifier-run rather than ours.

## Effect on this lane's claims — none, by design

- **Weak BSD over Q is the rank part only.** The BSD *formula* (leading term: regulator,
  torsion, Tamagawa, real period, Ш order) over Q is **not** covered by the external
  package — only over function fields. So "full BSD over Q" is not established by this;
  the page itself says the statement is "the rank part of BSD ... together with the
  meromorphic continuation".
- Our local computational results (family Ш[3]=0 via descent, certifications, torsors,
  exact rank certificates) are **unconditional and independent** of all of this; none
  of their hypotheses or conclusions change.
- Our scope rules are untouched: analytic Ш data in our computations stays
  BSD-conditional (it is a computation input, not a theorem we import); no #Sha
  cardinality claims are made anywhere in our artifacts; the finiteness-of-Ш theorem
  is external context, not something our ledger depends on.
- The frontier-table line "F3 two bare Lean files (no EC/Galois/Selmer formalization)"
  remains correct *for our repository*; the external package is a separate, verified
  artifact. Our own Lean files (E5Certificate/E5FiniteCertificate/E5Unit3, bare core,
  finite arithmetic) remain self-contained and do not depend on Mathlib or on this.
- Memo 36 (reviewer summary) and the frontier table need the one-line update that the
  external landscape now includes the verified weak-BSD/SH-finiteness package — offered
  to the owner, not yet applied.

## Citation (as the page requests)

Andrew V. Sutherland, *Verification files for Lean proofs of the weak Birch and
Swinnerton-Dyer conjecture and related results*, Massachusetts Institute of Technology,
19 December 2026, <https://math.mit.edu/~drew/openai-bsd/>.
(The checks were run with Claude Code; supported in part by the Renaissance Philanthropy
AI for Math Fund and the DARPA expMath program.)

BSD over Q in the full-formula sense: still OPEN in the mathematical community's sense;
weak BSD (rank = order) + elliptic RH + Ш-finiteness: externally proven in Lean and
verifier-checked. Our lane's local BSD-conditional statements remain unchanged.
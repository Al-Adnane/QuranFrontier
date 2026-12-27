# E5 Lean certificate, advanced (2026-12-27)

BSD remains OPEN. This is a formal artifact about finite linear-algebra facts on stored local data. It does not prove Sha(E5)[3] = 0, BSD, or any finiteness of Sha.

## Boundary (also in each Lean file header)
Formalized (kernel-checked): finite facts about (i) lists copied verbatim from stored JSON (SHA-256 in `lean/E5LocalData.lean` header), (ii) explicit finite subsets/subspaces of F_3^n, (iii) the ring Z[w]/9. NOT formalized: elliptic curves, Q_p, Kummer maps, Galois cohomology, Selmer groups as cohomological objects, the exact sequences over Q, local Tate duality, correctness of the point sampling behind the stored local images. The bridge to Sha(E)[phi] = 0 is a documented interface: `DescentInterface` in `E5LocalTheorems.lean` is an explicit hypothesis, and `conditional_on_interface` is arithmetic on naturals under that hypothesis.

## Builds (logs: build_and_axioms.log, mathlib_build.log, mathlib_axioms.log)
1. Existing files, `lean` directly: `E5Certificate.lean`, `E5FiniteCertificate.lean` compile, exit 0, no output. They state: (E5Certificate) dimension squeeze arithmetic, 2+1 = 2+1, the four stored local triples satisfy dim W_phi + dim W_phihat = dim H^1, and family count sums 3827; (E5FiniteCertificate) skew-form orthogonality/annihilator at p=7,19 on hard-coded vectors and the same squeeze. No sorry, no own axioms, no native_decide.
2. `lean/` (core Lean 4.34.1, no Mathlib; new `lakefile.toml`, `lean-toolchain`): `lake build` succeeded, 7 jobs, from clean. Files: E5Certificate, E5FiniteCertificate (untouched), E5LocalData (generated), E5Unit3, E5LocalTheorems. `grep sorry` finds only the word in two old header comments. Proofs use `decide` / `decide +kernel` (kernel evaluation, no `Lean.ofReduceBool`).
3. `lean_mathlib/` (Lean 4.36.0, Mathlib v4.36.0 commit fc4f59e5...): `lake build` succeeded (3252 jobs). `E5MathlibLinAlg.lean`, no sorry.

## Axioms (`#print axioms`)
Core files: all `decide`-style theorems depend on no axioms or only `propext`; theorems using `omega`/`simp` (squeeze, conditional_on_interface, e5_squeeze_arithmetic) use `propext, Classical.choice, Quot.sound`. Mathlib file: all use `propext, Classical.choice, Quot.sound` (standard). No `sorryAx`, no `Lean.ofReduceBool`. Full lists in the logs.

## Theorems, in plain words
Core, `E5Unit3.lean` (Z[w]/9 = Z[w]/pi^4, pairs (a,b) mod 9): the principal units U1 (a+b = 1 mod 3) number 27; U1 is closed, associative, commutative, has identity and inverses; the script's table from generators (2,8),(1,6),(7,3) is exactly U1; every element cubes to 1 (U1/U4 is an F_3-space of dimension 3); N(a,b)=a^2-ab+b^2 is multiplicative mod 9 on U1; its image is {1,4,7} (size 3) and its kernel has 9 elements.
Core, `E5LocalTheorems.lean`: the stored F_3 row bases have span sizes 3^dim matching the stored direct dims; stored duality sums dim W_phi + dim W_phihat = dim H^1 at p=2,3,7,19; stored alpha-images are consistent with the stored local span counts; at p=7,19 W_phihat equals the perp of W_phi under the skew form (the form is an assumed model, not derived); Sel^phihat, defined as the elements of F_3^4 = Q_S*/cubes whose restriction at each p in S lies in the stored alpha-image span, has exactly 3 elements, equals the span of the stored basis [0,0,1,0] (the class of 7) and is closed under addition; excess identity 2+1-(2+1)=0 on stored numbers; Selmer-ratio bookkeeping sum c_v + c_inf = 0, plus torsion exponent 1 gives dim Sel^phi - dim Sel^phihat = 1.
Mathlib, `E5MathlibLinAlg.lean`: genuine `Module.finrank` over `ZMod 3`: the spans of the stored bases have finrank 1,1,1,1,1,2 (p2 phi; p3 phi, hat; p7 phi, hat; p19 phi); local duality sums by rank; `sel_solution_set_is_subspace`: for every e in (ZMod 3)^4 the local conditions hold iff e lies in `Submodule.span` of [0,0,1,0], and `rank_sel`: that subspace has finrank 1; `excess_zero`: 2 + finrank + ... = (2+1)+0.

## Honest caveats found while reading the sources
- dim Sel^phi = 2, rank = 2, E'(Q)/phi E(Q) of dimension 2 are STORED inputs; Sel^phi is not recomputed in Lean (needs the K = Q(zeta_3) side).
- The p=3 "annihilator of W_phi has dim 3 = h-1" claim in the F2 summary is NOT backed: `f2_p3_certificate.py` only prints that text and computes no annihilator; `e5_local_tate_f2_status_2026-12-27.md` states the standard dot pairing fails in the stored coordinates (spans at p=2,3 live in different coordinate spaces: h_phi_space 2/4 vs direct dim H^1 = 1/2). Lean proves only the U1/U4 table facts above.
- The norm values quoted in the coordinator summary (N((1,8))=57, which would not be a unit) do not match the script's actual table: (1,8) is not in U1; actual keys begin (1,0),(7,3),(4,6),(1,6),(7,0).
- Local conditions in `sel_solution_set_is_subspace` encode the stored images in coordinates chosen here (valuation + cube class); the conditions are non-linear formulas whose solution set is proved to be a subspace; linearity of the underlying restriction maps is not formalized. c_inf = -1 comes from e5_selmer_review_2026-12-27.md, not JSON.
- Local image completeness at each p rests on point sampling in PARI/Python (not formalized).

## Files
lean/: lakefile.toml, lean-toolchain, E5LocalData.lean (generated), E5Unit3.lean, E5LocalTheorems.lean, E5AxiomsCheck.lean. lean_mathlib/: lakefile.toml, lean-toolchain, lake-manifest.json, E5Smoke.lean, E5MathlibLinAlg.lean, E5MathlibAxiomsCheck.lean. Generator: gen_e5_local_data.py (here). Downloads: DOWNLOADS.md.

import Lake
open Lake DSL

/-- CQRF frontier math: reproducible Lake build, core Lean 4 only (see lean-toolchain).
    All proofs live in `research/math/formal/` and compile under one `lake build`. -/
package cqrf_frontier where
  version := v!"5.0.0"

/-- Frontier mathematics: pure Lean 4, no Mathlib, no axioms, no `sorry`.
    Covers the frontier scaffold (`Sigma28Letter`, `GapLaw`, …) and the CQRF
    decidable kernel (`DeckKernel`, `Sigma28Image`). -/
@[default_target]
lean_lib CQRFMath where
  srcDir := "research/math/formal"
  roots := #[`Sigma28Letter, `TopBoundary, `R3Small, `Epistemic, `GapLaw,
             `DeckKernel, `Sigma28Image, `BehrendLemma, `OpenProblems, `CoreModel]

/-- The Qurʾān model: every proof and every world its results rest on, for each sura entered.
    Generated from the model's data by `python -m research.cqrf.ml.certify`. -/
@[default_target]
lean_lib QuranModel where
  srcDir := "research/cqrf/qmath/lean"
  roots := #[`QuranKernel, `QuranProofs, `QuranWorlds1, `QuranWorlds2, `QuranWorlds3, `QuranWorlds4,
             `QuranBaqarah]

import Lake
open Lake DSL

/-- CQRF frontier math: reproducible Lake build, core Lean 4 only (see lean-toolchain).
    Build with: lake build -/
package cqrf_frontier where
  version := v!"5.0.0"
  srcDir := "research/science/mathsuite/lean"

@[default_target]
lean_lib CQRFLeanScaffold where
  roots := #[`Sigma28Letter, `TopBoundary, `R3Small, `Epistemic, `GapLaw]

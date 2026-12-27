# CORRECTION — sha3_n201042_descent.json (2026-12-27, reconciliation memo 27)

The JSON is kept **unmodified** (digest preserved). The following fields are WITHDRAWN per
`research_notes/bsd_10_agents/27_reconcile_201042_descent.md`:

- **`quotients.*`** — computed in an UNSATURATED E₂(Q) basis (the `ellrank` generators have
  saturation index 3: 3·Sv2 ∈ ⟨Sv⟩, |det| = 9, factors (1,3,3)). True quotients in a saturated
  basis: E₂(Q)/φE(Q) ≅ (Z/3)² and E(Q)/φ̂E₂(Q) ≅ (Z/3)² — dims (2,2), sum = r+1 = 4 ✓.
- **`dim_sel_*_lower_bound`** — the withdrawn bounds (dim Sel^φ̂ ≥ 3, dim Sel^φ ≥ 1) are
  corrected to (≥ 2, ≥ 2).
- **`alpha_analysis.*`** — withdrawn: "α = [y−10x+363] is not the descent map / its dim-2 box
  contradicts the bound 3 / recorded INVALID" is wrong. With dim E/φ̂E₂ = 2 = dim im α, the
  dimension coincidence forces ker α = φ̂E₂(Q): α **is** a valid φ̂-descent map (the same
  E5-style construction works here, as it did for 308691b1).

**Unaffected:** the L'''≠0 certification (two independent Arb balls, n201042 receipts),
torsion/rank/Tamagawa data, and the local c_v(φ) values — c₁₇(φ) = 1/3 was independently
confirmed in memo 27 (17 ≡ 2 mod 3, #μ₃(Q₁₇) = 1). Side 1's descent numbers
(dims (2,2), Cassels ratio exponent 0, excess 0, Ш[3]=0) are confirmed.

**General lesson (memo 27 §8):** always saturate the Mordell–Weil basis (`ellsaturation`)
before expressing an isogeny image as a coordinate matrix; an unsaturated basis of index k
scales the quotient order by k and can invert a Selmer lower bound.
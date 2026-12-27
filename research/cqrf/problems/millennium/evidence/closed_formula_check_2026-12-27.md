# Closed-form L''' cross-check (2026-12-27)

Status: **secondary cross-check, not a certification.** Certificates remain
`certified_lderiv` G4/H1 contour enclosures.

Scripts copied to `tooling/mw_saturation/l3gen.py` / `l3.py` (from the scratchpad).

## Corrected formula (measure dy; earlier dy/y version rejected)

For E3 / N=88024, `L'''(E,1) = 2λ Σ a_n J_3(λ n)` (mpmath, 30 digits, M=10⁴):

- value: `45.87613643947683681021216` (matches certified `45.8761364…`);
- L'(1) zero test: `Σ a_n J_1(λ n) = 1.46e-29`, H-term contributes `1.7e-29`;
- tail bound: `4.82e-74` at M=8700, `5.62e-86` at M=10⁴; partial sums agree to <1e-30;
- runtime ~100 s per curve.

37a1 convention check: `L'(1)=2Σ a_n/n E1(λ n)`, M=600, `0.305999773834…` (10 digits).

Earlier error fixed: quadrature for K₂ lacked `e^{-x}` (gave 45.73); series/quadrature
cross-check at x=1,2 now agrees to 17 digits. The derivation/tail still need
rigorous Arb evaluation + reviewer before citing as certified; not needed to
certify L''' (contour G4/H1 already does).

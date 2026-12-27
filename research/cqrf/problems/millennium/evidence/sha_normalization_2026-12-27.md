# BSD quotient normalization memo (2026-12-27)

Produced by `tooling/sha_normalization.py` → `evidence/sha_normalization.json`
(digest `68ea8d23…`). Numerical only; no `#Sha` claim.

## Formula and Ω convention

\[
Q(E)=\frac{L^{(r)}(E,1)/r!}{|E(\mathbb Q)_{\rm tors}|^2/(\Omega_E\,\mathrm{Reg}(E)\prod_p c_p)}
\]

Equivalently \(Q=L^{(r)}(1)/r!\cdot t^2/(\Omega_E \mathrm{Reg}\prod c_p)\).
For the Néron differential, \(\Omega_E\) is the real period:
- if a period in the basis is purely real, use its absolute value;
- if the basis is a complex-conjugate pair, use \(2|\operatorname{Re}\omega_1|\);
- if \(\Delta>0\) (two real components), multiply by 2 (full real locus).

## Anchor checks

| curve | rank | torsion | Ω | quotient Q |
|---|---:|---:|---:|---:|
| 11a1 (known #Sha=1) | 0 | 5 | 1.2692093… | **1.000…** |
| 571a1 (known #Sha=4) | 0 | 1 | 0.4323412… | **4.000…** |
| 5077a1 | 3 | 1 | 4.1516879… | **1.000…** |
| N=201042 | 3 | 3 | 1.5137513… | **1.000…** |
| N=308691 | 3 | 3 | 0.9343036… | **1.000…** |

The earlier unresolved second-batch floats (`12.000…`, etc.) are explained by the
period convention: Δ>0 curves need the factor 2, and conjugate-pair periods need
\(2\operatorname{Re}\omega\). With the convention pinned by 11a1/571a1, the three
rank-3 curves give quotient 1 (numerical; not a proof of #Sha=1).

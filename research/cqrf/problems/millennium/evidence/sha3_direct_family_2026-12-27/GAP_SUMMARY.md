# Certificate gap: direct Sel^phi descent vs Cassels-ratio pipeline

Joined curves: **3827** | mismatches: **0** | errors: **0** |
incomplete: **0** | duality-complete at every prime of every curve: **True** |
excess_direct = 0 everywhere: **True**

Direct-method wall time: total 14456.3 s, median 3.52 s/curve, max 16.42 s.

## Trust-inventory delta (the actual gap)

**Eliminated by the direct method:** Cassels ratio (paywalled original; bridged citation); Schaefer lemma (cited); Tamagawa numbers + u-scaling bookkeeping at p=3.
**Added by the direct method:** local Tate duality annihilator theorem (one cited standard theorem).
**Unchanged:** rank + generators from tables (machine-bounded); PARI/GP for elliptic-curve arithmetic (ellisogeny, ellordinate, elldivpol); Velu model construction.

The ratio method's completeness chain cites Cassels (paywalled original) + Schaefer + Tamagawa scaling;
the direct method replaces all three with ONE cited theorem (local Tate duality annihilators) plus a
machine-checked per-prime dimension sum (duality_sum_ok). Rank+generators remain machine-bounded in both.

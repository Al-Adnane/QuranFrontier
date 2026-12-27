> Restored 2026-12-27 from the quarantine folder after the "fabricated" finding was refuted (`sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`). Caveat: mwrank saturation is a numerical (floating-point) check, not an interval certificate; M1 in the certified sense remains open.

# M1 cross-check: mwrank full saturation for E1–E4 (2026-12-27)

Sage 10.9 `EllipticCurve.saturation(points, max_prime=-1)` (mwrank's saturation with its own computed index bound), applied to our generators. Files: `sage_crosscheck_2026-12-27/`.

| curve | generators | mwrank index | regulator (mwrank) | rank (mwrank) |
|---|---|---|---|---|
| E1 | (-4,1),(-2,5),(0,1) | 1 | 0.930956925911069 | 3 |
| E2 | (-3,4),(-1,4),(0,2) | 1 | 1.36070046706515 | 3 |
| E3 | (0,1),(1,4),(4,11) | 1 | 1.98163842702495 | 3 |
| E4 | (1,6),(3,10),(28,150) | 1 | 4.56655003492058 | 3 |

Reading: an independent implementation (mwrank, Cremona–Prickett–Siksek style bound) agrees that our bases are saturated, with the same regulators as PARI and as Cremona's tables. mwrank also uses floating-point heights, so this is agreement of two machine computations, not an interval certificate. M1 stays a reproduction, now cross-checked; the candidate's Müller–Stumpe constants remain unverified.

# E5 Cassels–Tate residual ledger entry (conditional; 2026-12-27)

Status: conditional ledger entry only. **BSD remains OPEN; Sha finiteness is not proved.**
This note records the sharp residual constraint under explicit hypotheses; it is not a
computation and not an unconditional statement about `#Sha(E5)`.

## Known audited vanishing

| prime | statement | provenance | status |
|---:|---|---|---|
| 2 | `Sha(E5)[2] = 0` | PARI/GP 2.19.1 `ellrank(ellinit([-7,0,7,0,0])) = [2,2,0,...]`; `s=0`; with `r1=r2=2`, `Sha[2]=0` and hence `Sha[2^inf]=0` | machine-bounded, conditional on PARI 2-descent |
| 3 | `Sha(E5)[3] = 0` | direct Selmer record `1862a1` in `evidence/sha3_direct_selmer_full_2026-12-27/results.jsonl`: `dim Sel^phi=2`, `dim Sel^phihat=1`, excess 0, complete true; local certificate `evidence/e5_direct_local_certificate_2026-12-27.md` | machine-bounded, conditional on PARI/Galois-cohomology implementation, local Tate-duality identity, rank/generator inputs |
| p >= 5 | not audited | no `Sha[5]`, `Sha[7]`, `Sha[11]`, ... computation in the archived pipeline | absent |

Thus the audited bound is **B = 3** (the two primes 2 and 3), not B = 7 or B = 11.

## Conditional residual

Assume:
1. `Sha(E5/Q)` is finite; and
2. the Cassels–Tate pairing is nondegenerate on the finite group `Sha(E5/Q)` (so its
   order is a perfect square; alternating pairing for odd p and the standard 2-primary
   statement).

Then, because no prime <= 3 divides `#Sha(E5)`,

\[
\#\Sha(E_5/\Q)\in\{1\}\cup\{n^2:\ n>1,\ \gcd(n,6)=1\}
=\{1,\,25,\,49,\,121,\,169,\,289,\,361,\,529,\ldots\}.
\]

The minimum non-1 element is `25 = 5^2`, not `16` or `36`.

## Correction to the earlier B formula

If one later audits all primes `p <= B` and proves `Sha[p]=0`, the minimum non-1 order is
`q^2` where `q` is the smallest prime greater than `B`, not `(B+1)^2`:
- `B=3` -> `q=5`, minimum `25`;
- `B=7` -> `q=11`, minimum `121` (not 64);
- `B=11` -> `q=13`, minimum `169` (not 144).
More generally the residual is `{n^2 : n>1, all prime factors of n > B}`.

## What would make this unconditional

1. A proof of finiteness of `Sha(E5/Q)` or at least of its relevant primary parts.
2. Audits of `Sha[p]` for every prime `p <= B` one wishes to use; currently only p=2,3.
3. A non-heuristic proof of local completeness (the direct certificate is
   machine-bounded) and exact rank/saturation certificates.

The cell is therefore **CONDITIONAL / ledger entry**, not PROVED and not a `#Sha` claim.

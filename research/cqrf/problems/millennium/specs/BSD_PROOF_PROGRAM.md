# BSD proof-program ledger (Track T)

Date: 2026-12-26
Status: reference ledger; document only; no code, no receipts.
Purpose: separate what is actually proved about BSD, under which hypotheses, from what is open.
BSD remains `OPEN`. This ledger does not assert a solution and cannot be upgraded by any
finite computation.

## Statement (Birch and Swinnerton-Dyer, case E/ℚ)

For an elliptic curve E over ℚ, with L-function L(E, s) (entire by modularity), let
r = ord_{s=1} L(E, s). BSD says:

1. **Rank part.** r = rank_ℤ E(ℚ).
2. **Order formula.** lim_{s→1} L(E, s) / (s − 1)^r = |Ш(E/ℚ)| · Reg(E/ℚ) · ∏_p c_p / |E(ℚ)_tors|².

`Ш(E/ℚ)` (Tate–Shafarevich group), `Reg` (regulator of a basis of E(ℚ)/tors), `c_p`
(Tamagawa numbers). Only the case over ℚ is considered here; the conjecture extends to
number fields.

## Known results (what is proved, and under what hypotheses)

| # | Result | What it gives | Hypotheses / limits | Source (author, year) |
|---|---|---|---|---|
| T1 | Modularity of elliptic curves over ℚ | L(E,s) is entire, functional equation s ↔ 2−s | none for E/ℚ | Wiles 1995; Taylor–Wiles 1995; Breuil–Conrad–Diamond–Taylor 2001 |
| T2 | Gross–Zagier formula | L′(E,1) ≠ 0 ⇒ a Heegner point has infinite order; height formula relates L′(E,1) to its height | imaginary quadratic K satisfying the Heegner hypothesis | Gross–Zagier 1986 |
| T3 | Kolyvagin's Euler system | If ord_{s=1} L(E,s) ≤ 1, then rank E(ℚ) = ord and Ш(E/ℚ) is finite | analytic rank ≤ 1 only | Kolyvagin 1988 |
| T4 | p-parts of the BSD order formula | p-part of the BSD order formula (and finiteness of p-primary Ш) | analytic rank ≤ 1; conditions on the prime p (e.g. good ordinary) and the residual representation | Kolyvagin systems; Kato 2004; later refinements |
| T5 | CM elliptic curves | p-parts of BSD (rank 0; and analytic rank 0 or 1) | E has complex multiplication; good ordinary p; conditions | Coates–Wiles 1977; Rubin 1991 |
| T6 | p-adic BSD | p-adic L-function has the predicted order of vanishing; Iwasawa invariants; exceptional-zero interpolation | p-adic analogues; conditions | Mazur–Tate–Teitelbaum 1986; Greenberg; Rubin |
| T7 | Iwasawa main conjecture for GL₂ | main conjecture ⇒ p-part of BSD under conditions | irreducibility / non-exceptional conditions | Skinner–Urban 2014; Mazur–Rubin (CM) |
| T8 | Cassels–Tate pairing | If Ш(E/ℚ) is finite its order is a perfect square; non-square quotients cannot be Ш | finiteness of Ш assumed (or known via T3) | Cassels 1962/1964 |
| T9 | Parity (root number) | parity of rank predicted by root number w(E) = (−1)^rank | p-parity theorems under hypotheses; full parity separate | Dokchitser–Dokchitser; Nekovǎr |
| T10 | Descent / Selmer bounds | upper bounds on rank; generators up to index | fixed p; does not prove equality in general; saturation of generators is a finite computation | standard descent; PARI `ellsaturation` |

Notes.
- T3 does **not** give the full order formula for all rank 0/1 curves. T4–T7 give p-parts /
  full formula only under explicit hypotheses; the "all primes at once, no conditions"
  statement is not proved in general.
- No row proves rank equality for analytic rank ≥ 2.
- A finite survey (e.g. |a|,|b| ≤ R) checks a finite set of curves; it is not evidence for
  the universal statement. The exported boundary of what may be claimed from a bounded
  survey is `#Sha_pred` — a prediction under BSD, never a computation of Ш.

## Open core

1. **Rank ≥ 2.** No general rank = ord_{s=1} L result (no Gross–Zagier/Kolyvagin analogue
   beyond analytic rank 1).
2. **Exact Ш and its finiteness** in general (and the exact order formula for rank ≥ 2).
3. **Full leading-coefficient formula** for analytic rank ≤ 1 without conditions on p.
4. **p-adic BSD at exceptional zeros** and non-ordinary primes in generality.
5. **Full Iwasawa main conjecture** without hypotheses.
6. **Effective generators / index** of E(ℚ)/tors for general rank (saturation is finite per
   curve, not uniform).
7. **Average rank / distribution** (Goldfeld-type) — separate open circle of problems.

## What finite computation can and cannot do (Track V boundary)

Can: check `L(E,1)`, `L′(E,1)/1!` numerically with stated thresholds; count points and compute
`a_p` for small p; descent bounds; saturation of returned points; root numbers; Tamagawa
products; real periods as Arb enclosures; compare to Cremona/LMFDB tables; p-adic L-values.

Cannot: prove rank equality for any curve-of-analytic-rank ≥ 2 family; prove |Ш| order;
replace Euler-system / Iwasawa input; establish any universal statement.

## Reading entry points (proof-program)

- Wiles (1995), Taylor–Wiles (1995), Breuil–Conrad–Diamond–Taylor (2001) — modularity.
- Gross–Zagier (1986), Kolyvagin (1988), Kato (2004) — rank ≤ 1, Euler systems.
- Coates–Wiles (1977), Rubin (1991) — CM, Iwasawa.
- Mazur–Tate–Teitelbaum (1986) — p-adic BSD.
- Skinner–Urban (2014) — GL₂ main conjecture.
- Cassels (1962/1964) — Cassels–Tate pairing / square order of finite Ш.
- Dokchitser–Dokchitser, Nekovǎr — parity theorems.

Citations are given by author and year for orientation; consult the papers for exact
hypotheses before relying on any row.

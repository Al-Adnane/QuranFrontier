# New attack directions for the two open BSD problems (2026-12-27)

Research-directions memo. The two problems are **OPEN**; nothing here closes them.
Grounded in the sprint's existing tooling and the agents currently running. BSD remains
OPEN; no `#Sha` cardinality claims.

## The two open problems, and their dependency

1. **`Ш(E/Q)` finiteness at analytic rank ≥ 2.** Kolyvagin (1988/90) gives finiteness +
   the order formula for analytic rank ≤ 1 via a Heegner-point Euler system. At rank ≥ 2
   no Euler system is known; the Kolyvagin machinery does not extend. This is the deeper bar.
2. **The BSD order formula at rank 3.** `L'''(E,1)/3! = Ω·Reg·∏c_p·|Ш|/|tors|²` is a theorem
   only for r = 0, 1 (Gross–Zagier + Kolyvagin). At r ≥ 2 it is the conjecture.

**(2) requires `|Ш|`, hence (1).** You cannot get the order formula at rank 3 without
cracking `Ш` finiteness/computation at rank ≥ 2 first.

## What the sprint has established (prerequisites, NOT the open problems)

- **Rank part of BSD at rank 3: PROVED (machine-bounded) for E1–E4** — `ord L = rank = 3`
  (certified `L'''≠0` + w=−1 + `ellrank` + GZK). G4/H1 locked; do not reopen.
- **E1–E4:** `Ш[2^∞]=0`; exact MW basis/regulator is a **candidate** pending rigorous Arb
  height constants (E2 margin 1.96) — the `mw_saturation/` suite is building this.
- **E5 (rank 2):** `Sel^{φ̂}` dim 1, `Sel^φ` dim 2, `Sel_3` dim 3, `Ш[3]=0` — review verdict
  ACCEPT-WITH-CAVEATS (memo 11); grid cell **CONDITIONAL** (the local-image-completeness
  lemma is hand-argued, not machine-verified).
- **Second batch (N=201042, N=308691, N=5077):** rank 3; N=201042/308691 have rational
  3-isogeny + torsion Z/3; BSD quotient Q = 1.000 **numerically** under the corrected Ω
  (`sha_normalization.py`: c_∞=2 for Δ>0, anchors 5077a1/N201042; 11a1/571a1 are Δ<0).
  No `#Sha` claim.
- **Parity (Cassels):** if `Ш[3]` finite, `dim_F3 Ш[3]` even and `#Ш[3]` a square.

## Problem 1 — `Ш` finiteness at rank ≥ 2: new ideas

### Idea 1 — Isogeny-factored Kolyvagin system (3-part). [tractable; builds on running φ-descent]
Kolyvagin's rank-≤1 finiteness uses a Heegner-point **Euler system**. At rank ≥ 2 none is
known. **Blewitt–Herbeli–Rubin Kolyvagin systems are strictly weaker** — a compatible family
of cohomology classes that bounds `Ш[p^∞]` *without* a full Euler system. New idea: for the
rank-3 curves with a rational 3-isogeny (N=201042, N=308691), promote the φ-descent classes
(the rational points P₁,P₂ pushed through φ, together with `Sel^φ`/`Sel^{φ̂}`) to a
**3-primary Kolyvagin system** using the isogeny's derivative structure. If the distribution
relations hold, `Ш[3^∞]` is bounded — a finiteness statement at the 3-part for a rank-≥2
curve, via an isogeny rather than Heegner points. *Close step:* verify the Kolyvagin
distribution relations for the φ-descent classes. *Dependency:* the φ-descent agents'
`Sel^φ`/`Sel^{φ̂}` output. *Why it's new:* rank-≥2 Kolyvagin-system construction from
isogeny-descent data is not in the literature for these curves.

### Idea 2 — Iwasawa μ=0 + IMC via an isogeny-factored / EDS p-adic L. [hard; tool-blocked; novel bypass]
If `μ(Ш(E/Q_∞)[p])=0` and the Iwasawa main conjecture hold, the control theorem gives
`Ш(E/Q)[p]` finite. The p-adic L is **blocked in PARI** (`msinit` overflows for N≳25000;
agent 1). New bypass: E has a rational 3-isogeny φ:E→E′, so `L_p(E)` and `L_p(E′)` are
congruent (isogeny invariance up to Tamagawa factors), and a p-adic L can sometimes be built
from the **formal-group logarithm / elliptic divisibility sequence** without modular symbols.
Compute μ, λ at p=3 (or 5) for N=201042/308691 by this route; verify μ=0 + IMC → conditional
`Ш[p^∞]` finiteness. *Close step:* an EDS/formal-group p-adic L computation that bypasses
`msinit`. *Tractability:* hard; if blocked, map the exact obstruction and the Sage/Magma route.

### Idea 3 — honest ceiling.
Ideas 1–2 attack the 3-part (or p-part) for *specific* curves. **Unconditional finiteness of
`Ш` (all primes) at rank ≥ 2 for a general curve remains open** and needs a new Euler system
or Iwasawa advance beyond Kolyvagin. Not closable by computation.

## Problem 2 — order formula at rank 3: new ideas

### Idea 4 — the synthesis triangle → conditional order formula with |Ш|=1. [tractable; depends on running agents]
For N=201042/308691 (rank 3, rational 3-isogeny), assemble:
(i) `Ш[3]=0` via φ-descent (agents A-201042/A-308691 running);
(ii) exact `Reg` via global saturation (`mw_saturation/`, agent S);
(iii) certified `L'''≠0` (analytic rank 3);
(iv) Q = `L'''/3!·t²/(Ω·Reg·∏c_p)` = 1.000 numerically (`sha_normalization.py`, corrected Ω);
(v) parity (Cassels): `dim_F3 Ш[3]` even.
If `Ш[3]=0` and parity + Q=1 force `|Ш|=1` (trivial at 3, other primes controlled), the order
formula holds with `|Ш|=1` — **numerically (Q=1) and as a CONDITIONAL theorem** (given the
p-adic BSD, Track-T H2). *Close step:* prove `Ш[3]=0` + exact Reg + assemble. This is the
realistic "get close": a conditional, numerically-verified order formula for specific rank-3
curves — not a general proof. *Dependency:* the φ-descent + saturation agents.

### Idea 5 — isogeny-factored p-adic L third derivative → numerical p-adic BSD. [hard; same bypass as Idea 2]
The order formula follows from p-adic BSD (Bloch–Kato) + complex BSD. Computing `L_p`'s third
derivative via the Idea-2 bypass, against the certified complex `L'''` + a p-adic regulator
(formal-group height pairing), would **numerically verify p-adic BSD at rank 3** — turning
Track-T's H2 from conjectural into "numerically verified for this curve." *Tractability:*
hard/blocked; the bypass is the only PARI-side hope.

### Idea 6 — higher Gross–Zagier via Beilinson–Flach / triple product. [pure theory; very hard]
At rank 1, GZ: `L'(1)=height(Heegner point)`. At rank 3, a conjectural **triple diagonal
cycle / Beilinson–Flach height pairing** on E×E×E might give `L'''(1)` (Zhang's triple-product
/ higher diagonal cycles). If the heights are computable from the MW basis + height matrix
(`mw_inputs.py`, `mw_saturation/`), this could yield the order formula. *Close step:* formulate
+ test a higher-GZ against the certified `L'''` for E1–E4. *Tractability:* very hard, theory.

### Idea 7 — honest ceiling.
Even with `Ш[3]=0`, exact Reg, certified `L'''`, and Q=1, **proving the identity is BSD at
rank ≥ 2.** Numerical Q=1 + conditional theorems are the strongest available results; a proof
needs Idea 2/5/6-level theory.

## Dispatch plan (dependency-aware)

- **Idea 4 (synthesis) + Idea 1 (Kolyvagin):** dispatch the moment the φ-descent
  (A-201042, A-308691) and saturation (S) agents land — they produce the inputs. These are the
  realistic "get close" moves.
- **Idea 2/5 (isogeny-factored p-adic L):** independent of the running agents; can fire now as
  an attempt-or-map-obstruction agent, but likely tool-blocked (`msinit`) — low expected value
  while 3 agents run on a shared 8.6 GB box.
- **Idea 6 (higher GZ):** a bounded theory sprint, not a computation.

## What would actually close them

- **Problem 1:** a new Euler system or Iwasawa advance beyond Kolyvagin. Open research.
- **Problem 2:** Problem 1 + `|Ш|` + a proof of the leading-term identity (= BSD at rank ≥ 2).
  Blocked by Problem 1.

The sprint's toolchain establishes rank equality (done), saturation (in progress), partial
`Ш[3]` (in progress), and numerical order-formula evidence (Q=1, done). Neither open problem
is closable by these means; the ideas above are the strongest available attacks, and Idea 4 is
the one that can produce a concrete new conditional result from work already underway.

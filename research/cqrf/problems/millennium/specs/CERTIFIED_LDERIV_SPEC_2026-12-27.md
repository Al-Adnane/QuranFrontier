# Certified nonvanishing of L'''(E,1): specification and gates

Date: 2026-12-27
Status: DRAFT FOR OWNER APPROVAL. Writing this document certifies nothing. No agent has been launched.
Scope: four rank-3 curves from the radius-20 box. BSD stays OPEN.

## 0. What this would establish, and what it would not

If all gates pass for a curve E, the record states:

> `L'''(E,1) ≠ 0` for E in the list, with the tail and aliasing error bounds recorded.

Together with the root number and the Gross–Zagier–Kolyvagin argument (§2), this gives analytic rank 3 for that curve.

It does not establish:
- BSD, or the order formula (`#Ш`, `Reg`, `∏c_p`) for any curve.
- Finiteness of `Ш` for rank ≥ 2.
- Anything about curves outside the four-curve list.

The 2-Selmer rank 3 used in §2 comes from PARI `ellrank` (machine-bounded, per `BSD_CYCLE1_2026-12-26.md`). It is not a Lean proof and not an independent 2-descent.

## 1. Measured now (not certified)

Checked in this session with PARI/GP 2.19.1 at 60-digit precision. Scripts in the scratchpad; the numbers are reproducible from `lfun`.

| N | Curve | `ellrootno` | `L(1)`, `L'(1)`, `L''(1)` | `L'''(1)` (lfun) | `ellanalyticrank` 2nd value |
|---|---|---|---|---|---|
| 65428 | y² = x³ − 16x + 1 | −1 | ~1e−80 to 1e−96 | 44.1789 | 44.1789 (same) |
| 66848 | y² = x³ − 13x + 4 | −1 | same pattern | 46.5958 | 46.5958 (same) |
| 88024 | y² = x³ + 14x + 1 | −1 | same pattern | 45.8761 | 45.8761 (same) |
| 274784 | y² = x³ + 19x + 16 | −1 | same pattern | 101.7539 | 101.7539 (same) |

Notes:
- The `ellanalyticrank` second output equals `lfun(L,1,3)` to all digits shown (ratio 1.000…). So PARI returns the raw third derivative here, not `L'''/3!`. Any formula that divides by 3! must say which value it uses (§6, item 2).
- `L(1)`, `L'(1)`, `L''(1)` are at the precision floor. This is consistent with order 3, but is not a proof of it.
- The `1e−51` figure in `bsd_obligation_grid.json` is a deviation of a ratio. It is agreement between runs, not a measurement or an enclosure of `L'''`.

## 2. The chain this supports

1. `ε = ellrootno(E) = −1` (exact, from local data). Functional equation ⇒ analytic order is odd.
2. Certified `L'''(1) ≠ 0` ⇒ order ≤ 3. With step 1, order ∈ {1, 3}.
3. Algebraic rank 3 for E/ℚ from 2-Selmer (machine-bounded) and three independent points.
4. Gross–Zagier + Kolyvagin: order 1 ⇒ algebraic rank 1. Contrapositive with step 3 excludes order 1.
5. Order = 3 = algebraic rank.

Step 2 is the only new computation. Steps 1, 3 and 4 are in place or are theorems.

## 3. Gates (pre-committed; each must pass, in order)

**G0 — Root number.** `ellrootno(E) = −1` for all four curves. **Passed (§1).** If any curve gives `+1`, that curve is removed from the list and the result is `ROOT_NUMBER_POSITIVE`. No other gate for that curve runs.

**G1 — Exact approximate functional equation (AFE) reproduces PARI.**
Define, for weight 2 and conductor N with `Λ(s) = N^{s/2} (2π)^{−s} Γ(s) L(s)`:

$$\Lambda(s)=\sum_{n\ge1}a_n\!\left[\Big(\tfrac{\sqrt N}{2\pi n}\Big)^{s}\Gamma\!\Big(s,\tfrac{2\pi n}{\sqrt N}\Big)+\varepsilon\Big(\tfrac{\sqrt N}{2\pi n}\Big)^{2-s}\Gamma\!\Big(2-s,\tfrac{2\pi n}{\sqrt N}\Big)\right]$$

- Truncated at `n ≤ M` for a stated `M`, evaluated with Arb `acb` ball arithmetic.
- The `a_n` are exact integers. Check them against PARI `ellap` on `n ≤ 10^4`. Mismatch → `REFUTED` for that curve.
- Pass: the AFE value of `L(s)` and of `L'''(1)` (computed by the Cauchy method of G3) agree with PARI `lfun` to at least 40 digits at the four curves.
- Note: the formula above is the standard shape. Its constants must be checked by G1 before anything else runs. If G1 fails, the formula is wrong, not the curve.

**G2 — Proven tail bound.**
- Use `|a_n| ≤ d(n) √n` (Hecke multiplicativity plus `|a_p| ≤ 2√p`). Verify the inequality on `n ≤ 10^4` from G1's data.
- Use `Γ(s,x) ≤ x^{Re s − 1} e^{−x}` for `x` large (state the threshold).
- Give the explicit tail `Σ_{n>M} d(n)√n (log n)^3 e^{−2πn/√N}`, bounded by a finite sum, and record `M`.
- Pass: a tail bound `T_M` with `T_M < 10^{−k}` at the working precision, stated numerically in the receipt.

**G3 — Cauchy contour, certified.**
$$L'''(1)=\frac{3!}{2\pi i}\oint_{|z-1|=r}\frac{L(z)}{(z-1)^4}\,dz$$
- Trapezoid with `N_nodes` on the circle `|z−1| = r`. Each node is an Arb ball from G1.
- Aliasing bound: if `|L(z)| ≤ M_R` for `|z−1| ≤ R` with `R > r`, then
$$\Big|\tilde c_3-c_3\Big|\le\frac{M_R}{R^{3+N_\text{nodes}}}\cdot\frac{1}{1-R^{-N_\text{nodes}}}.$$
- `M_R` must be bounded rigorously (e.g. by the same AFE on the larger circle, with G2's tail). State how.
- Pass: the final ball for `L'''(1)/3!` (or `L'''(1)`, stated) excludes zero.
- Fail: the ball contains zero at the largest precision attempted → `PRECISION_BOUNDED`. Report the ball and the precision. Do not report "analytic rank unprovable".

**G4 — Independent reproduction.**
- Re-run G3 at a different `r`, `R`, `N_nodes`, and working precision. The two balls must overlap and both exclude zero.
- Mismatch → `REFUTED` for that curve, and G3 is wrong.

## 4. Outcomes (fixed enum)

`CERTIFIED_NONVANISHING | PRECISION_BOUNDED | REFUTED | ROOT_NUMBER_POSITIVE | ENVIRONMENT_UNAVAILABLE | STACK_OR_TIME_CAPPED`

`CERTIFIED_NONVANISHING` is only emitted by G4. It is not emitted by any agent's own summary.

## 5. Tooling and environment

- `python-flint 0.9.0` with `acb` is installed under `python3.14` (checked now).
- PARI/GP 2.19.1 is installed at `/opt/homebrew/bin/gp`.
- `acb_elliptic_l` is not checked in this spec. Do not rely on it.
- Receipt for each curve: `artifact_sha256` of the script, `exit_code`, `instrument_hashes` (Arb, PARI), the ball values, the tail bound, the aliasing bound, and the list of gates passed.

## 6. Open points for the owner

1. **Pre-wave root-number gate.** Done now: all four curves give `ε = −1`. So the pre-wave gate passes and does not block the build.
2. **Which derivative the grid uses.** The grid's BSD formula divides by `3!`. The PARI `ellanalyticrank` value equals the raw `L'''(1)`. One of them is wrong in the grid. This must be fixed before the grid is cited as a check (outside this spec).
3. **Source of `a_n`.** Plan uses PARI `ellap`. An independent source (e.g. point counting mod p for small p) is an extra check, not a requirement.
4. **Precision targets.** Choose the largest working precision and node count before G3 runs, so a failure cannot be fixed by moving the goalposts.

## 6a. Note on the proposed 10-agent run

The proposed 10-agent plan covers more than this certification. Its parts A8 and A9 (Quranic taxonomy, Ḥanafī kernel, mora, Zarkashī loci) do not bear on `L'''(1)` and should not be bundled into a BSD check. Its lock matrix also has agents writing files that this spec relies on (for example the grid). Recommended launch for this certification: one serial chain (G1 → G2 → G3 → G4), plus at most one independent reviewer for G4. That is a smaller run than ten agents, and the chain is sequential, so more agents do not speed it up.

## 7. Checklist

- [x] G0: root number `−1` for all four curves (verified now)
- [x] §1 magnitudes of `L'''(1)` measured (verified now)
- [ ] Owner approves this spec
- [ ] Owner decides the `3!` question (§6, item 2)
- [ ] G1: AFE vs `lfun` to 40 digits
- [ ] G2: tail bound stated and checked on `n ≤ 10^4`
- [ ] G3: certified ball for `L'''(1)` excludes zero, per curve
- [ ] G4: independent reproduction agrees
- [ ] Receipts written; nothing merged, committed or written to the ledger

Nothing in this checklist is complete. The spec is not ready to deliver.

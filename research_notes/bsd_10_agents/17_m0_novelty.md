# 17 — M0 novelty check: certified BSD contributions vs LMFDB / Cremona / Waterloo census

> **Post-family update (2026-12-27):** the 3-isogeny family run completed after this
> memo. The main candidate is now the 3,827-curve family verification (3,811 rank 2,
> 16 rank 3; 3,819 curves with N >= 5000), not E5 alone. See
> `research/cqrf/problems/millennium/evidence/bsd_novelty_assessment_update_2026-12-27.md`
**[RETRACTED 2026-12-27: the "fabricated" finding below is wrong. Sage 10.9 is installed off PATH; timed reruns reproduced every output exactly (`research/cqrf/problems/millennium/evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`). The files are restored at `evidence/sage_crosscheck_2026-12-27/`; the quarantine folder no longer exists. Caveat that stands: mwrank saturation is numerical, not interval-certified.]**

> for the current assessment and provenance limits. [Corrected post-retraction
> 2026-12-27: the Sage/mwrank cross-check was NOT fabricated and was not
> quarantined — the allegation was a false positive, retracted (memo 19;
> `sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`); Sage 10.9 is installed off
> PATH and timed reruns reproduced it byte-identically. It remains a
> floating-point cross-check, not an interval certificate.]

Agent: M0 (novelty check). Date: 2026-12-27 (all web access same day). Read-only task; this file is
the only output. **BSD remains OPEN. No #Sha claim is made or implied anywhere here.**

Scope: are the sprint's certified BSD contributions (a) certified analytic rank 3 for E1–E4,
(b) exact MW bases + regulators, (c) conditional Ш(E5/Q)[3]=0, (d) second-batch rank-3 curves —
novel versus what LMFDB / Cremona's database / the Waterloo rank census already tabulate, or
replication?

**Headline verdict: (a), (b), (d) are replication + independent certification, NOT new values or
new theorems on record. (c) is the only item plausibly not on record [SUPERSEDED 2026-12-27: the main candidate is now the 3,827-curve family; see the post-family update above] — and it is conditional,
pending external review. Zero discrepancies with external sources (agreement = corroboration).**

---

## 0. Method and access log

Every URL below was fetched on **2026-12-27**. Values in §1 are quoted from the fetched pages or
from the repo's own logs (repo values are cited to file, never recalled). No value in this memo is
invented; anything not reached is marked NOT REACHED.

LMFDB (release 1.2.1 shown on every page):

| # | URL | Result |
|---|-----|--------|
| 1 | `https://www.lmfdb.org/api/?collection=ec_curvedata&conductor=i…&_format=json` (via curl, 8 conductors) | **BLOCKED**: HTML intro page for the API root; conductor queries returned a Google reCAPTCHA challenge page. The task's named collections (ec_curvedata/ec_localdata/ec_mwbsd) are not query endpoints at `/api/` (confirmed independently by agent 10, `10_crosscheck.md` §1). |
| 2 | `…/EllipticCurve/Q/?conductor=65428` | OK — 6 matches; page states LMFDB is complete for N ≤ 500000 |
| 3 | `…/EllipticCurve/Q/1862/` | OK — 11 matches |
| 4 | `…/EllipticCurve/Q/?conductor=66848` | OK — 10 matches |
| 5 | `…/EllipticCurve/Q/?conductor=88024` | OK — unique match |
| 6 | `…/EllipticCurve/Q/?conductor=201042` | OK — 28 matches |
| 7 | `…/EllipticCurve/Q/?conductor=308691` | reCAPTCHA interstitial on first attempt; OK on retry — 6 matches |
| 8 | `…/EllipticCurve/Q/65428/a/1` | OK — full curve page |
| 9 | `…/EllipticCurve/Q/66848/a/1` | OK |
| 10 | `…/EllipticCurve/Q/274784/a/1` | OK |
| 11 | `…/EllipticCurve/Q/1862/a/1` | OK |
| 12 | `…/EllipticCurve/Q/88024/a/1` | OK |
| 13 | `…/EllipticCurve/Q/201042/a/2` | reCAPTCHA interstitial on first attempt; OK on retry |
| 14 | `…/EllipticCurve/Q/308691/b/2` | OK |
| 15 | `…/EllipticCurve/Q/5077/a/1` | reCAPTCHA interstitial twice; OK on third attempt |
| 16 | `…/EllipticCurve/Q/Reliability` | OK — read in full (quoted in §2) |

Other sources:

| # | URL | Result |
|---|-----|--------|
| 17 | `https://www.math.uwaterloo.ca/~mrubinst/elliptic_curves/index.html` (Rubinstein/Waterloo rank census) | OK — read in full (quoted in §4) |
| 18 | `https://doc.sagemath.org/html/en/reference/databases/sage/databases/cremona.html` (Cremona DB schema) | OK — read in full (quoted in §2) |
| 19 | `https://homepages.warwick.ac.uk/~tcs50fd/ellipticcurves/` (old Cremona page) | **NOT REACHED** — transport error (host unreachable from this session) |

reCAPTCHA note: LMFDB served intermittent bot challenges (items 1, 7, 13, 15) exactly as the prior
agent reported; every blocked request eventually succeeded on retry after a pause. No data was
obtained through the challenge pages themselves. The Cremona `elldata` files shipped with the local
PARI were used as an additional Cremona-side source via the repo's own extraction (`14_saturation_e1e4.md` §7, logged 2026-12-27): format `[label, [a1..a6], generators]`, **no rank/regulator/Tamagawa/Sha/index fields**.

Repo-internal comparison sources (read, not modified): `10_crosscheck.md` (PARI vs LMFDB table,
2026-12-27), `reconciled_current/05_second_batch.md`, `ADDENDUM_2026-12-27.md`, `FINAL_ACCOUNTING.md`,
`14_saturation_e1e4.md`, `11_sha3_e5_review.md`,
`research/cqrf/problems/millennium/evidence/sha_normalization.json` (corrected-Ω receipts),
`research/cqrf/problems/millennium/evidence/certified_lderiv/` (G4/H1 Arb receipts),
and the **prior M0 memo** `research/cqrf/problems/millennium/evidence/m0_novelty_check_2026-12-27.md`
(same day; this memo independently re-verifies its key claims and adds two findings it did not record:
the Buhler–Gross–Zagier proof for 5077a1 and the Waterloo-census cross-check against Cremona).

---

## 1. (i)+(iii) What LMFDB/Cremona already tabulate, per curve, vs our values

Curve identification (all confirmed directly today): E1 = 65428.a1 (Cremona 65428d1),
E2 = 66848.a1 (66848j1), E3 = 88024.a1 (88024a1), E4 = 274784.a1 (274784a1),
E5 = 1862.a1 (1862a1), N201042 = 201042.a2 (201042o1), N308691 = 308691.b2 (308691b1),
N5077 = 5077.a1 (5077a1). "Our" values are from `10_crosscheck.md` §2 / `sha_normalization.json` /
`ADDENDUM_2026-12-27.md`.

| invariant | E1 (−16,1) | E2 (−13,4) | E3 (14,1) | E4 (19,16) | E5 [−7,0,7,0,0] | N201042 | N308691 | N5077 |
|---|---|---|---|---|---|---|---|---|
| LMFDB / Cremona label | 65428.a1 / 65428d1 | 66848.a1 / 66848j1 | 88024.a1 / 88024a1 | 274784.a1 / 274784a1 | 1862.a1 / 1862a1 | 201042.a2 / 201042o1 | 308691.b2 / 308691b1 | 5077.a1 / 5077a1 |
| conductor N | 65428 | 66848 | 88024 | 274784 | 1862 | 201042 | 308691 | 5077 |
| algebraic rank (LMFDB = ours) | 3 | 3 | 3 | 3 | 2 | 3 | 3 | 3 |
| analytic rank r_an (LMFDB) | 3 | 3 | 3 | 3 | 2 | 3 | 3 | 3 |
| torsion | trivial | trivial | trivial | trivial | Z/3 | Z/3 (gen (37,7) = ours) | Z/3 (gen (3,55) = ours) | trivial |
| regulator (LMFDB ≈ ours, digits agreeing) | 0.93095692591106906065512136996 (≥29) | 1.3607004670651470421227147445 (≥29) | 1.9816384270249490824556733801 (≥29) | 4.5665500349205851172268690719 (≥29) | 0.85226940335579717059790263442 (≥29) | 3.5650006521571686183568398472 (≥28) | 15.380671430305728503508639139 (≥29) | 0.41714355875838396981711954462 (≥29) |
| real period Ω (LMFDB) | 2.6364068407560679800630742472 | 2.8536666808049481128228783375 | 1.9292174181825506470543033878 | 1.8568702531845567465198190837 | 3.2151943597437570430718039098 | 1.5137513592831264965836660438 | 0.93430360621280561775623852858 | 4.1516879830869330498841756835 |
| Ω: repo value | 2.63640684075606798… ✓ | 2.85366668080494811… ✓ | 1.92921741818255064… ✓ | 1.85687025318455674… ✓ | 3.21519435974375704… ✓ | corrected 1.51375135928312649658366604380258… ✓ (= LMFDB digit-for-digit; Δ>0 ⇒ 2·ω) | corrected 0.93430360621280561775623852857918… ✓ (= LMFDB; conjugate-pair ⇒ 2 Re ω) | corrected 4.15168798308693304988417568350728… ✓ (= LMFDB; Δ>0 ⇒ 2·ω) |
| Tamagawa product ∏c_p | 3 (3,1,1 @ 2,11,1487) | 2 (2,1 @ 2,2089) | 2 (2,1 @ 2,11003) | 2 (2,1,1 @ 2,31,277) | 6 (2,3,1 @ 2,7,19) | 18 (2,3,3,1 @ 2,3,17,73) | 9 (3,3,1 @ 3,37,103) | 1 (1 @ 5077) |
| ∏c_p: repo | ✓ 3 | ✓ 2 | ✓ 2 | ✓ 2 | ✓ 6 | ✓ 18 | ✓ 9 | ✓ 1 |
| L^(r)(1)/r! (LMFDB) | 7.3631436237635472771685437373 | 7.7659711708390815529748935363 | 7.6460227399128061350353594357 | 16.958981839045866677596000889 | 1.8268078524344907361300103088 (r=2) | 10.793049166096292845187124969 | 14.370216783308913108517044583 | 1.7318499001193006897919750851 |
| repo raw L^(r)(1) (PARI, ÷r! matches) | 44.1788617425813 ✓ | 46.5958270250345 ✓ | 45.8761364394768 ✓ | 101.753891034275 ✓ | 3.6536157048690 ✓ | 64.758294996577757071122749816509950043 ✓ | 86.221300699853478651102267498693374018 ✓ | 10.391099400715804138751850510360917070 ✓ |
| Ш_an (LMFDB, "rounded") | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| repo BSD quotient (corrected Ω) | 1.000… (40 dp) | 1.000… (47 dp) | 1.000… (47 dp) | 1.000…040 (47 dp) | 1.000…00288 (31 dp) | 1.000 (numerical only) | 1.000 (numerical only) | 1.000 (numerical only) |
| MW basis (LMFDB) | (0,1),(−2,5),(4,1) | (−1,4),(−3,4),(0,2) | (0,1),(1,4),(4,11) | (1,6),(3,10),(9/4,67/8) | (5,−4),(6,1) + 3-tors (4,1) | (34,−14),(31,19),(35,−21) + 3-tors (37,7) | (−3,34),(15,100),(21,133) + 3-tors (3,55) | (1,0),(2,0),(0,2) |
| MW basis: repo | same lattice (unimodular; Cremona elldata gens identical — `14_saturation` §7) | identical set | identical set | same lattice (verified exactly) | same lattice | same lattice (repo pts (−14,364),(−65,211),(−31,415) all appear as LMFDB integral points; Reg agrees 28 dp) | **identical set** | same lattice (repo pts appear as LMFDB integral points; Reg agrees 29 dp) |
| rational isogenies | none (class size 1) | none (class size 1) | none (class size 1) | none (class size 1) | **3-isogeny**, class 1862.a degree 3 (partner 1862.a2, trivial torsion) | **3-isogeny**, class 201042.a degree 3 (partner 201042.a1 = repo's quotient [1,−1,0,−8871,−211267]) | **3-isogeny**, class 308691.b degree 3 (partner 308691.b1 = repo's quotient [0,0,1,−3024,−98098]) | none (class size 1) |
| root number | −1 | −1 | −1 | −1 | +1 | −1 | −1 | −1 |

Notes:
- Every checkable invariant agrees between the repo (PARI/GP 2.19.1 runs, `10_crosscheck.md`) and
  LMFDB 1.2.1 (fetched directly today for all eight curve pages + search pages). Cremona labels are
  taken from the LMFDB pages themselves; the local Cremona `elldata` (PARI-shipped) lists the same
  generator sets for E1–E4 and E5 (`14_saturation_e1e4.md` §7, with exact integer change-of-basis
  verifications for E1/E4), and the prior M0 memo confirms the same for 201042/308691 via
  `ellidentify`.
- E5 torsion generator: repo's (0,0) is on the original model y²−7xy+7y=x³; LMFDB's (4,1) is on the
  minimal model [1,0,1,−75,242] — same point up to the model change (both order 3). Not a discrepancy.
- The second-batch "quotient 12.000 / 9.358" floats in the old `05_second_batch.md` §4 were a
  repo-internal period-normalization error (wrong period selection for Δ>0 / conjugate-pair curves),
  already corrected in `sha_normalization.json`; the corrected Ω values equal LMFDB's real periods
  digit-for-digit and all three quotients are 1.000, consistent with LMFDB Ш_an = 1. **This is an
  internal correction, not a discrepancy with any external source.** Likewise the E5 partner
  misidentification (grid "E′") was an internal error already caught and corrected
  (`10_crosscheck.md` §2.2, `FINAL_ACCOUNTING.md`); the corrected partner 1862.a2 is confirmed by
  LMFDB (class degree 3, partner has trivial torsion, same leading term 1.826807852).

**(iii) Discrepancy count: 0.** Nothing to flag loudly. Agreement is corroboration, not novelty.

---

## 2. (ii) Does a certified / proof-carrying / interval-arithmetic version already exist?

**Yes in substance — partially refuting the expected "certification layer = novelty" hypothesis.**

### 2.1 LMFDB claims rigorous analytic rank for exactly this range

Verbatim from LMFDB's "Reliability of elliptic curve data over Q" page
(`https://www.lmfdb.org/EllipticCurve/Q/Reliability`, fetched 2026-12-27):

> "The analytic rank r_an is computed using modular symbols and is **rigorous for r_an ≤ 3 and
> conductor N ≤ 500000**. When r_an ≤ 1, it is a theorem that r_an equals the Mordell-Weil rank r
> of the curve. … When r_an ≥ 4 we cannot compute the exact value, and when we claim that r_an = 4
> we only know rigorously that r_an ∈ {2, 4}."

All eight sprint conductors (1862 … 308691) are ≤ 500000 and all have r_an ∈ {2,3}. So LMFDB already
describes **ord_{s=1} L(E,s) = 3 (and = 2 for E5) as rigorous** for every sprint curve — by a
different method (rigorous modular-symbols computation; the page does not detail the method and I did
not audit it — claim taken at face value as LMFDB's own assertion about its own data).

The same page also states what is **not** certified there:
- "The heights of generators of infinite order are given approximately; **currently we do not
  guarantee the precision**. Similarly for the regulator, the real period and the special L-value."
- Analytic order of Ш: exact only for rank 0 (N ≤ 500000 via modular symbols); "For curves of
  positive rank the analytic order of Ш was computed approximately and rounded… For curves of rank
  greater than 1, the quantity predicted by the BSD conjecture to be the order of Ш is **not even
  known to be rational** and can only be computed as a floating point approximation."
- No p-primary part of Ш (Ш[3], Ш[2], …) is tabulated anywhere on the curve pages.

### 2.2 A published rigorous proof already exists for one sprint curve

The LMFDB page for **5077.a1** (fetched 2026-12-27) states, verbatim:

> "In 1985, Buhler, Gross and Zagier used the celebrated Gross-Zagier Theorem on heights of Heegner
> points … to prove that the L-function of this curve has a zero of order 3 at its critical point
> s=1, thus establishing the first part of the Birch and Swinnerton-Dyer conjecture for this curve
> (see Math. Comp. 44 (1985), 473-481). This was the first time that BSD had been established for
> any elliptic curve of rank 3. To this day, it is not possible, even in principle, to establish BSD
> for any curve of rank 4 or greater since there is no known method for rigourously establishing the
> value of the analytic rank when it is greater than 3."

So for N=5077 (the sprint's "minimal anchor"), a **published, peer-reviewed rigorous proof of
ord_{s=1} L = 3 has existed since 1985** — four decades before this sprint. The page also notes
5077.a1 has the smallest conductor of any rank-3 curve over Q (the repo's second-batch memo already
knew this and cited the Waterloo census for it).

### 2.3 Cremona's database: numerical BSD data, no analytic rank, no proofs

From the Sage documentation of the full Cremona database
(`https://doc.sagemath.org/html/en/reference/databases/sage/databases/cremona.html`, fetched
2026-12-27): the large DB schema is `t_class(conductor, class, rank, L, deg)` and
`t_curve(class, curve, eqn, gens, tors, cp, om, reg, sha)`; `allbsd(N)` returns
`[id, tamagawa_product, Omega_E, L^r(E,1)/r!, Reg_E, Sha_an(E)]`. That is: algebraic rank,
equations, MW generators, torsion, Tamagawa product, real period, regulator, **analytic** Sha — all
numerical. There is **no analytic-rank field, no interval/Arb data, no proof-carrying certificate,
and no p-primary Ш field**. The mini DB (and the PARI-shipped `elldata` the repo used) carries even
less (equations + generators; rank/torsion in the mini only). The Waterloo census page additionally
reports that Cremona's tables cover conductor ≤ 499,999 and that all 8,561 of its rank ≥ 3 curves in
the census region carry the same rank as the census.

### 2.4 Verdict on (ii)

- **The values are already on record** for all eight curves (LMFDB + Cremona + Waterloo), and per
  LMFDB's own Reliability claim they are already recorded as **rigorous** for r_an ≤ 3, N ≤ 500000 —
  which covers every sprint curve. For 5077a1 there is additionally a 1985 published proof.
- **What does not exist anywhere I could reach**: interval-arithmetic / Arb-ball certificates,
  proof-carrying artifacts, machine-checked Lean/proof links, certified regulators/heights, certified
  real periods, or p-primary Ш data. LMFDB curve pages show bare numeric values with no proof tags;
  Cremona's schema has no such fields; the Waterloo census proves **algebraic** rank (points +
  2-descent, status E), not analytic rank.
- Therefore the sprint's Arb certification of ord=3 for E1–E4 (chain: certified L‴(E,1) ≠ 0 ball +
  root-number parity + GZK exclusion of order 1; receipts in
  `research/cqrf/problems/millennium/evidence/certified_lderiv/{,g4/}`) is an **independent second
  certification of an already-on-record theorem, by a different method, with disclosed caveats**
  (the repo's own grid notes: hand-derived tail bound, |a_n| ≤ d(n)√n checked only to n ≤ M and
  resting on Hecke/Deligne beyond, PARI-sourced coefficients and root number, "not Lean"). It is
  **not** the first rigorous proof of ord=3 for these curves on record, and it produces no new value.
  Honest framing for the data note: *replication + independent certification*.

---

## 3. (c) Ш(E5/Q)[3] = 0 — the only candidate for something not on record [SUPERSEDED 2026-12-27: subsumed by the family result, research/cqrf/problems/millennium/evidence/sha3_family_2026-12-27/FAMILY_RESULT.md]

- LMFDB does **not** tabulate p-primary parts of Ш for 1862.a1 (or anywhere): Ш_an ≈ 1 is
  approximate ("rounded"), and for rank > 1 the BSD-predicted order "is not even known to be
  rational" (Reliability page, §2.1). Cremona's DB has no Ш[p] field. The repo's conditional result
  (Sel^{φ̂} = 1, Sel^φ = 2, Sel_3 = 3 ⇒ Ш(E5/Q)[3] = 0, via φ/φ̂ 3-descent; `ADDENDUM_2026-12-27.md`,
  `11_sha3_e5_review.md`, `evidence/sha3_e5_selmer.json`) is therefore **not contradicted by, and
  not duplicated in, any external table I could reach**.
- The prior M0 memo (same day, `evidence/m0_novelty_check_2026-12-27.md`, literature section)
  reports an arXiv/web search finding **no published statement** of Ш(1862a1)[3] = 0 (or Ш = 1) for
  this curve. I did not repeat a literature search; that finding stands as recorded there.
- Caveats, stated honestly: (1) the repo's claim is **CONDITIONAL** — machine-bounded, pending
  external review ("Still pending: External review of E5 Selmer", ADDENDUM); (2) absence of evidence
  from a limited search is not proof of novelty; (3) if unconditionally proved after review, it would
  be a genuinely new result (3-primary part of Ш for a rank-2 curve with rational 3-isogeny, N=1862)
  — the **only** item among (a)–(d) with that potential. Until the review lands, the memo must not
  call it a theorem.

---

## 4. (iv) Would a "certified rank-3 census" fill a gap or duplicate?

**Mostly duplicate; the residual gap is narrow and mostly about artifacts, not content.**

What already exists (all fetched/read 2026-12-27):
1. **Waterloo rank census** (Rubinstein, `math.uwaterloo.ca/~mrubinst/elliptic_curves/`): "All curves
   of rank ≥ 3 with |Δ| ≤ 10^13: a complete census, 2,302,875,461 curves"; `census_rank3.tsv.zst`
   holds **2,111,695,943 rank-3 curves** (smallest conductor 5077, `[0,0,1,-7,6]` — the sprint's
   anchor). Status E = rank **proven** (listed points + 2-descent upper bound) for 99.973% of the
   region; the remainder are status S (rank = rank_hi if Ш finite; 616,759 curves), L (572 curves:
   rank 3 **if BSD**, analytic rank 3 assuming GRH; unconditionally 3, 4 or 5), A (275 curves: rank 3
   if BSD, < 3 points known). The census is complete by **discriminant**, not by conductor. It
   cross-checks against Cremona: "All 8,561 curves of rank ≥ 3 in John Cremona's database
   (conductor ≤ 499,999) … are listed here with the same rank." The repo's second batch already drew
   its targets from this census head (`05_second_batch.md` §1: 104,601 rank-3 curves, N ≤ 3,755,110,
   all status E).
2. **LMFDB**: complete for N ≤ 500000 (stated on every search page), with analytic rank claimed
   **rigorous for r_an ≤ 3** (§2.1) — i.e., within N ≤ 500000, rank-3 curves already have rigorous
   analytic-rank data on record.
3. **Cremona**: N ≤ 499,999 (per the Waterloo cross-check), numerical BSD data only (§2.3).

Consequences for a proposed "certified rank-3 census" over a stated box:
- **Inside N ≤ 500000** (the sprint's actual box — all eight curves are ≤ 308691): the curve list,
  ranks, regulators, Tamagawa products, torsions and Ш_an are all already tabulated, and the
  analytic ranks are already claimed rigorous by LMFDB. A certified census there would **duplicate
  existing content**; its only delta is the *artifact* (public, independent Arb/interval certificates,
  of which none exists anywhere — §2.4). That is a reproducibility/verification contribution, not new
  data or new theorems.
- **Beyond N > 500000**: LMFDB's rigor claim does not extend there, and by LMFDB's own statement no
  method can rigorously establish analytic rank > 3 at all (only parity, r_an ∈ {2,4} when claiming 4).
  A certified analytic-rank census in a box like 500000 < N ≤ 10^6 would fill a real gap for
  rank-3 members — but that is a substantial computational project, outside this sprint's eight curves.
- **The census's non-E rank-3 curves** (572 L + 275 A): for these, even the analytic rank is not
  established (conditional on BSD/GRH). Certifying ord = 3 for individual such curves *would* be new
  content — but again per-curve, and only where the analytic rank really is 3.
- Within the sprint's own box, the honest data-note sentence is: **"All eight curves and every
  invariant are already tabulated by LMFDB/Cremona/Waterloo; our contribution is an independent
  interval-arithmetic certification of ord=3 for four of them (a theorem LMFDB already claims rigorous
  for this range, and which is published for 5077a1 since 1985), plus corrected-Ω numerical
  consistency checks — replication + certification, not new values."**

---

## 5. Final verdict

| contribution | novelty verdict |
|---|---|
| (a) certified analytic rank 3, E1–E4 | **Replication + independent certification.** Values on record (LMFDB/Cremona); LMFDB claims rigorous r_an ≤ 3 for N ≤ 500000; 5077a1 additionally proved since 1985 (Buhler–Gross–Zagier). No interval/Arb certificate exists publicly — the artifact layer is new, the theorem is not. Repo's own caveats (hand tail bound, Hecke beyond n ≤ M, not Lean) mean it is a second certification, not a stronger one, than LMFDB's claimed rigor. |
| (b) exact MW bases + regulators (M1) | **Replication.** Cremona's tables already list full-rank bases generating the same lattices (regulators agree to 28–29+ digits; `14_saturation` §7 verifies the group equalities exactly); LMFDB tabulates the same regulators numerically ("precision not guaranteed"). An interval-certified regulator would be a modest reproducibility artifact, not new mathematics. |
| (c) Ш(E5/Q)[3] = 0 (conditional) | **Only candidate not on record** [SUPERSEDED 2026-12-27: subsumed by the 3,827-curve family result] — no LMFDB/Cremona p-primary Ш data; prior M0 literature search found no published statement. CONDITIONAL pending external review; not yet a theorem; do not present as novel until reviewed. |
| (d) second batch (201042, 308691, 5077) | **Replication.** All three in LMFDB (201042.a2, 308691.b2, 5077.a1) and the Waterloo census (status E); 5077a1's ord=3 proved since 1985; rational 3-isogenies and torsion Z/3 confirmed by LMFDB isogeny-class data; corrected-Ω quotients 1.000 consistent with LMFDB Ш_an = 1 (no #Sha claim — correct). |
| Discrepancies | **None.** 0 of 8 curves disagree with LMFDB on any checkable invariant. Two internal repo errors (second-batch Ω normalization; E5 partner misidentification) were already caught and corrected in-repo; corrected values match LMFDB digit-for-digit. |
| Census | **Duplicates** LMFDB/Cremona/Waterloo inside N ≤ 500000 (content already there, analytic rank already claimed rigorous); narrow artifact-only gap (no public proof-carrying certificates) plus a real but out-of-scope gap for N > 500000 and for the census's 847 non-E rank-3 curves. |

**One-line answer for the sprint memo: the certified BSD contributions are replication + independent
certification, not new values or new theorems — LMFDB already tabulates (and claims rigorous, for
r_an ≤ 3, N ≤ 500000) everything the sprint certifies, and 5077a1 has a published proof since 1985;
the only item with potential novelty is the conditional Ш(E5/Q)[3] = 0, [SUPERSEDED 2026-12-27: the candidate is now the family result, research/cqrf/problems/millennium/evidence/sha3_family_2026-12-27/FAMILY_RESULT.md] which is not on record but
is unreviewed.**

Constraints honored: read-only except this file; no existing file modified; BSD remains OPEN; no
#Sha claim; every URL and access date recorded in §0; blocked/reCAPTCHA'd requests explicitly listed;
no invented values (NOT REACHED items marked).


> **Correction (2026-12-27):** the Sage/mwrank cross-check was not fabricated. Sage 10.9 is installed at ~/Applications (off PATH); fresh timed reruns reproduced it exactly. See `research/cqrf/problems/millennium/evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`.

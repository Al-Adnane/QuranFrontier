# 34 — Rank ≥ 2 detection spec: feasibility / decision memo (agent T4)

Date: 2026-12-27 (all web access same day; URLs + dates in `opencode/t4_feasibility/access_log.md`).
Task: make the approve/reject/modify decision on
`research/cqrf/problems/millennium/specs/SHA3_RANK2_DETECTION_SPEC_2026-12-27.md` easy for the owner,
WITHOUT running any search. Constraints honored: spec not edited; no descent run; no curve claims;
no gp/Sage computation this session (machine load ~115; web-first); BSD remains OPEN; no #Sha claim.

## 0. Status correction — the premise "no search has been run" is stale

The spec's header line 3 says "SPECIFICATION ONLY, awaiting the owner's approval. No search has been
run." Two things on disk contradict the second half and make the header internally inconsistent:

1. **The spec's own §10 records the owner's approval** (2026-12-27): "approve the rank-2 spec with
   the proposed budget" (A = 200, B = 2000, 500k ≤ N ≤ 10^8; 8 h, 6 workers, ≤ 50,000 rank-filtered
   curves), with decisions 2–7 resolved as listed there.
2. **A sibling run is in progress** at
   `research/cqrf/problems/millennium/evidence/sha3_rank2_controls_2026-12-27/`. State observed at
   ~13:25 UTC (counts quoted from the sibling's own logs; no curve values read or claimed):
   - Generation FINISHED (12:34 UTC): 402,000 pairs → 16,472 unique certified rank-2 curves
     (`work/filter_counts.json`; `logs/gen.log` EXIT=0).
   - Oracle FINISHED (12:45 UTC): stopping rule met — `positives=10 unforced=10`
     (`logs/oracle.log`; the spec's rule is ≥ 10 positives with ≥ 3 unforced). These are
     BSD-conditional PARI positives per the pre-registered criterion; their verification status is
     the sibling's, not claimed here.
   - Sage 10.9 verification of the positives IN PROGRESS (`work/sage/verify_*.jsonl` chunks growing;
     `verify.jsonl` still empty at 13:25 UTC).
   - Blind descent (spec §3.4 step B) NOT yet started: no `candidates.tsv`, `oracle.jsonl`,
     `ORACLE_SHA256`, `results.jsonl` or `comparison.json` at the folder root.

This memo therefore does two things: (A) records the feasibility analysis the owner asked for, which
stands independently of the run's progress; (B) flags that the approve/reject decision is already
recorded in §10 and being executed, so the useful output now is the MODIFY wording list (§4) plus the
unreachability statement (§3.4), which also feeds the Q4/Q5 gating (§5).

## 1. The question

The spec's goal: rank ≥ 2 curves with a rational point T of order 3 such that Ш(E)[3] or Ш(E′)[3] is
nontrivial, **established by a method independent of our descent**, then the unchanged descent run
blind and compared. Feasibility = (a) does any witness source exist (literature, databases beyond
N = 500,000, constructions)? (b) what can "independent of our descent" operationally mean, and with
what tools? Each route below is assessed against both questions.

## 2. Route map

### 2(a) Literature witnesses of rank ≥ 2 with 3 | Ш

Every source below was fetched 2026-12-27 (log W1–W13).

| Source | What it gives | Rank / torsion fit |
|---|---|---|
| Fisher's table of order-3 Sha elements, dpmms.cam.ac.uk/~taf1000/g1data/order3.html (page last updated 14 Jun 2013) | Explicit (Z/3)^2 Selmer subgroups for curves with 3 \| Sha_an, built with Cremona/O'Neil/Simon/Stoll | **"In all examples so far the Mordell-Weil rank is 0 or 1."** No rank ≥ 2. Confirms spec S5. |
| Groen–Top, arXiv 2102.11737 (2021-02-23) | Parametrized explicit Sha(E/Q)[3] elements | Their Corollary 1 (ar5iv body): the constructed families have **Mordell-Weil rank zero**. Confirms S5. |
| Miller 2011 (LMS J. Comput. Math. 14) | Proved BSD(E,3) for specific curves | Theorem 8.2 restricted to **ran(E) ≤ 1** (memo 22, repo-verified against the published text). No rank ≥ 2 coverage. |
| **Wu–Zhu, arXiv 2611.29541 (2026-11-22)** | **Theorem A: infinitely many rank-exactly-2 Fermat-cubic twists x³+y³=k with Ш(E_k/Q)[3^∞] ≅ (Z/3)^{2m}; explicit m=1 example** | **The only rank ≥ 2, 3-primary-nontrivial construction found anywhere in this search.** But: (i) **no rational 3-torsion** — the paper states E_k(Q)[3] = 0 (Lemma 4.1 proof); (ii) the explicit example's parameter k has **78 digits** (computed from the paper's own numbers a=5146061, b=17488921, u=213894000a), so its conductor is astronomically beyond the spec's 10^8 cap; (iii) **preprint, not peer-reviewed**. Out of reach for this box on all three counts. |
| Jetchev–Lauter–Stein, arXiv 0707.0032 (2007-06-30) | Explicit Heegner points on rank-2 curves; "non-trivial classes in the Shafarevich-Tate group" | Framed around **Kolyvagin's conjecture**; whether the produced classes are unconditionally nontrivial, and whether their curves have rational 3-torsion: **NOT REACHED** (paper not read in full). Not a usable witness source as it stands. |
| hexagonmath 2612.01664 (2026-12-13) | Quantitative (Z/3)^2 twists | **Rank 0**, "no rational three-isogeny" — not a rank ≥ 2 witness. |
| Zenodo preprint 19534428 (2026-04-12, 0 citations) | Cremona-DB study | Among 6,694 rank-2 curves with a 3-isogeny, conductor ≤ 400,000: **none** with non-trivial Ш[3]. Low-weight corroboration of the allbigsha picture below. |
| Repo: `allbigsha_comparison.json` | Cremona allbigsha, N < 500,000, all curves with analytic Ш > 1 | 42 rank ≥ 2 entries, **all with analytic Ш = 4**; none with 3 \| analytic Ш; none in a family isogeny class. |

**Verdict (a): no literature or table witness exists that is in-box (500k ≤ N ≤ 10^8), has a rational
3-torsion point, and has rank ≥ 2 with 3 | Ш.** Below 500k this is not just "not found" — allbigsha
covers every curve there with analytic Ш > 1, so the absence is exhaustive in that range. The single
literature construction (Wu–Zhu) fails every box requirement. The spec's own one-round search (S5)
reaching the same negative result is consistent.

### 2(b) Conductor ranges beyond 500,000

- **Cremona / allbigsha**: tables end at conductor 499,999 (Waterloo cross-check, memo 17 §2.3).
  Nothing above.
- **LMFDB**: complete only to N ≤ 500,000; beyond that, 7-smooth conductors and prime conductors ≤
  3·10^8 (spec S4 probe). The rigor claim (analytic rank rigorous for r_an ≤ 3) **does not extend
  past 500k**; analytic Ш at positive rank is approximate and rounded, and for rank > 1 the
  BSD-predicted order "is not even known to be rational" (Reliability page, memo 17 §2.1). The spec's
  probe `torsion=i3&rank=i2&sha=i9` returned no rows. So LMFDB can neither supply nor certify a
  rank ≥ 2, 3 | Ш witness above 500k.
- **Stein–Watkins** (spec S6, now checked, log W8–W10): 136,924,520 curves with conductor ≤ 10^8
  (plus 11,378,911 prime-conductor ≤ 10^10), hosted by LMFDB (10.9 GB, CC-BY-SA) and packaged for
  Sage (2.6 GB spkg, Public Domain). Schema includes rank, torsion and an **analytic** Ш column —
  i.e., the same BSD-conditional, non-certifying Ш data as everywhere else above 500k — and the
  database is explicitly incomplete ("need not list all curves of a given conductor"). A download
  would widen the *candidate pool* only; it adds no certification. Owner has not approved downloads
  (spec §10), so this stays skipped; the feasibility point is that even with the download, decision
  2's oracle question is unchanged.
- **Waterloo rank census**: complete by discriminant to 10^13 with proven ranks, but carries no
  torsion/3-isogeny/Ш fields — candidate-pool only.

**Verdict (b): above 500,000 there is no source of certified Ш[3] data at any rank, let alone rank ≥
2 with rational 3-torsion. Every available dataset is rank-only or analytic-Ш-only.**

### 2(c) Construction routes

- **S1 box generation (the spec's primary route)**: works mechanically — every rational 3-torsion
  curve has a Tate normal form model; the spec's probe curve (N = 519,213) shows rank-2 curves above
  500k are easy to produce; sibling timing (logs/timing_ellrank.txt): ellrank mean 14 ms, oracle
  0.2–0.6 s/curve — the 8 h budget is comfortable. Frequency of 3 | Ш_an among them was unknown a
  priori; the sibling oracle log's first-batch rate (10 numerically-positive curves in the first
  5,400 oracle-evaluated) suggests it is not vanishingly rare above 500k — the opposite of the < 500k
  picture. (Rate quoted from the sibling log; not a curve claim.)
- **S2 (j = 0 subfamily y² = x³ + n²)**: the two papers the spec flags are now verified (W3, W4):
  arXiv 2211.06062 (2022-11-11) shows for **almost all** n the φ-Selmer rank is 0 — the generic
  direction of this family is *small* Selmer groups; Bhargava–Elkies–Shnidman (2016-10-18) show the
  average is Tamagawa-sensitive and steerable. So S2 is a legitimate enrichment target but not a
  source of guaranteed witnesses; it adds nothing the S1+S3 arms do not already cover.
- **S3 (Tamagawa-ratio enrichment)**: internal and sound; the spec's forced/unforced labelling
  (|t| > r+1 ⇒ excess forced positive by the Cassels formula) is the right guard and must be kept.
- **Wu–Zhu-style theorem construction**: would require their full machinery (Stewart–Top sextics,
  prescribed Frobenius classes, Cassels–Tate pairing computations) and yields curves far outside the
  box without rational 3-torsion. Not a route for this spec.

**Verdict (c): the only construction route that lands in-box with rational 3-torsion is the spec's
own S1/S2/S3 generation — which is exactly what the spec proposes.**

### 2(d) Analytic Ш divisible by 3 at rank ≥ 2 as a search filter

- As a *filter* it is the only quantitative handle that exists above 500k (2b), but it is
  approximate: at rank ≥ 2 the BSD-predicted order is not known to be rational (memo 17 §2.1), so
  "Sha_an within 1e-10 of a square divisible by 3" is evidence, not theorem.
- **Independent confirmation methods at rank ≥ 2 — all closed on this machine:**
  - Stein–Wuthrich p-adic L route: out — additive/semistability conditions at 3 fail for these
    curves (task brief; memo 19 retraction section records a genuine Sage refusal log for rank-3
    curves; sibling t6 probe 13:21 UTC logs the same class of refusal for the 3-Selmer route).
  - Full 3-descent / Cassels–Tate (the method that would *prove* Ш[3] ≠ 0): needs Magma
    (`three_selmer_rank`), and **Magma is not installed** — see §3.4 tool check.
  - Our own descent: circular by construction (it is the object being calibrated).
  - Agent E's direct Q(ζ₃) Selmer rebuild: shares the isogeny approach; the spec itself (3.3)
    correctly demotes it to a cross-check, not an oracle.
- Therefore the spec's oracle — PARI `lfun` at 57 digits + Sage `an_numerical` cross-check +
  integrality/square/3-divisibility acceptance — is **the strongest confirmation available**, and it
  is the *same standard* used for the 33 rank-0/1 controls (which were later proved unconditionally
  by the descent + α-checks, at ranks where Kolyvagin finiteness applies; at rank ≥ 2 no such
  unconditional upgrade exists).

## 3. What "established independent of our descent" can operationally mean

| Meaning | Available? | Tool / cost | Risk |
|---|---|---|---|
| Unconditional proof (theorem) that Ш[3] ≠ 0 | **No in-box route.** Literature has none in-box (2a); no installed tool can produce one (2d). | — | — |
| Certified computation (proof-carrying / interval) | **No.** LMFDB rigor stops at 500k and never covers p-primary Ш; no p-primary Ш field exists in any source checked. | — | — |
| Independent *computation*, BSD-conditional | **Yes — this is what the spec does.** Oracle code (PARI/Sage L-data) is separate code from the descent; independence is enforceable at code level (frozen scripts, sha256 pins, blind ordering, ORACLE_SHA256 before step B). | gp 2.19.1 on PATH (`/opt/homebrew/bin/gp`; lfun probe 31 ms in spec §8); Sage 10.9 off-PATH at `~/Applications/SageMath-10-9.app/.../bin/sage` (binary presence confirmed this session; working install + byte-identical reruns recorded in memo 19's retraction; ~30 s start-up, 10–70 s/curve per sibling timing); Magma absent. | **Epistemic circularity is not removable**: at rank ≥ 2, 3 \| Sha_an does not imply Ш[3] ≠ 0 unless BSD holds for the curve. A "detection success" is agreement with a BSD-conditional prediction. |

### 3.4 Tool-existence check (per memo 19 rules; no tool computation run)

- gp: `/opt/homebrew/bin/gp`, on PATH. Present.
- Sage: off-PATH binary present at the app-bundle path above (`which sage` empty, as expected).
- Magma: **absent** — checked PATH, `/opt` (contains only `homebrew`), `/usr/local/bin`,
  `/Applications`, `~/Applications`, `mdfind -name magma` (no hits), and
  `find ~ -iname '*magma*' -not -path '*/Library/*'` (single hit: a sibling agent's *log* recording
  the absence). Independent corroboration: sibling probe `opencode/t6_sage3/probe02_threemagma.log`
  (13:21 UTC): Sage raises "unable to start magma because the command 'magma -n' failed".
- Consequence: the only machine capable of an unconditional 3-descent/Cassels–Tate certification of
  Ш[3] ≠ 0 at rank ≥ 2 is not on this machine.

## 4. VERDICT

**APPROVE — the spec as written is feasible and is the only reachable route; the owner's §10 approval
is confirmed as sound. No reason to REJECT.** Decisive reason: below 500k, allbigsha exhaustively
shows no rank ≥ 2 curve with 3 | analytic Ш exists; above 500k, no database, table, or literature
construction provides an in-box rank ≥ 2 rational-3-torsion witness with 3 | Ш (2a, 2b, 2c), and no
installed tool can unconditionally certify Ш[3] ≠ 0 at rank ≥ 2 (2d, 3.4). The spec's design —
generate in-box, certify rank twice, use the BSD-conditional analytic oracle at the same standard as
the 33 existing controls, run the descent blind — is not a compromise; it is the maximum the current
evidence and tool landscape allow.

**MODIFY (wording-level; no change to the running procedure is needed):**

1. **§1 and §3.3 — qualify "independent".** Add one sentence: *"Independent of our descent" means an
   independent BSD-conditional computation (separate code, separate inputs), not an independent proof:
   at rank ≥ 2 no unconditional certification method is available with the installed tools (Magma
   absent; Stein–Wuthrich conditions fail at 3; our own descent is circular). Every oracle positive
   is labelled "BSD-conditional" in all outputs.* (The spec already half-says this; make it explicit
   in the Goal, where a reader will stop.)
2. **§5 — rephrase the success criterion.** "Detection success: every oracle positive has e > 0"
   becomes "agreement with the BSD-conditional oracle prediction"; and a positive is never described
   as "Ш[3] ≠ 0 established" but as "3 | analytic Ш (BSD-conditional)". The failure-mode text
   ("blocks any rank-2 detection statement") should say it blocks a *conditional* detection claim.
3. **Header line 3 is stale** (says awaiting approval; §10 records approval; a run is in progress).
   Update or delete it when the spec is next touched (T4 did not edit the spec).
4. **Add the literature context to the final report** (not needed for the run): Wu–Zhu, arXiv
   2611.29541 (2026-11-22), is the only rank-2 construction with Ш[3^∞] ≅ (Z/3)^{2m} found in this
   search; it is out of box (no rational 3-torsion; 78-digit parameter; preprint). Fisher's table and
   Groen–Top are rank 0/1 only; Miller 2011 is ran ≤ 1 only.
5. **If the owner's actual requirement is an *unconditionally certified* Ш[3] ≠ 0 witness with
   rational 3-torsion at rank ≥ 2: the honest answer is that none is currently reachable with
   installed tools, and the run should be DEFERRED until Magma (or an equivalent certified
   Cassels–Tate toolchain) is installed, or until a peer-reviewed in-box witness appears.** This
   memo does not recommend that reading of the spec — §3.3 as written is conditional and the owner
   approved it — but the distinction must be stated plainly so the approval is not later read as
   promising more than it delivers.

## 5. Interaction with the triage (Q4/Q5 gating)

The owner's other session gated its Q4/Q5 ideas on "the rank-2 oracle yielding a certified
Ш[3] ≅ (Z/3)^2 witness". Under §3 above, "certified" can only ever mean **BSD-conditional** with the
installed toolchain — an unconditional-certification gate is unsatisfiable and would keep Q4/Q5
gated forever. Recommendation: restate the gate as
*"≥ 10 unforced oracle positives (3 | Sha_an(E)·Sha_an(E′), Sha_an square, BSD-conditional) that
survive the Sage verification step and blind-descent agreement (e > 0 wherever the oracle predicts
s > 0), all labelled BSD-conditional"*, or keep Q4/Q5 gated on a tool (Magma) that is not installed.
State of the sibling run at this memo's writing: stopping rule met at 12:45 UTC (10/10 unforced per
`logs/oracle.log`); Sage verification in progress; blind descent not yet started. Whether the
positives will survive verification and descent is the sibling's result, not claimed here.

## 6. Integrity statement

No descent run, no curve computation, no curve claim, no spec edit by this agent. Every literature
claim above comes from a source fetched 2026-12-27 (log in `opencode/t4_feasibility/access_log.md`);
items not reached are marked NOT REACHED (Jetchev–Lauter–Stein unconditional status). Counts about
the sibling run are quoted from its own logs. The oracle's 10 positives are reported as a log count,
not as witnesses. BSD remains OPEN; no #Sha cardinality claim is made anywhere in this memo.

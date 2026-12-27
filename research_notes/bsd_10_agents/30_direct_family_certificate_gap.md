# 30 — Full-family direct descent: the measured certificate gap (direct vs Cassels-ratio)

Date: 2026-12-27 (run completed ~14:5x). Coordinator memo. The full-family direct run of
`sel_phi_direct.py` (agent E's independent implementation, sha256 `b936ae91…`, provenance copy in
`evidence/sha3_direct_family_2026-12-27/`) over all 3,827 family curves is COMPLETE, and the
certificate gap versus the Cassels-ratio pipeline is now MEASURED. BSD remains OPEN; no #Sha
claim; the family result's framing (machine-bounded, internal, external review pending) is
unchanged — this memo adds evidence, it is not a review.

## 1. Run description

- Input: all 3,827 rows of `family_list.tsv` (cols 1–5: label, model, T, rank, gens) —
  `direct_family_input.tsv`, checksummed in `INPUT_SHA256SUMS`; split into 5 chunks of 766.
- Launch history (honesty note): a launch-argument typo initially directed chunks ac–ae output to
  `chunk_a*_log.txt`; the files were single-writer and intact (0 parse errors), renamed to
  `chunk_*_out.jsonl` before any analysis. No data was lost or re-run.
- Run stats: total 14,456 s CPU; median 3.52 s/curve; max 16.42 s/curve. Outputs: 5 ×
  `chunk_*_out.jsonl` (3,827 records), `gap_comparison.json`, `GAP_SUMMARY.md`, `SHA256SUMS`.

## 2. Results (measured)

| check | outcome |
|---|---|
| joined against ratio `results.jsonl` | **3,827 / 3,827** |
| dim Sel^φ, dim Sel^φ̂, excess mismatches | **0** |
| errors / incomplete records | **0 / 0** |
| duality_sum_ok at EVERY prime of EVERY curve | **true (3,827/3,827)** |
| excess_direct = 0 everywhere | **true** |
| task-2 consistency (agent E's 202 family curves) | **202 / 202 exact matches** |

The task-2 consistency includes the three named curves computed from DIFFERENT models
(1862a1_E5 in task 2: original model [−7,0,7,0,0], T=(0,0); this run: minimal model
[1,0,1,−75,242], T=(4,1); likewise 201042o1/308691b1 via their family rows) — confirming the
direct method is model-independent. (Task 2's 28 rank-1 + 6 rank-0 controls are not family
members and are not in the family input, by design.)

## 3. The certificate gap (the measured artifact)

### 3.1 Trust delta — what the direct method eliminates, adds, and shares

**Eliminated by the direct method** (each was a cited dependency of the ratio pipeline):
1. Cassels' Selmer ratio — original J. reine angew. Math. 217 (1965) paywalled/NOT REACHED,
   bridged via Miller–Stoll arXiv:1010.3334 §6 (memo 23 §3).
2. Schaefer's local-image lemma — J. Number Theory 56 (1996) 79–114 Lemma 3.8, cited
   (arXiv:1507.08324 reached; memo 23 §1, memo 26 item 4).
3. Tamagawa-number + u-scaling bookkeeping at p=3 (memo 23 §2).

**Added by the direct method:**
1. ONE cited theorem: local Tate duality — the φ and φ̂ Kummer images are exact annihilators in
   H¹(Q_p, Z/3) (dim 2 for p=3 or p≡1 mod 3, else 1). **Source pinning pending T2/memo 32.**
2. A MACHINE-CHECKED per-prime dimension sum: dim W_φ + dim W_φ̂ = dim H¹(Q_p, Z/3) forces both
   sampled spans to equal the images (both are lower bounds; equal dimension sum forces equality).
   Verified at every prime of every curve: 3,827/3,827 (Section 2).

**Shared by both methods (NOT eliminated):** rank + generators from Cremona's tables
(machine-bounded — two 2-descents + tables; the direct method takes the SAME rank/gens input);
PARI/GP elliptic-curve arithmetic; the Velu-model construction.

### 3.2 Completeness — the qualitative difference

The ratio method's completeness is an AUDITED ARGUMENT: span ⊆ image + Schaefer equality +
span meets formula ⟹ image = span (memo 26 item 3c; the audit verified the chain, with the
REPRO duality check closing 237 curves). The direct method's completeness is a PER-PRIME
MACHINE CERTIFICATE: the duality-sum check is computed and recorded per prime per curve
(`duality_sum_ok` in every record). For the family claim, the direct method therefore carries
the STRONGER completeness certificate: not "an argument that was audited" but "a check that ran
on all 3,827 × |S| primes". The memo-11 / memo-20 §7.5 / memo-26 completeness caveats are closed
family-wide FOR THE DIRECT CHAIN; the ratio chain remains audited-and-correct.

### 3.3 Sizes and cost (JSON record bytes as the size proxy; wall time)

- Certificate record size: direct 3,781,505 B total vs ratio 4,155,944 B — the direct records
  are ~9% SMALLER despite carrying the extra duality fields (the ratio records carry more
  local c_v / Schaefer / spans bookkeeping).
- Cost: direct 14,456 s CPU total (median 3.52 s/curve) vs the ratio family run's ~4,900 s
  per-curve total (tex L173) — the direct method costs ≈3× the ratio method per curve, buying
  the trust delta of §3.1.

## 4. What changes, what does not

**Changes:** the family Ш[3]=0 statement (3,827 curves / 3,563 isogeny classes) now rests on TWO
independent computations in exact agreement — the ratio method (cited-theorem chain) and the
direct method (one cited duality theorem + machine-checked dimension sums). The direct method is
the stronger certificate for the note: cited dependencies 3 → 1 (one of the 3 having a
paywalled original), and the completeness caveat closed per-prime by computation rather than by
audited argument.

**Does not change:** BSD remains OPEN; no #Sha claim is made or implied; the rank/gens input
stays machine-bounded in BOTH methods; the claim's review posture is unchanged (internal,
machine-bounded, external review pending — memo 20's ACCEPT-WITH-CAVEATS and this memo's
measurements are evidence, not review); nothing here touches the grid (integration still awaits
the owner's go, type-checker-guarded).

## 5. Pending integrations

- T5 integration draft Block 5 (trust-inventory placeholder): this memo supplies the measured
  half; the duality-theorem SOURCE (T2/memo 32) is the last pending marker before the trust
  inventory is submittable.
- Paper/`FAMILY_RESULT` direct-method section: owner/parallel-session decision (their files);
  the numbers above are ready to drop in.
- Grid: the `sha_3` cells for the family (if added) should cite BOTH chains with this memo as
  the agreement artifact.

## 6. Artifacts

`evidence/sha3_direct_family_2026-12-27/`: `sel_phi_direct.py` (+`SCRIPT_SHA256.txt`),
`direct_family_input.tsv` + 5 chunks (+`INPUT_SHA256SUMS`), 5 × `chunk_*_out.jsonl`
(3,827 records), `compare_direct_vs_ratio.py`, `gap_comparison.json`, `GAP_SUMMARY.md`,
`SHA256SUMS`. Scratch/consistency-check logs: this session's shell output (comparison + task-2
consistency run inline; re-runnable from the staged script).

## 7. Addendum (post-memo): a SECOND full-family direct run exists — cross-check EXACT

A parallel session independently completed a full-family direct run:
`evidence/sha3_direct_selmer_full_2026-12-27/` (RESULT.md; 3,827 records; 0 errors; 0 incomplete;
0 dim/excess mismatches vs the stored ratio results; `all_match: true`; the SAME script
sha256 `b936ae91…` = agent E's original; that run was interrupted once and resumed — 91 curves via
`rem_*.jsonl`; timings: total 12,998.1 s, mean 3.396 s, median 3.04 s, max 16.34 s; comparison
logic `research/ops/run_direct_full.py` + resume helper). The paper's tex L295 (Limitations,
Sel^φ item) cites that directory.

Coordinator cross-check (this lane, run inline): joining both runs on label — **3,827 common
labels, 0 only-theirs, 0 only-mine, 3,827 matched, 0 mismatches, 0 errors** on
(dim_sel_phi_direct, dim_sel_phihat_direct, excess_direct, complete). Both runs use the identical
script (sha256 `b936ae91…`). This is therefore a full-family **reproducibility artifact**: same
script, two independent executions (different input chunking, different machine load, one with an
interruption + resume), exact agreement — and both runs independently reproduce the ratio method's
stored results on every curve (theirs vs stored: RESULT.md; mine vs stored: §2 of this memo).

Citation reconciliation for the data note: tex L295 cites `sha3_direct_selmer_full_2026-12-27/`;
this memo (§§1–3) describes `sha3_direct_family_2026-12-27/`. Both are complete and in exact
agreement; the note may cite the paper's directory as primary with this memo's directory as an
independent exact-agreeing rerun (recommended wording: T5 integration draft, addendum A4). No
conflict; the trust inventory (memo 32 §5 + T5 Block 5) is unaffected — the direct method's
dependencies are identical in both runs.
# 33 — Stratum-level diagnostic of the family descent statistics (T3, 2026-12-27)

Question: within local-type (and other) strata of the 3827-curve Sha[3] family, does the
descent machinery actually *vary* — or is it blind (constant statistics that would certify
nothing)? Also: is every stratum parity-clean, and what is theorem-forced?

Status: pure data analysis of existing files; no new computations on curves. Machine-bounded
inputs only. **BSD remains OPEN. No #Sha cardinality claim is made here.**

## 1. What was run (integrity, memo 19 rules)

- Script: `research/cqrf/problems/millennium/evidence/sha3_stratum_diag_2026-12-27/stratum_diag.py`
  (sha256 `a22dbffb582799a8bcc22afd7d7028e0ec3ae8e94423ddb9bb367d48a2635c33`), Python 3.15.2,
  run 2026-12-27T13:33–13:36 UTC, exit 0, elapsed 1.8 s. Run log: `run.log` in the same
  directory. Every number below was computed by that script from the hashed inputs; nothing
  is quoted from memory. Claimed numbers from the documents were *parsed out of those files*
  (regexes in the script) and compared; all comparisons are recorded in `stratum_diag.json`.
- Outputs (all in `evidence/sha3_stratum_diag_2026-12-27/`, hashes in its `SHA256SUMS`,
  verified with `shasum -c` from the millennium root): `stratum_tables.md`,
  `stratum_diag.json` (all per-stratum counts), `run.log`, `SHA256SUMS`.
- Inputs (sha256): results.jsonl `37fa86bf…36d2` (identical to the hash recorded in
  `n2_audit.json` — the data file is untouched), P3_FORMULA_CHECK.md `1d612087…8d9de`,
  FAMILY_RESULT.md `0bea994d…2631`, summary.txt `a9e94d7d…1572`,
  paper/audit/audit_family.out `baaaa7e2…67b91`, tooling/sha3_family_summary.py
  `e32e0938…346e` (source of the Kodaira-code decoding, reused verbatim).
- Write scope: only the new evidence directory and this memo. No existing file edited
  (the repo showed unrelated `M` entries from parallel sessions; none are mine).
- Tools: python3 only. No Sage/PARI needed (nothing recomputed on curves).

## 2. Field notes — adaptations (required by memo 19)

Verified by reading `tooling/sha3_family_run.py` (lines 46–72, the runner that produced
results.jsonl) and by scanning every record's keys:

- `all_local_spans_meet_formula` was **renamed** to `spans_ok` in the family records. Used
  `spans_ok` for the meet-formula check.
- `local[*].h` (hdim) was **not copied** by the runner (only c_E, c_Ep, mu3_in_Qp,
  dim_alpha_formula, sampled_span_size were kept). Not needed: hdim is deterministic per
  prime and the formula checks below use dim_alpha_formula directly.
- `ratio_from_local_dims` was **not copied** into the family records (exists only in the
  full per-curve certificates; per review item D-M2 it equals cassels_ratio_exp by algebra).
  Instead verified the identity `cassels_ratio_exp = dim_sel_phi - dim_sel_phihat` on all
  3827 records (holds 3827/3827).
- Kodaira symbols at p ≠ 3 are **not in the records** (only at p=3, under `local3`, as
  integer codes). The p=2 secondary stratification therefore uses the (c_E, c_Ep) Tamagawa
  pair at 2 plus presence/absence of 2 in S — stated here, not silently substituted.
- `torsion` is a string ("[3]", "[6]", "[6, 2]"); kept verbatim as a stratum key.
- The task prompt placed `root_number_by_rank` in FAMILY_RESULT.md; it is actually in
  `paper/audit/audit_family.out` (line 10). FAMILY_RESULT.md carries the Selmer splits and
  the torsion/rank facts. Cross-checked against the file where the line actually lives.
- Kodaira integer codes decoded with the map from `tooling/sha3_family_summary.py`
  (KOD = {1:I0, 2:II, 3:III, 4:IV, −1:I0*, …, −4:IV*}; k>4 → I{k−4}; k<−4 → I{−k−4}*),
  the same decoding the existing summary.txt table uses.

## 3. Strata

| stratification | strata | notes |
|---|---|---|
| primary: (Kodaira E, Kodaira E') at p=3 | **30** | from `local3`; some pairs hold 2 refined types |
| refined local types (v3(N), Kodaira pair, c3 pair) | **41** | the "41 local types" of P3_FORMULA_CHECK.md |
| (rank, torsion) | 4 | (2,[3]) 3539; (2,[6]) 271; (3,[3]) 16; (2,[6,2]) 1 |
| S-size | 6 | sizes 2..7; 3 ∈ S always (3827/3827) |
| p=2 (Tamagawa pair + presence) | 17 | 705 curves have 2 ∉ S |

Full per-stratum tables (n, rank dist, w dist, splits, cassels_ratio_exp dist, dim α at 3,
φ'(0)_N dist, v3(N) dist, seconds; plus the all-true check table) are in
`evidence/sha3_stratum_diag_2026-12-27/stratum_tables.md`. Every stratification partitions
all 3827 records; per-stratum n and seconds sum to 3827 and 4903.2 s in all five.

## 4. Diagnostic answers

**(a) Does cassels_ratio_exp vary across strata? YES — the method is not blind.**
Global values: {−3: 981, −1: 1980, 0: 12, 1: 817, 2: 4, 3: 33} — six distinct values, not
one constant. It varies *within* strata too: 27/30 primary strata, 35/41 refined types,
3/4 (rank,torsion) strata, 6/6 S-size strata, 16/17 p=2 strata contain more than one value.
Examples: the (I0,I0) stratum (n=1345, good reduction at 3) contains all six values; the
(rank,torsion) = (2,[3]) stratum (n=3539) contains {−3,−1,1,3}; the (3,[3]) stratum
(n=16) contains {0,2}. Rank-3 curves sit at ratio exponents 0 and 2, rank-2 at −3,−1,1,3.

**(b) Do the local-image dims vary as P3_FORMULA_CHECK predicts? YES, exactly.**
- dim α at 3 is constant within **all 41** refined types (and φ'(0)_N is constant within
  each type too), as the formula dim = v3(c3(E)/c3(E')) + 1 − v3(φ'(0)_N) requires.
  Recomputed per record: the formula holds on **3827/3827** records.
- (IV,IV*) at v3(N)=4: c3 = 3/3 → dim 1, **100** curves; c3 = 3/1 → dim 2, **77** curves;
  φ'(0)_N = 1 in both groups (the Tamagawa-ratio contrast). Matches the claim 100/77.
- v3(N)=3, c3 = 3/1 in both: (IV,II) has φ'(0)_N = 3, dim 1, **99** curves; (IV*,II*) has
  φ'(0)_N = 1, dim 2, **157** curves (the scaling-term contrast). Matches 99/157.
- φ'(0)_N = 1 for **3105** curves, = 3 for **722** (computed from the u-ratio in the
  records; matches the claim and n2_audit's `phi0_neron_values`).
- `dim_phi_side` is not in the family records (dropped by the runner); at p=3 it equals
  2 − dim α by the script's identity — noted, not used as data.

**(c) Parity: 3827/3827 in every stratum. YES.** `parity_ok` and `rank_parity_ok` are true
in every stratum of all five stratifications (98 strata total, 0 failures). No stratum-level
parity failure.

**(d) Spans / meet-formula failures: NONE.** `spans_ok` (= all_local_spans_meet_formula) is
true in every stratum; independently, sampled_span_size = 3^(dim α formula) at p=3 on
3827/3827 records. `excess` is 0 on all 3827; the single conclusion string is
"Sha(E)[3]=0 and Sha(E')[3]=0" on all records.

**(e) Root numbers: forced pattern confirmed, and it is theorem-forced.**
Computed root_number_by_rank = {(2, +1): 3811, (3, −1): 16} — matches the audit line
`root_number_by_rank {(2, 1): 3811, (3, -1): 16}` in `paper/audit/audit_family.out` exactly.
w = (−1)^rank on all 3827 records; within-stratum violations: zero in every stratum
(rank-2 curves carry w=+1, rank-3 carry w=−1, in every stratum that contains them).
Consequence: given Ш[3^∞] = 0 for the family (FAMILY_RESULT.md, with the socle/isogeny
argument), the parity theorem (T. and V. Dokchitser, Annals 172 (2010) Thm 1.4, with the
Cassels product formula, J. Reine Angew. Math. 658 (2011) — as cited in FAMILY_RESULT.md)
forces w by rank parity. So within-stratum root-number variation is **zero BY THEOREM**: w
carries no information beyond rank parity, and the informative sensitivity diagnostics are
(a)–(d) only. (The per-curve machine check `rank_parity_ok` agrees with this on all 3827.)

## 5. Cross-checks — zero mismatches (flagged loudly per task: there are none)

- P3_FORMULA_CHECK.md claimed counts (100, 77, 99, 157, 3105, 722, "41 local types"):
  **ALL MATCH** the recomputed values.
- summary.txt 41-type table: recomputed 41 types, key sets and per-type {dim: count}
  identical, **0 mismatches**.
- FAMILY_RESULT.md "Selmer splits" line (rank 2: (1,2) 1980, (0,3) 981, (2,1) 817, (3,0) 33;
  rank 3: (2,2) 12, (3,1) 4): per-stratum splits sum to these values **within every one of
  the five stratifications** (each is a partition of the same 3827 records).
- audit_family.out lines cross-checked and matched: root_number_by_rank, rank_dist,
  torsion_dist {[3]:3555, [6]:271, [6,2]:1}, excess_dist {0:3827}, S_size_dist,
  splits_(rank,phi,phihat), n_local_types 41, phi0N_values, seconds_sum 4903.2.
- Per-record identities (my own recomputation, 3827/3827 each): Schaefer dim formula at 3;
  sampled span = 3^dim at 3; cassels_ratio_exp = dim_sel_phi − dim_sel_phihat; 3 ∈ S.

**Total cross-check mismatches: 0** (P3_FORMULA_CHECK 0, summary.txt types 0, FAMILY splits
0, audit lines 0). The family evidence is internally consistent at stratum level.

## 6. Summary — what varies vs what is theorem-forced

- **Varies (the method's sensitivity):** cassels_ratio_exp (6 values, varying within
  strata); Selmer splits (6 rank-consistent patterns); dim α at 3 (values 0, 1, 2 across
  the 41 types, constant within each type); φ'(0)_N (1 vs 3, 3105 vs 722); S-size (2..7);
  runtime (4903.2 s total). A constant statistic anywhere would have signalled blindness;
  none of the informative ones is constant across strata.
- **Constant by design/theorem:** dim α at 3 within a local type (Schaefer's formula: the
  type fixes both terms); w within a rank (parity theorem, given Ш[3^∞]=0 — machine-agrees
  via rank_parity_ok on all 3827); excess = 0 everywhere (that is the family result).
- **No stratum-level parity failure, no spans/meet-formula failure, no count mismatch**
  against P3_FORMULA_CHECK.md, summary.txt, FAMILY_RESULT.md, or audit_family.out.

BSD remains OPEN. This memo adds a consistency/sensitivity diagnostic only; it proves
nothing new about Sha or BSD.
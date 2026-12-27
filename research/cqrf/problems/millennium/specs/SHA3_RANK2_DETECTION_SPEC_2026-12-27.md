# Specification and verification document: rank >= 2 detection controls for the 3-isogeny descent (2026-12-27)

Status: SPECIFICATION ONLY, awaiting the owner's approval. No search has been run. BSD remains OPEN; nothing here bears on it.

## 0. Background (from project files, read for this spec)
- `evidence/sha3_family_2026-12-27/FAMILY_RESULT.md`: excess 0, hence Sha(E)[3] = Sha(E')[3] = 0, for 3,827 curves (3,811 rank 2, 16 rank 3) with a rational 3-torsion point and conductor < 500,000.
- Detection (excess > 0 when 3-torsion in Sha is present) is calibrated at rank 0 (5 controls, plus 53 excess-2 curves in D-T1 of `specs/SHA3_ADVERSARIAL_REVIEW_2026-12-27.md`) and rank 1 (28 controls, `evidence/sha3_positive_rank_controls_2026-12-27/CONTROLS_RESULT.md`).
- `allbigsha_comparison.json`: no rank >= 2 curve with 3 | analytic Sha below conductor 500,000. Detection at rank >= 2 is untested.
- The descent identity (`specs/SHA3_P3_PROOF_2026-12-27.md`, section 4): dim Sel^phi + dim Sel^phihat = r + 1 + dim Sha(E)[phi] + dim Sha(E')[phihat]. Excess = left side - (r + 1). A rank input that is too high hides Sha; so rank must be certified, not taken on trust.
- `specs/SHA3_NOTE_ACTION_PLAN_2026-12-27.md`, addition 2: this search is outside the note unless the owner approves this spec.

## 1. Goal
Find curves E/Q of rank >= 2 with a rational point T of order 3 such that Sha(E)[3] or Sha(E')[3] is nontrivial (E' = E/<T>), established by a method independent of our descent. Then run the unchanged descent on them blind and compare. These are positive controls for detection at rank 2. A rank-3 arm is optional (see 4.4).

Non-goals: no new claim about the 3,827-curve family; no BSD claim; no change to the note's frozen claim unless the owner decides so afterwards.

## 2. Candidate sources: what is known and what must be checked

| # | source | what is actually known | status |
|---|---|---|---|
| S1 | Tate normal form y^2 + a1 xy + a3 y = x^3, T = (0,0), integer (a1, a3) in a box | Every E/Q with a rational point of order 3 has such a model (standard; same reduction the descent code performs in `setup`). Probe (this spec): [a1,a2,a3,a4,a6] = [22,0,57,0,0] has conductor 519,213, w = +1, `ellrank` = [2,2,0], analytic Sha 1.000... in PARI and 1.0000000000000000 in Sage. So rank-2 curves above 500k are easy to produce. How often 3 divides Sha among them is unknown. | usable; frequency unknown |
| S2 | j = 0 subfamily y^2 = x^3 + m^2 (T = (0, m)), equivalently a1 = 0 in S1 | The 3-isogeny Selmer groups of y^2 = x^3 + n^2 are studied in arXiv 2211.06062 (title seen in a web search; content not read: to verify). Bhargava-Elkies-Shnidman, arXiv 1610.05759, show the average phi-Selmer size in y^2 = x^3 + k depends strongly on Tamagawa numbers of E_k and E_{-27k} (from the abstract as returned by search; to verify). This suggests the subfamily can be steered towards large Selmer groups. | to verify |
| S3 | Tamagawa-ratio enrichment inside S1/S2 | From the project's own Cassels formula: dim Sel^phi - dim Sel^phihat = t, with t = sum_p v3(c_p(E')/c_p(E)) + v3(u_E') - v3(u_E). Large |t| raises Selmer size. Caution: if |t| > r + 1 the excess is forced to be positive by the formula itself, so such a control tests the code's arithmetic but not detection. Every control is labelled "forced" (|t| > r + 1) or "unforced". | method, internal |
| S4 | LMFDB above conductor 500,000 | LMFDB Completeness page (fetched 2026-12-27): the database consists of all curves of conductor < 500,000, all curves with 7-smooth conductor, and all curves of prime conductor <= 300,000,000; 3,824,372 curves, max conductor 299,996,953. API probes (2026-12-27): `torsion=i3&rank=i2&sha=i9` returned no rows; `torsion=i3&rank=i2` sorted by conductor has 1190700.ci2, .eh2, .cs2 (7-smooth, sha 1) above 500k. Queries for torsion 6 and the 1190700 class were blocked by a reCAPTCHA after about seven requests. Prime-conductor curves with nontrivial torsion are expected to be very few (Mestre-Oesterlé; to verify), so S4 is probably limited to 7-smooth conductors. How LMFDB obtains `sha` at rank 2 is not stated on that page (to verify on its "Reliability" page). | must be checked by the owner or by a non-automated route; likely empty |
| S5 | Literature lists | Fisher's tables of elements of order 3 in Sha (dpmms.cam.ac.uk/~taf1000/g1data/order3.html): ranks 0 and 1 only (as reported by search; to verify). Groen-Top, arXiv 2102.11737: explicit Sha[3] elements on rank-0 curves (to verify). No rank >= 2 construction with rational 3-torsion and proven Sha[3] was found in one search round. | no rank-2 source found |
| S6 | Stein-Watkins database (large, incomplete, conductors up to 10^8 for some ranges) | Recalled, not checked: coverage, size and licence to verify. It would need a download (owner approval required). | open decision |

## 3. Method

### 3.1 Generation (S1 + S2, with S3 labels)
- Enumerate primitive (a1, a3) with 0 <= a1 <= A, 1 <= a3 <= B (box set by the owner; proposal A = 200, B = 2000), discriminant nonzero, conductor N with 500,000 <= N <= 10^8 (cap keeps L-function work cheap).
- Keep only w(E) = +1 (needed for 3.3) and PARI `ellrank` lower bound >= 2.
- Record t (S3) for every kept curve. Two arms, chosen before any Sha is computed:
  - Arm U (unenriched): a fixed-seed random sample of kept curves.
  - Arm T (enriched): kept curves with |t| >= 2, ordered by |t|.
- Remove duplicates by isomorphism class (`ellidentify` cannot be used above the tables; use j-invariant plus minimal model).

### 3.2 Rank certification (r = 2)
- PARI `ellrank(E)`: lower bound = upper bound = 2, with 2 explicit points.
- Second implementation: Sage `E.rank(algorithm='mwrank_lib', only_use_mwrank=True)` with `proof=True`; must agree. Any disagreement or unproved bound: curve excluded and listed.
- Independence of the generators: regulator of the height matrix > 0 (closes D-M5 for this set).
- Saturation: PARI `ellsaturation(E, gens, B)` (present in PARI 2.19.1, checked); B = 1000 proposed, and at least saturation at 3 must be proved, since a non-3-saturated basis divides Sha_an by 9 and would mislabel a control.
- The same for E', with generators mapped by `ellisogenyapply` and resaturated.

### 3.3 Independent establishment of 3 | Sha (the oracle)
Primary oracle, analytic Sha of E and of E' (BSD-conditional, the same standard used for the rank-0 and rank-1 controls, which were selected from Cremona's analytic Sha):
- L(E,1) = 0 exactly via modular symbols (Sage `E.modular_symbol()` value at 0, or PARI `msfromell`); L'(E,1) = 0 is automatic from w = +1. So analytic rank 2 is certified once L''(E,1) is shown nonzero numerically.
- L''(E,1) by PARI `lfun(E,1,2)` at 128-bit or more, cross-checked by Sage `E.sha().an_numerical(prec=...)` (both probed on the S1 curve: agree to the printed digits).
- Sha_an = (L''(1)/2) / (R * Omega * prod c_p / #tors^2), with PARI `ellbsd` giving Omega * prod c_p / #tors^2.
- Accept as a control only if Sha_an is within 10^-10 of an integer, is a square (expected if Sha is finite), and 3 divides Sha_an(E) * Sha_an(E').

Secondary, non-BSD evidence (optional, not fully independent): agent E's direct Q(zeta_3) Selmer rebuild (`evidence/sha3_repro_2026-12-27/sel_phi_direct.py`) gives Sel^phi without Cassels' formula; with the proved rank it proves dim Sha(E)[phi] unconditionally. It shares the isogeny approach, so it is reported as a code cross-check, not as an independent oracle. A full 3-descent or a Cassels-Tate computation is not available: Sage `three_selmer_rank` needs Magma, which is not installed (probe: "unable to start magma").

### 3.4 Blind run of the descent
- Step A writes `candidates.tsv` in the runner format (label, model, T, rank, gens, w, torsion) with no Sha field, and separately `oracle.jsonl`; sha256 of `oracle.jsonl` recorded in `ORACLE_SHA256` before step B.
- Step B: `tooling/sha3_family_run.py candidates.tsv results.jsonl --workers 6`, with `sha3_family_run.py` and `sha3_isogeny_descent.py` byte-identical to the family run (sha256 checked against `evidence/sha3_family_2026-12-27/INPUT_SHA256SUMS`). Probe: the runner accepted the off-table S1 curve, returned excess 0, parity and spans OK, 0.82 s.
- The descent sees every kept curve in both arms, not only the oracle positives, so false positives are measured too.
- Step C: `compare.py` joins results to the oracle and writes `comparison.json`.

## 4. Budget, stopping rule, tools
- Tools: PARI/GP 2.19.1 at `/opt/homebrew/bin/gp`; Sage 10.9 at `~/Applications/SageMath-10-9.app/Contents/Frameworks/Sage.framework/Versions/10.9/local/bin/sage` (start-up about 30 s, so batch curves per Sage call); python3.14.
- Measured cost (one probe each, not a benchmark): `lfun(E,1,2)` 31 ms at N = 519,213; descent 0.82 s. `ellrank` time above 500k was not measured; a timing on 20 curves is the first step of the run.
- Proposed budget: 6 workers, at most 8 hours of wall time in total, at most 50,000 curves passing the rank filter. Per-curve timeout 300 s for `ellrank`, 600 s for the oracle; timeouts are logged, never silently dropped.
- Stopping rule: stop when there are at least 10 positive controls including at least 3 unforced (Arm U, or Arm T with |t| <= r + 1), or when the budget is spent, whichever comes first. The descent (step B) runs once on the frozen candidate list.
- 4.4 Rank 3 (optional): analytic rank 3 cannot be certified the same way (w = -1, L'(1) = 0 is not provable in general), so any rank-3 control would rest on a numerical L'(1) ~ 0. Proposed: excluded from the success criteria; reported separately if the owner wants it.

## 5. Success criteria and failure modes
Per curve, with e = excess and s = v3(Sha_an(E)) + v3(Sha_an(E')):
- Detection success: every oracle positive (s > 0) has e > 0. The exact value of e is compared with the dimensions implied by Sha_an; on all previous controls e matched (Sha_an = 9 gave e = 2). A difference in value with e > 0 (for example Sha_an = 81 could be (Z/9)^2, dimension 2) is reported and analysed, not counted as a miss.
- Detection failure (the result that would count against the descent): any rank-certified, saturated, oracle-positive curve with e = 0. One such case is reported as a failure of the method at rank 2 and blocks any rank-2 detection statement.
- False positive: e > 0 with s = 0. This means a rank error, a Sha_an error or a descent bug; investigated and reported, never discarded.
- Overall success: at least 3 unforced positive controls, 0 failures, 0 unexplained false positives. Forced controls alone count only as "the code's arithmetic agrees", not as detection.
- Negative search result: if no oracle positive is found, the report says so, with the box, the counts at every filter, the timeouts, and the sentence "detection at rank >= 2 remains untested". No rate or density is extrapolated from it.

## 6. Verification checklist (to be completed at delivery)
- [ ] Script hashes for the descent match the family run.
- [ ] Every control: `ellrank` lower = upper = 2, mwrank agrees, regulator > 0, saturated (bound recorded), for E and E'.
- [ ] Every control: L(E,1) = 0 exactly, w = +1, L''(1) from PARI and Sage agree to 20 digits, Sha_an integer within 10^-10.
- [ ] `ORACLE_SHA256` written before the descent run; run log ends FINISHED, EXIT = 0.
- [ ] Parity and span checks hold on every curve.
- [ ] Every curve in candidates.tsv has a row in comparison.json; counts reconcile at each filter.
- [ ] Each control labelled forced or unforced, with t.
- [ ] Every external claim in the result marked sourced or "to verify".
- [ ] Output folder: `evidence/sha3_rank2_controls_<date>/` with INDEX.md, SHA256SUMS, RESULT.md.

## 7. Constraints
- BSD stays OPEN in every output.
- No edits to `bsd_evidence.json`, `tooling/registry.py`, `specs/BSD.md`; no `millennium --write`; no commits.
- No edits to the descent scripts; any helper is a new file.
- No deletions. LMFDB: no automated scraping and no CAPTCHA bypassing; LMFDB queries beyond the probes are done by the owner or through an approved bulk download.
- No downloads without the owner's approval.

## 8. Feasibility probes run for this spec (each under a minute)
1. PARI: S1 curve [22,0,57,0,0], N = 519,213, `ellrank` [2,2,0], `ellsaturation` present, analytic Sha 1.0000 (scratch `rank2spec/probe1.gp`).
2. Descent runner on that curve: excess 0, checks OK (scratch `rank2spec/probe_out.jsonl`).
3. Sage 10.9: `an_numerical` = 1.0000000000000000 on the same curve; `three_selmer_rank` fails (no Magma).
4. LMFDB API: maximum conductor 299,996,953; no rank-2, torsion-3, Sha-9 rows; rate limited by reCAPTCHA after about seven requests.
5. Web search: no rank >= 2 literature construction with rational 3-torsion and Sha[3] found (one round).
Scratch folder: `/private/tmp/claude-501/-Users-mac-Desktop-QuranFrontier/3b6af33c-a1a7-4251-838b-897d9eb67ec6/scratchpad/rank2spec/` (temporary).

## 9. Open decisions for the owner
1. Approve the box (A = 200, B = 2000, 500k <= N <= 10^8) and the budget (8 h, 6 workers, 50,000 rank-filtered curves).
2. Accept analytic Sha (BSD-conditional) as the oracle, as for the rank-0/1 controls, with the Q(zeta_3) rebuild as a secondary cross-check only.
3. Whether forced controls (S3, |t| > r + 1) are reported at all, or only unforced ones.
4. Rank 3: excluded (proposed) or reported separately.
5. LMFDB above 500k (7-smooth set): the owner runs the query in a browser, or skip it.
6. Stein-Watkins database: download (size and licence to check first) or skip.
7. Whether a successful result enters the note (it changes "calibrated at ranks 0 and 1"), which would need a new manifest entry under the freeze rule.

## 10. Owner decision (2026-12-27)
The owner approved this spec with the proposed box and budget: "approve the rank-2 spec with the proposed budget". Decision 1 is therefore settled (A = 200, B = 2000, 500k <= N <= 10^8; 8 h, 6 workers, at most 50,000 rank-filtered curves).
How the run treats the other decisions, which the owner did not address separately:
- 2: analytic Sha is used as the oracle, as written in section 3.3. It stays BSD-conditional and is labelled so in every output.
- 3: forced controls are kept, labelled forced, and listed separately. They do not count toward detection success (section 5).
- 4: rank 3 is excluded, as proposed.
- 5 and 6: skipped. There is no LMFDB query beyond the probes and no Stein-Watkins download, because the owner has not approved downloads.
- 7: no change to the note. Any result waits for the owner.
Code freeze: another task is hardening `tooling/sha3_isogeny_descent.py` at the same time. The run uses byte-identical copies of the family-run scripts, checked against `evidence/sha3_family_2026-12-27/INPUT_SHA256SUMS`, not the working-tree file.

#!/usr/bin/env python3.14
"""Assemble paper/NUMBER_AUDIT.md from the hand-checked rows below plus the per-cell table rows
in audit_tex_tables.out, and count the verdicts. Also writes coverage.out: every tex line holding
a digit that has no audit row and is not on the non-data list.
Run after all other audit scripts:  python3.14 -I paper/audit/build_number_audit.py
"""
import hashlib
import re
from collections import Counter
from pathlib import Path

A = Path(__file__).resolve().parent
P = A.parent
M = P.parent
TEX = P / "sha3_family_note.tex"
tex_sha = hashlib.sha256(TEX.read_bytes()).hexdigest()
FL = (A / "family_list.diff.out").read_text().strip() if (A / "family_list.diff.out").exists() else "not run"

E = "evidence/"
FAM = E + "sha3_family_2026-12-27/"
RES = FAM + "results.jsonl"
AU = "paper/audit/"

# (tex line, claim, source file, recomputed value, verdict)
R = [
 (30, "title: conductor below 500 000", FAM + "family_list.gp (forell 1..499999)", "max N in RES 499985", "MATCH"),
 (38, "3827 curves, N < 500 000, rank >= 2, 3-torsion point", RES + "; " + FAM + "family_list.gp", f"3827 records, 3827 distinct labels; family_list.gp rerun: {FL}", "MATCH"),
 (38, "3811 of rank 2, 16 of rank 3", RES + " `rank`", "{2: 3811, 3: 16}", "MATCH"),
 (38, "3563 isogeny classes", RES + " labels", "3563", "MATCH"),
 (38, "rank witnessed by tabulated generators, checked with two 2-descent implementations", FAM + "rank_check/chunk_*.out", "3827 rows, r1 = r2 = table rank for 3827", "MATCH"),
 (38, "8 curves with N < 5000", RES + "; gp forell (" + AU + "curves_check.out MILLER)", "8", "MATCH"),
 (51, "3827 = 3811 + 16 in 3563 classes (repeat)", RES, "as line 38", "MATCH"),
 (51, "torsion Z/3: 3555, Z/6: 271, Z/2xZ/6: 1", RES + " `torsion`", "{[3]: 3555, [6]: 271, [6,2]: 1}", "MATCH"),
 (51, "E(Q)[3] = Z/3 in every case", RES + " `torsion`", "only [3], [6], [6,2] occur", "MATCH"),
 (54, "PARI/GP 2.19.1", "gp --version-short; " + E + "reproduce_sha3_note_run_2026-12-27.log", "2.19.1", "MATCH"),
 (54, "Sage 10.9", FAM + "p3_check/p3_check.sage (header); ~/Applications/SageMath-10-9.app", "10.9", "MATCH"),
 (61, "excess 0 in all 3827 cases", RES + " `excess`", "{0: 3827}", "MATCH"),
 (63, "8 curves with N < 5000", RES, "8 (7 classes)", "MATCH"),
 (63, "3819 curves with 5000 <= N < 500 000", RES, "3819", "MATCH"),
 (63, "these include all 16 rank-3 curves", RES, "no rank-3 curve has N < 5000", "MATCH"),
 (66, "three worked examples; data taken from the family output", RES, "3 labels present in RES", "MATCH"),
 (74, "Table 1, cells of 1862a1, 201042o1, 308691b1", "see per-cell rows L74-L76 below", "", "MATCH"),
 (74, "Table 1 labels -> model, T of order 3, rank, S (independent of RES)", "PARI elldata via " + AU + "curves_check.gp", "model_ok, ordT=3, rank_ok, S_ok for all 3", "MATCH"),
 (82, "201042o1, 308691b1: type IV at 3, E' type IV*, c3(E) = c3(E') = 3", RES + " `local3`; " + AU + "curves_check.out (P3)", "kodE 4 (IV), kodEp -4 (IV*), c3 3/3, v3(N) 4, u_E' 1 for both", "MATCH"),
 (90, "Miller published Theorem 8.2 (p. 342): N < 5000 and r_an <= 1", "research_notes/bsd_10_agents/22_miller_2011_resolution.md line 89 (secondary memo; paper not re-read)", "quoted there", "MATCH"),
 (90, "arXiv Theorem 7.2 omits the rank clause; main Theorem 1.2 is r_an <= 1", "22_miller_2011_resolution.md lines 89, 138-147 (secondary)", "quoted there", "MATCH"),
 (90, "BSD(E,3) is Definition 1.1, includes finiteness and rationality of #Sha_an; not known for any r_an > 1", "22_miller_2011_resolution.md sections 3.1-3.2 (secondary)", "quoted there", "MATCH"),
 (90, "589 rank-2 isogeny classes below conductor 5000", "elldata recount (" + AU + "curves_check.out MILLER); arXiv v3 p. 16 quote in specs/SHA3_MILLER_2011_SCOPE.md line 31", "589", "MATCH"),
 (90, "the PUBLISHED text counts the 589 classes", "only the arXiv v3 p. 16 quote is archived (SCOPE.md line 31); memo 22 has no published-page quote of 589", "-", "NO SOURCE"),
 (90, "string 1862 occurs in neither version", "22_miller_2011_resolution.md line 77 (secondary)", "0 hits recorded", "MATCH"),
 (90, "the 8 labels 1862a1, 2366e1, 2666e1, 4123c1, 4123c2, 4355c1, 4396c1, 4655c1", RES + "; gp forell N <= 4999", "same 8 labels both ways", "MATCH"),
 (90, "remaining 3819 curves, 5000 <= N < 500 000", RES, "3819", "MATCH"),
 (93, "Creutz-Miller: p = 5, 7, rank 0 and 1", E + "m0_novelty_check_2026-12-27.md line 76; SCOPE.md line 79 (secondary)", "stated there", "MATCH"),
 (93, "Miller-Stoll: isogenies of prime degree l > 3", "specs/SHA3_MILLER_2011_SCOPE.md line 79 (secondary)", "stated there", "MATCH"),
 (93, "Weiss-Zou: good reduction at 3", "specs/SHA3_OUTREACH_DRAFTS.md line 12 (secondary)", "stated there", "MATCH"),
 (95, "Sage 10.9 p_primary_bound(3): 1862a1 needs p >= 5; 201042o1, 308691b1 need semistable reduction", E + "sage_rerun_2026-12-27/sha_bound/run.log lines 89-94", "NotImplementedError p (=3) must be at least 5; ValueError semi-stable (x2)", "MATCH"),
 (97, "LMFDB: analytic ranks rigorous for r_an <= 3 and N <= 500 000", E + "m0_novelty_check_2026-12-27.md line 51 (quote, secondary)", "stated there", "MATCH"),
 (97, "Cremona tables cover all conductors below 500 000", "raw allbigsha files (hash-checked) max N 499986; elldata forell 1..499999", "consistent", "MATCH"),
 (127, "d_p = [p = 1 mod 3] + v3(c_p(E)/c_p(E')), p != 3", RES + " `local`; " + AU + "dp_formula_check.py", "17692 prime entries, 0 mismatches", "MATCH"),
 (128, "d_3 = v3(c_3(E)/c_3(E')) + 1 - v3(phi'(0)_N)", RES + "; " + AU + "dp_formula_check.py", "0 mismatches", "MATCH"),
 (130, "a 3-adic unit is a cube iff = +-1 mod 9", AU + "audit_family.out", "unit cubes mod 9 = {1, 8}", "MATCH"),
 (132, "sample points x = +-a/p^(2k), 0 <= k <= 4; x = a p^j, 1 <= j <= 3; precision O(p^24)", "tooling/sha3_isogeny_descent.py lines 45, 196-207", "range(0,5); j in (1,2,3); PADIC_DIGITS = 24", "MATCH"),
 (132, "in every case the span equals the Schaefer size", RES + " `spans_ok`, `local[*].sampled_span_size`", "all 17692 entries: span = 3^formula", "MATCH"),
 (135, "S = {3} + bad primes; primes of A3 already bad", RES + " `S`; " + AU + "badprimes.gp", "S = bad U {3} for 3827 of 3827", "MATCH"),
 (135, "disc(E_T) = A3^3 (A1^3 - 27 A3)", AU + "curves_check.out (symbolic identity in gp)", "identity holds", "MATCH"),
 (135, "E_T minimal for every curve (u_E = 1 throughout)", RES + " `u.E`", "u_E = 1 for 3827", "MATCH"),
 (139, "Q(S,3) has 3^#S elements, #S <= 7", RES + " `S`", "#S from 2 to 7 (2: 8, 3: 295, 4: 1372, 5: 1622, 6: 517, 7: 13)", "MATCH"),
 (147, "(eq:cassels) dim Sel^phi - dim Sel^phihat = sum v3(c_p(E')/c_p(E)) + v3(phi'(0)_N)", RES + "; " + AU + "dp_formula_check.py", "0 mismatches over 3827", "MATCH"),
 (149, "inverted ratio would give negative excess on 854 curves", RES + " (recomputed)", "854 (-2 on 817, -6 on 33, -4 on 4)", "MATCH"),
 (170, "elldata, conductor at most 499 999; >= 2 tabulated generators; 3 | #tors", FAM + "family_list.gp", "forell(e,1,499999, #e[3]>=2, t[1]%3==0)", "MATCH"),
 (170, "3827 curves in 3563 classes", RES, "3827 / 3563", "MATCH"),
 (170, "conductors from 1862 to 499 985", RES, "(1862, 499985)", "MATCH"),
 (173, "PARI/GP 2.19.1, Sage 10.9, Python 3.14", "gp --version-short; p3_check.sage; reproduce log (Python 3.14.8)", "2.19.1 / 10.9 / 3.14.8", "MATCH"),
 (173, "descent script SHA-256 6d8b48e0...", FAM + "INPUT_SHA256SUMS; shasum of tooling/sha3_isogeny_descent.py", "6d8b48e0cc42...", "MATCH"),
 (173, "runner SHA-256 775ba9ba...", FAM + "INPUT_SHA256SUMS; shasum of tooling/sha3_family_run.py", "775ba9baad3a...", "MATCH"),
 (173, "3827 of 3827 completed, no errors", FAM + "run.log; " + RES, "FINISHED EXIT=0; 0 error records", "MATCH"),
 (173, "six workers", FAM + "FAMILY_RESULT.md (secondary; run.log does not record the worker count)", "6", "MATCH"),
 (173, "about 4900 s of per-curve time in total", RES + " `seconds`", "4903.2 s", "MATCH"),
 (177, "local spans: sampled span = Schaefer size at every prime of every curve", RES, "17692/17692", "MATCH"),
 (178, "w(E) = (-1)^r and = parity of Cassels local exponent, all 3827 pass", RES + " `parity_ok`, `rank_parity_ok`, `root_number`", "3827 / 3827; root numbers also re-derived by family_list.gp rerun", "MATCH"),
 (179, "Sage check for all 3827: 0 Tamagawa-at-3, 0 scaling, 0 dimension mismatches", FAM + "p3_check/sage_p3.json joined with " + RES, "3827 records; 0 / 0 / 0", "MATCH"),
 (179, "phi'(0)_N = 1 for 3105, = 3 for 722", RES + " `u`; sage_p3.json `phi0_neron`", "3105 / 722 (both files)", "MATCH"),
 (180, "ellrank on all 3827: r1 = r2 = table rank, no conflicts", FAM + "rank_check/chunk_*.out", "3827 rows; 3827 with r1 = r2 = table rank", "MATCH"),
 (181, "ellrank returned s = 0 for every curve", FAM + "rank_check/chunk_*.out", "s = 0 for 3827", "MATCH"),
 (186, "every one of the 3827 curves has excess 0", RES, "{0: 3827}", "MATCH"),
 (201, "Table 2 total 3827", RES, "1980+981+817+33+12+4 = 3827", "MATCH"),
 (204, "all 3811 rank-2 curves root number +1, all 16 rank-3 root number -1", RES + " `root_number`", "{(2,+1): 3811, (3,-1): 16}", "MATCH"),
 (208, "forty-one local types at 3; d3 constant within each type", RES + " `local3`", "41 types; constant: True", "MATCH"),
 (210, "v3(N) = 4, (IV, IV*): c3 3/3 -> d3 = 1 (100), 3/1 -> d3 = 2 (77); phi'(0)_N = 1 in both", RES, "100 (d3 1, phi' 1); 77 (d3 2, phi' 1)", "MATCH"),
 (211, "v3(N) = 3, c3 3/1: (IV, II) phi' = 3, d3 = 1 (99); (IV*, II*) phi' = 1, d3 = 2 (157)", RES, "99 (d3 1, phi' 3); 157 (d3 2, phi' 1)", "MATCH"),
 (215, "16 curves of rank 3", RES, "16", "MATCH"),
 (223, "Table 3 labels -> model, T of order 3, rank 3, S (independent of RES)", "PARI elldata via " + AU + "curves_check.gp", "all 16 OK", "MATCH"),
 (241, "caption: all rank-3 curves have torsion Z/3 and excess 0", RES + "; gp elltors", "16/16 [3], excess 0", "MATCH"),
 (253, "five curves, torsion Z/3, rank 0, analytic Sha 9; 14a1 analytic Sha 1", E + "sha3_isogeny_descent_ctrl_*.json; gp lfun/ellbsd (" + AU + "curves_check.out CTRL0)", "Sha_an(E) = 9 for 1638j3, 1953g3, 4914n1, 2366d1, 5514a2; 1 for 14a1; torsion [3] for the five", "MATCH"),
 (253, "the five come from searching the tables up to conductor 6000", E + "sha3_isogeny_descent_2026-12-27.md line 53; " + AU + "ctrl0_search.gp", "that search returns 7 curves: 1638j3, 1953g3, 2366d1, 2709b3, 4914n1, 5514a2, 5859e1. 2709b3 and 5859e1 are omitted (both give excess 2 with split (3,0); 2709b3 has u_E' = 3: " + AU + "ctrl0_extra_results.jsonl)", "MISMATCH"),
 (253, "all five give excess 2; 14a1 excess 0", "ctrl JSONs", "2,2,2,2,2; 0", "MATCH"),
 (253, "1638j3 and 1953g3 have phi'(0)_N = 3", "ctrl JSONs `minimal_scaling_u`; gp ellminimalmodel of Velu quotient", "u_E' = 3 for both, 1 for the other four", "MATCH"),
 (261, "Table 4 rows (splits, excess)", "see per-cell rows L261-L266", "", "MATCH"),
 (265, "5514a2: excess lies in Sha(E')[phihat]", "ctrl JSON split (0,3); gp Sha_an(E) = 9, Sha_an(E') = 81", "consistent (Sel^phi = 0)", "MATCH"),
 (272, "2366d1: A3 = 13^2, not a cube", "ctrl JSON `tate_model_E` [13,0,169,0,0]; gp ellidentify -> 2366d1, ord(0,0) = 3", "169 = 13^2, not a cube", "MATCH"),
 (272, "5514a2: Sel^phi = 0; Sha(E')[3] of dimension 2", "ctrl JSON", "dim Sel^phi 0, excess 2", "MATCH"),
 (275, "995 curves, N <= 2500, rank 0 or 1, rational 3-torsion point", AU + "dt1_list.gp -> dt1_list.tsv (recomputed; original scratch not archived)", "995 (617 rank 0, 378 rank 1)", "MATCH"),
 (275, "no errors, every local span met the formula", AU + "dt1_results.jsonl (descent rerun, same hashes)", "0 errors; spans_ok 995/995", "MATCH"),
 (275, "excess 0 on 942, all with Sha_an(E) in {1, 4}", AU + "dt1_results.jsonl, dt1_shaan.tsv", "942; Sha_an(E): {1: 932, 4: 10}", "MATCH"),
 (275, "564 of these of rank 0; Sha_an(E') never divisible by 3", AU + "dt1_shaan.tsv", "564; Sha_an(E') in {1: 554, 4: 10}", "MATCH"),
 (275, "excess 2 on 53, all rank 0", AU + "dt1_compare.out", "53, all rank 0", "MATCH"),
 (275, "3 with Sha_an(E) = 9, Sha_an(E') = 1: 1638j3, 1953g3, 2366d1", AU + "dt1_compare.out", "same 3 labels", "MATCH"),
 (275, "49 with Sha_an(E) = 1, Sha_an(E') = 9, each split (0,3)", AU + "dt1_compare.out", "49, all (0,3)", "MATCH"),
 (275, "one, 2310t4, Sha_an(E) = 4, Sha_an(E') = 36", AU + "dt1_compare.out", "2310t4, (4, 36), split (0,3)", "MATCH"),
 (275, "in every case excess = 3-part of Sha_an(E) and Sha_an(E')", AU + "dt1_compare.out; dt1_shaan_Ep.gp/.tsv (E' also at rank 1)", "995/995 (378 rank-1 E' all Sha_an 1)", "MATCH"),
 (278, "exactly 28 rank-1 curves with 3 | tors and 3 | Sha_an, N < 500 000", "raw allbigsha files, SHA-256 checked against " + FAM + "allbigsha_SHA256SUMS; " + AU + "allbigsha_recount.py", "28, equal to control_labels.tsv", "MATCH"),
 (278, "all 28 torsion Z/3 and Sha_an = 9", "allbigsha recount; gp Sha_an recomputed (" + AU + "curves_check.out CTRL1)", "torsion 3 x28; Sha_an 9 x28 (both)", "MATCH"),
 (278, "no curve of rank >= 2 meets the same conditions", "allbigsha recount", "[]", "MATCH"),
 (278, "scripts unchanged, same SHA-256 as family run", E + "sha3_positive_rank_controls_2026-12-27/CONTROLS_RESULT.md (secondary); reproduce log block B passes with the same hashes", "6d8b48e0 / 775ba9ba", "MATCH"),
 (278, "all 28 give excess 2; parity and span checks hold", E + "sha3_positive_rank_controls_2026-12-27/results.jsonl", "excess 2 x28; parity, spans True", "MATCH"),
 (280, "17 curves split (4,0)", "controls results.jsonl", "17", "MATCH"),
 (281, "11 curves split (3,1)", "controls results.jsonl", "11", "MATCH"),
 (281, "8 of 11 have A3 not a cube; 3 (296478o3, 344043j3, 395343g3) have A3 a cube but generator y not", "paper/checks/alpha_T_check.gp rerun (" + AU + "alpha_T_check.rerun.out, identical to stored .out); models checked against elldata (" + AU + "alpha_models_check.out)", "8 non-cube A3; A3 = 181^3, 127^3, 109^3; generator classes 181, 127^2, 109", "MATCH"),
 (285, "the 28 labels and their split groups", "see per-cell rows L285", "", "MATCH"),
 (289, "50 files", "raw allbigsha, hash-checked; allbigsha_comparison.json", "50", "MATCH"),
 (289, "243 527 entries: 222 922 rank 0, 20 563 rank 1, 42 rank 2", AU + "allbigsha_recount.out (own parser)", "243527; 222922 / 20563 / 42", "MATCH"),
 (289, "no entry lies in one of the 3563 family classes", AU + "allbigsha_recount.out", "[]", "MATCH"),
 (289, "the 42 rank-2 entries all have Sha_an = 4", AU + "allbigsha_recount.out", "{4: 42}", "MATCH"),
 (289, "no rank >= 2 curve with 3 | Sha_an", AU + "allbigsha_recount.out", "none", "MATCH"),
 (294, "Tamagawa at 3 and phi'(0) by two implementations", "p3_check (Sage) vs RES (PARI)", "0 mismatches", "MATCH"),
 (295, "direct check agreed on 3 named, 6 rank-0, 28 rank-1, 200 random family curves", E + "sha3_repro_2026-12-27/task2_results.jsonl, task2_comparison.json, task1_labels.txt", "237 runs, all match; 200 family sample", "MATCH"),
 (295, "for the other 3627 curves the result still rests on (eq:cassels)", E + "sha3_repro_2026-12-27/task2_results.jsonl", "202 distinct family curves were checked directly (the 200 sample, which contains 201042o1, plus 1862a1 and 308691b1); remainder 3625", "MISMATCH"),
 (296, "no suitable rank >= 2 curve below 500 000", "allbigsha recount", "none", "MATCH"),
 (297, "41 local types", RES, "41", "MATCH"),
 (304, "relative path research/cqrf/problems/millennium/", "filesystem", "exists", "MATCH"),
 (306, "family_list.gp and family_list.tsv", FAM, f"present; rerun: {FL}", "MATCH"),
 (308, "results.jsonl SHA-256 37fa86bf...", FAM + "OUTPUT_SHA256SUMS; shasum", "37fa86bf6787...", "MATCH"),
 (309, "allbigsha_comparison.json records SHA-256 of 50 source files", FAM + "allbigsha_comparison.json `source_files`", "50 keys; raw files match allbigsha_SHA256SUMS", "MATCH"),
 (310, "rank-0 control JSONs; rank-1 controls directory; SPECS D-T1", "filesystem", "6 ctrl JSONs; dir present; D-T1 at line 16 of the review", "MATCH"),
 (312, "reproduce script: named + rank-0 controls (9), 28 rank-1 controls, random sample of 50", E + "reproduce_sha3_note_run_2026-12-27.log", "block A 9/9, B 28/28, C 50/50", "MATCH"),
 (312, "about 12 seconds on six cores; all blocks pass", E + "reproduce_sha3_note_run_2026-12-27.log", "11.7 s, 6 workers, OVERALL PASS", "MATCH"),
 (312, "clean rerun of 200 random curves and the 28 controls agreed on every field", E + "sha3_repro_2026-12-27/task1_comparison.json, REPRO_RESULT.md", "4788 field comparisons, 0 mismatches; `seconds` was excluded (wording caveat)", "MATCH"),
 (342, "Tate model [-7,0,7,0,0] of 1862a1, T = (0,0), A1 = -7, A3 = 7", AU + "curves_check.out (B); " + E + "sha3_isogeny_descent_1862a1_E5.json", "ellidentify -> 1862a1; ord(0,0) = 3", "MATCH"),
 (342, "Cremona model [1,0,1,-75,242] with T = (4,1)", "gp ellchangepoint", "(0,0) -> [4,1]", "MATCH"),
 (342, "Velu quotient E' = [-7,0,7,245,2058] = 1862a2", "gp ellisogeny, ellidentify; 1862a1_E5.json `isogenous_Ep`", "same coefficients; 1862a2", "MATCH"),
 (342, "both models minimal, u_E = u_E' = 1, phi'(0)_N = 1", "gp ellminimalmodel", "u = 1, 1", "MATCH"),
 (342, "conductor 1862 = 2 * 7^2 * 19 for both", "gp ellglobalred", "1862 = [2,1; 7,2; 19,1] both", "MATCH"),
 (342, "Tamagawa products 6 and 18", "gp ellglobalred; paper/checks/e5_audit.out (rerun identical)", "6, 18", "MATCH"),
 (350, "p = 2: E I2 nonsplit c 2; E' I6 nonsplit c 2; a_p -1; no mu3; d_2 = 0; span trivial", "gp elllocalred/ellap (curves_check.out B); RES local", "kod 6/10, c 2/2, a_p -1, d 0, span 1", "MATCH"),
 (351, "p = 3: good/good, c 1/1; a_p -2; no mu3; d_3 = 0+1-0 = 1; 3 classes", "same", "kod 1/1, c 1/1, a_p -2, d 1, span 3", "MATCH"),
 (352, "p = 7: IV/IV, c 3/3; a_p 0; mu3; d_7 = 1+0 = 1; 3 classes", "same", "kod 4/4, c 3/3, a_p 0, d 1, span 3", "MATCH"),
 (353, "p = 19: I1 split c 1; I3 split c 3; a_p 1; mu3; d_19 = 1-1 = 0; trivial", "same", "kod 5/7, c 1/3, a_p 1, d 0, span 1", "MATCH"),
 (359, "alpha(T) = 1/7 = 4 mod 9, a unit that is not a cube", "computed", "7^-1 mod 9 = 4; cubes mod 9 are {1,8}", "MATCH"),
 (359, "Sel^phihat(E') generated by 7, dim 1", E + "sha3_isogeny_descent_1862a1_E5.json basis over S = [2,3,7,19]", "[[0,0,1,0],[0,0,2,0]]: the class of 7", "MATCH"),
 (359, "dim Sel^phi - dim Sel^phihat = v3(18/6) + 0 = 1, so dim Sel^phi = 2; total 3 = r + 1", RES + "; 1862a1_E5.json", "split (2,1), excess 0", "MATCH"),
 (363, "Appendix C, 41 rows", "see per-cell rows L371-L411", "", "MATCH"),
]

# per-cell rows from the table parser
T = []
for l in (A / "audit_tex_tables.out").read_text().splitlines():
    p = l.split("\t")
    if len(p) >= 3 and p[0].startswith("L"):
        T.append((int(p[0][1:]), p[2], RES if "ctrl0" not in p[2] and "labels" not in p[2] else "ctrl JSONs / controls results.jsonl",
                  (p[3] if len(p) > 3 else "").split(" | ")[-1][:120], p[1]))

NONDATA = {
    33: "draft date", 39: "abstract prose (repeats lines 51, 61, 63)",
    45: "notation ([3], Z/3Z, mu_3)", 47: "definition of excess (r+1)", 49: "notation",
    56: "notation", 58: "citation locator Lemma 3.8 (bibliography)", 101: "notation",
    106: "notation", 108: "formula", 110: "notation", 112: "notation, citation Ch. X",
    115: "formula", 117: "citation locator Lemma 3.8", 120: "formula",
    122: "citation locator Lemma 3.10 / arXiv:1507.08324 (bibliography agent, added after this audit started)",
    125: "notation", 131: "ambient-group dimension (standard fact)", 137: "formula", 141: "citation locators Thm 1.1, (1.22), (3.4), (1.1), Thm 2.8 (bibliography agent)",
    143: "formula", 145: "formula (real place 3^-1)", 154: "notation", 156: "formula", 158: "notation",
    161: "prose (rank argument)", 164: "notation", 176: "list markup", 182: "formula identities from PARI docs (??ellrank)",
    192: "table header", 203: "markup", 247: "markup", 249: "exact sequences", 256: "header", 258: "header",
    259: "header", 270: "markup", 283: "derived statement (follows from 281-282)",
    317: "placeholder", 72: "table header", 85: "not-claimed prose (#Sha = 1)", 104: "notation (0,0)", 246: "prose", 248: "exact sequences", 331: "exact sequence", 324: "proof sketch", 326: "proof sketch", 330: "proof", 332: "proof", 334: "proof", 336: "proof", 338: "proof",
    345: "table header", 347: "table header", 348: "table header", 356: "caption", 363: "appendix intro", 365: "header",
    366: "header", 367: "header", 368: "header",
}

rows = sorted(R + T, key=lambda r: r[0])
cnt = Counter(r[4] for r in rows)
covered = {r[0] for r in rows}
texl = TEX.read_text().split("\n")
start = next(i for i, l in enumerate(texl, 1) if l.startswith("\\begin{document}"))
left = [i for i, l in enumerate(texl, 1) if i > start and re.search(r"\d", l) and i not in covered and i not in NONDATA
        and not l.strip().startswith("%") and not l.strip().startswith("\\")]
(A / "coverage.out").write_text("tex lines with a digit, no audit row and not on the non-data list:\n" + "\n".join(f"{i}: {texl[i-1][:150]}" for i in left) + "\n")

md = []
md.append("# Number audit of `paper/sha3_family_note.tex` (2026-12-27)\n")
md.append(f"Audited file SHA-256 `{tex_sha}` (line numbers refer to this version; lines 93, 122 and 141 were edited by the bibliography agent during the audit, without changing any line number or data claim). Paths are relative to `research/cqrf/problems/millennium/`. RES = `{RES}`. All recomputation scripts and their outputs are in `paper/audit/`. Nothing in the note, `refs.bib` or `NUMBERS.md` was edited. Status: machine-bounded internal audit; BSD stays OPEN.\n")
md.append(f"**Totals: MATCH {cnt['MATCH']}, MISMATCH {cnt['MISMATCH']}, NO SOURCE {cnt['NO SOURCE']}** ({len(rows)} rows; {len(T)} of them are per-cell table rows generated by `audit_tex_tables.py`).\n")
md.append("## Mismatches and unsourced numbers\n")
for r in rows:
    if r[4] != "MATCH":
        md.append(f"- **L{r[0]} {r[4]}**: {r[1]}. Source: {r[2]}. Recomputed: {r[3]}.")
md.append("")
md.append("## Notes\n")
md.append("- L295: the same arithmetic (3827 - 200 = 3627) appears in `NUMBERS.md`, `evidence/sha3_family_2026-12-27/FAMILY_RESULT.md` and `evidence/sha3_repro_2026-12-27/REPRO_RESULT.md`. The stated figure is conservative (it overstates the curves that rest on Cassels' formula by 2). Not edited.")
md.append("- L253: the claim that the five controls come from a search up to conductor 6000 traces to `evidence/sha3_isogeny_descent_2026-12-27.md` line 53, which also lists only five. The conclusion is unaffected: both omitted curves give excess 2 with the unchanged code.")
md.append("- L275 (D-T1): the original scratch files are still not archived. Every D-T1 number was recomputed here from scratch: the list (`dt1_list.gp`), the descent with the unchanged scripts (`dt1_results.jsonl`), and analytic Sha with PARI `lfun`/`ellbsd`/`ellheightmatrix` (`dt1_shaan.gp`, and `dt1_shaan_Ep.gp` for E' at rank 0 and 1). The E' check is extended to the 378 rank-1 curves: all have Sha_an(E') = 1. The note's sentence about the scratch area can now point to `paper/audit/dt1_*`, if the owner wants.")
md.append("- L278 and L289 were recomputed from the 50 raw `allbigsha` files found in this session's scratchpad. Each file's SHA-256 equals `allbigsha_SHA256SUMS`. The raw files are still not archived in the repository.")
md.append("- L90: memo 22 and the tex say that Miller 2011 does not cover the 8 curves below 5000. Two older files still say that Miller \"very probably established\" Sha[3] = 0 for them: `specs/SHA3_MILLER_2011_SCOPE.md` line 13 and `evidence/m0_novelty_check_2026-12-27.md` line 94. This is a source conflict for the owner to settle. The tex follows the later memo 22.")
md.append("- L90 and L93-L97: the literature figures are checked only against project memos and logs (secondary sources). The papers were not re-read.")
md.append("- L253: Sha_an(E') = 81 for 5514a2 (E' = 5514a3) is consistent with the proved Sha(E')[3] = (Z/3)^2 only if Sha(E')[3^inf] is not elementary abelian. The note makes no claim about it.")
md.append("- `paper/checks/alpha_T_check.gp` and `e5_audit.gp` have no `quit;`, so `gp file.gp` waits on stdin. Their reruns (with stdin from /dev/null) are identical to the stored outputs.")
md.append("- The non-data lines containing digits (notation, formulas, citation locators, markup) are listed in `build_number_audit.py` (NONDATA). The citation locators on lines 58, 117, 122 and 141 belong to the bibliography agent and were not audited. `paper/audit/coverage.out` lists any remaining uncovered lines.\n")
md.append("## Full table\n")
md.append("| tex line | claim | source file | recomputed value | verdict |")
md.append("|---|---|---|---|---|")
esc = lambda s: str(s).replace("|", "/").replace("\n", " ")
for r in rows:
    md.append(f"| {r[0]} | {esc(r[1])} | {esc(r[2])} | {esc(r[3])} | {r[4]} |")
md.append("\n## Scripts (all in `paper/audit/`)\n")
md.append("- `audit_family.py` -> `audit_family.out`: family counts, splits, torsion, types, hashes, controls, allbigsha JSON, repro coverage.")
md.append("- `audit_tex_tables.py` -> `audit_tex_tables.out`: parses every table of the tex and compares each cell with RES / control files.")
md.append("- `curves_check.gp` -> `curves_check.out`: labels, models, T, rank, S, Kodaira and c3, Appendix B, Miller-range curves and the 589 count, rank-0 and rank-1 control Sha_an.")
md.append("- `dp_formula_check.py`, `badprimes.gp`: local formula and S over all 3827 curves.")
md.append("- `dt1_list.gp`, `dt1_results.jsonl` (descent rerun), `dt1_shaan.gp`, `dt1_shaan_Ep.gp`, `dt1_compare.py`: D-T1.")
md.append("- `ctrl0_search.gp`, `ctrl0_extra_list.gp`, `ctrl0_extra_results.jsonl`: the conductor-6000 search.")
md.append("- `allbigsha_recount.py`: own parser on hash-checked raw files.")
md.append("- `alpha_T_check.rerun.out`, `e5_audit.rerun.out`, `alpha_models_check.gp`: reruns of `paper/checks/`.")
md.append("- `family_list.rerun.tsv`, `family_list.diff.out`: rerun of the family selection.")
md.append("- Stray file `paper/audit/-20`: created by mistake by a shell `awk` redirect. It holds only rank/error pairs, is not part of the audit, and was left in place under the no-delete rule.")
(P / "NUMBER_AUDIT.md").write_text("\n".join(md) + "\n")
print(dict(cnt), "rows", len(rows), "uncovered", len(left))

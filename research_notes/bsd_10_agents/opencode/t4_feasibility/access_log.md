# T4 scratch — access log (all access 2026-12-27 UTC)

## Web fetches (all via websearch tool + direct fetch, same day)

| # | URL | What was taken |
|---|-----|----------------|
| W1 | https://arxiv.org/abs/2611.29541 | Title/authors/date (2026-11-22, Wu–Zhu), abstract (rank-2 Fermat cubic twists, Sha[3^∞] ≅ (Z/3)^{2m}). Paper body (via search-result full text): explicit example m=1, D=17·233, a=5146061, b=17488921, u=213894000a; "E_k(Q)[3] = 0" in Lemma 4.1 proof. k digit count computed from these numbers: 78 digits. |
| W2 | https://www.dpmms.cam.ac.uk/~taf1000/g1data/order3.html | Fisher table; fetched 200; "Last updated 14th June 2013"; "(In all examples so far the Mordell-Weil rank is 0 or 1.)" |
| W3 | https://arxiv.org/abs/2211.06062 | "The 3-isogeny Selmer groups of the elliptic curves y^2=x^3+n^2", 2022-11-11; abstract: for almost all n, rank Sel_φ(E_n) = 0. |
| W4 | https://arxiv.org/abs/1610.05759 | Bhargava–Elkies–Shnidman, 2016-10-18; abstract: average φ-Selmer size sensitive to Tamagawa numbers; average rank < 1.21. |
| W5 | https://arxiv.org/abs/2102.11737 | Groen–Top, 2021-02-23; abstract: explicit Sha(E/Q)[3] elements. ar5iv body fetched: Corollary 1 — the constructed families E_h, E'_h have Mordell-Weil rank zero. |
| W6 | https://www.wstein.org/papers/kolyconj/ | Jetchev–Lauter–Stein page; abstract: Heegner points, Kolyvagin's conjecture, rank-two curves, "non-trivial classes in the Shafarevich-Tate group". Unconditional status of the classes: NOT REACHED (paper not read in full). |
| W7 | arXiv API search (export.arxiv.org) | Confirmed W6 = arXiv 0707.0032, published 2007-06-30. |
| W8 | https://www.lmfdb.org/EllipticCurve/Q/stein-watkins | Stein–Watkins on LMFDB: 136,924,520 curves N ≤ 10^8; 11,378,911 prime-conductor ≤ 10^10; schema includes Ш_an (analytic), torsion, rank. |
| W9 | https://doc.sagemath.org/html/en/reference/databases/sage/databases/stein_watkins.html | spkg: 2.6 GB, Public Domain, "need not list all curves of a given conductor". |
| W10 | https://www.lmfdb.org/datasets/ | LMFDB auxiliary datasets: Stein-Watkins 10.9 GB, CC-BY-SA. |
| W11 | https://wstein.org/papers/current/sha_rank2/sha_rank2.pdf (via search) | "Questions About Finiteness…": no known rank ≥ 2 curve with unconditionally known Ш finiteness; squareness known only for ord ≤ 1 and "specific examples". |
| W12 | hexagonmath.org/2612.01664 (via search) | Rank-0 twists with (Z/3)^2, "no rational three-isogeny" — not a rank ≥ 2 witness. |
| W13 | doi.org/10.5281/zenodo.19534428 (via search) | Preprint (0 citations): rank-2 + 3-isogeny, conductor ≤ 400,000: none with non-trivial Ш[3]. Corroborates allbigsha; low weight. |

## Local reads (repo)

- specs/SHA3_RANK2_DETECTION_SPEC_2026-12-27.md (full; note §10 owner approval vs stale header line 3)
- evidence/sha3_family_2026-12-27/allbigsha_comparison.json (42 rank≥2 entries, all sha=4, none with 3|sha)
- evidence/sha3_positive_rank_controls_2026-12-27/CONTROLS_RESULT.md
- research_notes/bsd_10_agents/{15,17,19,22} + ADDENDUM
- evidence/sha3_rank2_controls_2026-12-27/ (sibling run state): PREREGISTRATION.md, logs/oracle.log, logs/gen.log, logs/timing_ellrank.txt, work/filter_counts.json, logs/sage_verify_*.log, work/sage/ (verify.jsonl empty at 13:25 UTC)
- research/ops/update_sha3_manifest.py (references planned rank-2 outputs)

## Tool-existence checks (no gp/Sage computation run; machine load ~115)

- `which gp` → /opt/homebrew/bin/gp (on PATH)
- Sage: `which sage` empty; binary present at ~/Applications/SageMath-10-9.app/Contents/Frameworks/Sage.framework/Versions/10.9/local/bin/sage (off-PATH; working install + byte-identical reruns recorded in memo 19 retraction; not re-probed this session to respect load)
- Magma: ABSENT. Checked: PATH (`which magma` empty), /opt (only `homebrew`), /usr/local/bin, /Applications, ~/Applications, `mdfind -name magma` (no hits), `find ~ -iname '*magma*' -not -path '*/Library/*'` (single hit: sibling agent's probe LOG mentioning the absence). Sibling corroboration: opencode/t6_sage3/probe02_threemagma.log (13:21 UTC): Sage "unable to start magma because the command 'magma -n' failed".
- mwrank: no standalone binary (expected; internal to Sage).

## No descent run, no curve computation, no spec edit by T4. BSD remains OPEN; no #Sha claim.

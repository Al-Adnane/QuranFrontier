# H1 closure record (2026-12-27)

Status: H1 numeric criteria pass for curves 0-3 under the rgamma cover, with the precommitted M rule. Reviewer verdicts: REVIEW.md, REVIEW2.md, REVIEW3.md (all read). The review-3 conditions C1, C2 and C4 are closed or standing as stated; C3 is recorded as UNVERIFIED PROVENANCE. Nothing here proves rank 3 or BSD. BSD remains OPEN.

## Accepted runs (captured logs, EXIT=0)
| Curve | N | M (rule) | Tail T(M)/m_G | Folder |
|---|---|---|---|---|
| 0 | 65428 | 7300 | 9.827e-73 | h1_rgamma_captured/curve0_N65428/ |
| 1 | 66848 | 7379 | 9.986e-73 | h1_rgamma_captured/curve1_N66848/ |
| 2 | 88024 | 8481 | 9.821e-73 | h1_rgamma_captured/curve2_N88024/ |
| 3 | 274784 | 15076 | 9.997e-73 | h1_rgamma/curve3_N274784/ |

## Provenance status
- Each accepted run has CAPTURE_NOTE.md (curve 3's written at 2026-12-27 after review 3).
- The script's own exit_code field is hardcoded to 0 (C4). The real status is the log's EXIT=0 line.
- Curve 2's receipt_script_internal_copy.json: UNVERIFIED PROVENANCE (C3), see h1_rgamma_captured/curve2_N88024/C3_PROVENANCE.md. Auxiliary only.

## Superseded or withdrawn
- h1/curve3_N274784/ (acb(1)/gamma bound; M=15467) is superseded by the rgamma rerun. Its DEVIATION_NOTE.md is marked SUPERSEDED. Kept as history.
- h1_fixedM/ runs are kept as the fixed-M record (curve 3 fixed M=15106 gives H1_FAIL).

## Not done
- No commit. Owner approval needed.
- The grid's G4_CAVEATS text in bsd_obligation_grid.py still says curve 274784's H1 bound is "cruder ... min|Gamma| >= 0.0045". That is stale after the rgamma rerun, which gives 0.4836. Not changed here, since editing it regenerates the grid JSON. Owner decision.
- The reviewers have not reviewed this closure record itself.

# H1 Receipt Inventory

Schema version: H1-RECEIPT-INVENTORY-1.0
Generated at: 2026-12-27T07:31:48.892032+00:00
Source: research/cqrf/problems/millennium/evidence/certified_lderiv/
Run count: 12
Receipts with an outcome field: 9
Receipts with tail bound below 1e-72: 8

## Runs

| run_id | series | curve | conductor | outcome | tail < 1e-72 | M | ball_excludes_zero | overlap_with_g4 | exit_code | exit_in_log | receipt_sha256 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| h1_primary_curve0_N65428 | h1_primary | curve0 | 65428 | H1_PASS (h1_outcome) | True | 7300 | True | True | 0 | None | 6c52c9600d97... |
| h1_fixedM_curve0_N65428 | h1_fixedM | curve0 | 65428 | H1_PASS (h1_outcome) | True | 7314 | True | True | 0 | None | 527bfe27a052... |
| h1_primary_curve1_N66848 | h1_primary | curve1 | 66848 | H1_PASS (H1_outcome) | True | 7379 | True | True | 0 | None | 503bd69341f3... |
| h1_fixedM_curve1_N66848 | h1_fixedM | curve1 | 66848 | H1_PASS (H1_outcome) | True | 7394 | True | True | 0 | None | b11ad74afc05... |
| h1_primary_curve2_N88024 | h1_primary | curve2 | 88024 | H1_CONFIRMED (outcome) | True | 8481 | True | True | 0 | None | 80e6f49de9f5... |
| h1_fixedM_curve2_N88024 | h1_fixedM | curve2 | 88024 | H1_PASS (outcome) | True | 8498 | True | True | 0 | None | b5dbd17f633c... |
| h1_primary_curve3_N274784 | h1_primary | curve3 | 274784 | H1_PASS (outcome) | True | 15467 | True | True | 0 | None | f815a287c6c5... |
| h1_fixedM_curve3_N274784 | h1_fixedM | curve3 | 274784 | H1_FAIL (outcome) | False | 15106 | True | True | 0 | None | 93597d119de6... |
| h1_rgamma_curve3_N274784 | h1_rgamma | curve3 | 274784 | H1_PASS (h1_outcome) | True | 15076 | True | True | 0 | EXIT=0 | c0845ca18df7... |
| h1_rgamma_captured_curve0_N65428 | h1_rgamma_captured | curve0 | 65428 | None (None) | None | None | None | None | None | EXIT=0 | ... |
| h1_rgamma_captured_curve1_N66848 | h1_rgamma_captured | curve1 | 66848 | None (None) | None | None | None | None | None | EXIT=0 | ... |
| h1_rgamma_captured_curve2_N88024 | h1_rgamma_captured | curve2 | 88024 | None (None) | None | None | None | None | None | EXIT=0 | ... |

## Discrepancies / hygiene

| run | issue | severity | detail |
|---|---|---|---|
| h1_primary_curve2_N88024 | non-standard outcome value | hygiene | outcome='H1_CONFIRMED' (not H1_PASS / H1_FAIL) |
| multiple | overlap key naming mismatch | hygiene | overlap keys in use: ['overlap_with_G4_ball', 'overlap_with_g4', 'overlap_with_g4_ball'] |
| h1_primary_curve0_N65428 | exit_code recorded but not captured in a log | evidence | exit_code=0 is script/hardcoded; no EXIT= line in any log |
| h1_fixedM_curve0_N65428 | exit_code recorded but not captured in a log | evidence | exit_code=0 is script/hardcoded; no EXIT= line in any log |
| h1_primary_curve1_N66848 | exit_code recorded but not captured in a log | evidence | exit_code=0 is script/hardcoded; no EXIT= line in any log |
| h1_fixedM_curve1_N66848 | exit_code recorded but not captured in a log | evidence | exit_code=0 is script/hardcoded; no EXIT= line in any log |
| h1_primary_curve2_N88024 | exit_code recorded but not captured in a log | evidence | exit_code=0 is script/hardcoded; no EXIT= line in any log |
| h1_fixedM_curve2_N88024 | exit_code recorded but not captured in a log | evidence | exit_code=0 is script/hardcoded; no EXIT= line in any log |
| h1_primary_curve3_N274784 | exit_code recorded but not captured in a log | evidence | exit_code=0 is script/hardcoded; no EXIT= line in any log |
| h1_fixedM_curve3_N274784 | exit_code recorded but not captured in a log | evidence | exit_code=0 is script/hardcoded; no EXIT= line in any log |
| h1_primary_curve3_N274784 | no run log for primary curve-3 run | evidence | log was overwritten by a concurrent run (per DEVIATION_NOTE.md) |
| h1_fixedM_curve3_N274784 | fixed-M run fails tail target | result | outcome=H1_FAIL; tail 7.54e-71 > 1e-72 at M=15106 |
| h1_rgamma_curve3_N274784 | exit_code hardcoded; real EXIT=0 only in log | hygiene | receipt exit_code=0 set by script; process status captured as EXIT=0 in curve3_rgamma.log |
| deviation_note | DEVIATION_NOTE.md marked SUPERSEDED | documentation | superseded by h1_rgamma/curve3 run (M=15076, tail 9.9974e-73); kept as historical record |

## Reviewer verdicts

### h1_review_REVIEW.md
- path: millennium/evidence/certified_lderiv/h1_review/REVIEW.md
- sha256: 42585af101a8c0c70d9514f216a7982a8f2b2f656ca166833ad2a81e100d2b21
- verdict: REJECT curve-3 deviation as written; ACCEPT WITH CONDITIONS curves 0-2 (receipt hygiene)

### h1_review2_REVIEW2.md
- path: millennium/evidence/certified_lderiv/h1_review2/REVIEW2.md
- sha256: 85673c71039b162ebdae6c25194c622848f61cdfa063fb6145cac855a2cdd186
- verdict: ACCEPT WITH CONDITIONS for the rgamma run as curve 3's H1 result

## Deviation note

- path: millennium/evidence/certified_lderiv/h1/curve3_N274784/DEVIATION_NOTE.md
- sha256: 4e9fb507c9c06b98eee82e864d68ef6d64efe0812b2fe4b57c811825f749112a
- status: SUPERSEDED

> This inventory records what is on disk. It does not certify any result; 
> reviewer verdicts and status fields are quoted verbatim.

# CAPTURE NOTE: h1_rgamma/curve3_N274784

Status: captured-log rerun, rgamma cover. Written 2026-12-27.

## Source
- Log: curve3_rgamma.log  sha256 e9b58f77c98505909e1c6765b6e605de435472478ece2f69b8b81ed9126eebac
- Final log line: `EXIT=0`
- Exact command: `python3.14 h1_gamma_rigorous.py 3 > curve3_rgamma.log 2>&1; echo "EXIT=$?" >> curve3_rgamma.log` (run from this folder, as a script; the argument guard required 3)
- Script: h1_gamma_rigorous.py  sha256 d439029361a36a1ddd5cbb4366aa495156caf351290dab2dd8db84427574d122
- Params: h1_params.json  sha256 f3f57152aded6be7facaedf07ec0e661250729c9de28ef14a55e2784934e2aea

## Provenance of receipt.json
- receipt.json was written by the SCRIPT (not hand-transcribed). Its `exit_code` field is hardcoded to 0 by the script, so it is NOT evidence of the process exit status. The process exit status is the `EXIT=0` line in the log.
- The curve-3 run ran once, with argument 3 (the script's guard originally required 0; the change is documented in the captured-run review).

## Result (from receipt.json, cross-checked against the log)
- outcome field: empty in receipt.json; the H1 outcome is in `h1_outcome`: H1_PASS
- M: 15076 (rule-derived; the log reports quarterings 0 over 9025 cells)
- quartering_count: None
- ball_excludes_zero: True; overlap_with_g4_ball: None

## Limits
- The script's exit-code field is hardcoded (review condition C4).
- This note is a provenance sidecar. It does not replace the receipt or the run.

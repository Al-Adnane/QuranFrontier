# CAPTURE NOTE: curve2_N88024

Status: captured-log rerun, rgamma cover. Written 2026-12-27.

## Source
- Log: curve2_rgamma_captured.log  sha256 423bbd0dc07e9546d17139bd0b7e69c777ac5a8c1408fb3eeebe3c04e704dd73
- Final log line: `EXIT=0`
- Exact command: `python3.14 h1_gamma_rigorous.py 2 > curve2_rgamma_captured.log 2>&1; echo "EXIT=$?" >> curve2_rgamma_captured.log` (run from this folder, not an import; no `-I`)
- Script: h1_gamma_rigorous.py  sha256 a942e3ee0f2ce5c8f084184d6f4c74f112e78b2f9b653ae2196a5107edc4205e
- Params: h1_params.json  sha256 683089b4b92bcdc0cecb2b0084a1f232564536bfbfb38c0d8953cc55056fbc17

## Provenance of receipt.json
- receipt.json was HAND-TRANSCRIBED from the log and the script output. It is not script-generated.
- The script's own output, receipt_script_internal_copy.json, has `exit_code` = 0. The script hardcodes `exit_code: 0`, so that field is NOT evidence of the process exit status.
- The process exit status is the `EXIT=0` line in the log, which the shell wrapper appended.

## Result (from receipt.json, cross-checked against the log)
- outcome: H1_PASS
- M: 8481
- tail_T_L_upper: [9.8212937133459039058681907956448644539...
- quartering_count: 0
- excludes_zero: True (receipt ball_excludes_zero = True; log line 'excludes True'); overlap_with_g4: True; pari_contained: True

## Limits
- The script's exit-code field is hardcoded and is a review condition.
- A fixed script that records the real exit status is not yet written; it will be a new copy for future runs only. This run is not rerun.

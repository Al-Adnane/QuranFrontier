# CAPTURE NOTE: curve1_N66848

Status: captured-log rerun, rgamma cover. Written 2026-12-27.

## Source
- Log: curve1_rgamma_captured.log  sha256 5d49d79aaffb333d5d622d9c1709c2a5bdd12bcc3185c502260a53630058ee02
- Final log line: `EXIT=0`
- Exact command: `python3.14 h1_gamma_rigorous.py 1 > curve1_rgamma_captured.log 2>&1; echo "EXIT=$?" >> curve1_rgamma_captured.log` (run from this folder, not an import; no `-I`)
- Script: h1_gamma_rigorous.py  sha256 5026d5ff0deec00a0057d72efbf77ffd345789216e685b498792dd5ff08d2b39
- Params: h1_params.json  sha256 40cf39de2389e77b64af7fdfc43292afebfa7edc84f1264844abd71b389a5e92

## Provenance of receipt.json
- receipt.json was HAND-TRANSCRIBED from the log and the script output. It is not script-generated.
- The script's own output, script_receipt.json, has `exit_code` = 0. The script hardcodes `exit_code: 0`, so that field is NOT evidence of the process exit status.
- The process exit status is the `EXIT=0` line in the log, which the shell wrapper appended.

## Result (from receipt.json, cross-checked against the log)
- outcome: H1_PASS
- M: 7379
- tail_T_L_upper: 9.98550948650480715279475975608537732009...
- quartering_count: 0
- excludes_zero: True; overlap_with_g4: True; pari_contained: True

## Limits
- The script's exit-code field is hardcoded and is a review condition.
- A fixed script that records the real exit status is not yet written; it will be a new copy for future runs only. This run is not rerun.

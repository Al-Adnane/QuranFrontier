# CAPTURE NOTE: curve0_N65428

Status: captured-log rerun, rgamma cover. Written 2026-12-27.

## Source
- Log: curve0_rgamma_captured.log  sha256 5607f8116a6c20feb01f04d9c9280debeb91346fa16acf74823f6e3ab9e060d8
- Final log line: `EXIT=0`
- Exact command: `python3.14 h1_gamma_rigorous.py 0 > curve0_rgamma_captured.log 2>&1; echo "EXIT=$?" >> curve0_rgamma_captured.log` (run from this folder, not an import; no `-I`)
- Script: h1_gamma_rigorous.py  sha256 607f710f632c6d257090d8ad6d4c7bae4f61c17940be90a838433bf90fc162df
- Params: h1_params.json  sha256 3d1aba281074deb2f35100a72741c6151b88ed06cb3a5b88f6f4343082544714

## Provenance of receipt.json
- receipt.json was HAND-TRANSCRIBED from the log and the script output. It is not script-generated.
- The script's own output, receipt_script_output.json, has `exit_code` = 0. The script hardcodes `exit_code: 0`, so that field is NOT evidence of the process exit status.
- The process exit status is the `EXIT=0` line in the log, which the shell wrapper appended.

## Result (from receipt.json, cross-checked against the log)
- outcome: H1_PASS
- M: 7300
- tail_T_L_upper: 9.82698927358633522310190770148201747202...
- quartering_count: 0
- excludes_zero: True; overlap_with_g4: True; pari_contained: True

## Limits
- The script's exit-code field is hardcoded and is a review condition.
- A fixed script that records the real exit status is not yet written; it will be a new copy for future runs only. This run is not rerun.

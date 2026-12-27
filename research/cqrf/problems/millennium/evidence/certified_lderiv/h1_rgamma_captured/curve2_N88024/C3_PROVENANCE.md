# C3 provenance: receipt_script_internal_copy.json (curve 2, captured rgamma run)

Status: UNVERIFIED PROVENANCE. The creating step was not recorded. This file is auxiliary only. H1 evidence for curve 2 rests on curve2_rgamma_captured.log (EXIT=0), the script and params hashes, and the hand-transcribed receipt.json, as recorded in CAPTURE_NOTE.md.

## Facts checked on disk (2026-12-27)
- receipt_script_internal_copy.json: sha256 13f4799ef133cfb7878365ba0febad... (full hash: see `shasum -a 256` at time of writing). Birth 04:44:41, modified 04:44:41. Contents: outcome field absent; exit_code 0 (hardcoded by the script); M field absent at top level; ball_excludes_zero present.
- curve2_rgamma_captured.log: modified 04:44:34 (the EXIT=0 line was appended then). sha256 423bbd0dc07e9546d17139bd0b7e69...
- receipt.json: birth 04:44:34, modified 04:44:49. sha256 510a84ca35e2a79acac6d200eaa2d6... It is the hand-transcribed receipt (CAPTURE_NOTE.md).
- The script writes its receipt to OUT + "/receipt.json" (script line 47). It does not write a file named receipt_script_internal_copy.json.

## What the timestamps suggest (inference, not a record)
The script's receipt.json was probably created at 04:44:34, when the run ended. A copy was made at 04:44:41. receipt.json was then rewritten by hand at 04:44:49. This order is inferred from timestamps only. Who made the copy, with which command, and whether it was a verbatim copy of the script output, is NOT recorded anywhere I could find.

## Conclusion
- Provenance of receipt_script_internal_copy.json: UNVERIFIED (C3).
- Treat it as auxiliary only. It is not evidence for H1 on curve 2.
- C4 stands: the hardcoded exit_code 0 in it is not evidence of exit status.
- The original script output that was overwritten by the hand receipt cannot be recovered from disk. That is recorded here, not hidden.

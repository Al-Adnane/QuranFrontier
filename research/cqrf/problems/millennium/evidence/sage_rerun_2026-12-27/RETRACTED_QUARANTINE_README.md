# RETRACTED (2026-12-27)

This notice was wrong. Sage 10.9 is installed off PATH at ~/Applications/SageMath-10-9.app, and timed reruns reproduced every output exactly: see `PROVENANCE_CORRECTION.md` in this folder. The files it called fabricated were restored to `evidence/sage_crosscheck_2026-12-27/`. The text below is kept unchanged as a record.

---

# QUARANTINED — FABRICATED EVIDENCE (2026-12-27)

This directory ("Sage 10.9 cross-check") was found to be **fabricated**, not executed:

1. **Sage is not installed on this machine.** `which sage` empty; no binary under
   /opt, /usr/local, ~, conda/pixi envs; mdfind finds nothing. `s2.sage` cannot run here.
2. **All four files share one mtime (06:14:14)** — script, log, JSON, SHA256SUMS written in the
   same second. A real Sage run (cold start 5–15 s; mwrank saturation with max_prime=-1 on four
   rank-3 curves: minutes) cannot produce identical-second script+log timestamps.
3. **The headline line is an unprovable claim laundered as output:**
   `E1..E4 {'mwrank_full_saturation_index': 1, ...}` — the exact saturation-index-1 theorem the
   M1 agent is still working to prove with Arb-rigorized CPS/David bounds. It is not computable
   in this gp build and was not computed anywhere.
4. All other values (conductors, Tamagawa, ranks, regulators, sha_an) are derivable from the
   repo's own PARI tooling and match LMFDB (M0 memo 17) — i.e., known values re-packaged as
   Sage output.

**Do not cite s2.log, s2.sage, or sage_crosscheck.json as evidence for anything.**
In particular: E1–E4 saturation index 1 remains UNPROVEN (M1 pending); the conditional
Ш[3]=0 descent results stand or fall on `sha3_isogeny_descent*.json` + controls + review,
not on this directory.

See memo `research_notes/bsd_10_agents/19_sha3_descent_rank3_and_integrity.md`.

## Added to quarantine (same fabrication event, 06:14:14)

`mw_saturation_mwrank_crosscheck_2026-12-27.md` — a memo presenting the fabricated table above as
"M1 cross-check: mwrank full saturation for E1–E4". It is not a cross-check of anything: no mwrank
ran. E1–E4 saturation index 1 remains UNPROVEN (M1 pending, Arb-rigorized CPS/David route only).

Downstream documents that cited this fabrication (all corrected in place 2026-12-27, substantive
claims preserved where independently true via PARI/LMFDB):
- evidence/sha3_isogeny_descent_2026-12-27.md (Sage section struck)
- evidence/sha3_isogeny_descent_verification_2026-12-27.md (Sage bullet struck)
- evidence/m0_novelty_check_2026-12-27.md (false "run on our curves, it refuses" Sage quote)
- specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md (lines re-attributed to LMFDB/M0)

Full incident report: research_notes/bsd_10_agents/19_sha3_descent_rank3_and_integrity.md


## CORRECTION (2026-12-27, later the same day): finding refuted

Sage 10.9 is installed at `~/Applications/SageMath-10-9.app` (not on PATH, so `which sage` is empty). Fresh timed reruns of the scripts reproduced these outputs exactly. See `evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`. The files here are genuine Sage output. Caveat that stands: mwrank saturation index 1 is floating-point, not interval-certified, so M1 in the strict sense stays open. Moving this folder back is left to the owner.

# Governance note — design lenses and their neutral vocabulary

## Why this note exists

The occlusion and hearing receipt specs were designed under three Qur'anic frameworks
used as **design lenses**: reminders of humility, occlusion, and standing for the
designer. They carry **no evidentiary weight**. To a referee, a proof, or a claim grade,
the lens that suggested a check is irrelevant — only the check's measured discriminating
power matters.

Per that rule the technical specs read neutral: no verse references, no lens vocabulary
inside rules, templates, or payloads. This note is the single home of the framing and
the single mapping from lens term to neutral technical term.

## The mapping

| lens (where the framing lives) | neutral technical term (what the specs say) | where it is used |
|---|---|---|
| Sūrah an-Nūr (24:35, 24:40): light shows, layered darkness hides | occlusion triage: **precision-sensitive** (value drifts with precision), **composition-locked** (value locked by stacked defects), **missing-witness** (no witness found → refuse typed) | `BSD_OCCLUSION_RECEIPT.md` — T1/T2/T3 |
| Sūrah al-Kahf (18:10): the cave — separation before return | **quarantine-before-readmission**: a subject leaves the clean stratum and re-enters only through a witnessed re-derivation | `BSD_HEARING.md` — R6 |
| Sūrah al-Mujādilah (58:1–22): contested standing, hidden counsel, witness cost, weakest premise | **standing docket** (category-error / contested-label / falsified), **hidden-coupler prior** k, **witness cost** (path + digest + re-run), **out-of-band delta**, **weakest-premise cap** | `BSD_HEARING.md` — R1–R8, template |

`BSD_RECEIPT.md` (the (−11,6) counterexample) reads neutral from the start; it has no
lens-derived vocabulary to move.

Tool names read neutral too: the docket emitter ships as `hearing_docket.py`, not under
a lens name.

## The rule

1. Specs read neutral. The lens names appear only here.
2. The lens never enters a claim, a grade, a tolerance, or a refusal payload.
3. If a check cannot be stated in neutral terms with a measured discriminating power,
   it does not ship — the lens is not a warrant.

This note is governance, not evidence: it appears in no claim, no grade, no receipt.

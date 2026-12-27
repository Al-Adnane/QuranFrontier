# Spec: Hearing receipt — standing & disputation for contested subjects

## Purpose

Model verification as a hearing under contested standing rather than a static gate: the
docket decides **what may be said about a subject, at which ceiling, and what witness
would reopen it** — never whether the underlying mathematics is true. Where the occlusion
receipt triages *how a number hides* (precision-sensitive / composition-locked /
missing-witness), this layer triages *who may speak it and under what deposit* (standing,
hidden couplers, out-of-band isolation and witness cost, weakest-premise caps).

## Status

Spec written, awaiting approval. **Layer 3 of the receipt stack**: build order is
`BSD_RECEIPT` → `BSD_OCCLUSION_RECEIPT` → this spec, because the first instance's
witnesses point at those receipts' repro outputs. Nothing below is built until approved.

## Deliverables

1. `research/cqrf/problems/millennium/specs/receipt_hearing.md`
   The one-page template (content fixed by the Template section below). Standing alone
   next to the two receipt specs; `millennium.validate()` is unaffected (it opens only
   `specs/{pid}.md` for the seven ids).

2. `research/cqrf/problems/millennium/tooling/hearing_docket.py`
   Emitter/validator: takes declared hearing input, renders the
   template, and enforces rules R1–R8 below. `--write` renders `evidence/hearing_*.md`;
   `--check` re-validates every rendered file (this walk **is** the standing ledger —
   mechanism 5, no new JSON store). Refusal at emission: a failed run writes nothing.
   Contract, amended from the sketch (each amendment keeps a single source of truth):

   ```python
   from research.cqrf.tools.proof_ledger import GRADES   # 6 values, imported never re-declared

   Ceiling = GRADES            # the sketch's 5-value Literal omitted machine_complete;
                               # re-declaring would drift from proof_ledger.py:32
   DocketStatus = Literal["ADMITTED", "HEARING_OPEN", "QUARANTINED_REMEDIATION", "REFUSED"]
   Standing = Literal["CATEGORY_ERROR", "CONTESTED_LABEL", "FALSIFIED"]
                               # added: the standing distinction (wrong model class
                               # vs contested label vs falsified claim)

   @dataclass(frozen=True)
   class Claim:
       id: str
       text: str
       kind: Literal["agreement", "measurement", "cited", "mechanism", "status"]
       ceiling: Ceiling         # validated ∈ GRADES
       witness_refs: tuple[str, ...]   # "path first-12-hex --check-cmd", each verified

   @dataclass(frozen=True)
   class HearingReceipt:
       subject_id: str
       status: DocketStatus
       standing: Standing
       ceiling: Ceiling         # DERIVED = weakest claim (min in GRADES order);
                                # a declared value that disagrees is an error (dual path)
       hidden_coupler_prior: int      # = len(shared_channels); see R4
       out_of_band_delta: bool        # declared AND computed; mismatch = error (R5)
       remediation_required: str      # non-empty iff status == QUARANTINED_REMEDIATION
       re_admission_predicate: str    # non-empty iff remediation is required
       witness_refs: tuple[str, ...]
       claims: tuple[Claim, ...]
   ```

   Emission rules (each machine-checked):

   - **R1 grades** — every `ceiling` ∈ imported `GRADES`; the receipt ceiling is
     computed as the weakest claim and must equal the declared one (figure-as-fact
     dual path: mismatch is an error, not a footnote).
   - **R2 witness cost** — every claim carries ≥ 1 witness ref of the form
     `path first12hex --check-cmd`; the emitter verifies the file exists and
     `sha256(file)[:12] == first12hex`. A claim with no verified witness is
     `UNWITNESSED_CLAIM` and blocks `ADMITTED`. No free assertions: the deposit is
     re-runnable, not rhetorical.
   - **R3 standing** — `CATEGORY_ERROR` may be excluded **with warrant** (a
     witnessed exclusion predicate, e.g. `4a³+27b² = 0` for the three singular pairs);
     `CONTESTED_LABEL` may never be silently dropped — it must carry a hearing ruling
     (`HEARING_OPEN`, `QUARANTINED_REMEDIATION`, or `ADMITTED` with the flattening
     named). A subject id present in the declared subjects list with no hearing file
     fails `--check`.
   - **R4 hidden coupler** — `hidden_coupler_prior = len(shared_channels)`
     between the routes a claim's evidence draws on; if an `agreement`-kind claim
     exists and the shared-channel list is empty, k is forced to **1** (the prior:
     opaque provenance assumes a hidden coupler). When k ≥ 1, every `agreement`-kind
     claim must carry ceiling `measured` or weaker — apparent agreement is
     unverified correlation, not independence. Measurement-kind claims are exempt:
     their strength comes from the bounded computation, not from agreement (this is
     the narrow reading of the cap; see Open items).
   - **R5 out-of-band delta** — `out_of_band_delta` is declared by the builder and
     computed by scanning each claim's text for decimal literals ≥ 6 significant
     digits and requiring them to appear in that claim's cited witness files;
     declared ≠ computed → error. `out_of_band_delta = True` caps status at
     `HEARING_OPEN` (prose ahead of payload may never be admitted). Residual, recorded
     in `NOT_CHECKED`: fractions and short integers are below the scan's reach.
   - **R6 remediation ladder** — `QUARANTINED_REMEDIATION` requires
     `remediation_required` and `re_admission_predicate` both non-empty; the ruling
     separates **diagnostic** (understanding the defect — e.g. the 2/9 → 1/9 → 2 → 1
     ladder) from **remediation** (a state change: quarantine to a separate stratum,
     family fix, re-run). No undo by assertion: re-admission requires a witnessed
     re-derivation, never a declared fix.
   - **R7 ruling & refusal payload** — typed as in the occlusion spec
     (`type`, `refuses[]` with `grade_cap` per claim, `emits_instead`); emission fails
     unless every refused claim carries a `grade_cap`.
   - **R8 forbidden + inputs** — `FORBIDDEN_CLAIMS` scan before write (the occlusion
     list plus `"hearing proves"`, `"settled the conjecture"`); inputs header (commit,
     toolchain, stdout digest; absent input recorded, not failed).

3. `research/cqrf/problems/millennium/evidence/hearing_m16.md`
   First instantiation — subject `curve:(-16,16)`, the archetypal contested subject:
   - **The flattening (named, not anonymous):** `short_model_is_minimal` admitted it
     through a sweeping formula (u⁴ | a passes at 16 | −16, u⁶ ∤ b at 64 ∤ 16), and
     the survey's bucket routing then dismissed it — 2/9 is not a rational square, so
     the row landed in `not_a_square` and `regulator_diagnosis`, wired only to the
     `fractional` rows ([bsd_leading_coefficient.py:629](../tooling/bsd_leading_coefficient.py)),
     never ran on it. Two flattening layers, zero standing records.
   - **Standing:** `CONTESTED_LABEL` — the label "not a square" is true but functions
     as a summary dismissal; the appeal carries the measured ladder as witness.
   - **Status:** `QUARANTINED_REMEDIATION` — quarantined from the clean-survey stratum;
     `remediation_required` = the family fix (a exclude u > 1 / b correct by u) plus a
     re-run; `re_admission_predicate` = joint ladder lands on 1 ± ball with the
     `v = [2,0,0,4]` witness re-derived under the corrected family.
   - **k:** shared channels between the ladder's two evidence sides = PARI/GP 2.19.1
     (L-value, ellheight, ellglobalred, elltors — one implementation) → k = 1; the
     cross-tool identity (Arb Ω vs PARI ellbsd) shares no channel → k = 0 for that
     claim, so its `machine_bounded` grade from the occlusion spec stands unchanged.
     The PARI-vs-PARI identity `L/ellbsd = h(Q)` is `agreement`-kind with k = 1 →
     capped at `measured`.
   - **Ruling & payload:** refuses `#Sha = 1` (cap `assumption`), `independent
     confirmation` (cap `measured`), unqualified `index = 3` (cap `machine_bounded`,
     Q-direction only) — the occlusion payload, now attached to a standing record.
   - Every number in the instance comes from `occlusion_repro.py` output (witness
     refs point at its stdout digest); no hand-typed digits.

4. `research/cqrf/problems/millennium/tooling/registry.py`
   Append `hearing_docket.py` to the BSD scope string (tests assert only `TOOLING`
   keys and `["tool"]`).

## The template (fixed content of deliverable 1)

```markdown
# Hearing receipt — <subject_id>
(inputs header: producer, commit, toolchain, stdout digest)

| field | value |
|---|---|
| status | ADMITTED / HEARING_OPEN / QUARANTINED_REMEDIATION / REFUSED |
| standing | CATEGORY_ERROR / CONTESTED_LABEL / FALSIFIED |
| ceiling | <derived: weakest claim — declared value verified against computed> |
| hidden_coupler_prior | k = <n> (shared channels: <list>; the prior applies when provenance is opaque) |
| out_of_band_delta | <declared = computed; true caps status at HEARING_OPEN> |

## 1. The flattening
What sweeping formula or bucket dismissed the subject, and where it is recorded.
## 2. Standing
Category error (wrong model class) vs contested label vs falsified claim; the appeal.
## 3. Witness deposit
| id | claim | kind | ceiling | witness (path + first-12-hex + --check) |
## 4. Hidden-coupler check
Declared shared channels between routes; k; which claims are capped at `measured`.
## 5. Remediation ladder
Diagnostic (understanding) vs remediation (state change), kept separate;
quarantine terms; re-admission predicate; no undo by assertion.
## 6. Ruling & refusal payload
Typed payload: type, refuses[] with grade_cap each, emits_instead; the missing
witness that would reopen each refusal.
## 7. doesNotEstablish / NOT_CHECKED
Carried from the underlying receipts, plus this hearing's own residuals.
```

## Claims allowed in a hearing

1. The standing record itself: what flattened the subject, at which ceiling, with
   which witnessed numbers.
2. Every `machine_bounded`/`measured`/`cited` claim of the deposit table, at its
   grade, with its witness verified.
3. The refusal payload as a first-class output — a hearing that refuses nothing has
   not examined the standing.
4. Statements about *this instrument and this subject only*.

## Claims forbidden

- Any statement that the hearing establishes the truth of the subject's mathematics:
  **a hearing decides what may be said, not what is true.** BSD stays OPEN.
- `#Sha = 1`, `independent confirmation`, unqualified `index = 3`, any unmeasured
  tolerance, any survey total not yet merged into `bsd_evidence.json`.
- Admission while `out_of_band_delta = true`, or with any unwitnessed claim.

## Acceptance

1. `python3.14 .../hearing_docket.py --check` → exit 0 over all rendered hearings;
   `--write` for `hearing_m16.md` renders it.
2. Forced-failure runs (a claim without witness, a declared ceiling weaker than the
   computed one, k ≥ 1 with an agreement claim graded `machine_bounded`, a
   `QUARANTINED_REMEDIATION` with empty predicate) each write nothing and name the
   failing rule.
3. Declared vs computed `out_of_band_delta` agree on the instance; every decimal ≥ 6
   significant digits in a claim appears in its cited witness file.
4. Gates re-run: `millennium.py --write` then `--check`, the ledger check, and
   `pytest research/cqrf/tests/test_millennium_tooling.py
   research/cqrf/tests/test_millennium_specs.py` → 22 passed.
5. Nothing staged beyond the files named here; nothing committed; nothing pushed.

## Open items (decisions this spec does not make)

- **Breadth of the hidden-coupler cap:** this spec applies it to `agreement`-kind claims
  only (R4, narrow reading). The broad reading — every claim in a receipt whose routes
  share a channel caps at `measured` — would downgrade the ladder claims too. Pick one
  before build.
- **Scope of R3's completeness rule:** v1 validates rendered hearings and one
  declared subjects list. Extending "every silent exclusion has a docket entry" to
  the survey's full exclusion set (the three singular pairs `[(-3,-2), (-3,2), (0,0)]`
  as the first `CATEGORY_ERROR` entries; u > 1 pairs after the family fix) is a
  follow-on.
- **Agent-action subjects:** the schema is generic ("contested curve or agent
  action"), but v1 instantiates curves only; wiring `Synthesis.receipt()` refusals
  into docket entries is deferred.
- **Injection probes** (hidden-coupler shadow tests) belong to the adversarial
  twin-injection spec already queued — this spec ships the *check* (k, caps), not the
  *attack* (synthetic couplers).

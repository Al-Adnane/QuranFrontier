# Verification Report — E(2) v2, schema `E-2.0` (2026-12-23)

**Artifact:** `research/science/ops/artifacts/output/BAQARAH_MATH_EXPLANATION.json`
**Builder:** `research/cqrf/ml/baqarah_model.py` + `research/cqrf/ml/e2_sections.py`
**Tests:** `research/cqrf/tests/test_baqarah_model.py` — **27/27 passing**
**Build hash:** `7b588af45632cb2fe24f33786010f541d72f887fe08850116b3890a4edec13d4` (deterministic; changed 2026-12-25 when the verse records gained local-source evidence and the waqf tiers / divisions fields)
**Spec:** `docs/SPEC_E2_V2.md` · **Approved §8 answers:** recommended for all three
**Runtime:** ~51 s with store `~/.cache/tafsir-mcp/quran.db` (`QURAN_TAFSIRCENTER_DB`)

---

## 1. What changed from `E-1.0`

v1 is intact: `V 286 · W 6,117 · S 57 · X 14,626 · M 7 · Π`. v2 adds the sections below and
updates `schemaVersion` to `E-2.0`. `claimCount` is 14,626 = 286 FACTUAL + 14,302 ATTRIBUTED
+ 38 ABSTAIN (39 until 2026-12-25, when Makkī wa Madanī became attested from tanzil's surah
type; the ABSTAIN row for it is no longer emitted) — see §6 deviation.

| System | Content | Measured |
|---|---|---|
| **L** layers | 20 per verse (16 measured + 4 added) | see coverage table |
| **G** groups | `group` on 57 science nodes, 10 groups | 10 distinct, exact distribution {1:6, 2:6, 3:4, 4:5, 5:8, 6:10, 7:8, 8:3, 9:3, 10:4} |
| **R** riwāyāt | 20 per verse, ordered array | 5,720 cells: **agrees 2,384 · differs 3,303 · unverified 33** |
| **F** frameworks | 80 Itqān + 47 Burhān | **127 nodes** |
| **T** theorems | T1–T9 dual-graded | **9 nodes**, T9 conflict carried |
| **Q** quantum | per-verse profile | 285 defined, 2:1 `too short`, **0/286 mismatches** with record |
| **D** deck | word exact, verse bits | words **k=1 5,893 · >1 224 · max 8**; verse `bits` only |
| **A** agentic | R1–R4 canaries | **4/4 raised**, receipt digest present |
| **CONF** | conflicts | **4**, all `carried_unresolved` |

## 2. Layer coverage (L)

| Layer | Present | Layer | Present |
|---|---:|---|---:|
| 1 tafsīr | 286 | 11 tawjīḥ | 95 |
| 2 asbāb | 89 | 12 tajwīd | 286 |
| 3 naskh | 35 | 13 munāsabāt | ABSTAIN (no index) |
| 4 wujūh | ABSTAIN | 14 aḥkām | 137 |
| 5 amthāl | ABSTAIN | 15 mutashābih | 37 |
| 6 qiṣaṣ | ABSTAIN | 16 uṣūlī | 193 |
| 7 fawāṣil | 286 | 17 waqf pauses | 57 |
| 8 iʿrāb | 286 | 18 waqf marks | 210 |
| 9 gharīb/lexemes | 285 | 19 balāgha | 54 |
| 10 qirāʾāt | 286 | 20 lexicon roots | 285 |

Every verse carries exactly 20 cells; each is `present`, `absent`, or `ABSTAIN(reason)`.

## 3. Riwāyāt (R) and conflicts (CONF)

- 20 per verse; totals over live cells match the spec exactly: 2,384 / 3,303 / 33.
- 2:132 and 2:219 carry `conflict: true` (record snapshot vs live differ in the Hishām cell).
- `CONF-1` T9 grade (`measured` in ledger vs `machine_complete` in source) — both kept;
  ledger untouched. `CONF-2` 2:132, `CONF-3` 2:219, `CONF-4` Millennium RH pointer — all
  `carried_unresolved`.

## 4. F, T, A

- **F**: 127 nodes (80 `itqan`, 47 `burhan`); status totals as in `frameworks.catalogue()`.
- **T**: 9 nodes with `gradeLedger` and `gradeSource`; T9 shows both and `CONF-1`.
- **A**: canary self-tests construct deliberately invalid objects of our own `epistemic.py`
  and catch the `Violation`: R1 weigh() override, R2 ḍaʿīf as ḥujjah, R3 position without
  holder/source, R4 dalālah without school — all `raised: true`. R4 domain audit: 0/286
  per-verse dalālah labels (enforcement, not a gap); R1–R3 `notInstantiated` with reasons.

## 5. Islamic-layer fact check (Ansari, 2026-12-23)

- al-Suyūṭī's *al-Itqān* enumerates **80** sciences; al-Zarkashī's *al-Burhān* **47** —
  confirmed (caveat: chapter headings, not exhaustive sub-disciplines; al-Suyūṭī's earlier
  *al-Taḥbīr* listed 102).
- The ten canonical readings × two transmitters = **20 riwāyāt** — confirmed, with the ten
  readers named.
- Tafsīr genres (bi-l-maʾthūr, bi-l-dirāyah, ishārī, ʿaqadī/kalāmī, adabī ijtimāʿī, mawḍūʿī,
  munāsabāt, naẓm) are all recognised; *Naẓm al-Durar* is al-Biqāʿī's work; "ring composition"
  is a modern literary framework (Cuypers, Farrin).
- **Correction recorded in the model:** Ibn ʿAbbās's fourfold report is **ḍaʿīf in isnād but
  accepted in meaning (ṣaḥīḥ al-maʿnā)**; the `COMPREHENSION_MODELS` source note now carries
  that grading.

## 6. Deviation from the spec (declared)

§4-X described new claim families (layer aggregates, deck/quantum/riwāyat aggregates, T1–T9,
canaries) added to `X`. This build **keeps `X` as a per-verse ledger plus the abstain register**
(14,626 claims = 286 FACTUAL + 14,302 ATTRIBUTED + 38 ABSTAIN after 2026-12-25; see §1) and
carries those aggregates in `meta` and the section payloads (`meta.deckStats`,
`meta.quantumMismatches`, `F`, `T`, `A`, `CONF`, `V[*].payload.*`) instead. No aggregate claim
was added to `X`, so the tri-state audit totals move only when a layer's evidence changes.

## 7. Reproduce

```bash
cd /Users/mac/Desktop/QuranFrontier
QURAN_TAFSIRCENTER_DB=$HOME/.cache/tafsir-mcp/quran.db python3 research/cqrf/ml/baqarah_model.py
QURAN_TAFSIRCENTER_DB=$HOME/.cache/tafsir-mcp/quran.db python3 -m pytest research/cqrf/tests/test_baqarah_model.py -q
```

Expected: build hash `7b588af45632cb2fe24f33786010f541d72f887fe08850116b3890a4edec13d4`;
tests 27 passed.

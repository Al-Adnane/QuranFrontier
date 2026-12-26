# Sūrat al-Fātiḥa — Formal Artifact for Math-Speaking Beings

**Status:** `∎?` — the map knows it is a map.  
**Method:** source-or-abstain. Every claim is FACTUAL (computed from stored text), ATTRIBUTED (store + locator), or ABSTAIN (reason). No generated tafsīr, no fatwā, no spiritual scores, no phenomenology.  
**Domain:** formal structure only. What does not translate is listed in §7, not guessed.

---

## §0. Method and boundary

This artifact presents Sūrat al-Fātiḥa (7 verses) as a formal object readable by a math-speaking being. It carries three grades:

| Grade | Meaning |
|---|---|
| `⊤` | Attested / structural: cell names its evidence |
| `·` | Base: present by taxonomy, no verse-level evidence on file |
| `∅` | Source silent: searched, confirmed absent |
| `?` | Unmodeled: nothing on file yet |
| `Ω` | Not representable: explicitly outside this instrument |

The model refuses to compute what it cannot honestly compute. `T₉` (§6) states the irreducible residue. The skeleton is complete; the body is not here.

---

## §1. Σ₀ invariant subsignature

The invariant core shared by every school theory (`ι_m : Σ₀ ↪ Σ_m`):

| Sort | Relations | Axioms |
|---|---|---|
| Text, Sentence, Rule, Cause, Scope | Naskh, Takhṣīṣ, Taʿlīl, Posteriority, Contradiction, CoExtensive | temporal condition of naskh; structural distinction of takhṣīṣ; no evidentiary bootstrapping |

Source: `research/cqrf/ml/fatiha_cosmic.py`, `SIGMA0` (§76–95). Every school fiber in this artifact carries Σ₀; embedding verified (`embedding_ok = True`).

---

## §2. Seven verses × 31 layers

**Verse keys:** `1:1` … `1:7` (stored text in `research/cqrf/data/surah_001.json`, field `level1_textualFoundation.textUthmani`).

**Layer set (31):** tajwid, qiraat, waqf, rasm, fawasil, sarf, nahw, gharib, wujuh_nazair, maani, bayan, badi, ijaz, makki_madani, asbab, naskh, tafsir_mathur, qisas, ayat_ahkam, amm_khass, muhkam_mutashabih, maqasid, aqida, jadal, munasabat, nazm, mawdui, tadabbur, ishari, adabi_ijtimai, ijaz_ilmi.

**Domains:** propositional (19), graph (2: munasabat, nazm), automata (5: tajwid, waqf, rasm, fawasil, badi), allusive-open (5: ijaz, maqasid, tadabbur, ishari, adabi_ijtimai, ijaz_ilmi — actually 6; one is quarantined), quarantine (Ω_core).

**Cell status:** each cell carries one of `⊤ / · / ∅ / ? / Ω`. Open domains (ijas, maqasid, tadabbur, ishari, adabi_ijtimai, ijaz_ilmi) carry `Ω` by construction; no evidence, no guess.

**Source:** `research/cqrf/ml/fatiha_model.py` `LAYERS` (§33–65), `research/cqrf/ml/e2_sections.py` `LAYER_NAMES` (§22–27), `research/cqrf/ml/fatiha_exhaustive.py` cell partition (§46–59).

**Not included:** verse text (stored externally, not reproduced here to avoid transcription error), layer content beyond status glyphs.

---

## §3. Extension sets: basmala dispute

**Dispute:** two countings of the opening of Sūrat al-Fātiḥa:
- `basmala` — basmala counted as verse 1 (7 verses total)
- `anamta` — basmala not counted (6 verses, ending at "anʿamta ʿalayhim")

**School positions (as reported, quotations checked against stored answers):**

| Question | Shāfiʿī | Ḥanafī | Mālikī | Ḥanbalī |
|---|---|---|---|---|
| Basmala is a verse of al-Fātiḥa | yes | no | no | no |
| Imam and alone must recite al-Fātiḥa in every rakʿa | yes | no | yes | yes |
| Āmīn said aloud in audible prayers | yes | no | no | yes |
| Able to recite in Arabic may recite in another language | no | no | no | no |

**Extension-set views (computed, not asserted):**

| View | Extension |
|---|---|
| `ijmāʿ = ⋂ extensions` | ∅ (no consensus on basmala counting) |
| `ikhtilāf = (⋃) \ (⋂)` | {basmala, anamta} |
| `shādhdh = ¬⋃` | ∅ |

**Source:** `research/cqrf/ml/fatiha_model.py` `BASMALA` (§73–91), `RULINGS` (§95–111), `dispute` Graph (§322–323), `fatiha_cosmic.py` fibres (§249–261), `extension_views` (§99–119).

**Two-stage defeat:** rebuts are preference-sensitive; undercutters are school-relative (`Ṣāḥibayn` admits `mashhūr`; Ḥanafī rejects it; Mālikī admits `ʿamal`; Shāfiʿī rejects it). Defeat is preference-independent once admitted.

**Metamorphic invariance:** extensions identical under every linear extension of `≤_m` for all four fibres.

---

## §4. Ω_core register (4 anchors)

| ID | Arabic | English | Verse | Modality |
|---|---|---|---|---|
| 12 | الإعجاز | iʿjāz | 17:88 | may_not |
| 13 | الغيب | ghayb | 6:59 | may_not |
| 14 | الهداية | hidāyah | 6:59 | may_not |
| 15 | البركة | barakah | 18:109 | may_not |

These are catalogue entries only. No position is normative; no level is maximal; `normativeStance = "none"`. The ghayb is not quantifiable.

**Source:** `research/cqrf/core/models.py` `residualOmega` (§291–302), `research/cqrf/core/guardrails.py` `_ALLOWED_OMEGA_POSITIONS` (§76).

---

## §5. Ω_μ Muqattaʿāt register

| ID | Arabic | Locus | Moraic weight | Transmission | Taʾwīl status | In measurable domain |
|---|---|---|---|---|---|---|
| H1 | الم | 2:1, 3:1, 29:1, 30:1, 31:1, 32:1 | unmodeled | Qaṭʿī | ASSERTED_NOT_PROVED | No |
| H2 | الر | 10:1, 11:1, 12:1, 14:1, 15:1 | unmodeled | Qaṭʿī | ASSERTED_NOT_PROVED | No |
| H3 | كهيعص | 19:1 | unmodeled | Qaṭʿī | ASSERTED_NOT_PROVED | No |
| H4 | طه | 20:1 | unmodeled | Qaṭʿī | ASSERTED_NOT_PROVED | No |
| H5 | يس | 36:1 | unmodeled | Qaṭʿī | ASSERTED_NOT_PROVED | No |
| H6 | حم | 40:1, 41:1, 42:1, 43:1, 44:1, 45:1, 46:1 | unmodeled | Qaṭʿī | ASSERTED_NOT_PROVED | No |
| H7 | ق | 50:1 | unmodeled | Qaṭʿī | ASSERTED_NOT_PROVED | No |
| H8 | ن | 68:1 | unmodeled | Qaṭʿī | ASSERTED_NOT_PROVED | No |

Weights are UNMODELED — not fabricated. Prior drafts asserted 4μ or 6μ; those claims are not carried here.

**Source:** `research/cqrf/ml/fatiha_cosmic.py` `QURANIC_OMEGA_REGISTER` (§334–344), `research/cqrf/core/model.py` `MUQATTAAAT_LETTERS` (§72).

---

## §6. T₉

**Statement:** `∀e ∈ E. Ω_irred(e) ≠ ∅`  
**Status:** `asserted_not_proved`  
**In system:** `False`  
**Bound layer:** 13

Independence is provable in EPR if `E, C, R` are declared with DCA on `C` only. That obligation is named, not discharged.

**Source:** `research/cqrf/ml/fatiha_cosmic.py` `T9_STATEMENT`, `T9_STATUS`, `T9_IN_SYSTEM` (§355–357), `research/cqrf/core/open_problem_ledger.py` `RH` entry (§47–55).

---

## §7. Phenomenology boundary (what does not translate)

The following are explicitly **not** in this artifact. They are not gaps to be filled by more data; they are outside the instrument by design:

| What | Reason |
|---|---|
| The sound of the Arabic | Acoustic event, not a formal structure |
| What worship feels like | `ω(a,d) = ⊤` is the truth condition, not the truth |
| What mercy feels like | Universal scope `∀y` is geometry, not warmth |
| What guidance means to a lost being | `P = argmin ℒ` is geometry, not relief |
| Transformation of recitation over time | No variable tracks it |
| The what-it-is-like of recitation | Phenomenology is not formalizable in principle |

This is not a limitation of this model alone; it is a limitation of all models. The model's honesty is that it says so, via `Ω` and `T₉`, rather than pretending the skeleton is the body.

---

## §8. Source index

| Artifact | Path | Role |
|---|---|---|
| Σ₀ signature, extension sets, fibres | `research/cqrf/ml/fatiha_cosmic.py` | §1, §3, §5 |
| Layer taxonomy, glyph system | `research/cqrf/ml/fatiha_model.py` | §2 |
| Exhaustive cell partition | `research/cqrf/ml/fatiha_exhaustive.py` | §2 |
| Ω_core positions, guardrails | `research/cqrf/core/models.py`, `research/cqrf/core/guardrails.py` | §4 |
| T₉ statement, ledger | `research/cqrf/ml/fatiha_cosmic.py`, `research/cqrf/core/open_problem_ledger.py` | §6 |
| Muqattaʿāt letters | `research/cqrf/core/model.py` | §5 |
| Stored verse text | `research/cqrf/data/surah_001.json` | §2 (referenced, not reproduced) |

---

**Terminal signature:** `∎?`

The being would understand the model. Whether it would understand the Fātiḥa depends on whether understanding requires living — and that question is itself an `ω` this model carries without answering.

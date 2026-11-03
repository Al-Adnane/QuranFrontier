# The agentic layer: reasoning over evidence, with refusal as output

Built 2026-10-22. `research/cqrf/agent/`, 17 tests, wired to the corpus of 49,870 spans.

## 1. One design decision, made first

An agent that *generates* tafsīr would break the rule the whole project is built on. So the
agentic layer does not reason by writing prose. It reasons by:

- retrieving the text (never generating it),
- applying classical evidence rules **mechanically**, so a violation raises instead of being
  softened into a sentence,
- and reporting its gaps as `not_retrieved`, never as absence.

This is the difference between an agent that sounds like a muḥaqqiq and one whose output can
be audited. Every stage carries `generated: false`, and a test enforces it.

## 2. The rules, as code

`agent/epistemic.py` implements the four distinctions a scholar applies before speaking:

| Rule | Statement | Where it fires |
|---|---|---|
| **R1** | A ẓannī text may not override a qatʿī one | `weigh()` — reports the attempt as `refusedOverrides` |
| **R2** | A ḍaʿīf narration is not *ḥujjah*; it may serve *faḍāʾil* or *qiṣaṣ* with disclosure | `Evidence.check_use()` raises |
| **R3** | Synthesis maps to documented positions; no invented third view | `Synthesis.check()` raises |
| **R4** | Dalālah is per-claim and needs a school and a source | `Evidence.check_dalalah()` raises |

`Thubut` (qatʿī/ẓannī) and `Dalalah` (qatʿī/ẓannī/mutashābih) are enums, not strings, so a
typo cannot become a claim.

**R1 in practice.** The pipeline registers the verse itself as qatʿī al-thubūt — the Qur'ān is
mutawātir by consensus — so a ẓannī report offered against it is flagged rather than absorbed.
An earlier version omitted this and reported "0 qatʿī" about a verse, which is a category
error.

**R2 in practice.** Testing the hadith agent on a Tirmidhi query returned **15 narrations usable
as proof and 5 demoted to *faḍāʾil***, with the weak ones never reaching the `ḥujjah` field.

## 3. The five tools

`agent/tools.py`, each wrapping a corpus that is actually on disk:

```
lookup_verse_tradition(surah, ayah, scholar=None)   # 13 works with locators
verify_hadith(query, required_grade=..., books=...) # Kalimat + collection check
check_naskh_status(surah, ayah)                     # Abu ʿUbayd, al-Zuhri, cited passages
analyze_morphology(surah, ayah, word_index=None)    # iʿrāb, lexemes, ṣarf per word
fetch_cross_references(surah, ayah)                 # al-Biqāʿī's munāsabāt, quoted
```

A tool that cannot reach its source returns `unavailable` with the reason. It never returns an
empty success — "no data" and "not authorised" are different facts, and conflating them is how
a model claims a verse has no ḥadīth when it simply had no key.

## 4. The council

`agent/council.py` — five specialists, each with a refusal that is part of its answer:

| Agent | Discipline | Refusal |
|---|---|---|
| `LinguistAgent` | ʿilm al-lugha wa-l-iʿrāb | will not infer case endings from the bare rasm |
| `HadithEvaluatorAgent` | muṣṭalaḥ al-ḥadīth | reports non-retrieval as non-retrieval |
| `UsuliAgent` | uṣūl al-fiqh | **will not label ʿāmm/khāṣṣ, muṭlaq/muqayyad or mansūkh** |
| `RhetoricAgent` | ʿilm al-balāgha | will not describe rhetoric from its own reading |
| `SynthesisAgent` | al-muḥaqqiq | will not issue a ruling, fatwa, or novel position |

**The Uṣūlī was rewritten after Ansari's review.** The first version withheld ʿāmm/khāṣṣ,
muṭlaq/muqayyad and naskh entirely, calling them ijtihād. Ansari judged that *excessive
caution*: al-Shāṭibī (*al-Muwāfaqāt*) and Ibn Taymiyyah both treat establishing a verse's
scope as tafsīr work that *precedes and constrains* fiqh, with ijtihād operating in
*application*, not in the initial categorisation.

The original design conflated two different refusals. Refusing to *derive* the label is
correct. Refusing to *report* what the mufassirūn established is not. So the agent now
reports scope and naskh passages, quoted with attribution — the distinction being between
"al-Rāzī treats this as ʿāmm" (reportable) and "this verse is ʿāmm" (ijtihād).

Measured effect: on 2:229 it now surfaces Ibn Kathīr quoting Ibn ʿAbd al-Barr that
*al-khulʿ* is claimed abrogated — a documented position the first version suppressed. It
finds nothing on the narrative 2:60, which is the correct result, not a failure.

## 5. The state machine

`agent/pipeline.py` — the seven stages, in the order you set, and the order is enforced:

```
1 linguistic → 2 balāgha → 3 Qur'an by Qur'an → 4 ma'thūr → 5 asbāb → 6 juridical → 7 tarjīḥ
```

**Corrected after Ansari's review (2026-10-22).** The first order put balāgha at stage 6.
Ansari called that the weakest point: al-Zamakhsharī, al-Rāzī and Abū Ḥayyān integrate
rhetoric *into* the analysis of meaning, and al-Sakkākī and al-Qazwīnī (*Talkhīṣ al-Miftāḥ*)
treat it as inseparable from dalālat al-alfāẓ. A rhetorical feature is not commentary added
afterwards — it is how the meaning is carried. So balāgha now runs second. Asbāb stays late,
which Ansari permits under Ibn Taymiyyah's *al-ʿibra bi-ʿumūm al-lafẓ lā bi-khuṣūṣ al-sabab*.

A stage cannot report before the one above it, and a stage that cannot be grounded passes its
gap upward rather than being skipped. Each stage yields retrieved text with a locator, or says
`not_retrieved`.

```
python3 -m research.cqrf.tools.agent_reason 2 60
python3 -m research.cqrf.tools.agent_reason 2 187 --hadith "white thread dawn fasting"
```

For 2:60 the run produced **13 works in stage 3** (al-Ṭabarī 9,090; al-Rāzī 12,618 at printed
p. 89; al-Ālūsī 14,547 at p. 270; al-Qurṭubī 9,954; Ibn ʿĀshūr 8,005 at p. 518; al-Biqāʿī 6,682
at p. 403), 14 naskh passages in stage 5, and **four refusals**, one of which is that the
agent will not perform ijtihād.

## 6. What is genuinely agentic here, and what is not

**Agentic:** stage ordering that cannot be bypassed; rules that raise; tools that distinguish
unavailability from absence; a synthesis that compares attributed positions instead of
averaging them; and a refusal list that is treated as part of the answer.

**Not agentic, deliberately:** no free-form planning, no self-directed exploration, no
generation. Those are what make an AI's tafsīr untrustworthy. If a later layer adds an LLM to
*choose* which tool to call, the retrieved text and the rules must still be the only things
producing claims — otherwise this becomes the "ai_tafsir" key that `core/guardrails.py`
already forbids.

## 7. Verification

```
env -u KALIMAT_API_KEY python3 -m pytest research/cqrf/tests -q
# 301 passed, 3 skipped
```

The pipeline tests skip when live sources are unreachable rather than passing vacuously.

## 8. The ordering question, settled (Ansari, 2026-10-24)

This document previously recorded that "*balāgha* must precede the transmitted tradition,
because a rhetorical feature is not commentary added afterwards — it is how the meaning is
carried." **Ansari has superseded that answer on the same question**, and the correction
matters.

The two replies are reconciled by separating what had been conflated:

| | |
|---|---|
| **competence** | knowing Arabic is a *prerequisite*, not a step. This is what al-Zarkashī and al-Suyūṭī mean by calling language the *aṣl* of tafsīr. |
| **inference** | deriving meaning from language alone ranks **fifth**, after the Qur'ān, the Sunnah, the Ṣaḥāba and the Tābiʿūn — Ibn Taymiyyah's order in the *Muqaddimah*. |
| **balāgha** | al-Sakkākī and al-Qazwīnī treat rhetoric as **descriptive** of meaning already established, not constitutive of it. |

So the pipeline emits **two orders, labelled**:

```
analysis order   linguistic → balagha → Qur'an by Qur'an → ma'thūr → asbāb → juridical → tarjīḥ
authority order  Qur'an by Qur'an → Sunnah → Ṣaḥāba → Tābiʿūn → LANGUAGE → sound ra'y
```

Language is first in one and fifth in the other, and that is not a contradiction: a reader
must parse the words before weighing what explains them, while language carries the lowest
authority of the classical sources. `pipeline.POLICY` records the ruling, both roles, and
the fact that it supersedes the earlier answer. Five tests pin it, including one that
requires the superseded claim to remain visible in the source as superseded.

The practical consequence: if a computed signal ever conflicts with a transmitted reading,
the transmitted reading wins. The ordering is not decoration — it decides which object has
authority when they disagree.

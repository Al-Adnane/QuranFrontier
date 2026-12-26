# Al-Fātiḥa model: what it does, and the fact check behind it

Date: 2026-12-24. Status: working. The formulas are hand-written and have not been reviewed by a scholar.

    .venv/bin/python -W ignore -m research.cqrf.ml.fatiha_master
    .venv/bin/python -W ignore -m research.cqrf.ml.fatiha_master --reading nafi.warsh
    .venv/bin/python -W ignore -m research.cqrf.ml.train_quran_math_translator translate 1 --math

Files: `ml/fatiha_model.py`, `ml/fatiha_sound.py`, `ml/fatiha_math.py`, `ml/fatiha_sources.json`, `tests/test_fatiha_model.py`.
The command exits with an error if any check fails.

## What was kept from the pasted framework

The idea of sending each of the 31 sciences to the kind of mathematics that suits it. Four kinds are used:
propositions, links between verses, spoken and written form, and layers given no truth value.
Maqāṣid was moved to the last group, as in the project's own table of 57 layers.

## What was corrected or left out

| Claim in the pasted framework | Finding | In the model |
|---|---|---|
| "CERTIFIED" | The file crashes before reporting. With two crashes repaired: 26 tests pass, 3 fail, "UNVERIFIED" | Not used |
| Type numbers in al-Burhān and al-Itqān | 1 of 24 and 2 of 26 match the contents lists of [al-Burhān](https://ketabonline.com/ar/books/54603) and [al-Itqān](https://shamela.ws/book/11728). Matching titles to layers, and the ranges, are this project's judgement | Replaced; blank where a book has no such type |
| 98 positive / 35 negative cells | All seven verses have the same row and no sources | Status is read from the records. The rows still differ little: only word variants and script vary, because the same books cover all seven verses |
| Transmission test by minimum cut | Accepts a chain with no unbroken path from source to end | Left out |
| Preferred positions in a dispute | Returns {A, C} where B attacks both and nothing attacks B; the right answer is {B} | `qmath/dispute.py` used instead |
| 13 outcomes of combined rulings | 14 declared, 10 reachable; ordinary mixes are called incoherent | Left out |
| Weight is conserved at a pause | True of these seven endings. False in general: 1,097 of 6,216 verse endings (17.6%) lose weight | Shown as a measurement, not a law |
| All endings superheavy | True if the basmala is verse 1. If verse 6 ends at "ʿalayhim", that ending weighs 2 | Both countings shown |
| 18:109 as anchor for baraka, 6:59 for guidance | 18:109 is about God's words; 6:59 does not mention guidance | Left out |
| Ḥanbalī position on the basmala, flat negative | al-Ālūsī reports the opposite as ascribed to Aḥmad: a verse of al-Fātiḥa only. Found by word search in four commentaries; Ḥanbalī law books were not consulted | Reported with its source |
| Meccan, without qualification | al-Baghawī reports most for Mecca, Mujāhid for Medina, and an unnamed view that it came down twice; he prefers Mecca | All three reported |

The 17.6% figure comes from a script that classifies the last word of each verse from its marks. Twenty verses had no readable text field.

## Conflict between sources, not resolved here

Jurists of Kūfa on the basmala in al-Fātiḥa: al-Baghawī says they do not count it; al-Qurṭubī says they do.

## What is unfinished

- `?` in the output marks a layer with nothing on file for that verse.
- `·` marks the base text with no word variant on file.
- `⊤` means evidence is on file. It does not mean the layer is complete or expressed as a formula.
- Asbāb is `∅` because the source has no occasion for the single verses. Al-Wāḥidī does have an entry on the sura as a whole.
- Al-Ālūsī counts ten views on the basmala. The model only separates counting it as verse 1 from not doing so.
- Reading differences cover every word the Tafsir Center qirāʾāt records list for the sura (they list none at 1:1, 1:2 and 1:3): 1:4 word 1, 1:5 word 3, 1:6 word 2, 1:7 words 1, 4 and 7. General rules of a reader that those records do not list are not modelled.
- A long vowel always weighs 2. Recited lengths of 4 or 6 counts are not modelled.
- Links show that two verses share a symbol in these formulas. They are not a scholar's statement of munāsaba. The separate grammar links come from the iʿrāb records.
- Pause grades are al-Sarrāj's only and refer to the Ḥafṣ wording.
- `data/corpus/qiraat_variants_selected.json` wrongly gave al-Kisāʾī the short form at 1:4. Corrected 2026-12-24 on Adnane's decision: the entry was removed, since the file lists only differences from Ḥafṣ.
- The same entry still gives "khalaf" the short form and omits other readers of it. The label does not say whether Khalaf the transmitter of Ḥamza or Khalaf the tenth reader is meant.

## Added after scanning the Python files in Downloads, 2026-12-24

- **Conclusions.** The model proves what follows from its statements and one commentator, with every smallest set of premises.
  Requests (1:6, 1:7) are never premises, because asking for something does not state that it is so.
  Conclusions about the two groups in 1:7 rest on al-Saʿdī and on the modelling assumption that each group has a member.
- **Grammar links.** 1:3 and 1:4 depend on 1:2; 1:7 depends on 1:6. The iʿrāb records state the last one.
  For the first three the record gives an ordinal, and the word described is inferred.

238 Python files were found outside archives; 5 mention the Qurʾān. Results of running them:

| File | Result |
|---|---|
| `m_fatiha_v2.py` | Stops on import: its weight rule rejects its own first syllable |
| `deepseek_python_20261224_2d3149.py` | Stops in its own tests before giving a verdict |
| `Qwen_python_20261224_ua5fbceob.py` | Runs and reports failures |
| `deepseek_python_20261223_c537e9.py` | Runs, 26 of 30 of its checks pass; many cells name no source |
| `deepseek_python_20261213_6c8987.py` | General proof bookkeeping, not about al-Fātiḥa; read in outline, not run |

No code or data was copied from them. The type numbers for al-Burhān and al-Itqān in the first two are the same wrong ones as before.
Five older CQRF archives were listed; only v8.1 was searched for al-Fātiḥa content.

### `m_fatiha_v2.py` and `m_fatiha_authoritative.cpython-312.pyc`, second look

Two ideas from v2 were rebuilt here, no code copied:

- **Open points.** Each check says how it is settled (proved, source, computed), and the report ends with
  what no check settles. The list is read from the model, and the model says "not certified" while any remain.
- **Bad input.** `verse("1:8")` now raises `SpecViolation` with a message; before, it failed with a bare `StopIteration`.

Not used:

| File | Fault, tested on a scratch copy or read from the bytecode |
|---|---|
| v2 | The weight rule adds 1 for the onset, so nothing loads. With the rule corrected, its own table is wrong at 1:7: "ḍāl" is 3, not 2 |
| v2 | With the rule switched off, its test suite still crashes at test N3b |
| v2 | The transmission cut is 0 even for a complete 3 by 3 chain, because the middle links are left out |
| v2 | Rules marked rejected are applied and rules marked admitted are not |
| v2 | tajwīd, waqf, rasm, fawāṣil and badīʿ all return the same numbers |
| compiled v1 | Compiled form of the framework already checked above: same type numbers, and "preferred" sets are only the largest conflict-free sets |

The admission fault and the missing middle links are new in v2: the bytecode of v1 tests "is not admitted" and does include the middle links.

## The page without words

`python -m research.cqrf.ml.fatiha_page` writes `docs/fatiha_model.html` from the model. It teaches its signs by example, then
shows the verses, conclusions, links and layers. The pictures show one small example world in which every formula is true; they add no claim.
What each symbol refers to is listed there as unknown. The page of 23 December is kept as `docs/fatiha_model_2026-12-23.html`.

## The pasted specification with sections 0 to 8, 2026-12-24

Taken: the blessed know the truth and comply with it. Al-Saʿdī says of the path at 1:6 "وهو معرفة الحق والعمل به".
Added as claim A14, with conclusion K9. Claim A8 now has a second route, from A14, A11 and A12.

Not taken:

- Section 0 sets the power set of creation equal to three groups. A power set has 2^n members, so never three.
- Section 7 puts every human in one of three groups. With its definitions this proves that nobody complies without knowing. No source is given.
- Section 8 calls eight axioms consistent. Six are named, and A_PATH is a request, which has no truth value.
- Section 2 gives weight 12 to 1:2. The verse weighs 20, its last word 8. Twelve is its number of syllables when joined.
- Section 3 makes al-Raḥmān general and al-Raḥīm for believers only. Al-Baghawī reports this as one view; others hold the two names have one meaning.
- Section 4 joins "king" and "owner". They belong to two readings, and al-Baghawī reports a dispute on whether they mean the same.
- Section 5 adds rulings (wājib, ḥarām) with no source.
- Section 8 on transmission has no chains of narrators behind it.

The part that can be typed (sorts, mercy, praise, day, worship, help, three groups) is consistent and no axiom in it is redundant.
Its rhyme sequence m n m n n m n matches ours under the counting where the basmala is verse 1.

## Ibn Kathīr on 1:7, 2026-12-24

Third commentator, from the Tafsir Center text, quoted exactly (passage `katheer/1:7`, claims IK1 to IK6).
Conclusions K6 to K9 are proved with his claims alone. For K7 and K8 one route needs no unsourced premise (A9, A10).

His definitions are written for one typical member of each group (IK2, IK3), not as rules for everyone in it. He also says
"وكل من اليهود والنصارى ضال مغضوب عليه", each is both astray and under anger, and that anger and astrayness are only what is most
particular to each. Rules for everyone would contradict that sentence (IK5). This is our reading and needs a scholar's review.

- The groups overlap in his text, so he does not support section 7's division of all humans into three separate groups.
- Al-Saʿdī's A11 and A12, which we wrote as rules for everyone, cannot hold together with IK5. The model lists this as an open point.
- Correction to the section above: the definitions in section 7 do have support, here and in al-Saʿdī. What has no confirmed source is the division of every human.
- Ansari gave quotations on this from Ibn Kathīr, al-Ṭabarī, al-Rāzī and Ibn al-Qayyim. The first is reworded, not his text. The others are unconfirmed. None is used.

## Can the formulas say what the symbols are? 2026-12-24

No. Any renaming that keeps the formulas true gives an equally good model, so the referents come from outside (`signature.json`).
What can be measured is which symbols the formulas tell apart (`qmath/output/SYMBOLS.txt`, lines "Aut"):

- al-Saʿdī: creates, bestows and governs are interchangeable. No other swap was found.
- al-Baghawī, as modelled: the two groups of 1:7 are interchangeable.
- Ibn Kathīr, as modelled: no swap was found.

Only swaps and pairs of swaps are searched, so an absence is not a proof. Ω is outside the model and never a premise.

## Standalone folder

`python -m research.cqrf.ml.fatiha_package` writes `dist/fatiha-model/` and a zip of it. Code is copied unchanged; shared data files are cut to
their al-Fātiḥa rows. On 2026-12-24 it gave the same output as the project for all 20 readings and the page, with the network blocked.
The folder is a copy: change the project files, then run the command again.

## The ascending protocol, Layers 0 to 4, 2026-12-24

`ml/fatiha_protocol.py` holds the protocol from Ansari web as its own theory: physics, numbers, logic, existence (C1 to C4), al-Fātiḥa (C5 to C17).
Nineteen of the 20 lines carry a quotation; C18 is stated by the protocol only. C15 and C16 clash with Ibn Kathīr (IK5); both are kept.
Changed from the paste: the weights are 18 + 20 + 12 + 11 + 21 + 16 + 42 = 140 (20 is verse 1:2 alone), and transmission is "?", with no chains on file.
Not encoded: "no creature shares every property with God" (second order), and three of the five legal categories, which are named there without a formula.

## Review by six independent readers, 2026-12-24

Changed after checking each point against the text, the solver or the source:
- **1:6, 1:7.** Only guidance is asked for. That the path is straight, that it is the path of the blessed, and that the blessed are in neither other group are stated. The stated force of 1:7 is inferred from its grammar; no source says it in so many words.
- **1:2.** Praise due to God alone is in the formula, after al-Baghawī.
- **1:4.** Added A15: people are repaid for their deeds on that Day (al-Saʿdī).
- **Protocol.** C1 and C3 now quote al-Rāzī on 2:255; C14 to C17 quote Ibn al-Qayyim on 1:7, who speaks of those held accountable. He also says each of the last two groups is both astray and under anger, against Q3; this is an open point.
- **Conclusions.** Added K10 to K12, Q5 and Q6. K12 (no one is in both groups) is proved from al-Saʿdī and refuted from Ibn Kathīr.
- **Checks.** The model is compared with a fresh build, so any change to it is caught.

Still open: nothing links being guided (γ) to walking the path (π); C9 and C5 to C7 say somewhat more than their quotations; "we" in 1:5 may be one person; the hydrogen unit is not used after Layer 0; the signs of the layer table and the pause marks are not taught on the page. The three page readers knew the project, so whether a stranger can read the page is untested.

## Obligation, prohibition, and the reading switch, 2026-12-24

- **C19, C20.** Worshipping God alone is obligatory (al-Saʿdī on 4:36); worshipping anything else is forbidden to everyone (al-Saʿdī on 6:151). Ansari gives the same two rulings. "Obligatory, so not forbidden" is inferred. Q7: the reciter of 1:5 does what is obligatory and nothing forbidden.
- **Switch.** The page carries both readings of 1:4. The formula, the sound and the proofs that depend on it change together.
- **Not taken from the pasted "v2 audit":** a legal value of 3 for the astray (no source given); a pausal ending of 4 (the ending "mīn" is 3, or 1:2 would weigh 21, not 20); 12 syllables at pause (12 is joined, 11 at pause); the path as a geodesic with orthogonal deviations (6:153 says nothing of the kind).

## "ʿalayhim" and five layer cells, 2026-12-24

- **1:7, words 4 and 7** (Tafsir Center qirāʾāt). Ḥamza and Yaʿqūb: "ʿalayhum", same weight. Ibn Kathīr and Abū Jaʿfar: "ʿalayhimū" when reading on, so the verse weighs 44, not 42; stopping on the word gives "ʿalayhim". Qālūn has both ways; the second is kept as `soundToo`.
- **Theology at 1:2, 1:4, 1:5, 1:6 and refutation at 1:6** now cite al-Saʿdī's closing paragraph on 1:7. `⊤` there means a source is on file, not that a formula was added. 59 of 217 cells still have nothing on file.

## The last two listed reading differences, 2026-12-24

- **1:6 word 2 and 1:7 word 1, "ṣirāṭ"** (Tafsir Center qirāʾāt). Khalaf from Ḥamza blends the ṣād with zāy in both, written `ẕ`. Khallād from Ḥamza has both ways at 1:6 (the blend is `soundToo`) and a plain ṣād at 1:7. The weight does not change.
- **1:5 word 3, "wa-iyyāka"**. Reading on, all agree. Stopping on the word, Ḥamza softens the hamza, written `ʾ`, or keeps it. Both ways are in `stops`.

## From the whole Ansari conversation, 2026-12-24

- **C21.** God owns everything other than Him (al-Baghawī on 1:2).
- **C22.** 1:6 also asks for more guidance, besides guidance and being kept on the path (al-Baghawī on 1:6). A request, so never a premise.
- **C23.** Asking for this guidance is a duty in every rakʿa. This is al-Saʿdī's statement on 1:6, not an agreed ruling.
- **Rulings.** Four questions by four schools, as Ansari answered them on 2026-12-24. The answers are stored whole in `ml/fatiha_sources.json`. Their quotations were not checked against the books. Yes/no drops detail that the stored answers keep: the follower's case, and that in the Mālikī school the imam does not say āmīn in audible prayers.
- **New conflicts, not settled:** al-Saʿdī (C23) and the Ḥanafī position; al-Ālūsī and Ansari on Aḥmad's school and the basmala.
- **Left out, no source given there:** the path as a shortest curve with orthogonal deviations, the transmission proof (its chains are invented examples), and the 31-layer table where it cites nothing.

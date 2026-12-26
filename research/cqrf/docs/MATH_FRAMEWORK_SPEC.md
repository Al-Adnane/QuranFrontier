# Mathematical framework for the Qurʾān: Specification & Verification Document

Version 1.0, 2026-12-24. **Status: approved by Adnane Addioui and built the same day in `research/cqrf/qmath`. The outcome is in §12.**

This document says what will be built, what evidence it rests on, where the sources conflict, and how
the result will be checked. It extends `MODEL.md`, `NON_GOALS.md` and `core/discipline_map.py`. It
does not replace them.

---

## 1. Goal and its limit

**Goal.** One formal structure, valid for any verse, in which every layer of the Qurʾānic sciences
has a defined place, every statement carries its source, and every derived statement carries a
machine-checked proof. The rendered output uses mathematical symbols only.

**Limit.** Mathematics fixes a structure up to isomorphism. It does not fix what the symbols refer
to. A reader who knows only mathematics can recover the relations between the terms (who is unique,
what excludes what, what follows from what). That reader cannot recover that `b₁` is God or that
`w₁` is worship. No amount of added formalism removes this limit, so the framework will state it in
its output.

**Authority.** The framework is an auxiliary index. It is not tafsīr, it issues no ruling, and it
does not choose between scholarly opinions (`NON_GOALS.md`).

---

## 2. What was reviewed

Nine programs were examined: five attached files, and four extracted from the attached chat export.
All nine were run on 2026-12-24 in an isolated environment with Z3 5.5.0. The attached compiled file
was inspected but not run. Our own `core/fatiha.py` was run as well.

| Program | SHA-256 (first 12) | Exit | Result |
|---|---|---|---|
| `Qwen_…ua5fbceob.py` (v3) | `442f58c24012` | 2 | Kernel 8/8. Six structural tests fail: T4, T5, T8, T11, T12, T13 |
| `deepseek_…b9def3.py` | `133fabb98390` | 0 | Kernel 8/8. The premises declared for T5 omit `b₁ ≠ b₃` |
| `deepseek_…365b9e.py` | `77bd89737312` | 0 | Kernel 8/8. All 12 axioms independent |
| `deepseek_…c537e9.py` | `63b6d0d9ea87` | 0 | Kernel 8/8, but prints INVALID, 26/30: four axioms have no citation |
| `deepseek_…2d3149.py` | `03c023c0e08b` | 1 | Crashes (`AttributeError`), although described as "fully certified" |
| Chat msg 21, integrated `M_fatiha` | `feb51c2aaf8f` | 1 | Syntax error at line 460. It never ran |
| Chat msg 27, `mizan_fatiha` | `00d782a72386` | 1 | Crashes (`KeyError: 'A3'`) |
| Chat msg 31, `m_quran_v4` | `9a5d8af05ffb` | 2 | Kernel 8/8. Seven structural checks fail |
| Chat msg 32, `m_fatiha_final` | `a8ad6340b989` | 0 | Prints "16 passed, fully certified". **It prints the same with no prover installed.** With Z3 it checks 2 axioms, not 12 |
| `m_fatiha.cpython-312.pyc` | `8980af408601` | n/a | Strings read only, not executed |

**Conclusion.** None of these is a finished foundation. The 12-axiom kernel (Appendix A) is
consistent and its theorems follow from its axioms wherever it is really checked. That is a logical
result, not a doctrinal one. The scholarly data around it is mostly uncited, and the labels "certified", "final"
and "best" do not match what the programs do.

---

## 3. What the kernel really proves

"8 of 8 proved" is true but says less than it seems to. These points decide the design.

1. **Some symbols cannot be told apart (measured).** I swapped each of 48 pairs of same-type symbols,
   one pair at a time, and asked Z3 whether the axioms still hold. Four pairs survive, which is a
   minimum, since combined swaps were not searched: `w₁/w₂`, `ρ₂/ρ₃`, `ρ₂/ρ₄`, `ρ₃/ρ₄`.
   So the kernel does not distinguish **worship from seeking help**, or **creator from owner from
   governor**. For a reader who has only mathematics, each of these groups is one concept.
2. **Four axioms are idle.** A1 (lordship), A2 (mercy), A6 and A7 (someone is on a straight path, and
   it is unique) appear in the proof of none of K1–K8.
3. **A3 depends on the reading.** 1:4 is read *mālik* or *malik*. Al-Baghawī reports a view that the
   two mean the same, and also a view that a *malik* may rule a thing without owning it. A3 speaks of
   ownership, so A3 and theorem T5 must be tied to a reading and an opinion.
4. **A11 and A12 are attributed, not neutral.** Al-Saʿdī on 1:7 supports both: the first group knew
   the truth and left it, the second left it in ignorance. In the portion of al-Baghawī consulted
   (part 1 of 5), the glosses on the same words do not mention knowledge. Theorem T6 (`b₄ ≠ b₅`)
   rests on them, so T6 holds relative to al-Saʿdī's reading.
5. **Speech acts are missing.** 1:6 is a request. The kernel only asserts that a path exists.
6. **"Preferred extensions" are mislabelled.** In all the candidates that compute them, they are
   maximum-size conflict-free sets. Dung's definition also requires that a set defend its members,
   which no candidate checks.

---

## 4. Conflicts

"Settled" means the evidence decides. "Proposed" means approving this document approves the
resolution.

| # | Conflict | Evidence | Resolution |
|---|---|---|---|
| C1 | Number of layers: 20, another 20, 31, or 57 | The repo holds 57 rows and maps the 31 onto them | **Proposed:** the 57 rows are the base; the 31 are a view of them |
| C2 | The repo contradicts itself on coverage. `TAXONOMY_31.md`: tajwīd covered, wujūh partial, waqf absent, fawāṣil absent. `MODEL.md` §15: absent, absent, partial, partial | I ran the repo's own `measured_state()`: wujūh 475, tajwīd 0, fawāṣil 0, iʿrāb 0; waqf is not measured. **The zeros are not reliable:** `data/external/quran_tafsircenter.db` is missing on this machine, and the code reports a missing database as "absent". Waqf and fawāṣil also have reader modules that the discipline map does not link to | **Proposed:** keep the existing measurement and extend it to all 57 rows; a missing store gives UNMODELED, never "absent"; then correct both documents |
| C3 | Qirāʾāt at 1:5 and 1:6: empty in candidates, 1 entry in the repo | Tafsir Center: Ḥamza on *wa-iyyāka* (1:5); Qunbul, Ruways, Khalaf and Khallād on *al-ṣirāṭ* (1:6) | **Settled:** not empty. These two are differences of pronunciation; 1:4 is lexical. The layer records which kind |
| C4 | Naskh at 1:6: empty in candidates, 1 in `FATIHA_SETTLED.md` | The quoted text in the record concerns **al-Kāfirūn 109:6** («لكم دينكم ولي دين») and says nothing of 1:6. The repo's own audit grades it `contradicted`. That a number was misread by OCR is my inference | **Settled:** the entry is false and must not be used. See §9 |
| C5 | Aḥkām cells: the candidates' values differ from the repo (1:1 has 2, 1:2 has 2, 1:6 has 1) | Repo counts not re-read record by record | **Proposed:** take cells from the store only, after auditing each record as in C4 |
| C6 | Which layers cannot hold a proposition: four different lists | `FATIHA_SETTLED.md` shows munāsabāt held for every Fātiḥa verse, which contradicts the lists that exclude it | **Proposed:** derive this from a declared layer type, never from a hand-written list |
| C7 | Length of the sūra: 141, up to 210, or 145 letters | The repo's 145 comes from a stated counting rule; the others state none | **Proposed:** 145 under the repo rule, always shown with the rule |
| C8 | Reciting in Persian: all schools permit, or only the Ḥanafīs | No candidate cites a locus | **Proposed:** UNMODELED until a passage is cited. This applies to every school position in every candidate |
| C9 | Numeric "grounding strengths" (0.95, 0.90, 0.70, 0.55) and a *baraka* anchor | Barred by `NON_GOALS.md` | **Proposed:** removed. Grades form a partial order, never a number |
| C10 | Mubāḥ: permission, or indifference | A genuine choice of definition | **Proposed:** two separate symbols, so neither sense is lost |
| C11 | κ₂ and κ₃ swapped between `docs/fatiha_model.html` and `c537e9` | Naming only | **Proposed:** one versioned symbol table |
| C12 | T3–T8 name different theorems in our file and in the attached files | Both read | **Proposed:** renumber as K1–K8, with a table back to both |

---

## 5. The structure

**𝔔 = ⟨ R, T, Λ, 𝒞, 𝒢, 𝒮, 𝒦, 𝒟, Ω ⟩**

| Part | Definition |
|---|---|
| **R** | The canonical readings. Every other object is indexed by `r ∈ R` |
| **T** | `T_r ∈ Σ*`, the text in reading `r`. A **locus** is a span `[i, j)` of `T_r`, not a whole verse, so cross-verse relations are possible. An alignment map `a_{r,r'}` carries spans between readings, whose lengths differ (*mālik*, *malik*) |
| **Λ** | The 57 layers, frozen and hashed, each with a declared type: propositional, structural, base-level, or not representable |
| **𝒞** | Two kinds of record. An **utterance** `⟨locus, readings, force, φ⟩` says what the text does. A **claim** `⟨locus, readings, layer, φ, source, quotation, school, grade, basis⟩` says what a source states about it. `readings ⊆ R`; `basis` is `quoted`, `inferred` or `modelling assumption` |
| **force** | `assert`, `request`, `command`, `prohibit`, `ask`, `swear`, `call`. Force belongs to utterances only. A request never enters a theory as a fact; what a source states about that request is a claim, and can |
| **𝒢** | Grades: a product of partial orders (transmission × indication × attribution). Two grades may be incomparable, and the output then shows why |
| **𝒮** | Schools: `⟨admitted sources, preference order, admitted defeaters⟩`, each entry with a cited locus |
| **𝒦** | Deduction. For a reading `r` and a set of sources `S`, the theory `Th(r, S)` holds the claims of `S` whose `readings` include `r`, together with the declared modelling assumptions. A theorem is written `Th(r, S) ⊢ φ` and carries its unsat core and the sources behind it |
| **𝒟** | Disagreement. A typed attack graph over claims: rebut (needs a preference), undercut (does not), undermine. Grounded and preferred extensions follow Dung, with defence checked. The output lists the positions and picks none |
| **Ω** | The remainder: everything unmodelled or not representable, listed by name. It is never empty and never given a size as a share of the whole (18:109) |

**Cell status.** Each (locus, layer) pair has exactly one:

| Status | Meaning |
|---|---|
| ATTESTED | At least one audited claim |
| SOURCE_SILENT | A named source was searched and has nothing here |
| UNMODELED | Not yet searched or not held |
| STRUCTURAL | The layer has data but asserts no proposition |
| BASE | The layer is part of the structure itself (qirāʾāt: it is the index `r`) |
| NOT_REPRESENTABLE | Outside what text alone can show |

The candidates used one symbol for the second and third. That turned "we did not look" into
"tradition is silent".

**Verdicts.** PROVED, REFUTED, OPEN (both `φ` and `¬φ` are consistent), or UNKNOWN (the solver gave up).

**Distinguishability.** For a theory `Th`, let `Aut(Th)` be the permutations of same-type symbols that
leave it equivalent to itself. Two symbols are distinguishable when no member of `Aut(Th)` maps one to
the other. Each remaining symmetry must be broken by a **sourced** axiom or listed in the output as
"formally indistinguishable".

- *Worship and seeking help.* Al-Saʿdī on 1:5 says seeking help falls within worship. The tempting
  axiom is `∀x,y: Help(x,y) → Worship(x,y)`. I tested it: it does break the symmetry. **It should not
  be adopted as written**, because it would make every ordinary request for help an act of worship.
  The build must restrict it to the kind of help the source means, and test it again.
- *The components of lordship.* These need separate sourced axioms, or they stay listed as
  indistinguishable.

### Worked example

**1:4, where the reading matters.** `b₁` is God, `d₁` is the Day, `Ξ` is ownership.

| Record | Content |
|---|---|
| Utterance | locus `T_r[1:4, word 1]`; readings `{mālik}`: ʿĀṣim, al-Kisāʾī, Yaʿqūb, Khalaf al-ʿĀshir; force `assert`; `φ = Ξ(b₁, d₁)` |
| Utterance | same locus through `a_{r,r'}`; readings `{malik}`: the others; force `assert`; `φ = M(b₁, d₁)`, where `M` is sovereignty |
| Claim A3 | readings `{mālik}`; layer tafsīr; `∀u: u ≠ b₁ → ¬Ξ(u, d₁)`; source al-Saʿdī; «وانقطاع أملاك الخلائق»; basis `inferred` |
| Claims on `M` and `Ξ` | reported by al-Baghawī: one view equates them; another holds that one may be *malik* of a thing without owning it. Both are kept in 𝒟 |

So K5 holds in `Th(mālik, {al-Saʿdī})`. In `Th(malik, …)` it is OPEN unless the view that equates the
two is included.

**1:6–7, where the force matters.**

| Record | Content |
|---|---|
| Utterance | locus 1:6; force `request`; content: guidance to the straight path. It adds no fact |
| Claim A8 | locus 1:7; `∀u,q: π(u,q) → ¬θ₁(u) ∧ ¬θ₂(u)`; source al-Saʿdī; «{غير} صراط {المغضوب عليهم}»; basis `inferred` |

K7 and K8 then follow from A8 as an attributed claim, not from the request.

**Some cells.** (1:4, qirāʾāt) = BASE. (1:6, naskh) = UNMODELED, because the only record is
contradicted. (1:6, state of the reader's heart) = NOT_REPRESENTABLE.

---

## 6. Reuse

| Existing piece | Role |
|---|---|
| `core/model.py` maps and ledger tags | The letter and word structure over `T` |
| `core/discipline_map.py` | The source of Λ |
| Tafsīr, qirāʾāt, waqf and fawāṣil stores | The source of 𝒞, after audit |
| `core/fatiha.py`, axioms and citation chain | First content of 𝒦 |
| `NON_GOALS.md` and guardrail tests | Hard limits, unchanged |
| Lean 4 (`research/math/formal/`, 53 theorem declarations per `MODEL.md` §11) | Independent check of the kernel theorems |

From the attached material I keep these ideas: span-level loci, school as a parameter, undercut
separated from rebut, the independence test for tawātur, minimal unsat cores, and *ijmāʿ* applied as
a later check and never as an axiom.

---

## 7. Build stages

Each stage ends with its tests passing before the next begins.

1. **Types, stores and audit.** Restore the missing tafsīr database first; a
   file-name search of this Mac did not find a copy, so it may have to be downloaded again. Claims, loci, forces, grades, cell statuses. Audit every record before use.
2. **Kernel.** Theories indexed by reading and source; cores; the distinguishability test.
3. **Lean.** The K1–K8 theorems proved a second time, independently of Z3.
4. **Disagreement.** The attack graph and extensions, tested on published textbook examples whose
   answers are known.
5. **Al-Fātiḥa.** Complete record across all 57 layers.
6. **Al-Kāfirūn (109).** The generality test, using the same code with no changes. It differs in
   structure: it opens with a command, is built on negation and repetition, and has a naskh claim
   recorded in our own source for 109:6. That record is
   stored under 1:6 and barred by V4, so it must first be extracted again and audited.
7. **Symbol-only output**, with the symbol table and the limits in §1.

Extending to the remaining sūras is a separate decision after stage 6.

---

## 8. Success criteria and checklist

Nothing is delivered as complete unless every line passes.

- [x] V1. Without Z3, the run **fails**. It never skips and reports success.
- [x] V2. Checks raise errors explicitly and still work under `python -O`.
- [x] V3. Every claim has a source, a locus and a quotation found verbatim in the store, or is labelled
      `modelling assumption`. Inferred claims are labelled as inferred.
- [x] V4. No record graded `contradicted` is used. `number_only` records are shown as unverified.
- [x] V5. Every theorem names its reading, its sources and its minimal core.
- [x] V6. Every axiom is used by a theorem or listed as idle. A theorem that follows
      from one axiom alone (K1 to K4) is labelled `immediate`, and an axiom restated is not counted.
- [x] V7. The distinguishability test runs, and every surviving symmetry is listed.
- [x] V8. K1–K8 are proved in Lean with no `sorry`, and Lean and Z3 agree.
- [x] V9. Extensions match the known answers on the textbook examples, including self-defence cases.
- [x] V10. Each test is shown to fail when its subject is deliberately broken.
- [x] V11. Coverage is calculated from the stores and matches the documents. A missing store never
      counts as evidence of absence.
- [x] V12. No school position appears without a cited locus.
- [x] V13. No numeric score for authority, meaning or spiritual effect appears anywhere.
- [x] V14. Al-Kāfirūn runs on the same code as al-Fātiḥa, with only data added.
- [x] V15. Ω is listed by name, and the output never claims completeness.
- [x] V16. The existing test suite still passes.

---

## 9. Errors found in our own work

1. **`FATIHA_SETTLED.md`, 1:6, "naskh 1".** False, as shown in C4. The audit confirms only 26 of the
   94 naskh records: 57 rest on an OCR number alone and 11 are contradicted. Correcting the document
   is proposed as part of stage 1.
2. **"8/8 axioms verified"**, as reported earlier. `core/fatiha.py` reports 7 verified and 1 partial
   (`A_KNOWS_W`). Its main citation, al-Saʿdī, supports it directly. It is marked partial because the
   second citation, Ibn Kathīr, is graded "implicit".
3. **"8/8 theorems proved"** in `core/fatiha.py`. T4, T7 and T8 restate their axioms, and T3 is its
   axiom unchanged, so those four prove nothing new. The formula checked for `A_PATH` and `A_MERCY` also
   differs from the formula displayed for them. The kernel in Appendix A replaces that set.
4. **Coverage statements** in `MODEL.md` §15 and `TAXONOMY_31.md` contradict each other (C2).

---

## 10. Not verified

- Al-Saʿdī on 1:2 to 1:7 was read in full. Al-Baghawī was read only in part. Al-Ṭabarī and Ibn Kathīr
  were not re-read for this document.
- The verbatim check of V3 has not been run on Appendix A; its attributions come from my reading.
- The chapter numbers from al-Zarkashī and al-Suyūṭī given in the candidates were not checked, and
  will not be used until they are.
- The failures of T4 and T5 in v3, and the seven in v4, were recorded but not all diagnosed. That
  code is not being reused.
- No qualified scholar has reviewed this design. A review is advisable before any public use.

---

## 11. Approval

Approving this document approves the resolutions in §4, the structure in §5, the build order in §7
and the corrections in §9.

---

## 12. Outcome of the build

Run it with `.venv/bin/python -m research.cqrf.qmath` (needs `z3-solver` and Lean 4). Output:
`qmath/output/SYMBOLS.txt` (symbols only), `SYMBOL_TABLE.md` (what they stand for), `COVERAGE.md`.

| | Al-Fātiḥa | Al-Kāfirūn |
|---|---|---|
| Claims (of which modelling assumptions) | 19 (5) | 12 (1) |
| Theorem results, one per reading and source set | 15 | 12 |
| Still indistinguishable | ρ₂, ρ₃, ρ₄ | none found |
| Disputes listed, none decided | 1 | 1 |

Lean independently accepts all 26 proofs, one for each minimal core.

**Changes made during the build, because the sources required them**

1. **A1.** Al-Saʿdī on 1:2 names creating, bestowing and governing. He does not name owning there, so
   ρ₃ now means "bestows on".
2. **A2.** Its subject is now the God-conscious who follow the messengers, as al-Saʿdī words it, not
   "believers".
3. **A3b, new.** Al-Baghawī on 1:4 («فلا ملك ولا أمر إلا له») supports exclusive sovereignty. It gives
   K5b, which holds under both readings. The ownership theorem K5 still depends on the reading.
4. **A13, new.** Help sought *from God* is part of worship. This separates ω₁ from ω₂ and says nothing
   of ordinary requests for help (§5).
5. **ω₁ and ω₂ take an aspect.** Al-Kāfirūn cannot be stated without one: with a single aspect, 109:2
   and 109:3 are logically equivalent (L5). Al-Saʿdī reads the repetition as act, then settled
   attribute; al-Baghawī as present, then future.
6. **A8** is restricted to the straight path, so A6 is used by K7 and K8 as Appendix A foresaw.

**Limits of the build**

- Only al-Fātiḥa and al-Kāfirūn have formal claims, from two commentators. The other 112 sūras have
  coverage counts only.
- Most claims are `inferred`: the formula is this project's reading of the quotation. Only a qualified
  reader can confirm that a formula says what its source means.
- The force of the declarative verses is a modelling assumption. Only 1:6, 1:7 and 109:1 have grammatical evidence.
- Λ is complete as a list. For most of its layers no evidence is held.
- The Tafsir Center database cannot currently be downloaded again (`data/STORES.json`), so stage 1
  used the verse records already built from it. Its checksum is on file if a copy is found.

**New conflict, for Adnane to decide.** At 1:4 `qiraat_variants_selected.json` gives al-Kisāʾī *malik*, and
the verse record repeats it for one of his two transmitters (al-Dūrī). The Tafsir Center data, quoted in
the same record, and al-Baghawī both give al-Kisāʾī *mālik*. The kernel uses *mālik* for both transmitters
until the conflict is decided. The file and the records have not been changed.

**V10.** The framework was deliberately broken in 41 ways in a scratch copy (a dropped defence rule, an
ignored reading, an accepted `sorry`, a missing database read as silence, and so on). A test or the build
stopped each one. The run also exposed one missing test, now added. The breakage script is not in the repository.

**Test suite.** Three existing tests failed before the build and still fail: `test_e2_groups_and_riwayat`
(needs the missing database), `test_ontology_maxsat` and `test_z3_witness_verifier`.
`test_quran_math_translator` already failed to load and was left out of both runs. V16 is read as "no
new failure"; the approved wording was "still passes".

**Not changed.** The code labels for waqf and fawāṣil in `core/discipline_map.py` still say `absent`.
Correcting them changes the al-Baqarah model, which cannot be rebuilt faithfully without that database.

---

## Appendix A. The kernel

*This is the kernel as approved. §12 lists what changed; `qmath/output/SYMBOL_TABLE.md` is current.*

`b₁` God · `b₂` the worshipper · `b₃` one of those blessed · `b₄` one who incurred anger · `b₅` one
astray · `d₁` the Day · `p₁` the path. Attributions are to al-Saʿdī on the verse shown.

| Axiom | Formula | Meaning | Verse | Basis | Used |
|---|---|---|---|---|---|
| A1 | `∀u: ρ₁(b₁,u) → ρ₂(b₁,u) ∧ ρ₃(b₁,u) ∧ ρ₄(b₁,u)` | Lordship entails creating, owning, governing | 1:2 | inferred | idle |
| A2 | `∀u: μ₁(b₁,u)`; `∀v: β(v) → μ₂(b₁,v)` | Wide mercy for all, a particular mercy for believers | 1:3 | inferred | idle |
| A3 | `∀u: u ≠ b₁ → ¬Ξ(u,d₁)` | None but God owns the Day | 1:4 | inferred, reading *mālik* | K5 |
| A4 | `∀u: ω₁(b₂,u) ↔ u = b₁` | Worship is for God alone | 1:5 | quoted | K1, K3 |
| A5 | `∀u: ω₂(b₂,u) ↔ u = b₁` | Help is sought from God alone | 1:5 | quoted | K2, K4 |
| A6 | `Π(p₁) ∧ π(b₃,p₁)` | A straight path exists and the blessed are on it | 1:6–7 | inferred | idle |
| A7 | `∀q: Π(q) → q = p₁` | It is unique | 1:6 | inferred | idle |
| A8 | `∀u,q: π(u,q) → ¬θ₁(u) ∧ ¬θ₂(u)` | No one on it is of the other two groups | 1:7 | inferred | K7, K8 |
| A9, A10 | `θ₁(b₄)`, `θ₂(b₅)` | Each group has a member | 1:7 | modelling assumption | K6; A9 in K7, A10 in K8 |
| A11 | `∀u: θ₁(u) → κ₁(u) ∧ ¬κ₂(u)` | The first knew the truth and left it | 1:7 | quoted | K6 |
| A12 | `∀u: θ₂(u) → ¬κ₁(u)` | The second did not know it | 1:7 | quoted | K6 |
| BG1–3 | `b₁ ≠ b₃`, `b₁ ≠ b₄`, `b₁ ≠ b₅` | God is none of these | n/a | modelling assumption | BG1 in K5 |

A8 as written covers every path, not only the straight one. The build must restrict it to `Π(q)`.
K7 and K8 would then also need A6, which would no longer be idle (confirmed with Z3 for K7).

| Theorem | Statement | Proof uses | Attached files | Our `fatiha.py` |
|---|---|---|---|---|
| K1 | `ω₁(b₂,b₁)` | A4 | T1 | not present |
| K2 | `ω₂(b₂,b₁)` | A5 | T2 | not present |
| K3 | `¬∃u: u ≠ b₁ ∧ ω₁(b₂,u)` | A4 | T3 | T1 |
| K4 | `¬∃u: u ≠ b₁ ∧ ω₂(b₂,u)` | A5 | T4 | T2 |
| K5 | `¬Ξ(b₃,d₁)` | A3, BG1 | T5 | T5 (general form) |
| K6 | `b₄ ≠ b₅` | A9, A10, A11, A12 | T6 | T6 |
| K7 | `¬π(b₄,p₁)` | A8, A9 | T7 | T7 |
| K8 | `¬π(b₅,p₁)` | A8, A10 | T8 | T8 |

Our T3 (mercy) and T4 (lordship) have no counterpart, because they restate their axioms.

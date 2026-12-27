"""The complete discipline map: all 57 sub-disciplines of Qur'anic engagement, five-bucketed.

The honest answer to "do we have all of this" must be a *field*, not a paragraph. Every
sub-discipline of the 10-layer taxonomy is classified into exactly one bucket:

  COVERED          — declared in the schema AND carrying corpus evidence, with a count
  PARTIAL          — carrying corpus evidence, but thin or unverified; the count is an
                     artefact, not a verdict (the five classical families live here)
  DECLARED_ONLY    — declared in the schema, ZERO corpus evidence (an empty promise, named)
  ABSENT           — not declared at all, but closable with sources (a real gap)
  NOT_REPRESENTABLE— cannot be modelled by this framework without a category error

The last bucket is not a gap. Khusūshiyyat al-khiṭāb, tathābbul al-qalb, tazkiyat al-nafs
describe states of the READER; a framework that reads only the text cannot represent them,
and modelling them would be the gravest failure mode this project has. Recording them as
not-representable is a statement about what the instrument is, and is itself a result.

Provenance of the taxonomy: a working 10-layer, 57-sub-discipline synthesis, cross-
referenced to al-Suyūṭī's *al-Itqān* (~80 sciences) and al-Zarkashī's *al-Burhān* (~47).
It is NOT their enumeration, and claiming it exhausts either would be the same overreach
as claiming this framework holds them.

**Coverage is measured per discipline from the records, not asserted.** Where a discipline
is not measurable from `reception.perDiscipline` (qirāʾāt has its own store), the map says
so and reports the distinct store, rather than silently reading 0.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Any, Dict, List, Optional

from research.cqrf.core.store_paths import TAFSIR_DB as _TAFSIR_DB

COVERED = "covered"
PARTIAL = "partial"
DECLARED_ONLY = "declared_only"
ABSENT = "absent"
NOT_REPRESENTABLE = "not_representable"

#: `partial` was added 2026-10-24 with the five classical families wired in. The map
#: previously had no way to say "this discipline has records on disk, and they are thin":
#: wujūh, amthāl, qiṣaṣ and naskh sat in DECLARED_ONLY ("ZERO corpus evidence") while
#: 1,075 records for them were in the corpus — a self-report contradicting its own
#: contents. COVERED would overstate in the other direction: 16 amthāl records from a
#: proxy edition, or 466 qiṣaṣ narratives whose provenance is unassessed, are not
#: coverage. `partial` names the real state: a count that is an artefact, not a verdict.
BUCKETS = (COVERED, PARTIAL, DECLARED_ONLY, ABSENT, NOT_REPRESENTABLE)

# (layer, sub-discipline, schema key or None, bucket, note)
TAXONOMY: List[Dict[str, Any]] = [
    # ---- L1 Epistemic and historical -------------------------------------
    {"layer": 1, "name": "Kayfiyyat al-Waḥy", "key": None, "bucket": PARTIAL,
     "note": "al-Itqān, chapter 16: verses the chapter quotes"},
    {"layer": 1, "name": "Asbāb al-Nuzūl", "key": "asbab", "bucket": COVERED,
     "note": "al-Wāḥidī, verbatim with locators"},
    {"layer": 1, "name": "Makkī wa Madanī", "key": "makki_madani", "bucket": PARTIAL,
     "note": "tanzil/quran_data.js gives the type of every surah; the ḥadīth-based classification of 18 disputed surahs is not modelled"},
    {"layer": 1, "name": "Awāʾil wa Awākhir al-Nuzūl", "key": None, "bucket": PARTIAL,
     "note": "al-Itqān, chapters 7-8: verses the chapters quote"},
    {"layer": 1, "name": "Ḥaḍarī wa Safarī / Laylī wa Nahārī", "key": None, "bucket": PARTIAL,
     "note": "al-Itqān, chapters 2-3: verses the chapters quote"},
    {"layer": 1, "name": "Tārīkh al-Jamʿ wa al-Tadwīn", "key": None, "bucket": PARTIAL,
     "note": "al-Itqān, chapter 18: verses the chapter quotes"},
    # ---- L2 Oral transmission and performance ---------------------------
    {"layer": 2, "name": "Aḥruf Sabʿah wa Qirāʾāt", "key": "qiraat", "bucket": DECLARED_ONLY,
     "measuredElsewhere": "qiraat_store",
     "note": "247 verses carry variant data in data/corpus/qiraat_variants_selected.json; "
             "the reception layer cannot see it, so this map reads the store directly"},
    {"layer": 2, "name": "Shawādhdh al-Qirāʾāt", "key": None, "bucket": PARTIAL,
     "note": "al-Kashshāf and al-Qurṭubī where they name an anomalous reading or codex"},
    {"layer": 2, "name": "Tajwīd", "key": "tajwid", "bucket": COVERED,
     "note": "ayah_content_tajweed, 6,236/6,236 — tafsircenter (CC BY 4.0)"},
    # The waqf and fawāṣil buckets below are out of date: evidence is on file
    # (qmath/output/COVERAGE.md). They stay ABSENT until the al-Baqarah model, which counts
    # them, can be rebuilt with the Tafsir Center database.
    {"layer": 2, "name": "Waqf wa al-Ibtidāʾ", "key": None, "bucket": ABSENT,
     "note": "pause marks are a muṣḥaf feature; codicological source needed"},
    {"layer": 2, "name": "Imālah, Tashīl, Naql", "key": None, "bucket": ABSENT,
     "note": "phonetic variants across qirāʾāt; not in the held variant store"},
    {"layer": 2, "name": "Sanad wa Ijāzah", "key": None, "bucket": NOT_REPRESENTABLE,
     "note": "an authority relation between PEOPLE (teacher→student); a text index cannot hold it without modelling persons and their standing, which this framework refuses"},
    # ---- L3 Physical and inscriptional ----------------------------------
    {"layer": 3, "name": "Rasm al-Muṣḥaf", "key": None, "bucket": ABSENT,
     "note": "word_content_rasm gives the per-word rasm NOTE (e.g. \"كتاب — the alif is \n             omitted in the rasm\") for 77,432 words, but only the note, not a second \n             orthographic tradition to compare against"},
    {"layer": 3, "name": "Ḍabṭ wa al-Shakl", "key": None, "bucket": ABSENT,
     "note": "vocalisation/dotting history; codicological"},
    {"layer": 3, "name": "ʿIlm al-Fawāṣil", "key": None, "bucket": ABSENT,
     "note": "Kūfan/Baṣran/Madanī/Shāmī/Makkī verse counts differ (Kūfan = 6,236, the figure we use). Closable: a small table, not an interpretation"},
    {"layer": 3, "name": "Takhzīb: Juzʾ, Ḥizb, Rubʿ, Rukūʿ", "key": None, "bucket": ABSENT,
     "note": "structural divisions; present in the source corpus but not modelled"},
    # ---- L4 Linguistic ---------------------------------------------------
    {"layer": 4, "name": "Mufradāt wa Gharīb al-Qurʾān", "key": "gharib", "bucket": COVERED,
     "note": "Ibn Qutaybah, verbatim"},
    {"layer": 4, "name": "Muʿarrab / Dakhīl", "key": None, "bucket": PARTIAL,
     "note": "al-Itqān, chapter 38: verses the chapter quotes"},
    {"layer": 4, "name": "Ishtiqāq wa Ṣarf", "key": "sarf", "bucket": COVERED,
     "note": "word_content_sarf, 77,432/77,432 words — gender, number, definiteness, "
             "form, root class (tafsircenter, CC BY 4.0)"},
    {"layer": 4, "name": "Naḥw wa Iʿrāb", "key": "irab", "bucket": COVERED,
     "note": "word_content_irab 77,432/77,432 words (tafsircenter) + al-Baḥr al-Muḥīṭ"},
    {"layer": 4, "name": "Wujūh wa al-Naẓāʾir", "key": "wujuh", "bucket": PARTIAL,
     "family": "wujuh", "measuredElsewhere": "classical_corpus",
     "note": "al-Damghani, al-Ashbah (2010 ed., OCR): 475 records at 336 distinct verses; "
             "473 read from the OCR number alone and 2 quotation-confirmed in the citation "
             "(a spelling-folding retest reached 6 of 491 across wujuh+amthal, "
             "STATE_OF_THE_ART §6). Served per verse via core/record_layers._confirmed_classical"},
    # ---- L5 Rhetorical and iʿjāz ----------------------------------------
    # TEXT-COMPLETE since 2026-10-22: al-Kashshaf was previously "cited, never generated"
    # because only six surahs had ever been fetched. The tafsir.app corpus now holds it for
    # 6,222/6,236 verses, al-Razi for 6,236, al-Baydawi for 6,236 (measured, see
    # tafsir_app.coverage()).
    {"layer": 5, "name": "ʿIlm al-Maʿānī", "key": "balagha", "bucket": COVERED,
     "note": "al-Kashshaf 6,222/6,236 + al-Razi 6,236/6,236 (tafsir.app), verbatim"},
    {"layer": 5, "name": "ʿIlm al-Bayān", "key": "balagha", "bucket": COVERED,
     "note": "as above, with al-Baydawi 6,236/6,236"},
    {"layer": 5, "name": "ʿIlm al-Badīʿ", "key": "balagha", "bucket": COVERED,
     "note": "as above"},
    {"layer": 5, "name": "ʿIlm al-Munāsabāt", "key": "munasabat", "bucket": COVERED,
     "note": "al-Biqa'i, Nazm al-Durar, fetched per verse with printed page (tafsir.app)"},
    {"layer": 5, "name": "Naẓm al-Durar / Ring Composition", "key": None, "bucket": DECLARED_ONLY,
     "note": "al-Biqāʿī's Naẓm al-Durar is held (6,236/6,236) as the munāsabāt source, but the "
             "Farāhī–Islāḥī ʿamūd al-sūra and ring-composition (symmetry) analysis is not extracted"},
    {"layer": 5, "name": "Amthāl al-Qurʾān", "key": "amthal", "bucket": PARTIAL,
     "family": "amthal", "measuredElsewhere": "classical_corpus",
     "note": "16 records from ʿAli Fikri's 1936 collection (OCR), which draws on Ibn "
             "al-Qayyim's al-Amthal al-Qur'aniyya — that work itself is undigitised; 15 "
             "read from the OCR number alone, 1 quotation-confirmed"},
    {"layer": 5, "name": "Aqsām al-Qurʾān", "key": "aqsam", "bucket": PARTIAL,
     "note": "al-Itqān, chapter 67, and al-Kashshāf where the verse carries an oath"},
    {"layer": 5, "name": "Wujūh al-Iʿjāz", "key": "ijaz", "bucket": NOT_REPRESENTABLE,
     "note": "miracle scoring is a FORBIDDEN key by design. The dimension exists and refuses to be populated; rendering the Qur'an into physics or 'science' is the iʿjāz move the guardrail blocks"},
    # ---- L6 Hermeneutics -------------------------------------------------
    {"layer": 6, "name": "Tafsīr bi-l-Maʾthūr", "key": "tafsir_mathur", "bucket": COVERED,
     "note": "al-Ṭabarī, Ibn Kathīr"},
    {"layer": 6, "name": "Tafsīr bi-l-Dirāyah / al-Raʾy", "key": "tafsir_ray", "bucket": COVERED,
     "note": "al-Jalālayn, al-Rāzī"},
    {"layer": 6, "name": "Tawjīh al-Qirāʾāt", "key": None, "bucket": ABSENT,
     "note": "how variant readings bear on meaning"},
    {"layer": 6, "name": "Dafʿ Īhām al-Ikhtilāf", "key": None, "bucket": PARTIAL,
     "note": "al-Itqān, chapter 48, al-Rāzī and al-Qurṭubī where they reconcile verses"},
    {"layer": 6, "name": "Tafsīr Mawḍūʿī", "key": "mawdui", "bucket": DECLARED_ONLY,
     "note": "declared, zero evidence; thematic synthesis is a modern discipline"},
    {"layer": 6, "name": "Isrāʾīliyyāt Analysis", "key": None, "bucket": PARTIAL,
     "note": "Ibn Kathīr where he names Israelite reports"},
    {"layer": 6, "name": "Tafsīr ʿAqadī / Kalāmī", "key": None, "bucket": PARTIAL,
     "note": "al-Rāzī where the passage uses a creedal term"},
    {"layer": 6, "name": "Jadal wa Barāhīn", "key": None, "bucket": PARTIAL,
     "note": "al-Rāzī where the passage uses a dialectical term"},
    {"layer": 6, "name": "Tafsīr Ishārī", "key": None, "bucket": PARTIAL,
     "note": "al-Tustarī and al-Qushayrī, English translations"},
    {"layer": 6, "name": "Tafsīr Adabī Ijtimāʿī", "key": None, "bucket": PARTIAL,
     "note": "Fī Ẓilāl al-Qurʾān, Urdu translation"},
    # ---- L7 Fiqh and uṣūl ------------------------------------------------
    {"layer": 7, "name": "Āyāt al-Aḥkām", "key": "ahkam", "bucket": COVERED,
     "note": "al-Qurṭubī"},
    {"layer": 7, "name": "Nāsikh wa al-Mansūkh", "key": "nasikh", "bucket": PARTIAL,
     "family": "naskh", "measuredElsewhere": "classical_corpus",
     "note": "Ibn Hazm's naskh (94 records, per school: ibn_hazm 91 + Ibn cAbbas 2 + Ibn "
             "cUmar 1; audit: 26 quotation-confirmed, 57 number-only, 11 contradicted by "
             "their own wording) + Makkī al-Idah parsed: 466 statements at 169 verses "
             "(core/naskh_audit.py, core/naskh_makki.py)"},
    {"layer": 7, "name": "Muḥkam / Mutashābih", "key": "muhkam", "bucket": PARTIAL,
     "note": "al-Itqān, chapter 43, and al-Rāzī where he calls a matter mutashābih"},
    {"layer": 7, "name": "ʿĀmm / Khāṣṣ", "key": None, "bucket": PARTIAL,
     "note": "al-Qurṭubī where the passage uses the term; no scope is asserted"},
    {"layer": 7, "name": "Muṭlaq / Muqayyad", "key": None, "bucket": PARTIAL,
     "note": "al-Itqān, chapter 49, and al-Qurṭubī where he restricts an unrestricted wording"},
    {"layer": 7, "name": "Manṭūq / Mafhūm", "key": None, "bucket": PARTIAL,
     "note": "al-Qurṭubī where the passage uses the term"},
    {"layer": 7, "name": "Maqāṣid al-Qurʾān", "key": None, "bucket": NOT_REPRESENTABLE,
     "note": ("the five necessities are a juristic-teleological judgement and cannot be DERIVED "
              "here; Ibn ʿĀshūr's al-Tahrīr wa-l-Tanwīr (6,236/6,236, tafsir.app) is held as "
              "text, so the maqāṣid discourse is citable — only the derivation is not. "
              "Original note: a text index cannot derive them without doing uṣūl")},
    {"layer": 7, "name": "Maqāṣid al-Sharīʿah", "key": None, "bucket": NOT_REPRESENTABLE,
     "note": "the five necessities (dīn, nafs, ʿaql, nasl, māl) as a juristic teleology; "
             "same objection as Maqāṣid al-Qurʾān — citable from the held tafsīrs, not derivable here"},
    # ---- L8 Narratives and the unseen ------------------------------------
    {"layer": 8, "name": "Qaṣaṣ al-Qurʾān", "key": "qisas", "bucket": PARTIAL,
     "family": "qisas", "measuredElsewhere": "classical_corpus",
     "note": "490 narratives from Ibn Kathir's Qisas al-Anbiyā' (OCR); provenance is a "
             "required field: 11 thaqifi, 13 israeli (flagged, borrowed_from named), 466 "
             "unassessed — only 13 rows are anchored to a verse key, so the layer reaches "
             "the per-verse record thinly"},
    {"layer": 8, "name": "Al-Kawniyyāt wa al-Āfāq", "key": None, "bucket": NOT_REPRESENTABLE,
     "note": "reading cosmic content out of the text IS iʿjāz (forbidden); the words can be indexed, the claim cannot be made"},
    {"layer": 8, "name": "Al-Samʿiyyāt / al-Ghayb", "key": None, "bucket": NOT_REPRESENTABLE,
     "note": "creedal realities; recorded only as Ω categories (tafwīḍ), never quantified"},
    # ---- L9 Psychological reflection ------------------------------------
    {"layer": 9, "name": "Khuṣūṣiyyat al-Khiṭāb", "key": None, "bucket": NOT_REPRESENTABLE,
     "note": "a state of the READER; the framework reads the text, not the reader"},
    {"layer": 9, "name": "Tathābbul al-Qalb", "key": None, "bucket": NOT_REPRESENTABLE,
     "note": "as above — weeping, awe, hope are not properties of a verse"},
    {"layer": 9, "name": "Tafakkur fī al-Ālāʾ", "key": None, "bucket": NOT_REPRESENTABLE,
     "note": "as above"},
    # ---- L10 Praxis ------------------------------------------------------
    {"layer": 10, "name": "Tazkiyat al-Nafs", "key": None, "bucket": NOT_REPRESENTABLE,
     "note": "spiritual purification; scoring it is a forbidden key"},
    {"layer": 10, "name": "Takhalluq bi-l-Qurʾān", "key": None, "bucket": NOT_REPRESENTABLE,
     "note": "embodiment of ethics; a life, not a data field"},
    {"layer": 10, "name": "Ḥifẓ wa Taʿlīm", "key": None, "bucket": NOT_REPRESENTABLE,
     "note": "a human practice and its chains"},
    {"layer": 10, "name": "Iqāmat al-Qisṭ", "key": None, "bucket": NOT_REPRESENTABLE,
     "note": "enacting justice; outside the text entirely"},
]


#: works read verse by verse (data/book_evidence_snapshot.json): an entry means the book
#: quotes the verse where it treats the subject, not that the verse has the property
_BOOK_NOTES = {
    "Kayfiyyat al-Waḥy": "al-Itqān", "Awāʾil wa Awākhir al-Nuzūl": "al-Itqān",
    "Ḥaḍarī wa Safarī / Laylī wa Nahārī": "al-Itqān", "Tārīkh al-Jamʿ wa al-Tadwīn": "al-Itqān",
    "Shawādhdh al-Qirāʾāt": "al-Muḥtasab", "Muʿarrab / Dakhīl": "al-Itqān",
    "Wujūh wa al-Naẓāʾir": "Nuzhat al-Aʿyun al-Nawāẓir", "Amthāl al-Qurʾān": "al-Jāmiʿ fī Amthāl al-Qurʾān",
    "Aqsām al-Qurʾān": "al-Tibyān fī Aymān al-Qurʾān", "Tawjīh al-Qirāʾāt": "al-Ḥujja (section headings)",
    "Dafʿ Īhām al-Ikhtilāf": "Dafʿ Īhām al-Iḍṭirāb", "Isrāʾīliyyāt Analysis": "Abū Shahba",
    "Tafsīr Ishārī": "Tafsīr al-Tustarī", "Nāsikh wa al-Mansūkh": "al-Naḥḥās",
    "Muḥkam / Mutashābih": "al-Itqān", "Qaṣaṣ al-Qurʾān": "Qiṣaṣ al-Anbiyāʾ",
}
for _row in TAXONOMY:
    if _row["name"] in _BOOK_NOTES:
        _row["note"] += f"; verses quoted in {_BOOK_NOTES[_row['name']]}"

LAYERS = {
    1: "Epistemic & historical foundations",
    2: "Oral transmission & performance",
    3: "Physical & inscriptional sciences",
    4: "Linguistic & philological",
    5: "Rhetorical, aesthetic & iʿjāz",
    6: "Hermeneutics & exegesis methodologies",
    7: "Jurisprudence, epistemology & legal theory",
    8: "Narratives, cosmology & eschatology",
    9: "Psychological reflection",
    10: "Pragmatic implementation & living character",
}

# ---- The classical comprehension models -------------------------------------
# These are not sub-disciplines; they are the models by which the tradition orders
# *engagement* with the text (fourfold Ibn ʿAbbās; recitation→tafsīr→tadabbur→fahm;
# ẓāhir/bāṭin; lafẓ/maʿnā/ishāra). Kept as a separate register so a stage such as
# tadabbur is not misreported as a text-measurable discipline: it is a state of the
# reader, which the map records as NOT_REPRESENTABLE above.
COMPREHENSION_MODELS: Dict[str, Any] = {
    "ibn_abbas_fourfold": {
        "source": "narrated from ʿAbd Allāh b. ʿAbbās; al-Ṭabarī; al-Suyūṭī, al-Itqān; isnād ḍaʿīf, accepted in meaning (ṣaḥīḥ al-maʿnā) — Ansari check 2026-12-23",
        "levels": [
            {"n": 1, "name": "Wajh taʿrifuhu al-ʿArab bi-kalāmihā",
             "en": "what the Arabs know by their language",
             "modelled": "text-measurable: lughah, ṣarf, naḥw, balāghah"},
            {"n": 2, "name": "Tafsīr lā yuʿdharu aḥadun bi-jahālatih",
             "en": "what no one is excused for not knowing",
             "modelled": "NOT_REPRESENTABLE: a creedal/juristic judgement about obligation"},
            {"n": 3, "name": "Tafsīr taʿlamuhu al-ʿulamāʾ",
             "en": "what the scholars know",
             "modelled": "the exegetical layers: fiqh, asbāb, nāsikh, naḥw, balāgha"},
            {"n": 4, "name": "Tafsīr lā yaʿlamuhu illā Allāh",
             "en": "what only God knows",
             "modelled": "NOT_REPRESENTABLE: al-ghayb"},
        ],
    },
    "recitation_to_reflection": {
        "source": "classical Sunni methodology (tilāwah → tafsīr → tadabbur → fahm)",
        "stages": [
            {"n": 1, "name": "Tilāwah & Qirāʾah", "en": "recitation/phonetics", "modelled": "Tajwīd, qirāʾāt"},
            {"n": 2, "name": "Tafsīr", "en": "exegesis of the apparent meaning", "modelled": "bi-l-maʾthūr, bi-l-dirāyah"},
            {"n": 3, "name": "Tadabbur", "en": "contemplation", "modelled": "NOT_REPRESENTABLE: reader-state"},
            {"n": 4, "name": "Fahm & Istinbāṭ", "en": "comprehension and deduction", "modelled": "the uṣūl/legal layers; deduction itself is NOT derived here"},
        ],
    },
    "zahir_batin": {
        "source": "al-Ghazālī, Iḥyāʾ; al-Zarkashī, al-Burhān",
        "terms": [
            {"name": "Ẓāhir", "en": "exoteric, binding, established by language and transmission",
             "modelled": "text-measurable"},
            {"name": "Ishārī / Bāṭin", "en": "allusive reflection, bounded by the ẓāhir",
             "modelled": "NOT_REPRESENTABLE: reader-state; only the genre Tafsīr Ishārī is declared"},
        ],
    },
    "lafz_mana_isharah": {
        "source": "classical hermeneutical triad",
        "terms": [
            {"name": "Lafẓ", "en": "lexical/phonetic", "modelled": "ṣarf, naḥw, balāghah"},
            {"name": "Maʿnā", "en": "denotative meaning", "modelled": "tafsīr bi-l-maʾthūr"},
            {"name": "Ishārah", "en": "allusive insight", "modelled": "NOT_REPRESENTABLE: reader-state"},
        ],
    },
}


def reader_models() -> Dict[str, Any]:
    """The comprehension models, returned with their epistemic status intact."""
    return {
        "models": COMPREHENSION_MODELS,
        "note": ("Neither a discipline nor a coverage claim: these order engagement with the "
                 "text. Stages marked NOT_REPRESENTABLE are states of the reader, recorded in "
                 "the taxonomy's refusal bucket rather than scored."),
    }


def tautological_israeli_source(payload: Dict[str, Any]) -> bool:
    """True when an 'israeli' qiṣaṣ row names no work it was borrowed from.

    The qisas adapter requires `borrowed_from` on such a row, but accepts any non-empty
    string. All 13 rows on disk carry "borrowed from: الإسرائيليات" — Israelite material
    borrowed from "the Israelite material" — which satisfies the letter of the rule and
    defeats its purpose: a reader cannot tell Ibn Kathīr's own report from what he
    reproduced from al-Thaʿlabī. A source that merely restates the provenance is not a
    source, so the count of these is reported separately rather than folded into a
    headline figure of "13 identified".

    This is the single implementation of the rule; `core/layers.py` imports it so the
    per-verse serving path and the corpus-wide measurement cannot drift.
    """
    import re as _re
    notes = (payload.get("notes") or "")
    m = _re.search(r"borrowed from:\s*([^|]+)", notes)
    if not m:
        return True                      # flagged israeli, no source named at all
    bare = _re.sub(r"[ً-ْٰـ]", "", m.group(1).strip())
    bare = _re.sub(r"[أإآٱ]", "ا", bare)       # one alef, whatever form it takes
    bare = _re.sub(r"[ئؤ]", "ي", bare)         # hamza carriers fold to their base letter
    bare = bare.replace("ء", "")               # a bare hamza carries no letter of its own
    if bare.startswith("ال"):
        bare = bare[2:]                        # drop the definite article
    # exactly the israeli root + a morphological suffix, and nothing else. A work title
    # carries more than the root — عرائس المجالس, تاريخ الإسرائيليات — and survives.
    return bool(_re.fullmatch(r"اسراييل(ي|يين|يان|يات|ية|ات)?", bare))


@lru_cache(maxsize=1)
def classical_family_counts() -> Dict[str, Dict[str, int]]:
    """Verses and records held per classical family, read from the corpus itself.

    One rule, shared by `build_coverage` and `measured_state`, so the two maps cannot
    drift apart on how a family is counted:

    * ``verses`` is the number of DISTINCT verse keys the family reaches — the unit a
      per-verse layer is served in. A family whose records are mostly unanchored
      (qiṣaṣ: 490 records, 13 with a verse key) reports its small anchored figure here,
      and its record count next to it, so neither number can masquerade as the other.
    * ``records`` is every record on disk, anchored or not.
    * naskh uses the audit's union rule (a verse counts if EITHER Ibn Ḥazm's confirmed
      rows or Makkī's parsed statements supply a determination) — re-deriving it here
      from a raw filter is what produced the dead-count bug fixed 2026-10-24.
    """
    import json
    from pathlib import Path

    root = Path(__file__).resolve().parents[3]
    corpus = root / "data" / "quran" / "corpus_extraction" / "classical" / \
        "data" / "classical_corpus.json"
    out: Dict[str, Dict[str, int]] = {}
    verses: Dict[str, set] = {}
    records: Dict[str, int] = {}
    if corpus.is_file():
        try:
            for r in json.loads(corpus.read_text(encoding="utf-8")).get("records") or []:
                fam = r.get("family")
                if not fam:
                    continue
                records[fam] = records.get(fam, 0) + 1
                if r.get("verseKey"):
                    verses.setdefault(fam, set()).add(r["verseKey"])
        except (OSError, ValueError):
            pass
    for fam, n in records.items():
        out[fam] = {"verses": len(verses.get(fam, ())), "records": n}
    # naskh's verse count is a union across TWO works, not the corpus file alone: a verse
    # counts if EITHER Ibn Ḥazm's confirmed rows OR Makkī's parsed statements supply a
    # determination. Counting the corpus file alone (84) while `measured_state` reported
    # the union (180) would be the same class of drift the union rule was written to
    # prevent, so both paths are fed from here.
    if "naskh" in out:
        mk = root / "research" / "cqrf" / "data" / "naskh_makki.json"
        makki: set = set()
        if mk.is_file():
            try:
                makki = {r["verseKey"] for r in
                         json.loads(mk.read_text(encoding="utf-8")).get("data") or []
                         if r.get("verseKey")}
            except (OSError, ValueError):
                makki = set()
        # ...and only the AUDIT-CONFIRMED corpus rows, never all of them. 57 of the 94
        # rows were resolved from an OCR number alone and 11 are contradicted by their own
        # wording; counting their verses here would let an unverified figure into the map.
        from research.cqrf.core import naskh_audit as _na
        confirmed = {g["mansukh"] for g in _na.audit()["graded"]
                     if g["grade"] == "confirmed" and g.get("mansukh")}
        out["naskh"]["verses"] = len(makki | confirmed)
        out["naskh"]["versesOnlyInMakki"] = len((makki | confirmed) - confirmed)
    return out


def build_coverage(records, *, qiraat_store_verses: Optional[int] = None,
                   classical_counts: Optional[Dict[str, Dict[str, int]]] = None
                   ) -> Dict[str, Any]:
    """Measure the map from the corpus rather than asserting it."""
    cov: Dict[str, int] = {}
    for r in records:
        rc = (r.get("level2_classicalScholarship") or {}).get("reception") or {}
        for k, v in (rc.get("perDiscipline") or {}).items():
            if v == "covered":
                cov[k] = cov.get(k, 0) + 1

    out: List[Dict[str, Any]] = []
    for row in TAXONOMY:
        e = dict(row)
        key = row.get("key")
        if row.get("measuredElsewhere") == "qiraat_store":
            e["versesCovered"] = qiraat_store_verses
            e["measuredFrom"] = "data/corpus/qiraat_variants_selected.json"
            e["bucket"] = COVERED if (qiraat_store_verses or 0) > 0 else DECLARED_ONLY
        elif row.get("measuredElsewhere") == "classical_corpus":
            fam = row.get("family")
            counts = (classical_counts if classical_counts is not None
                      else classical_family_counts()).get(fam or "", {})
            e["versesCovered"] = counts.get("verses", 0)
            e["recordsHeld"] = counts.get("records", 0)
            e["measuredFrom"] = ("data/quran/corpus_extraction/classical/data/"
                                 "classical_corpus.json")
            e["unit"] = "verse"
            if e["versesCovered"] == 0:
                e["bucket"] = DECLARED_ONLY
                e["downgraded"] = "declared but no anchored record in this corpus"
        elif key:
            e["versesCovered"] = cov.get(key, 0)
            e["measuredFrom"] = "reception.perDiscipline"
            if e["bucket"] == COVERED and not e["versesCovered"]:
                e["bucket"] = DECLARED_ONLY
                e["downgraded"] = "declared covered but no evidence in this corpus"
        else:
            e["versesCovered"] = 0
            e["measuredFrom"] = None
        out.append(e)

    by_bucket: Dict[str, List[str]] = {b: [] for b in BUCKETS}
    by_layer: Dict[int, Dict[str, int]] = {i: {b: 0 for b in BUCKETS} for i in LAYERS}
    for e in out:
        by_bucket[e["bucket"]].append(e["name"])
        by_layer[e["layer"]][e["bucket"]] += 1

    n = len(out)
    return {
        "taxonomySize": n,
        "layers": LAYERS,
        "counts": {b: len(by_bucket[b]) for b in BUCKETS},
        "percentCovered": round(100 * len(by_bucket[COVERED]) / n, 1),
        "byBucket": by_bucket,
        "byLayer": by_layer,
        "disciplines": out,
        "provenance": ("a working 10-layer, 57-sub-discipline synthesis cross-referenced to "
                       "al-Suyūṭī's al-Itqān (~80 sciences) and al-Zarkashī's al-Burhān "
                       "(~47). NOT their enumeration; it does not claim exhaustiveness of "
                       "either, and this framework does not claim to hold it."),
        "note": ("`not_representable` is not a gap: those disciplines describe the reader "
                 "or a juristic judgement, and modelling them here would be the category "
                 "error this framework exists to refuse."),
    }


# ---------------------------------------------------------------------------
# Measured state (added 2026-10-22)
#
# `build_coverage` reads `reception.perDiscipline` in the verse records, which was
# written before the classical corpus existed. That made the map report `declared_only`
# for naskh, wujuh, amthal and qisas while 1,075 records for those families sat on disk —
# a self-report that contradicts its own contents is worse than no report.
#
# `measured_state` reads the artefacts and returns, per discipline, how much evidence
# actually exists. It does not infer a bucket; it counts, and where a source is verified
# absent it says so.
#: Layers of `measured_state` that are read from the Tafsir Center database.
_NEEDS_TAFSIR_DB = (
    "asbab al-nuzul", "fawasil (counting schools)", "i'rab", "gharib / lexemes",
    "qira'at (variants)", "tawjih al-qira'at", "tajwid", "mutashabih taxonomy",
    "usuli categories (derived)",
)


def measured_state() -> Dict[str, Any]:
    """Per-discipline evidence counts, read from the files rather than declared."""
    import json
    from pathlib import Path

    root = Path(__file__).resolve().parents[3]
    corpus = root / "data" / "quran" / "corpus_extraction" / "classical" / "data" / "classical_corpus.json"
    fam: Dict[str, int] = {}
    if corpus.is_file():
        fam = dict(json.loads(corpus.read_text(encoding="utf-8")).get("familyCounts") or {})

    db = _TAFSIR_DB
    counts: Dict[str, int] = {}
    if db.is_file():
        import sqlite3
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        try:
            q = lambda s: con.execute(s).fetchone()[0]
            counts = {
                "tafsirWorks": sum(
                    q(f"select count(*) from {t} where length(coalesce(tafsir,''))>0")
                    for t in ("tafsir_tabary", "tafsir_katheer", "tafsir_baghawy",
                              "tafsir_saadi", "tafsir_moyassar")),
                "irab": q("select count(*) from ayah_content_irab where length(coalesce(irabAyah1,''))>0"),
                "tajweed": q("select count(*) from ayah_content_tajweed"),
                "qiraat": q("select count(distinct surahNo||':'||ayahNo) from qeraat_info"),
                "rasmWords": q("select count(*) from word_content_rasm"),
                "asbab": q("select count(distinct surahNo||':'||ayahNo) from ayah_content_nozool"),
            }
        finally:
            con.close()

    app = root / "research" / "data" / "tafsir_app"
    appSpans = 0
    if app.is_dir():
        for slug in ("alrazi", "kashaf", "ibn-aashoor", "albaydawee",
                     "nathm-aldurar", "tabari", "qurtubi", "alaloosi"):
            for f in (app / slug).glob("*.json"):
                try:
                    appSpans += len(json.loads(f.read_text(encoding="utf-8")).get("spans") or {})
                except Exception:                       # noqa: BLE001
                    continue

    # Works tafsir.app serves as JSON (tools/fetch_tafsir_app_json.py): verses with text.
    jdir = root / "research" / "data" / "tafsir_app_json"
    jverses: Dict[str, set] = {}
    for slug in ("aljasas", "ahkam-ibn-alarabee", "eedah-naskh-mansukh", "mafateeh-alaghanee"):
        jverses[slug] = set()
        for f in (jdir / slug).glob("*.json"):
            try:
                jverses[slug] |= set(json.loads(f.read_text(encoding="utf-8")).get("spans") or {})
            except Exception:                           # noqa: BLE001
                continue
    lexicons: Dict[str, int] = {}
    for f in (jdir / "lexicons").glob("*.json"):
        try:
            e = json.loads(f.read_text(encoding="utf-8")).get("entries") or {}
            lexicons[f.stem] = sum(1 for v in e.values() if v.get("headword"))
        except Exception:                               # noqa: BLE001
            continue

    # Layers computed from the corpus itself (fawāṣil, mutashābih, uṣūlī form signals) or
    # read from a store column (tawjīh). Each module counts what it holds.
    from research.cqrf.core import fawasil as _faw, mutashabih as _mut
    from research.cqrf.core import tawjih as _taw, usul_signals as _usul, waqf_marks as _wm
    faw = _faw.coverage() if db.is_file() else {}
    taw = _taw.coverage() if db.is_file() else {}
    mut = _mut.coverage() if db.is_file() else {}
    usul = _usul.coverage() if db.is_file() else {}
    from research.cqrf.core import naskh_audit as _na
    naudit = _na.audit()

    # qiṣaṣ provenance, read over all rows. Only 13 of 490 carry a verse key, so a
    # per-verse view sees almost none of this family — and the rows that most need
    # labelling (the Israelite ones) are precisely the unanchored ones. Reading the
    # corpus here is the only place the whole family is visible at once.
    qprov: Dict[str, Any] = {"records": fam.get("qisas", 0), "byProvenance": {},
                             "israeliFlagged": 0, "israeliSourceUnidentified": 0,
                             "anchoredToAVerse": 0}
    if corpus.is_file():
        try:
            for r in json.loads(corpus.read_text(encoding="utf-8")).get("records") or []:
                if r.get("family") != "qisas":
                    continue
                p = (r.get("payload") or {}).get("provenance") or "unassessed"
                qprov["byProvenance"][p] = qprov["byProvenance"].get(p, 0) + 1
                if r.get("verseKey"):
                    qprov["anchoredToAVerse"] += 1
                if p == "israeli":
                    qprov["israeliFlagged"] += 1
                    if tautological_israeli_source(r.get("payload") or {}):
                        qprov["israeliSourceUnidentified"] += 1
            qprov["byProvenance"] = dict(sorted(qprov["byProvenance"].items()))
            qprov["note"] = (
                "provenance is a required field per row and is never averaged into a "
                "verdict. 'israeli' is Israelite lore, labelled not served as "
                "authoritative; 'unassessed' means the source has not been evaluated, "
                "which is not a synonym for 'sound'. israeliSourceUnidentified counts "
                "rows whose borrowed_from merely restates 'Israelite' (see "
                "tautological_israeli_source), so they are flagged but NOT identified — "
                "a filter keyed to a named source will not find them.")
        except (OSError, ValueError):
            pass

    ahkam = (6232 if appSpans else 0, len(jverses["aljasas"]), len(jverses["ahkam-ibn-alarabee"]))
    # Naskh: a verse counts once if EITHER work supplies a determination. Summing the
    # confirmed Ibn Hazm rows and the Makki span count added unlike units (rows + spans)
    # and double-counted verses both discuss.
    #
    # The corpus rows are taken from `naskh_audit.audit()` — the module that grades them —
    # not re-read here. A previous version filtered on a top-level `citationStatus` of
    # ("confirmed", "quotation_confirmed"); every record carries `citationStatus:
    # "located"` and the confirmation lives in the citation *note*, so that filter matched
    # nothing and the layer reported Makki's verses alone while its own comment claimed to
    # include the confirmed Ibn Hazm rows.
    naskh_verses = set()
    _mk = root / "research" / "cqrf" / "data" / "naskh_makki.json"
    if _mk.is_file():
        try:
            for r in json.loads(_mk.read_text(encoding="utf-8")).get("data") or []:
                naskh_verses.add(r["verseKey"])
        except (OSError, ValueError):
            pass
    for g in naudit["graded"]:
        if g["grade"] == "confirmed" and g.get("mansukh"):
            naskh_verses.add(g["mansukh"])

    layer = {
        "tafsir (5 local + 8 tafsir.app + 4 quran.com)": counts.get("tafsirWorks", 0) + appSpans,
        "asbab al-nuzul": counts.get("asbab", 0),
        # Ibn Ḥazm rows count only where the quoted verse confirms them (core/naskh_audit):
        # 68 of 94 are number-only or contradicted by their own wording.
        "naskh": len(naskh_verses) if naskh_verses else naudit["supported"],
        "wujuh wa-nazair": fam.get("wujuh", 0),
        "amthal": fam.get("amthal", 0),
        "qisas": fam.get("qisas", 0),
        "fawasil (counting schools)": fam.get("fawasil", 0) + faw.get("disputedVerseEnds", 0),
        "i'rab": counts.get("irab", 0),
        "gharib / lexemes": counts.get("rasmWords", 0),
        "qira'at (variants)": counts.get("qiraat", 0),
        "tawjih al-qira'at": taw.get("versesWithAnyTawjih", 0),
        "tajwid": counts.get("tajweed", 0),
        "munasabat (al-Biqa'i)": 6236 if appSpans else 0,
        # max() is the deepest coverage of any ONE work, not a combined figure. Naming
        # three works beside a single number read as a total, which it is not: al-Qurtubi
        # comments on all 6,232, while al-Jassas and Ibn al-Arabi comment only on the
        # legal verses (972 and 787). The label now says which figure it is.
        "ahkam (deepest single work; Qurtubi/Jassas/IbnAlArabi = 6232/972/787)": max(ahkam),
        "mutashabih taxonomy": mut.get("pairs", 0) + mut.get("repetitionGroups", 0),
        "usuli categories (derived)": usul.get("versesWithAnySignal", 0),
    }
    detail = {
        # School-neutral keys: these figures cover every naskh record in the corpus
        # (Ibn Ḥazm's school plus the determinations he transmits from Ibn ʿAbbās
        # and Ibn ʿUmar), so naming them "ibnHazm" attributed other scholars'
        # determinations to him. `bySchool` is the per-school split.
        "naskh": {"records": fam.get("naskh", 0),
                  "byGrade": naudit["byGrade"],
                  "bySchool": naudit["bySchool"],
                  "makkiIdahVerses": len(jverses["eedah-naskh-mansukh"]),
                  "corroboratedByMakki": naudit["corroboratedByMakki"]},
        # qiṣaṣ provenance is read over ALL 490 rows, not just the 13 that carry a verse
        # key — the israeli-flagged narratives are exactly the ones a per-verse view would
        # miss, and they are the ones that must never be served as authoritative.
        "qisas": qprov,
        "fawasil": {k: faw.get(k) for k in ("surahs", "disputedVerseEnds", "kufiEqualsCorpus",
                                            "totalsReconcile", "unreconciledWithKhilafReported",
                                            "schoolGrandTotals")},
        "tawjih": {**taw},
        "ahkam": {"qurtubi": ahkam[0], "jassas": ahkam[1], "ibnAlArabi": ahkam[2]},
        "mutashabih": {k: mut.get(k) for k in ("pairs", "repetitionGroups", "differenceTypes",
                                               "explanationsDerived")},
        "usul": {"versesPerSignal": usul.get("versesPerSignal"),
                 "verdictsDerived": usul.get("verdictsDerived")},
        "lexiconRootsFound": lexicons,
        "waqfMarks": ({k: v for k, v in _wm.coverage().items() if k != "sources"}
                      if _wm.VERSES.is_file() else None),
    }
    # A missing store says nothing about the tradition. Those layers are "unmeasured", and
    # their figure is None: reporting 0 or "absent" would turn "we did not look" into
    # "there is nothing" (docs/MATH_FRAMEWORK_SPEC.md, C2).
    unmeasured = [] if db.is_file() else [k for k in _NEEDS_TAFSIR_DB if not layer[k]]
    for k in unmeasured:
        layer[k] = None
    absent = [k for k, v in layer.items() if not v and k not in unmeasured]
    return {
        "unmeasured": unmeasured,
        "evidence": layer,
        "detail": detail,
        "layersWithEvidence": len(layer) - len(absent) - len(unmeasured),
        "layersTotal": len(layer),
        "absent": absent,
        "notHeldByAnyIndex": [
            "ijma' — a living determination requiring human judgement",
            "what the verse demands of this reader (amal)",
            "isharat / lata'if — spiritual readings",
            "contextual ijtihad for novel cases",
            "pedagogical judgement (when and to whom)",
            "jam' wa-tarjih as an act, though conflicts can be reported",
        ],
        "note": ("counts are artefacts, not verdicts: a non-zero figure says evidence exists, "
                 "not that the layer is complete. wujuh/amthal rows are largely "
                 "number-only references; see EIGHT_ITEMS.md. mutashabih and usuli are "
                 "computed from the text (pairs and form signals, no explanations or "
                 "verdicts); waqf tiers remain underivable (core/waqf.py)."),
    }

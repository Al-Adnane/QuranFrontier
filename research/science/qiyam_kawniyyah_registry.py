#!/usr/bin/env python3
"""Qiyam Kawniyyah Registry — shared canonical data tables for the Encyclopedia of the
Universal Values System in the Noble Quran (Mawsu'at Manzumat al-Qiyam al-Kawniyya fi
al-Quran al-Karim, IIIT/CMERE, 2026).

This is not itself a QSM model; it is the shared reference data imported by the modules
that operationalize the encyclopedia's methodology:
  - qiyam_kawniyyah_network        (QSM-1080, conceptual-field graph)
  - qiyam_component_classifier      (QSM-1081, 4-component classifier)
  - qiyam_maqasid_domain_matrix     (QSM-1082, maqasid x domain cross-tabulation)
  - qiyam_indicator_extraction_scorer (QSM-1083, 6-criteria indicator scorer)

CORE_VALUES: the encyclopedia's closed set of 26 core values (Table 1, p.75, reconfirmed
as Table 3, p.84 after applying all five linguistic + three substantive extraction
criteria). Reproduced here as (english transliteration, arabic, gloss).
"""
from typing import List, Tuple

CORE_VALUES: List[Tuple[str, str, str]] = [
    ("al-haqq", "الحق", "truth"),
    ("al-rahma", "الرحمة", "mercy"),
    ("al-dhikr", "الذكر", "remembrance"),
    ("al-hamd", "الحمد", "praise"),
    ("al-salam", "السلام", "peace"),
    ("al-hikma", "الحكمة", "wisdom"),
    ("al-sabr", "الصبر", "patience"),
    ("al-iman", "الإيمان", "faith"),
    ("al-adl", "العدل", "justice"),
    ("al-qist", "القسط", "equity"),
    ("al-maghfira", "المغفرة", "forgiveness"),
    ("al-ihsan", "الإحسان", "excellence/beneficence"),
    ("al-sidq", "الصدق", "truthfulness"),
    ("al-izza", "العزة", "dignity"),
    ("al-hubb", "الحب", "love"),
    ("al-ikram", "الإكرام", "generosity/honoring"),
    ("al-rafa", "الرأفة", "compassion"),
    ("al-amn", "الأمن", "security"),
    ("al-afw", "العفو", "pardon"),
    ("al-mawadda", "المودة", "affection"),
    ("al-islah", "الإصلاح", "reform/reconciliation"),
    ("al-nush", "النصح", "sincere counsel"),
    ("al-shukr", "الشكر", "gratitude"),
    ("al-istihya", "الاستحياء", "modesty"),
    ("al-taaffuf", "التعفف", "self-restraint/chastity"),
    ("al-amana", "الأمانة", "trustworthiness"),
]

assert len(CORE_VALUES) == 26

# The four structural components every value's conceptual-field elements are classified
# into (Table 10, p.102): cognitive, two behavioral sub-modes, and affective.
COMPONENTS: List[str] = ["cognitive", "verbal_behavioral", "active_behavioral", "affective"]

# The nine contemporary development domains the encyclopedia cross-classifies values
# against (Chapter 4 sec.2, pp.104-105, 137-141).
DEVELOPMENT_DOMAINS: List[str] = [
    "creedal_worship",       # al-majal al-'aqadi al-'ibadi
    "educational",           # al-majal al-ta'limi al-ta'allumi
    "legal_rights",          # al-majal al-huquqi
    "social_familial",       # al-majal al-ijtima'i al-usari
    "economic_financial",    # al-majal al-iqtisadi al-mali
    "communicative_media",   # al-majal al-tawasuli al-i'lami
    "health_preventive",     # al-majal al-sihhi al-wiqa'i
    "environmental",         # al-majal al-bi'i
    "artistic_aesthetic",    # al-majal al-fanni al-jamali
]

# The four higher governing objectives (maqasid 'ulya hakima), per Fathi Malkawi's
# "Manzumat al-Qiyam al-'Ulya" and Figure 12 (p.108, elaborated p.143): each organizes
# one of the human being's four fundamental relations, and the book states explicitly
# that the four form "one interacting, undivided bloc" (kutla wahida mutafa'ila la
# infisal baynaha) — i.e. mutually exclusive but jointly exhaustive relational axes.
MAQASID: List[str] = [
    "tawhid",            # human <-> Creator
    "tazkiya",           # human <-> self
    "material_civilization",  # human <-> cosmos/environment (al-'umran al-hadi/al-madi)
    "human_civilization",     # human <-> society (al-'umran al-bashari)
]

MAQASID_RELATION = {
    "tawhid": "creator",
    "tazkiya": "self",
    "material_civilization": "cosmos",
    "human_civilization": "society",
}

# --- Cross-validation criteria (Chapter 3 sec.2, pp.75-84) ------------------------
#
# Beyond the primary masdar (verbal-noun) morphological criterion that yields
# CORE_VALUES, the encyclopedia runs four further extraction passes and checks that
# every value they turn up is already inside the 26-value set — i.e. the passes
# converge rather than expand the taxonomy. Each list below is transcribed from the
# book's own stated final result for that criterion.

# 2nd linguistic criterion: mubalagha (intensive-form) morphology (fa''al, mif'al,
# fa'ul, fa'il, fa'il). The book states explicitly (p.76) that this pass "did not add
# any new value to the 26" — it is a confirming, not an expanding, criterion.
MUBALAGHA_RESULT = {"new_values_found": 0, "confirms_core_count": 26}

# 1st substantive criterion: values whose name is one of God's Beautiful Names (asma'
# Allah al-husna) or an attribute of His (Table 2, p.80). al-lutf and al-hilm were
# excluded from the final count because they describe a disposition rather than a
# standing/mustaqirr value per the study's own value-definition, per p.80-81.
DIVINE_NAMES_VALUES: List[str] = [
    "al-adl", "al-rahma", "al-salam", "al-izza", "al-maghfira", "al-shukr",
    "al-karam", "al-haqq", "al-wudd", "al-hamd", "al-afw", "al-rafa", "al-hikma",
]

# 2nd substantive criterion: attributes of the prophets and messengers (initial list
# of ~40 attributes drawn from ayat describing them, p.81-82) narrowed, after applying
# the value-definition criterion, to those that survive as genuine values (p.82-83).
PROPHETIC_ATTRIBUTE_VALUES: List[str] = [
    "al-maghfira", "al-shukr", "al-sidq", "al-amana", "al-nush", "al-haqq",
    "al-hikma", "al-iffa", "al-rahma", "al-iman", "al-rafa",
]

# 3rd substantive criterion: things explicitly paired with divine love (yuhibbuhum,
# p.82-83) — initial list of 8 narrowed to 6 after excluding al-taqwa (subsumes all of
# them) and al-tahara (too generic/purely ritual) as duplicative rather than distinct.
DIVINE_LOVE_VALUES: List[str] = [
    "al-ihsan", "al-qist", "al-tawba", "al-tawakkul", "al-sabr", "al-sidq",
]

# al-iffa ("chastity/scrupulousness") and al-tawba/al-tawakkul/al-wudd/al-karam surface
# in the validating lists above under names slightly different from the 26-value
# canonical labels (e.g. al-'iffa ~ al-ta'affuf, al-wudd ~ al-mawadda, al-karam ~
# al-ikram); the book treats these as the same value reached by a different lexical
# route. This alias map lets convergence-checking code recognize that identity.
VALIDATING_LIST_ALIASES = {
    "al-iffa": "al-taaffuf",
    "al-wudd": "al-mawadda",
    "al-karam": "al-ikram",
    "al-tawba": None,   # attested as a distinct near-value, not one of the core 26
    "al-tawakkul": None,  # attested as a distinct near-value, not one of the core 26
}

# Synonym/antonym field for al-ihsan (Table 4, p.90) — the encyclopedia's worked
# example of how a value's linguistic field is bounded from both directions.
IHSAN_SYNONYMS: List[str] = [
    "al-naqa", "al-safa", "al-riqqa", "al-tazyin", "al-fadl", "al-istiqama",
    "al-ikhlas", "al-itqan", "al-ijada", "al-jud", "al-ata", "al-in'am", "al-birr",
]
IHSAN_ANTONYMS: List[str] = ["al-qubh", "al-masawi", "al-tahawun", "al-ihmal"]

# The 27-element full conceptual-structure schema every value is analyzed into
# (Figure 16 / appendix table, pp.108, 119, 149-152), grouped by the three
# cross-tabulation stages the book applies in sequence.
ELEMENT_SCHEMA: List[str] = [
    "linguistic_source", "derivations", "meanings", "antonyms",
    "encouragement_styles", "ranks_and_degrees",
    "matching_acts", "matching_sayings", "matching_attributes", "opposing_attributes",
    "cross_value_linkage",
    "partial_purposes_of_rulings", "rulings", "source_party",
    "reward_matching_acts", "reward_opposing_acts",
    "reward_matching_sayings", "reward_opposing_sayings",
    "reward_matching_attributes", "reward_opposing_attributes",
    "effect_of_requital",
    "divine_manifestations", "entitled_party",
    "domain_matching_acts", "domain_opposing_acts",
    "domain_matching_sayings", "domain_opposing_sayings",
]

assert len(ELEMENT_SCHEMA) == 27

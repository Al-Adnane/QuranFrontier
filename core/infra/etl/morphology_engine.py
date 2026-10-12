#!/usr/bin/env python3
"""
Arabic Morphology Engine (صرف)
Full morphological analysis: verb forms I-XV, noun patterns, broken plurals,
prefix/suffix decomposition, proper root extraction.
"""

import re
import unicodedata
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field

# Diacritics pattern
DIACRITICS = re.compile(
    "[\u0617-\u061A\u064B-\u0652\u0656-\u065F\u0670\u06D6-\u06DC"
    "\u06DF-\u06E4\u06E7\u06E8\u06EA-\u06ED]"
)


def strip_diacritics(text: str) -> str:
    return DIACRITICS.sub("", text)


def normalize_arabic(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    text = re.sub("[إأآٱا]", "ا", text)
    text = text.replace("ة", "ه")
    text = text.replace("ى", "ي")
    text = text.replace("ـ", "")
    return text


@dataclass
class MorphemeDecomposition:
    """Decomposition of an Arabic word into morphemes."""
    full_word: str
    prefix: str = ""
    core: str = ""
    suffix: str = ""
    definite_article: bool = False
    conjunction: str = ""
    preposition: str = ""
    pronoun_suffix: str = ""
    object_suffix: str = ""


@dataclass
class VerbAnalysis:
    """Analysis of a verb form."""
    root: str
    form_number: int  # I through XV
    form_name: str
    tense: str  # past, present, imperative, participle
    voice: str  # active, passive
    person: str  # 3ms, 3fs, 2ms, 2fs, 1s, 3md, 3mp, 3fp, 2mp, 2fp, 1p
    verbal_noun: str = ""  # مصدر
    pattern: str = ""  # الوزن


@dataclass
class NounAnalysis:
    """Analysis of a noun form."""
    root: str
    pattern: str
    pattern_name: str
    noun_type: str  # مصدر, اسم مكان, اسم زمان, اسم آلة, صفة مشبهة, etc.
    gender: str  # masculine, feminine
    number: str  # singular, dual, plural_regular, plural_broken
    broken_plural_form: str = ""
    definite: bool = False


@dataclass
class WordAnalysis:
    """Complete morphological analysis of a word."""
    original: str
    stripped: str
    normalized: str
    root: Optional[str]
    morphology_type: str  # verb, noun, particle, proper_noun
    prefix_decomposition: Dict
    suffix_decomposition: Dict
    verb_analysis: Optional[VerbAnalysis] = None
    noun_analysis: Optional[NounAnalysis] = None
    is_particle: bool = False
    confidence: float = 0.0


# ============================================
# VERB FORM PATTERNS (أوزان الأفعال) I-XV
# ============================================

VERB_FORMS = {
    1: {
        "name_ar": "فَعَلَ يَفْعُلُ",
        "name_en": "Form I (Basic)",
        "past_pattern": "فَعَلَ",
        "present_pattern": "يَفْعُلُ",
        "imperative_pattern": "اُفْعُلْ",
        "active_participle": "فَاعِل",
        "passive_participle": "مَفْعُول",
        "verbal_noun_patterns": ["فَعْل", "فُعُول", "فِعْلَة", "فَعَالَة", "فُعْلَة", "فِعَال"],
        "meaning": "Basic action",
        "example_root": "كتب",
        "example_past": "كَتَبَ",
        "example_present": "يَكْتُبُ",
    },
    2: {
        "name_ar": "فَعَّلَ يُفَعِّلُ",
        "name_en": "Form II (Causative/Intensive)",
        "past_pattern": "فَعَّلَ",
        "present_pattern": "يُفَعِّلُ",
        "imperative_pattern": "فَعِّلْ",
        "active_participle": "مُفَعِّل",
        "passive_participle": "مُفَعَّل",
        "verbal_noun_patterns": ["تَفْعِيل", "تَفْعِلَة", "تَفْعَال"],
        "meaning": "Causative, intensive, declarative",
        "example_root": "عَلِمَ",
        "example_past": "عَلَّمَ",
        "example_present": "يُعَلِّمُ",
    },
    3: {
        "name_ar": "فَاعَلَ يُفَاعِلُ",
        "name_en": "Form III (Reciprocal)",
        "past_pattern": "فَاعَلَ",
        "present_pattern": "يُفَاعِلُ",
        "imperative_pattern": "فَاعِلْ",
        "active_participle": "مُفَاعِل",
        "passive_participle": "مُفَاعَل",
        "verbal_noun_patterns": ["مُفَاعَلَة", "فِعَال"],
        "meaning": "Reciprocal/participatory action",
        "example_root": "كتب",
        "example_past": "كَاتَبَ",
        "example_present": "يُكَاتِبُ",
    },
    4: {
        "name_ar": "أَفْعَلَ يُفْعِلُ",
        "name_en": "Form IV (Causative)",
        "past_pattern": "أَفْعَلَ",
        "present_pattern": "يُفْعِلُ",
        "imperative_pattern": "أَفْعِلْ",
        "active_participle": "مُفْعِل",
        "passive_participle": "مُفْعَل",
        "verbal_noun_patterns": ["إِفْعَال"],
        "meaning": "Causative, making something do",
        "example_root": "خرج",
        "example_past": "أَخْرَجَ",
        "example_present": "يُخْرِجُ",
    },
    5: {
        "name_ar": "تَفَعَّلَ يَتَفَعَّلُ",
        "name_en": "Form V (Reflexive of II)",
        "past_pattern": "تَفَعَّلَ",
        "present_pattern": "يَتَفَعَّلُ",
        "imperative_pattern": "تَفَعَّلْ",
        "active_participle": "مُتَفَعِّل",
        "passive_participle": None,
        "verbal_noun_patterns": ["تَفَعُّل"],
        "meaning": "Reflexive of Form II",
        "example_root": "عَلِمَ",
        "example_past": "تَعَلَّمَ",
        "example_present": "يَتَعَلَّمُ",
    },
    6: {
        "name_ar": "تَفَاعَلَ يَتَفَاعَلُ",
        "name_en": "Form VI (Reciprocal of III)",
        "past_pattern": "تَفَاعَلَ",
        "present_pattern": "يَتَفَاعَلُ",
        "imperative_pattern": "تَفَاعَلْ",
        "active_participle": "مُتَفَاعِل",
        "passive_participle": None,
        "verbal_noun_patterns": ["تَفَاعُل"],
        "meaning": "Mutual/reciprocal with pretense",
        "example_root": "مار",
        "example_past": "تَمَارَى",
        "example_present": "يَتَمَارَى",
    },
    7: {
        "name_ar": "اِنْفَعَلَ يَنْفَعِلُ",
        "name_en": "Form VII (Passive/Reflexive)",
        "past_pattern": "اِنْفَعَلَ",
        "present_pattern": "يَنْفَعِلُ",
        "imperative_pattern": "اِنْفَعِلْ",
        "active_participle": "مُنْفَعِل",
        "passive_participle": None,
        "verbal_noun_patterns": ["اِنْفِعَال"],
        "meaning": "Passive/reflexive of Form I",
        "example_root": "صر",
        "example_past": "اِنْصَرَفَ",
        "example_present": "يَنْصَرِفُ",
    },
    8: {
        "name_ar": "اِفْتَعَلَ يَفْتَعِلُ",
        "name_en": "Form VIII (Reflexive)",
        "past_pattern": "اِفْتَعَلَ",
        "present_pattern": "يَفْتَعِلُ",
        "imperative_pattern": "اِفْتَعِلْ",
        "active_participle": "مُفْتَعِل",
        "passive_participle": "مُفْتَعَل",
        "verbal_noun_patterns": ["اِفْتِعَال"],
        "meaning": "Reflexive of Form I",
        "example_root": "جمع",
        "example_past": "اِجْتَمَعَ",
        "example_present": "يَجْتَمِعُ",
    },
    9: {
        "name_ar": "اِفْعَلَّ يَفْعَلُّ",
        "name_en": "Form IX (Colors/Defects)",
        "past_pattern": "اِفْعَلَّ",
        "present_pattern": "يَفْعَلُّ",
        "imperative_pattern": "اِفْعَلَّ",
        "active_participle": None,
        "passive_participle": None,
        "verbal_noun_patterns": ["اِفْعِلَال"],
        "meaning": "Colors and physical defects",
        "example_root": "حمر",
        "example_past": "اِحْمَرَّ",
        "example_present": "يَحْمَرُّ",
    },
    10: {
        "name_ar": "اِسْتَفْعَلَ يَسْتَفْعِلُ",
        "name_en": "Form X (Requesting/Considering)",
        "past_pattern": "اِسْتَفْعَلَ",
        "present_pattern": "يَسْتَفْعِلُ",
        "imperative_pattern": "اِسْتَفْعِلْ",
        "active_participle": "مُسْتَفْعِل",
        "passive_participle": "مُسْتَفْعَل",
        "verbal_noun_patterns": ["اِسْتِفْعَال"],
        "meaning": "Requesting, considering, seeking",
        "example_root": "غفر",
        "example_past": "اِسْتَغْفَرَ",
        "example_present": "يَسْتَغْفِرُ",
    },
    11: {
        "name_ar": "اِفْعَالَّ يَفْعَالُّ",
        "name_en": "Form XI (Intensive Color)",
        "past_pattern": "اِفْعَالَّ",
        "present_pattern": "يَفْعَالُّ",
        "verbal_noun_patterns": ["اِفْعِيلَال"],
        "meaning": "Intensive colors",
        "example_root": "حمر",
        "example_past": "اِحْمَارَّ",
    },
    12: {
        "name_ar": "اِفْعَوْعَلَ يَفْعَوْعِلُ",
        "name_en": "Form XII (Intensive/Pretense)",
        "past_pattern": "اِفْعَوْعَلَ",
        "present_pattern": "يَفْعَوْعِلُ",
        "verbal_noun_patterns": ["اِفْعِيعَال"],
        "meaning": "Intensive/pretense (rare)",
    },
    13: {
        "name_ar": "اِفْعَوَّلَ يَفْعَوِّلُ",
        "name_en": "Form XIII (Rare)",
        "past_pattern": "اِفْعَوَّلَ",
        "present_pattern": "يَفْعَوِّلُ",
        "verbal_noun_patterns": [],
        "meaning": "Rare verb form",
    },
    14: {
        "name_ar": "اِفْعَنْلَلَ يَفْعَنْلِلُ",
        "name_en": "Form XIV (Rare)",
        "past_pattern": "اِفْعَنْلَلَ",
        "present_pattern": "يَفْعَنْلِلُ",
        "verbal_noun_patterns": [],
        "meaning": "Rare verb form",
    },
    15: {
        "name_ar": "اِفْعَنْلَى يَفْعَنْلِي",
        "name_en": "Form XV (Rare)",
        "past_pattern": "اِفْعَنْلَى",
        "present_pattern": "يَفْعَنْلِي",
        "verbal_noun_patterns": [],
        "meaning": "Rare verb form",
    },
}

# ============================================
# NOUN PATTERNS (صيغ الأسماء)
# ============================================

NOUN_PATTERNS = {
    "فَعْل": {"meaning": "verbal noun (basic)", "type": "masc_noun"},
    "فُعْل": {"meaning": "verbal noun", "type": "masc_noun"},
    "فِعْل": {"meaning": "verbal noun", "type": "masc_noun"},
    "فَعَل": {"meaning": "verbal noun", "type": "masc_noun"},
    "فُعُل": {"meaning": "verbal noun", "type": "masc_noun"},
    "فِعَل": {"meaning": "verbal noun", "type": "masc_noun"},
    "فَعَال": {"meaning": "verbal noun / intensive adjective", "type": "masc_noun"},
    "فُعُول": {"meaning": "intensive noun", "type": "masc_noun"},
    "فَعِيل": {"meaning": "intensive adjective / passive participle", "type": "adj"},
    "فَعُول": {"meaning": "intensive active participle", "type": "adj"},
    "فَاعِل": {"meaning": "active participle", "type": "participle"},
    "مَفْعُول": {"meaning": "passive participle", "type": "participle"},
    "مِفْعَال": {"meaning": "intensive agent noun", "type": "masc_noun"},
    "فَعَّال": {"meaning": "intensive professional/agent", "type": "masc_noun"},
    "فُعَّال": {"meaning": "intensive agent", "type": "masc_noun"},
    "مِفْعَل": {"meaning": "place/time noun", "type": "place_time"},
    "مَفْعِل": {"meaning": "place/time noun", "type": "place_time"},
    "مَفْعَل": {"meaning": "place/time noun", "type": "place_time"},
    "فَعِلَة": {"meaning": "quality noun", "type": "fem_noun"},
    "فُعَيْلَة": {"meaning": "diminutive", "type": "diminutive"},
    "فُعَيْل": {"meaning": "diminutive", "type": "diminutive"},
    "تَفْعِيل": {"meaning": "verbal noun (form II)", "type": "masdar"},
    "تَفَعُّل": {"meaning": "verbal noun (form V)", "type": "masdar"},
    "مُفَاعَلَة": {"meaning": "verbal noun (form III)", "type": "masdar"},
    "اِفْتِعَال": {"meaning": "verbal noun (form VIII)", "type": "masdar"},
    "اِسْتِفْعَال": {"meaning": "verbal noun (form X)", "type": "masdar"},
    "إِفْعَال": {"meaning": "verbal noun (form IV)", "type": "masdar"},
    "اِنْفِعَال": {"meaning": "verbal noun (form VII)", "type": "masdar"},
}

# ============================================
# BROKEN PLURAL PATTERNS (جموع التكسير)
# ============================================

BROKEN_PLURALS = {
    # Pattern: (singular_pattern, plural_pattern, description)
    "فُعُل": {"from": "فَعْل", "example": "كُتُب from كِتَاب"},
    "أَفْعَال": {"from": "فَعْل", "example": "أَكْوَان from كَوْن"},
    "أَفْعُل": {"from": "فَعِيل", "example": "أَمِير → أُمَرَاء"},
    "فِعَال": {"from": "فَعْل", "example": "كِتَاب → كُتُب"},
    "فُعَلَاء": {"from": "فَعِيل", "example": "كَبِير → كُبَرَاء"},
    "فَعَلَة": {"from": "فَاعِل", "example": "كَاتِب → كَتَبَة"},
    "فُعَّال": {"from": "فَعِيل", "example": "صَغِير → صُغَّار"},
    "فِعْلَان": {"from": "فَعْل", "example": None},
    "فُعَلَى": {"from": "فَعِيل", "example": "صَبُور → صُبْرَى"},
    "فَوَاعِل": {"from": "فَاعِل", "example": "فَارِس → فَوَارِس"},
    "مَفَاعِل": {"from": "مِفْعَل", "example": "مِقْدَار → مَقَادِير"},
    "مَفَاعِيل": {"from": "مَفْعُول", "example": "مَعْبُود → مَعَابِيد"},
    "تَفَاعِيل": {"from": "تَفْعِيل", "example": "تَصْوِير → تَصَاوِير"},
}

# ============================================
# PREFIXES (حروف الجر والتعريف)
# ============================================

PREFIXES = {
    "ال": {"type": "definite_article", "meaning": "the"},
    "وَال": {"type": "conjunction+definite", "meaning": "and the"},
    "فَال": {"type": "conjunction+definite", "meaning": "so/then the"},
    "بِال": {"type": "preposition+definite", "meaning": "in/with the"},
    "لِل": {"type": "preposition+definite", "meaning": "to/for the"},
    "كَال": {"type": "preposition+definite", "meaning": "like the"},
    "وَ": {"type": "conjunction", "meaning": "and"},
    "فَ": {"type": "conjunction", "meaning": "so/then"},
    "بِ": {"type": "preposition", "meaning": "in/with/by"},
    "لِ": {"type": "preposition", "meaning": "to/for"},
    "كَ": {"type": "preposition", "meaning": "like"},
    "سَ": {"type": "future_particle", "meaning": "will (near future)"},
    "أَ": {"type": "interrogative", "meaning": "question particle"},
    "لَن": {"type": "negation", "meaning": "will not (emphatic future negation)"},
    "لَم": {"type": "negation", "meaning": "did not (past negation)"},
    "لَا": {"type": "negation", "meaning": "not"},
    "مَا": {"type": "negation", "meaning": "not"},
    "إِن": {"type": "conditional", "meaning": "if"},
    "أَن": {"type": "particle", "meaning": "that"},
    "كَأَن": {"type": "particle", "meaning": "as if"},
    "لَكِن": {"type": "particle", "meaning": "but"},
    "لَيْت": {"type": "particle", "meaning": "would that"},
    "لَعَل": {"type": "particle", "meaning": "perhaps/maybe"},
}

# ============================================
# SUFFIXES (الضمائر)
# ============================================

SUFFIXES = {
    # Pronominal suffixes
    "هُ": {"type": "pronoun", "person": "3ms", "meaning": "him/it (masc)"},
    "هَا": {"type": "pronoun", "person": "3fs", "meaning": "her/it (fem)"},
    "هُمَا": {"type": "pronoun", "person": "3d", "meaning": "them two"},
    "هُم": {"type": "pronoun", "person": "3mp", "meaning": "them (masc)"},
    "هُن": {"type": "pronoun", "person": "3fp", "meaning": "them (fem)"},
    "كَ": {"type": "pronoun", "person": "2ms", "meaning": "you (masc)"},
    "كِ": {"type": "pronoun", "person": "2fs", "meaning": "you (fem)"},
    "كُمَا": {"type": "pronoun", "person": "2d", "meaning": "you two"},
    "كُم": {"type": "pronoun", "person": "2mp", "meaning": "you (masc pl)"},
    "كُن": {"type": "pronoun", "person": "2fp", "meaning": "you (fem pl)"},
    "ي": {"type": "pronoun", "person": "1s", "meaning": "me/my"},
    "نِي": {"type": "pronoun", "person": "1s", "meaning": "me"},
    "نَا": {"type": "pronoun", "person": "1p", "meaning": "us/our"},
    # Tanwin (nunation)
    "ًا": {"type": "tanwin", "case": "accusative"},
    "ٌ": {"type": "tanwin", "case": "nominative"},
    "ٍ": {"type": "tanwin", "case": "genitive"},
    # Plural markers
    "ون": {"type": "plural", "gender": "masculine", "case": "nominative"},
    "ين": {"type": "plural", "gender": "masculine", "case": "accusative/genitive"},
    "ات": {"type": "plural", "gender": "feminine"},
    "ان": {"type": "dual", "case": "nominative"},
    "ين": {"type": "dual", "case": "accusative/genitive"},
}

# ============================================
# ARABIC PARTICLES (الحروف)
# ============================================

PARTICLES = {
    # Articles and prepositions
    "في": {"type": "preposition", "meaning": "in"},
    "من": {"type": "preposition", "meaning": "from"},
    "إلى": {"type": "preposition", "meaning": "to"},
    "على": {"type": "preposition", "meaning": "on/upon"},
    "عن": {"type": "preposition", "meaning": "about/from"},
    "مع": {"type": "preposition", "meaning": "with"},
    "عند": {"type": "preposition", "meaning": "at/near"},
    "لدى": {"type": "preposition", "meaning": "at/in possession of"},
    "بين": {"type": "preposition", "meaning": "between"},
    "فوق": {"type": "preposition", "meaning": "above"},
    "تحت": {"type": "preposition", "meaning": "under"},
    "أمام": {"type": "preposition", "meaning": "in front of"},
    "خلف": {"type": "preposition", "meaning": "behind"},
    "قبل": {"type": "preposition", "meaning": "before"},
    "بعد": {"type": "preposition", "meaning": "after"},
    "حول": {"type": "preposition", "meaning": "around"},
    "دون": {"type": "preposition", "meaning": "without/below"},
    "سوى": {"type": "preposition", "meaning": "except"},
    "لدن": {"type": "preposition", "meaning": "from/since"},

    # Conjunctions
    "أو": {"type": "conjunction", "meaning": "or"},
    "ثم": {"type": "conjunction", "meaning": "then"},
    "أم": {"type": "conjunction", "meaning": "or (question)"},
    "بل": {"type": "conjunction", "meaning": "rather"},
    "حتى": {"type": "conjunction", "meaning": "until"},
    "كي": {"type": "conjunction", "meaning": "so that"},
    "لكن": {"type": "conjunction", "meaning": "but"},

    # Conditional
    "إذا": {"type": "conditional", "meaning": "when/if"},
    "لو": {"type": "conditional", "meaning": "if (counterfactual)"},
    "أما": {"type": "conditional", "meaning": "as for"},

    # Interrogative
    "هل": {"type": "interrogative", "meaning": "question particle"},
    "أين": {"type": "interrogative", "meaning": "where"},
    "كيف": {"type": "interrogative", "meaning": "how"},
    "متى": {"type": "interrogative", "meaning": "when"},
    "ماذا": {"type": "interrogative", "meaning": "what"},
    "لم": {"type": "interrogative", "meaning": "why"},

    # Relative
    "الذي": {"type": "relative", "gender": "masc", "number": "singular", "meaning": "who/which/that"},
    "التي": {"type": "relative", "gender": "fem", "number": "singular", "meaning": "who/which/that"},
    "الذين": {"type": "relative", "gender": "masc", "number": "plural", "meaning": "who/which/that"},
    "اللاتي": {"type": "relative", "gender": "fem", "number": "plural", "meaning": "who/which/that"},

    # Demonstratives
    "هذا": {"type": "demonstrative", "gender": "masc", "meaning": "this"},
    "هذه": {"type": "demonstrative", "gender": "fem", "meaning": "this"},
    "ذلك": {"type": "demonstrative", "meaning": "that"},
    "أولئك": {"type": "demonstrative", "meaning": "those"},

    # Personal pronouns (standalone)
    "هو": {"type": "pronoun", "person": "3ms", "meaning": "he"},
    "هي": {"type": "pronoun", "person": "3fs", "meaning": "she"},
    "هما": {"type": "pronoun", "person": "3d", "meaning": "they two"},
    "هم": {"type": "pronoun", "person": "3mp", "meaning": "they (masc)"},
    "هن": {"type": "pronoun", "person": "3fp", "meaning": "they (fem)"},
    "أنت": {"type": "pronoun", "person": "2ms", "meaning": "you (masc)"},
    "أنتِ": {"type": "pronoun", "person": "2fs", "meaning": "you (fem)"},
    "أنتما": {"type": "pronoun", "person": "2d", "meaning": "you two"},
    "أنتم": {"type": "pronoun", "person": "2mp", "meaning": "you (masc pl)"},
    "أنتن": {"type": "pronoun", "person": "2fp", "meaning": "you (fem pl)"},
    "أنا": {"type": "pronoun", "person": "1s", "meaning": "I"},
    "نحن": {"type": "pronoun", "person": "1p", "meaning": "we"},

    # Quantifiers
    "كل": {"type": "quantifier", "meaning": "every/all"},
    "بعض": {"type": "quantifier", "meaning": "some"},
    "جميع": {"type": "quantifier", "meaning": "all together"},
    "أكثر": {"type": "quantifier", "meaning": "more/most"},
    "أقل": {"type": "quantifier", "meaning": "less/least"},
    "كثير": {"type": "quantifier", "meaning": "much/many"},
    "قليل": {"type": "quantifier", "meaning": "little/few"},
}


class ArabicMorphologyEngine:
    """Full Arabic morphological analysis engine."""

    def __init__(self):
        self.verb_forms = VERB_FORMS
        self.noun_patterns = NOUN_PATTERNS
        self.broken_plurals = BROKEN_PLURALS
        self.prefixes = PREFIXES
        self.suffixes = SUFFIXES
        self.particles = PARTICLES

    def strip_diacritics(self, text: str) -> str:
        return strip_diacritics(text)

    def normalize(self, text: str) -> str:
        return normalize_arabic(text)

    def is_particle(self, word: str) -> bool:
        """Check if word is a particle."""
        clean = strip_diacritics(word)
        return clean in self.particles

    def get_particle_info(self, word: str) -> Optional[Dict]:
        """Get particle information."""
        clean = strip_diacritics(word)
        return self.particles.get(clean)

    def decompose_prefixes(self, word: str) -> Dict:
        """Decompose prefixes from a word."""
        clean = strip_diacritics(word)
        prefix = ""
        conjunction = ""
        preposition = ""
        definite = False

        # Sort prefixes by length (longest first)
        sorted_prefixes = sorted(self.prefixes.keys(), key=len, reverse=True)

        for p in sorted_prefixes:
            if len(clean) <= len(p):
                continue
            if clean.startswith(p):
                pinfo = self.prefixes[p]
                if pinfo["type"] == "definite_article":
                    prefix = p
                    definite = True
                elif pinfo["type"] in ("conjunction+definite", "preposition+definite"):
                    prefix = p
                    definite = True
                    if p.startswith("و"):
                        conjunction = "وَ"
                    elif p.startswith("ف"):
                        conjunction = "فَ"
                    elif p.startswith("ب"):
                        preposition = "بِ"
                    elif p.startswith("ل"):
                        preposition = "لِ"
                    elif p.startswith("ك"):
                        preposition = "كَ"
                elif pinfo["type"] == "conjunction":
                    prefix = p
                    conjunction = p
                elif pinfo["type"] == "preposition":
                    prefix = p
                    preposition = p
                elif pinfo["type"] in ("particle", "negation", "future_particle",
                                        "conditional", "interrogative"):
                    prefix = p
                break

        core = clean[len(prefix):] if prefix else clean
        return {
            "prefix": prefix,
            "core": core,
            "conjunction": conjunction,
            "preposition": preposition,
            "definite": definite,
        }

    def decompose_suffixes(self, word: str) -> Dict:
        """Decompose suffixes from a word."""
        clean = strip_diacritics(word)
        suffix = ""
        pronoun = ""

        # Sort suffixes by length (longest first)
        sorted_suffixes = sorted(
            [(k, v) for k, v in self.suffixes.items() if v["type"] == "pronoun"],
            key=lambda x: len(x[0]),
            reverse=True
        )

        for s, sinfo in sorted_suffixes:
            if len(clean) <= len(s) + 1:  # Need at least 1 char for root
                continue
            if clean.endswith(s):
                suffix = s
                pronoun = sinfo["meaning"]
                break

        core = clean[:len(clean) - len(suffix)] if suffix else clean
        return {
            "suffix": suffix,
            "core": core,
            "pronoun": pronoun,
        }

    def extract_root(self, word: str) -> Optional[str]:
        """
        Extract Arabic root using proper morphological analysis.
        Handles verb forms, noun patterns, prefixes, suffixes.
        """
        # Strip diacritics and normalize
        clean = strip_diacritics(word)
        normalized = self.normalize(clean)

        # Check if it's a particle first
        if clean in self.particles:
            return None

        # Remove definite article
        if normalized.startswith("ال") and len(normalized) > 4:
            normalized = normalized[2:]
        elif normalized.startswith("بال") and len(normalized) > 5:
            normalized = normalized[3:]
        elif normalized.startswith("كال") and len(normalized) > 5:
            normalized = normalized[3:]
        elif normalized.startswith("فال") and len(normalized) > 5:
            normalized = normalized[3:]
        elif normalized.startswith("لل") and len(normalized) > 4:
            normalized = normalized[2:]

        # Remove conjunction prefixes
        if normalized.startswith("و") and len(normalized) > 3:
            normalized = normalized[1:]
        elif normalized.startswith("ف") and len(normalized) > 3:
            normalized = normalized[1:]

        # Remove preposition prefixes
        if normalized.startswith("ب") and len(normalized) > 3:
            normalized = normalized[1:]
        elif normalized.startswith("ل") and len(normalized) > 3:
            normalized = normalized[1:]
        elif normalized.startswith("ك") and len(normalized) > 3:
            normalized = normalized[1:]

        # Remove future particle
        if normalized.startswith("س") and len(normalized) > 3:
            normalized = normalized[1:]

        # Remove pronominal suffixes
        for suffix in ["هم", "هن", "كم", "كما", "هما", "ني", "نا"]:
            if normalized.endswith(suffix) and len(normalized) > len(suffix) + 2:
                normalized = normalized[:-len(suffix)]
                break

        # Remove feminine plural
        if normalized.endswith("ات") and len(normalized) > 4:
            normalized = normalized[:-2]
        elif normalized.endswith("ون") and len(normalized) > 4:
            normalized = normalized[:-2]
        elif normalized.endswith("ين") and len(normalized) > 4:
            normalized = normalized[:-2]
        elif normalized.endswith("ان") and len(normalized) > 4:
            normalized = normalized[:-2]

        # Remove taa marbuta
        if normalized.endswith("ة") and len(normalized) > 3:
            normalized = normalized[:-1]

        # Form X: استفعل -> فعل
        if normalized.startswith("است") and len(normalized) > 5:
            normalized = normalized[3:]

        # Form IX: افعلّ -> فعل
        if normalized.endswith("ّ") and normalized.startswith("ا") and len(normalized) > 4:
            normalized = normalized[1:-1]

        # Form VIII: افتعل -> فعل (remove ا and ت)
        if normalized.startswith("ا") and "ت" in normalized[1:] and len(normalized) > 4:
            idx = normalized.index("ت", 1)
            if idx <= 3:
                normalized = normalized[1:idx] + normalized[idx + 1:]

        # Form VII: انفعل -> فعل
        if normalized.startswith("ن") and len(normalized) > 4:
            normalized = normalized[1:]

        # Form VI: تفاعل -> فعل
        if normalized.startswith("تا") and len(normalized) > 4:
            normalized = normalized[2:]

        # Form V: تفعل -> فعل
        if normalized.startswith("ت") and len(normalized) > 4:
            normalized = normalized[1:]

        # Form IV: افعل -> فعل
        if normalized.startswith("ا") and len(normalized) > 4:
            normalized = normalized[1:]

        # Form III: فاعل -> فعل
        if len(normalized) >= 5 and normalized[1] == "ا":
            normalized = normalized[0] + normalized[2:]

        # Form II: فعّل -> فعل
        if "ّ" in normalized:
            normalized = normalized.replace("ّ", "")

        # Extract consonantal root (remove weak letters)
        weak_letters = set("واي")
        consonants = []
        for ch in normalized:
            if ch not in weak_letters and ch.isalpha() and ord(ch) >= 0x0600:
                if not consonants or consonants[-1] != ch:
                    consonants.append(ch)

        if len(consonants) >= 3:
            return "".join(consonants[:3])

        if len(normalized) >= 3:
            return normalized[:3]

        return None

    def detect_verb_form(self, word: str, root: str) -> Optional[Dict]:
        """Detect which verb form (I-XV) a word belongs to."""
        clean = strip_diacritics(word)
        normalized = self.normalize(clean)

        # Form X: استفعل
        if normalized.startswith("است"):
            return {"form": 10, "name": "اِسْتَفْعَلَ", "confidence": 0.9}

        # Form IX: افعلّ
        if normalized.endswith("ّ") and normalized.startswith("ا"):
            return {"form": 9, "name": "اِفْعَلَّ", "confidence": 0.9}

        # Form VIII: افتعل
        if normalized.startswith("ا") and "ت" in normalized[1:4]:
            return {"form": 8, "name": "اِفْتَعَلَ", "confidence": 0.85}

        # Form VII: انفعل
        if normalized.startswith("ا") and len(normalized) > 3 and normalized[1] == "ن":
            return {"form": 7, "name": "اِنْفَعَلَ", "confidence": 0.85}

        # Form VI: تفاعل
        if normalized.startswith("تا") and len(normalized) >= 5:
            return {"form": 6, "name": "تَفَاعَلَ", "confidence": 0.85}

        # Form V: تفعل
        if normalized.startswith("ت") and "ّ" in normalized:
            return {"form": 5, "name": "تَفَعَّلَ", "confidence": 0.85}

        # Form IV: أفعل
        if normalized.startswith("ا") and len(normalized) == 4:
            return {"form": 4, "name": "أَفْعَلَ", "confidence": 0.8}

        # Form III: فاعل
        if len(normalized) >= 5 and normalized[1] == "ا":
            return {"form": 3, "name": "فَاعَلَ", "confidence": 0.8}

        # Form II: فعّل
        if "ّ" in normalized and len(normalized) >= 4:
            return {"form": 2, "name": "فَعَّلَ", "confidence": 0.8}

        # Form I: فعل
        if len(normalized) == 3:
            return {"form": 1, "name": "فَعَلَ", "confidence": 0.7}

        return None

    def analyze(self, word: str) -> WordAnalysis:
        """Full morphological analysis of an Arabic word."""
        clean = strip_diacritics(word)
        normalized = self.normalize(clean)

        # Check if particle
        particle_info = self.get_particle_info(clean)
        if particle_info:
            return WordAnalysis(
                original=word,
                stripped=clean,
                normalized=normalized,
                root=None,
                morphology_type="particle",
                prefix_decomposition={},
                suffix_decomposition={},
                is_particle=True,
                confidence=0.95,
            )

        # Decompose prefixes and suffixes
        prefix_info = self.decompose_prefixes(clean)
        suffix_info = self.decompose_suffixes(clean)

        # Extract root
        root = self.extract_root(clean)

        # Detect verb form
        verb_form = self.detect_verb_form(clean, root)

        # Determine word type
        if verb_form:
            morph_type = "verb"
            verb_analysis = VerbAnalysis(
                root=root or "",
                form_number=verb_form["form"],
                form_name=verb_form["name"],
                tense="past" if not clean.startswith("ي") else "present",
                voice="active",
                person="3ms",
                pattern=verb_form["name"],
            )
            noun_analysis = None
        else:
            morph_type = "noun"
            verb_analysis = None
            noun_analysis = NounAnalysis(
                root=root or "",
                pattern="",
                pattern_name="",
                noun_type="masc_noun",
                gender="masculine",
                number="singular",
            )

        return WordAnalysis(
            original=word,
            stripped=clean,
            normalized=normalized,
            root=root,
            morphology_type=morph_type,
            prefix_decomposition=prefix_info,
            suffix_decomposition=suffix_info,
            verb_analysis=verb_analysis,
            noun_analysis=noun_analysis,
            is_particle=False,
            confidence=verb_form["confidence"] if verb_form else 0.6,
        )


if __name__ == "__main__":
    engine = ArabicMorphologyEngine()

    test_words = [
        "بِسْمِ",
        "ٱللَّهِ",
        "ٱلرَّحْمَـٰنِ",
        "يَكْتُبُونَ",
        "أَخْرَجَ",
        "تَعَلَّمُوا",
        "مُؤْمِنِينَ",
        "كِتَـٰبٌ",
        "رَبِّ",
        "عَلَّمَ",
    ]

    for word in test_words:
        result = engine.analyze(word)
        print(f"{word} -> root: {result.root} | type: {result.morphology_type} | "
              f"prefix: {result.prefix_decomposition.get('prefix','')} | "
              f"suffix: {result.suffix_decomposition.get('suffix','')} | "
              f"form: {result.verb_analysis.form_number if result.verb_analysis else '-'}")

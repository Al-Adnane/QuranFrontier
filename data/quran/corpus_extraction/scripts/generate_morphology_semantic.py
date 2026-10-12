#!/usr/bin/env python3
"""
Comprehensive Morphological Database and Semantic Fields Generator

Generates:
1. Morphological Database - Roots with derivation rules and forms
2. Semantic Field Dataset - Lisan al-Arab mappings

Sources:
- Classical Arabic Morphology (Sarf)
- Lisan al-Arab by Ibn Manzur
- Al-Qamus al-Muhit by Al-Fayruzabadi
- Taj al-Arus by Al-Zabidi
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List


# ============================================================================
# MORPHOLOGICAL DATABASE
# Comprehensive root database with derivation rules
# ============================================================================

MORPHOLOGICAL_DATABASE = {
    # ===== DERIVATION RULES (SARF) =====
    "derivation_rules": {
        "form_i": {
            "name_ar": "فَعَلَ",
            "name_en": "Form I - Basic",
            "pattern": "fa'ala",
            "meaning": "Basic verbal form - simple action",
            "example": "كَتَبَ (kataba) - he wrote"
        },
        "form_ii": {
            "name_ar": "فَعَّلَ",
            "name_en": "Form II - Causative/Intensive",
            "pattern": "fa''ala",
            "meaning": "Causative or intensive action",
            "example": "كَتَّبَ (kattaba) - he made write / he wrote extensively"
        },
        "form_iii": {
            "name_ar": "فَاعَلَ",
            "name_en": "Form III - Associative",
            "pattern": "fa'ala",
            "meaning": "Action involving another person",
            "example": "كَاتَبَ (kātabā) - he corresponded with"
        },
        "form_iv": {
            "name_ar": "أَفْعَلَ",
            "name_en": "Form IV - Causative",
            "pattern": "af'ala",
            "meaning": "Causative action",
            "example": "أَكْتَبَ (aktaba) - he dictated / made write"
        },
        "form_v": {
            "name_ar": "تَفَعَّلَ",
            "name_en": "Form V - Reflexive",
            "pattern": "tafa''ala",
            "meaning": "Reflexive of Form II",
            "example": "تَكَتَّبَ (takattaba) - he enrolled"
        },
        "form_vi": {
            "name_ar": "تَفَاعَلَ",
            "name_en": "Form VI - Reciprocal",
            "pattern": "tafā'ala",
            "meaning": "Reciprocal of Form III",
            "example": "تَكَاتَبَ (takātabā) - they corresponded"
        },
        "form_vii": {
            "name_ar": "انْفَعَلَ",
            "name_en": "Form VII - Passive",
            "pattern": "infa'ala",
            "meaning": "Intransitive/passive meaning",
            "example": "انْكَتَبَ (inkataba) - it was written"
        },
        "form_viii": {
            "name_ar": "افْتَعَلَ",
            "name_en": "Form VIII - Reflexive",
            "pattern": "ifta'ala",
            "meaning": "Reflexive or self-beneficial",
            "example": "اكْتَتَبَ (iktataba) - he registered himself"
        },
        "form_ix": {
            "name_ar": "افْعَلَّ",
            "name_en": "Form IX - Colors/Defects",
            "pattern": "if'alla",
            "meaning": "Colors and physical defects",
            "example": "احْمَرَّ (iḥmarra) - it became red"
        },
        "form_x": {
            "name_ar": "اسْتَفْعَلَ",
            "name_en": "Form X - Seeking",
            "pattern": "istaf'ala",
            "meaning": "Seeking or asking for action",
            "example": "اسْتَكْتَبَ (istaktaba) - he asked to write"
        }
    },
    
    # ===== COMPREHENSIVE ROOT DATABASE =====
    "roots": {
        # ===== HIGH-FREQUENCY ROOTS (100+ occurrences) =====
        
        # Root: Allah - The Divine Name
        "ا ل هـ": {
            "root": "ا ل هـ",
            "letters": ["ا", "ل", "هـ"],
            "meaning_en": "God, deity, the One worthy of worship",
            "meaning_ar": "إله، معبود، الله",
            "category": "divine_names",
            "frequency": 2699,
            "derived_forms": {
                "الله": {
                    "form": "proper noun",
                    "pos": "noun",
                    "meaning_en": "Allah, God",
                    "meaning_ar": "الله",
                    "grammar_notes": "Proper name of the One God in Islam"
                },
                "لله": {
                    "form": "li-llah",
                    "pos": "prep + noun",
                    "meaning_en": "to/for Allah",
                    "meaning_ar": "لله",
                    "grammar_notes": "Preposition 'li' + Allah"
                },
                "إله": {
                    "form": "noun",
                    "pos": "noun",
                    "meaning_en": "deity, god",
                    "meaning_ar": "إله",
                    "grammar_notes": "Generic term for deity"
                },
                "آلهة": {
                    "form": "plural",
                    "pos": "noun",
                    "meaning_en": "gods, deities",
                    "meaning_ar": "آلهة",
                    "grammar_notes": "Plural of ilah"
                }
            }
        },
        
        # Root: Rabb - Lord
        "ر ب ب": {
            "root": "ر ب ب",
            "letters": ["ر", "ب", "ب"],
            "meaning_en": "to be lord, master, to nurture, to raise",
            "meaning_ar": "رب، سيد، مربي",
            "category": "divine_names",
            "frequency": 980,
            "derived_forms": {
                "رب": {
                    "form": "noun",
                    "pos": "noun",
                    "meaning_en": "Lord, Master, Sustainer",
                    "meaning_ar": "رب",
                    "grammar_notes": "One of the Names of Allah"
                },
                "ربكم": {
                    "form": "noun + pronoun",
                    "pos": "noun",
                    "meaning_en": "your Lord",
                    "meaning_ar": "ربكم"
                },
                "ربي": {
                    "form": "noun + pronoun",
                    "pos": "noun",
                    "meaning_en": "my Lord",
                    "meaning_ar": "ربي"
                },
                "ربنا": {
                    "form": "noun + pronoun",
                    "pos": "noun",
                    "meaning_en": "our Lord",
                    "meaning_ar": "ربنا"
                },
                "رب العالمين": {
                    "form": "phrase",
                    "pos": "phrase",
                    "meaning_en": "Lord of the Worlds",
                    "meaning_ar": "رب العالمين"
                }
            }
        },
        
        # Root: Hamd - Praise
        "ح م د": {
            "root": "ح م د",
            "letters": ["ح", "م", "د"],
            "meaning_en": "to praise, to commend, to laud",
            "meaning_ar": "حمد، ثناء، مدح",
            "category": "worship",
            "frequency": 38,
            "derived_forms": {
                "حمد": {
                    "form": "masdar",
                    "pos": "noun",
                    "meaning_en": "praise",
                    "meaning_ar": "حمد"
                },
                "الحمد": {
                    "form": "definite masdar",
                    "pos": "noun",
                    "meaning_en": "the praise",
                    "meaning_ar": "الحمد"
                },
                "حميد": {
                    "form": "ism fa'il",
                    "pos": "adj",
                    "meaning_en": "Praiseworthy",
                    "meaning_ar": "حميد",
                    "grammar_notes": "Name of Allah - Al-Hamid"
                },
                "محمد": {
                    "form": "passive participle",
                    "pos": "name",
                    "meaning_en": "Muhammad (the praised one)",
                    "meaning_ar": "محمد"
                },
                "احمد": {
                    "form": "elative",
                    "pos": "name",
                    "meaning_en": "Ahmad (most praised)",
                    "meaning_ar": "أحمد"
                }
            }
        },
        
        # Root: Rahman/Rahim - Mercy
        "ر ح م": {
            "root": "ر ح م",
            "letters": ["ر", "ح", "م"],
            "meaning_en": "to have mercy, to show compassion",
            "meaning_ar": "رحمة، شفقة",
            "category": "divine_attributes",
            "frequency": 339,
            "derived_forms": {
                "رحمن": {
                    "form": "intensive ism fa'il",
                    "pos": "adj",
                    "meaning_en": "Most Merciful, All-Merciful",
                    "meaning_ar": "رحمن",
                    "grammar_notes": "Name of Allah - Al-Rahman"
                },
                "رحيم": {
                    "form": "ism fa'il",
                    "pos": "adj",
                    "meaning_en": "Ever-Merciful, Bestower of Mercy",
                    "meaning_ar": "رحيم",
                    "grammar_notes": "Name of Allah - Al-Rahim"
                },
                "رحمة": {
                    "form": "masdar",
                    "pos": "noun",
                    "meaning_en": "mercy",
                    "meaning_ar": "رحمة"
                },
                "راحم": {
                    "form": "ism fa'il",
                    "pos": "adj",
                    "meaning_en": "merciful",
                    "meaning_ar": "راحم"
                },
                "مرحوم": {
                    "form": "ism maf'ul",
                    "pos": "adj",
                    "meaning_en": "shown mercy",
                    "meaning_ar": "مرحوم"
                },
                "أرحام": {
                    "form": "plural",
                    "pos": "noun",
                    "meaning_en": "wombs, kinship ties",
                    "meaning_ar": "أرحام"
                }
            }
        },
        
        # Root: Iman - Faith
        "ء م ن": {
            "root": "ء م ن",
            "letters": ["ء", "م", "ن"],
            "meaning_en": "to be secure, to believe, to trust",
            "meaning_ar": "أمن، إيمان، تصديق",
            "category": "faith",
            "frequency": 879,
            "derived_forms": {
                "آمن": {
                    "form": "form IV madi",
                    "pos": "verb",
                    "meaning_en": "he believed",
                    "meaning_ar": "آمن"
                },
                "يؤمن": {
                    "form": "form IV mudari'",
                    "pos": "verb",
                    "meaning_en": "he believes",
                    "meaning_ar": "يؤمن"
                },
                "مؤمن": {
                    "form": "ism fa'il",
                    "pos": "noun",
                    "meaning_en": "believer",
                    "meaning_ar": "مؤمن"
                },
                "إيمان": {
                    "form": "masdar",
                    "pos": "noun",
                    "meaning_en": "faith, belief",
                    "meaning_ar": "إيمان"
                },
                "أمان": {
                    "form": "masdar",
                    "pos": "noun",
                    "meaning_en": "security, safety",
                    "meaning_ar": "أمان"
                },
                "آمنين": {
                    "form": "plural",
                    "pos": "adj",
                    "meaning_en": "secure, safe",
                    "meaning_ar": "آمنين"
                }
            }
        },
        
        # Root: Ilm - Knowledge
        "ع ل م": {
            "root": "ع ل م",
            "letters": ["ع", "ل", "م"],
            "meaning_en": "to know, to have knowledge",
            "meaning_ar": "علم، معرفة",
            "category": "knowledge",
            "frequency": 854,
            "derived_forms": {
                "علم": {
                    "form": "masdar/noun",
                    "pos": "noun",
                    "meaning_en": "knowledge",
                    "meaning_ar": "علم"
                },
                "عليم": {
                    "form": "intensive ism fa'il",
                    "pos": "adj",
                    "meaning_en": "All-Knowing",
                    "meaning_ar": "عليم",
                    "grammar_notes": "Name of Allah - Al-Alim"
                },
                "يعلم": {
                    "form": "mudari'",
                    "pos": "verb",
                    "meaning_en": "he knows",
                    "meaning_ar": "يعلم"
                },
                "عالم": {
                    "form": "ism fa'il",
                    "pos": "noun",
                    "meaning_en": "knower, scholar, world",
                    "meaning_ar": "عالم"
                },
                "عالمين": {
                    "form": "plural",
                    "pos": "noun",
                    "meaning_en": "worlds, universes",
                    "meaning_ar": "عالمين"
                },
                "معلم": {
                    "form": "ism fa'il (form II)",
                    "pos": "noun",
                    "meaning_en": "teacher",
                    "meaning_ar": "معلم"
                }
            }
        },
        
        # Root: Khalaqa - Creation
        "خ ل ق": {
            "root": "خ ل ق",
            "letters": ["خ", "ل", "ق"],
            "meaning_en": "to create, to make, to determine",
            "meaning_ar": "خلق، إبداع، تقدير",
            "category": "creation",
            "frequency": 261,
            "derived_forms": {
                "خلق": {
                    "form": "madi",
                    "pos": "verb",
                    "meaning_en": "he created",
                    "meaning_ar": "خلق"
                },
                "يخلق": {
                    "form": "mudari'",
                    "pos": "verb",
                    "meaning_en": "he creates",
                    "meaning_ar": "يخلق"
                },
                "خالق": {
                    "form": "ism fa'il",
                    "pos": "noun",
                    "meaning_en": "Creator",
                    "meaning_ar": "خالق",
                    "grammar_notes": "Name of Allah - Al-Khaliq"
                },
                "مخلوق": {
                    "form": "ism maf'ul",
                    "pos": "noun",
                    "meaning_en": "created being, creature",
                    "meaning_ar": "مخلوق"
                },
                "خلق": {
                    "form": "masdar",
                    "pos": "noun",
                    "meaning_en": "creation, nature",
                    "meaning_ar": "خلق"
                },
                "خليقة": {
                    "form": "noun",
                    "pos": "noun",
                    "meaning_en": "creation, creatures",
                    "meaning_ar": "خليقة"
                }
            }
        },
        
        # Root: Qawl - Speech
        "ق و ل": {
            "root": "ق و ل",
            "letters": ["ق", "و", "ل"],
            "meaning_en": "to say, to speak",
            "meaning_ar": "قول، كلام",
            "category": "communication",
            "frequency": 1722,
            "derived_forms": {
                "قال": {
                    "form": "madi",
                    "pos": "verb",
                    "meaning_en": "he said",
                    "meaning_ar": "قال"
                },
                "يقول": {
                    "form": "mudari'",
                    "pos": "verb",
                    "meaning_en": "he says",
                    "meaning_ar": "يقول"
                },
                "قول": {
                    "form": "masdar",
                    "pos": "noun",
                    "meaning_en": "saying, statement",
                    "meaning_ar": "قول"
                },
                "أقوال": {
                    "form": "plural",
                    "pos": "noun",
                    "meaning_en": "sayings, statements",
                    "meaning_ar": "أقوال"
                },
                "قائل": {
                    "form": "ism fa'il",
                    "pos": "noun",
                    "meaning_en": "speaker, sayer",
                    "meaning_ar": "قائل"
                },
                "مقول": {
                    "form": "ism maf'ul",
                    "pos": "noun",
                    "meaning_en": "what is said",
                    "meaning_ar": "مقول"
                }
            }
        },
        
        # Root: Salat - Prayer
        "ص ل و": {
            "root": "ص ل و",
            "letters": ["ص", "ل", "و"],
            "meaning_en": "to pray, to bless, to supplicate",
            "meaning_ar": "صلاة، دعاء، بركة",
            "category": "worship",
            "frequency": 99,
            "derived_forms": {
                "صلاة": {
                    "form": "masdar",
                    "pos": "noun",
                    "meaning_en": "prayer, blessing",
                    "meaning_ar": "صلاة"
                },
                "صلى": {
                    "form": "madi",
                    "pos": "verb",
                    "meaning_en": "he prayed",
                    "meaning_ar": "صلى"
                },
                "يصلي": {
                    "form": "mudari'",
                    "pos": "verb",
                    "meaning_en": "he prays",
                    "meaning_ar": "يصلي"
                },
                "مصلى": {
                    "form": "ism zaman/makan",
                    "pos": "noun",
                    "meaning_en": "place of prayer",
                    "meaning_ar": "مصلى"
                },
                "صلوات": {
                    "form": "plural",
                    "pos": "noun",
                    "meaning_en": "prayers, blessings",
                    "meaning_ar": "صلوات"
                }
            }
        },
        
        # Root: Qalb - Heart
        "ق ل ب": {
            "root": "ق ل ب",
            "letters": ["ق", "ل", "ب"],
            "meaning_en": "to turn, to change; heart",
            "meaning_ar": "قلب، تحول",
            "category": "spiritual",
            "frequency": 168,
            "derived_forms": {
                "قلب": {
                    "form": "noun",
                    "pos": "noun",
                    "meaning_en": "heart",
                    "meaning_ar": "قلب"
                },
                "قلوب": {
                    "form": "plural",
                    "pos": "noun",
                    "meaning_en": "hearts",
                    "meaning_ar": "قلوب"
                },
                "انقلب": {
                    "form": "form VII",
                    "pos": "verb",
                    "meaning_en": "to turn back, to return",
                    "meaning_ar": "انقلب"
                },
                "تقلب": {
                    "form": "form V",
                    "pos": "verb",
                    "meaning_en": "to change, to vary",
                    "meaning_ar": "تقلب"
                }
            }
        },
        
        # Root: Huda - Guidance
        "هـ د ي": {
            "root": "هـ د ي",
            "letters": ["هـ", "د", "ي"],
            "meaning_en": "to guide, to lead aright",
            "meaning_ar": "هداية، إرشاد",
            "category": "guidance",
            "frequency": 316,
            "derived_forms": {
                "هدى": {
                    "form": "masdar",
                    "pos": "noun",
                    "meaning_en": "guidance",
                    "meaning_ar": "هدى"
                },
                "هاد": {
                    "form": "ism fa'il",
                    "pos": "noun",
                    "meaning_en": "guide",
                    "meaning_ar": "هاد"
                },
                "يهدي": {
                    "form": "mudari'",
                    "pos": "verb",
                    "meaning_en": "he guides",
                    "meaning_ar": "يهدي"
                },
                "مهتدي": {
                    "form": "ism fa'il (form VIII)",
                    "pos": "adj",
                    "meaning_en": "guided one",
                    "meaning_ar": "مهتدي"
                },
                "هدانا": {
                    "form": "madi + pronoun",
                    "pos": "verb",
                    "meaning_en": "He guided us",
                    "meaning_ar": "هدانا"
                }
            }
        },
        
        # Root: Abd - Worship
        "ع ب د": {
            "root": "ع ب د",
            "letters": ["ع", "ب", "د"],
            "meaning_en": "to worship, to serve, to be a slave",
            "meaning_ar": "عبادة، خدمة، عبد",
            "category": "worship",
            "frequency": 275,
            "derived_forms": {
                "عبد": {
                    "form": "noun",
                    "pos": "noun",
                    "meaning_en": "servant, slave, worshiper",
                    "meaning_ar": "عبد"
                },
                "عباد": {
                    "form": "plural",
                    "pos": "noun",
                    "meaning_en": "servants, worshipers",
                    "meaning_ar": "عباد"
                },
                "عبادة": {
                    "form": "masdar",
                    "pos": "noun",
                    "meaning_en": "worship",
                    "meaning_ar": "عبادة"
                },
                "عابد": {
                    "form": "ism fa'il",
                    "pos": "noun",
                    "meaning_en": "worshiper",
                    "meaning_ar": "عابد"
                },
                "نعبد": {
                    "form": "mudari' + pronoun",
                    "pos": "verb",
                    "meaning_en": "we worship",
                    "meaning_ar": "نعبد"
                },
                "معبود": {
                    "form": "ism maf'ul",
                    "pos": "noun",
                    "meaning_en": "worshiped",
                    "meaning_ar": "معبود"
                }
            }
        },
        
        # Root: Kitab - Writing/Book
        "ك ت ب": {
            "root": "ك ت ب",
            "letters": ["ك", "ت", "ب"],
            "meaning_en": "to write, to prescribe",
            "meaning_ar": "كتابة، كتاب، فرض",
            "category": "writing",
            "frequency": 319,
            "derived_forms": {
                "كتاب": {
                    "form": "noun",
                    "pos": "noun",
                    "meaning_en": "book, scripture",
                    "meaning_ar": "كتاب"
                },
                "كتب": {
                    "form": "madi",
                    "pos": "verb",
                    "meaning_en": "he wrote",
                    "meaning_ar": "كتب"
                },
                "يكتب": {
                    "form": "mudari'",
                    "pos": "verb",
                    "meaning_en": "he writes",
                    "meaning_ar": "يكتب"
                },
                "كاتب": {
                    "form": "ism fa'il",
                    "pos": "noun",
                    "meaning_en": "writer, scribe",
                    "meaning_ar": "كاتب"
                },
                "مكتوب": {
                    "form": "ism maf'ul",
                    "pos": "adj",
                    "meaning_en": "written, prescribed",
                    "meaning_ar": "مكتوب"
                },
                "كتب": {
                    "form": "plural",
                    "pos": "noun",
                    "meaning_en": "books",
                    "meaning_ar": "كتب"
                }
            }
        },
        
        # Root: Ghufraan - Forgiveness
        "غ ف ر": {
            "root": "غ ف ر",
            "letters": ["غ", "ف", "ر"],
            "meaning_en": "to forgive, to cover, to protect",
            "meaning_ar": "مغفرة، عفو، ستر",
            "category": "forgiveness",
            "frequency": 234,
            "derived_forms": {
                "غفر": {
                    "form": "madi",
                    "pos": "verb",
                    "meaning_en": "he forgave",
                    "meaning_ar": "غفر"
                },
                "يغفر": {
                    "form": "mudari'",
                    "pos": "verb",
                    "meaning_en": "he forgives",
                    "meaning_ar": "يغفر"
                },
                "غفور": {
                    "form": "intensive ism fa'il",
                    "pos": "adj",
                    "meaning_en": "Most Forgiving",
                    "meaning_ar": "غفور",
                    "grammar_notes": "Name of Allah - Al-Ghafur"
                },
                "غفار": {
                    "form": "intensive ism fa'il",
                    "pos": "adj",
                    "meaning_en": "Oft-Forgiving",
                    "meaning_ar": "غفار",
                    "grammar_notes": "Name of Allah - Al-Ghaffar"
                },
                "مغفرة": {
                    "form": "masdar",
                    "pos": "noun",
                    "meaning_en": "forgiveness",
                    "meaning_ar": "مغفرة"
                },
                "استغفر": {
                    "form": "form X",
                    "pos": "verb",
                    "meaning_en": "he sought forgiveness",
                    "meaning_ar": "استغفر"
                }
            }
        },
        
        # Root: Nas - People
        "ن و س": {
            "root": "ن و س",
            "letters": ["ن", "و", "س"],
            "meaning_en": "to be human, people",
            "meaning_ar": "ناس، إنس",
            "category": "humanity",
            "frequency": 241,
            "derived_forms": {
                "ناس": {
                    "form": "noun",
                    "pos": "noun",
                    "meaning_en": "people, mankind",
                    "meaning_ar": "ناس"
                },
                "الناس": {
                    "form": "definite noun",
                    "pos": "noun",
                    "meaning_en": "the people, mankind",
                    "meaning_ar": "الناس"
                },
                "أناس": {
                    "form": "plural",
                    "pos": "noun",
                    "meaning_en": "people",
                    "meaning_ar": "أناس"
                }
            }
        },
        
        # Root: Samawat - Heavens
        "س م و": {
            "root": "س م و",
            "letters": ["س", "م", "و"],
            "meaning_en": "to be high, heaven, sky",
            "meaning_ar": "سماء، علو",
            "category": "cosmology",
            "frequency": 310,
            "derived_forms": {
                "سماء": {
                    "form": "noun",
                    "pos": "noun",
                    "meaning_en": "heaven, sky",
                    "meaning_ar": "سماء"
                },
                "سماوات": {
                    "form": "plural",
                    "pos": "noun",
                    "meaning_en": "heavens, skies",
                    "meaning_ar": "سماوات"
                },
                "السماء": {
                    "form": "definite noun",
                    "pos": "noun",
                    "meaning_en": "the heaven, the sky",
                    "meaning_ar": "السماء"
                },
                "سموي": {
                    "form": "nisba",
                    "pos": "adj",
                    "meaning_en": "heavenly, celestial",
                    "meaning_ar": "سموي"
                }
            }
        },
        
        # Root: Ardh - Earth
        "أ ر ض": {
            "root": "أ ر ض",
            "letters": ["أ", "ر", "ض"],
            "meaning_en": "earth, land, ground",
            "meaning_ar": "أرض، بلاد",
            "category": "cosmology",
            "frequency": 461,
            "derived_forms": {
                "أرض": {
                    "form": "noun",
                    "pos": "noun",
                    "meaning_en": "earth, land",
                    "meaning_ar": "أرض"
                },
                "الأرض": {
                    "form": "definite noun",
                    "pos": "noun",
                    "meaning_en": "the earth",
                    "meaning_ar": "الأرض"
                },
                "أرضين": {
                    "form": "plural",
                    "pos": "noun",
                    "meaning_en": "earths, lands",
                    "meaning_ar": "أرضين"
                }
            }
        },
        
        # Root: Jannah - Paradise
        "ج ن ن": {
            "root": "ج ن ن",
            "letters": ["ج", "ن", "ن"],
            "meaning_en": "to cover, to hide; garden, paradise",
            "meaning_ar": "جنة، غطاء، جنان",
            "category": "paradise",
            "frequency": 147,
            "derived_forms": {
                "جنة": {
                    "form": "noun",
                    "pos": "noun",
                    "meaning_en": "paradise, garden",
                    "meaning_ar": "جنة"
                },
                "جنات": {
                    "form": "plural",
                    "pos": "noun",
                    "meaning_en": "gardens, paradises",
                    "meaning_ar": "جنات"
                },
                "الجنة": {
                    "form": "definite noun",
                    "pos": "noun",
                    "meaning_en": "Paradise, the Garden",
                    "meaning_ar": "الجنة"
                },
                "جنان": {
                    "form": "plural",
                    "pos": "noun",
                    "meaning_en": "gardens, hearts",
                    "meaning_ar": "جنان"
                }
            }
        },
        
        # Root: Nar - Fire
        "ن و ر": {
            "root": "ن و ر",
            "letters": ["ن", "و", "ر"],
            "meaning_en": "fire, light",
            "meaning_ar": "نار، نور",
            "category": "elements",
            "frequency": 145,
            "derived_forms": {
                "نار": {
                    "form": "noun",
                    "pos": "noun",
                    "meaning_en": "fire",
                    "meaning_ar": "نار"
                },
                "النار": {
                    "form": "definite noun",
                    "pos": "noun",
                    "meaning_en": "the Fire (Hell)",
                    "meaning_ar": "النار"
                },
                "نور": {
                    "form": "noun",
                    "pos": "noun",
                    "meaning_en": "light",
                    "meaning_ar": "نور"
                },
                "نيران": {
                    "form": "plural",
                    "pos": "noun",
                    "meaning_en": "fires",
                    "meaning_ar": "نيران"
                }
            }
        },
        
        # Root: Yawm - Day
        "ي و م": {
            "root": "ي و م",
            "letters": ["ي", "و", "م"],
            "meaning_en": "day",
            "meaning_ar": "يوم، نهار",
            "category": "time",
            "frequency": 475,
            "derived_forms": {
                "يوم": {
                    "form": "noun",
                    "pos": "noun",
                    "meaning_en": "day",
                    "meaning_ar": "يوم"
                },
                "اليوم": {
                    "form": "definite noun",
                    "pos": "noun",
                    "meaning_en": "the day, today",
                    "meaning_ar": "اليوم"
                },
                "يومئذ": {
                    "form": "compound",
                    "pos": "noun",
                    "meaning_en": "on that day",
                    "meaning_ar": "يومئذ"
                },
                "أيام": {
                    "form": "plural",
                    "pos": "noun",
                    "meaning_en": "days",
                    "meaning_ar": "أيام"
                }
            }
        },
        
        # Root: Qiyamah - Resurrection
        "ق و م": {
            "root": "ق و م",
            "letters": ["ق", "و", "م"],
            "meaning_en": "to stand, to rise; people",
            "meaning_ar": "قيام، قوم",
            "category": "resurrection",
            "frequency": 560,
            "derived_forms": {
                "قام": {
                    "form": "madi",
                    "pos": "verb",
                    "meaning_en": "he stood",
                    "meaning_ar": "قام"
                },
                "يقوم": {
                    "form": "mudari'",
                    "pos": "verb",
                    "meaning_en": "he stands",
                    "meaning_ar": "يقوم"
                },
                "قيام": {
                    "form": "masdar",
                    "pos": "noun",
                    "meaning_en": "standing",
                    "meaning_ar": "قيام"
                },
                "قيامة": {
                    "form": "noun",
                    "pos": "noun",
                    "meaning_en": "Resurrection",
                    "meaning_ar": "قيامة"
                },
                "قوم": {
                    "form": "noun",
                    "pos": "noun",
                    "meaning_en": "people, nation",
                    "meaning_ar": "قوم"
                },
                "مستقيم": {
                    "form": "ism fa'il (form X)",
                    "pos": "adj",
                    "meaning_en": "straight, upright",
                    "meaning_ar": "مستقيم"
                }
            }
        },
        
        # Root: Shukr - Gratitude
        "ش ك ر": {
            "root": "ش ك ر",
            "letters": ["ش", "ك", "ر"],
            "meaning_en": "to be grateful, to thank",
            "meaning_ar": "شكر، امتنان",
            "category": "gratitude",
            "frequency": 75,
            "derived_forms": {
                "شكر": {
                    "form": "masdar",
                    "pos": "noun",
                    "meaning_en": "gratitude, thanks",
                    "meaning_ar": "شكر"
                },
                "شاكر": {
                    "form": "ism fa'il",
                    "pos": "adj",
                    "meaning_en": "grateful",
                    "meaning_ar": "شاكر"
                },
                "شكور": {
                    "form": "intensive ism fa'il",
                    "pos": "adj",
                    "meaning_en": "Most Grateful/Appreciative",
                    "meaning_ar": "شكور",
                    "grammar_notes": "Name of Allah - Al-Shakur"
                },
                "اشكر": {
                    "form": "form IV",
                    "pos": "verb",
                    "meaning_en": "be grateful",
                    "meaning_ar": "اشكر"
                }
            }
        },
        
        # Root: Sabr - Patience
        "ص ب ر": {
            "root": "ص ب ر",
            "letters": ["ص", "ب", "ر"],
            "meaning_en": "to be patient, to persevere",
            "meaning_ar": "صبر، احتمال",
            "category": "patience",
            "frequency": 103,
            "derived_forms": {
                "صبر": {
                    "form": "masdar",
                    "pos": "noun",
                    "meaning_en": "patience",
                    "meaning_ar": "صبر"
                },
                "صابر": {
                    "form": "ism fa'il",
                    "pos": "adj",
                    "meaning_en": "patient",
                    "meaning_ar": "صابر"
                },
                "صابرون": {
                    "form": "plural",
                    "pos": "adj",
                    "meaning_en": "patient ones",
                    "meaning_ar": "صابرون"
                },
                "اصبر": {
                    "form": "form IV",
                    "pos": "verb",
                    "meaning_en": "be patient",
                    "meaning_ar": "اصبر"
                }
            }
        },
        
        # Root: Taqwa - God-consciousness
        "و ق ي": {
            "root": "و ق ي",
            "letters": ["و", "ق", "ي"],
            "meaning_en": "to protect, to be God-conscious",
            "meaning_ar": "وقاية، تقوى",
            "category": "spiritual",
            "frequency": 258,
            "derived_forms": {
                "تقوى": {
                    "form": "masdar (form V)",
                    "pos": "noun",
                    "meaning_en": "God-consciousness, piety",
                    "meaning_ar": "تقوى"
                },
                "متقين": {
                    "form": "ism fa'il (form V)",
                    "pos": "adj",
                    "meaning_en": "God-conscious ones",
                    "meaning_ar": "متقين"
                },
                "اتقوا": {
                    "form": "form V command",
                    "pos": "verb",
                    "meaning_en": "be God-conscious",
                    "meaning_ar": "اتقوا"
                },
                "وقاية": {
                    "form": "masdar",
                    "pos": "noun",
                    "meaning_en": "protection",
                    "meaning_ar": "وقاية"
                }
            }
        },
    }
}


# ============================================================================
# SEMANTIC FIELDS DATABASE
# Based on Lisan al-Arab and classical Arabic lexicography
# ============================================================================

SEMANTIC_FIELDS = {
    # ===== DIVINE NAMES AND ATTRIBUTES =====
    "divine_names": {
        "field_id": "divine_names",
        "name_ar": "أسماء الله الحسنى",
        "name_en": "Divine Names and Attributes",
        "description": "The Beautiful Names of Allah and His divine attributes",
        "roots": ["ا ل هـ", "ر ب ب", "ر ح م", "ع ل م", "ق د ر", "ع ز ز", "ح ك م", "س م ع", "ب ص ر"],
        "words": [
            {"word": "الله", "meaning": "Allah - The One God"},
            {"word": "الرحمن", "meaning": "The Most Merciful"},
            {"word": "الرحيم", "meaning": "The Ever-Merciful"},
            {"word": "الملك", "meaning": "The King"},
            {"word": "القدوس", "meaning": "The Holy"},
            {"word": "السلام", "meaning": "The Source of Peace"},
            {"word": "المؤمن", "meaning": "The Faithful"},
            {"word": "المهيمن", "meaning": "The Guardian"},
            {"word": "العزيز", "meaning": "The Mighty"},
            {"word": "الجبار", "meaning": "The Compeller"},
            {"word": "المتكبر", "meaning": "The Supreme"},
            {"word": "الخالق", "meaning": "The Creator"},
            {"word": "البارئ", "meaning": "The Evolver"},
            {"word": "المصور", "meaning": "The Fashioner"},
            {"word": "الغفار", "meaning": "The Forgiver"},
            {"word": "القهار", "meaning": "The Subduer"},
            {"word": "الوهاب", "meaning": "The Bestower"},
            {"word": "الرزاق", "meaning": "The Provider"},
            {"word": "الفتاح", "meaning": "The Opener"},
            {"word": "العليم", "meaning": "The All-Knowing"},
            {"word": "القابض", "meaning": "The Constrictor"},
            {"word": "الباسط", "meaning": "The Expander"},
            {"word": "الخافض", "meaning": "The Abaser"},
            {"word": "الرافع", "meaning": "The Exalter"},
            {"word": "المعز", "meaning": "The Honorer"},
            {"word": "المذل", "meaning": "The Humiliator"},
            {"word": "السميع", "meaning": "The All-Hearing"},
            {"word": "البصير", "meaning": "The All-Seeing"},
            {"word": "الحكم", "meaning": "The Judge"},
            {"word": "العدل", "meaning": "The Just"},
            {"word": "اللطيف", "meaning": "The Subtle"},
            {"word": "الخبير", "meaning": "The Aware"},
            {"word": "الحليم", "meaning": "The Forbearing"},
            {"word": "العظيم", "meaning": "The Great"},
            {"word": "الغفور", "meaning": "The Forgiving"},
            {"word": "الشكور", "meaning": "The Appreciative"},
            {"word": "العلي", "meaning": "The Most High"},
            {"word": "الكبير", "meaning": "The Greatest"},
            {"word": "الحفيظ", "meaning": "The Preserver"},
            {"word": "المقيت", "meaning": "The Nourisher"},
            {"word": "الحسيب", "meaning": "The Reckoner"},
            {"word": "الجليل", "meaning": "The Majestic"},
            {"word": "الكريم", "meaning": "The Generous"},
            {"word": "الرقيب", "meaning": "The Watchful"},
            {"word": "المجيب", "meaning": "The Responsive"},
            {"word": "الواسع", "meaning": "The Vast"},
            {"word": "الحكيم", "meaning": "The Wise"},
            {"word": "الودود", "meaning": "The Loving"},
            {"word": "المجيد", "meaning": "The Glorious"},
            {"word": "الباعث", "meaning": "The Resurrector"},
            {"word": "الشهيد", "meaning": "The Witness"},
            {"word": "الحق", "meaning": "The Truth"},
            {"word": "الوكيل", "meaning": "The Trustee"},
            {"word": "القوي", "meaning": "The Strong"},
            {"word": "المتين", "meaning": "The Firm"},
            {"word": "الولي", "meaning": "The Friend"},
            {"word": "الحميد", "meaning": "The Praiseworthy"},
            {"word": "المحصي", "meaning": "The Appraiser"},
            {"word": "المبدئ", "meaning": "The Originator"},
            {"word": "المعيد", "meaning": "The Restorer"},
            {"word": "المحيي", "meaning": "The Giver of Life"},
            {"word": "المميت", "meaning": "The Taker of Life"},
            {"word": "الحي", "meaning": "The Living"},
            {"word": "القيوم", "meaning": "The Self-Subsisting"},
            {"word": "الواجد", "meaning": "The Finder"},
            {"word": "الماجد", "meaning": "The Noble"},
            {"word": "الواحد", "meaning": "The One"},
            {"word": "الصمد", "meaning": "The Eternal"},
            {"word": "القادر", "meaning": "The Able"},
            {"word": "المقتدر", "meaning": "The Powerful"},
            {"word": "المقدم", "meaning": "The Expediter"},
            {"word": "المؤخر", "meaning": "The Delayer"},
            {"word": "الأول", "meaning": "The First"},
            {"word": "الآخر", "meaning": "The Last"},
            {"word": "الظاهر", "meaning": "The Manifest"},
            {"word": "الباطن", "meaning": "The Hidden"},
            {"word": "الوالي", "meaning": "The Governor"},
            {"word": "المتعالي", "meaning": "The Exalted"},
            {"word": "البر", "meaning": "The Source of Goodness"},
            {"word": "التواب", "meaning": "The Acceptor of Repentance"},
            {"word": "المنتقم", "meaning": "The Avenger"},
            {"word": "العفو", "meaning": "The Pardoner"},
            {"word": "الرؤوف", "meaning": "The Compassionate"},
            {"word": "مالك الملك", "meaning": "Owner of Sovereignty"},
            {"word": "ذو الجلال والإكرام", "meaning": "Lord of Majesty and Bounty"},
            {"word": "المقسط", "meaning": "The Equitable"},
            {"word": "الجامع", "meaning": "The Gatherer"},
            {"word": "الغني", "meaning": "The Rich"},
            {"word": "المغني", "meaning": "The Enricher"},
            {"word": "المانع", "meaning": "The Preventer"},
            {"word": "الضار", "meaning": "The Distresser"},
            {"word": "النافع", "meaning": "The Propitious"},
            {"word": "النور", "meaning": "The Light"},
            {"word": "الهادي", "meaning": "The Guide"},
            {"word": "البديع", "meaning": "The Incomparable"},
            {"word": "الباقي", "meaning": "The Everlasting"},
            {"word": "الوارث", "meaning": "The Inheritor"},
            {"word": "الرشيد", "meaning": "The Guide to the Right Path"},
            {"word": "الصبور", "meaning": "The Patient"},
        ],
        "quranic_occurrences": 2699,
        "related_fields": ["worship", "faith", "guidance"]
    },
    
    # ===== FAITH AND BELIEF =====
    "faith": {
        "field_id": "faith",
        "name_ar": "الإيمان والتوحيد",
        "name_en": "Faith and Monotheism",
        "description": "Words related to belief, faith, and Islamic monotheism (Tawhid)",
        "roots": ["ء م ن", "ك ف ر", "ش ر ك", "ت و ح د", "ص د ق"],
        "words": [
            {"word": "إيمان", "meaning": "faith, belief"},
            {"word": "مؤمن", "meaning": "believer"},
            {"word": "توحيد", "meaning": "monotheism"},
            {"word": "كفر", "meaning": "disbelief"},
            {"word": "كافر", "meaning": "disbeliever"},
            {"word": "شرك", "meaning": "polytheism"},
            {"word": "مشرك", "meaning": "polytheist"},
            {"word": "صدق", "meaning": "truthfulness"},
            {"word": "صادق", "meaning": "truthful"},
            {"word": "يقين", "meaning": "certainty"},
        ],
        "quranic_occurrences": 879,
        "related_fields": ["divine_names", "guidance", "worship"]
    },
    
    # ===== WORSHIP AND DEVOTION =====
    "worship": {
        "field_id": "worship",
        "name_ar": "العبادة والطاعة",
        "name_en": "Worship and Devotion",
        "description": "Words related to worship, prayer, and devotion to Allah",
        "roots": ["ع ب د", "ص ل و", "ز ك و", "ص و م", "ح ج ج", "ج هـ د"],
        "words": [
            {"word": "عبادة", "meaning": "worship"},
            {"word": "عبد", "meaning": "servant, worshiper"},
            {"word": "صلاة", "meaning": "prayer"},
            {"word": "زكاة", "meaning": "charity, alms"},
            {"word": "صيام", "meaning": "fasting"},
            {"word": "حج", "meaning": "pilgrimage"},
            {"word": "جهاد", "meaning": "striving"},
            {"word": "سجود", "meaning": "prostration"},
            {"word": "ركوع", "meaning": "bowing"},
            {"word": "دعاء", "meaning": "supplication"},
        ],
        "quranic_occurrences": 450,
        "related_fields": ["divine_names", "faith", "purification"]
    },
    
    # ===== GUIDANCE AND TRUTH =====
    "guidance": {
        "field_id": "guidance",
        "name_ar": "الهداية والحق",
        "name_en": "Guidance and Truth",
        "description": "Words related to divine guidance, the straight path, and truth",
        "roots": ["هـ د ي", "ض ل ل", "ح ق ق", "ص ر ط", "ط ر ق"],
        "words": [
            {"word": "هدى", "meaning": "guidance"},
            {"word": "هاد", "meaning": "guide"},
            {"word": "مهتدي", "meaning": "guided one"},
            {"word": "ضلال", "meaning": "error, misguidance"},
            {"word": "ضال", "meaning": "astray"},
            {"word": "حق", "meaning": "truth"},
            {"word": "صراط", "meaning": "path"},
            {"word": "مستقيم", "meaning": "straight"},
            {"word": "طريق", "meaning": "way"},
            {"word": "سبيل", "meaning": "path, way"},
        ],
        "quranic_occurrences": 450,
        "related_fields": ["faith", "divine_names", "knowledge"]
    },
    
    # ===== MERCY AND FORGIVENESS =====
    "mercy_forgiveness": {
        "field_id": "mercy_forgiveness",
        "name_ar": "الرحمة والمغفرة",
        "name_en": "Mercy and Forgiveness",
        "description": "Words related to Allah's mercy, forgiveness, and pardon",
        "roots": ["ر ح م", "غ ف ر", "ع ف و", "ت و ب"],
        "words": [
            {"word": "رحمة", "meaning": "mercy"},
            {"word": "رحمن", "meaning": "Most Merciful"},
            {"word": "رحيم", "meaning": "Ever-Merciful"},
            {"word": "مغفرة", "meaning": "forgiveness"},
            {"word": "غفور", "meaning": "Most Forgiving"},
            {"word": "عفو", "meaning": "pardon"},
            {"word": "توبة", "meaning": "repentance"},
            {"word": "تواب", "meaning": "Accepting of repentance"},
        ],
        "quranic_occurrences": 600,
        "related_fields": ["divine_names", "faith", "spiritual_states"]
    },
    
    # ===== KNOWLEDGE AND WISDOM =====
    "knowledge": {
        "field_id": "knowledge",
        "name_ar": "العلم والحكمة",
        "name_en": "Knowledge and Wisdom",
        "description": "Words related to knowledge, understanding, and wisdom",
        "roots": ["ع ل م", "ح ك م", "ف ق ه", "د ر ي", "ب ص ر"],
        "words": [
            {"word": "علم", "meaning": "knowledge"},
            {"word": "عليم", "meaning": "All-Knowing"},
            {"word": "حكمة", "meaning": "wisdom"},
            {"word": "حكيم", "meaning": "All-Wise"},
            {"word": "فقه", "meaning": "understanding"},
            {"word": "فقيه", "meaning": "jurist"},
            {"word": "بصيرة", "meaning": "insight"},
            {"word": "بصير", "meaning": "All-Seeing, insightful"},
        ],
        "quranic_occurrences": 854,
        "related_fields": ["divine_names", "guidance", "judgment"]
    },
    
    # ===== CREATION AND COSMOLOGY =====
    "creation_cosmology": {
        "field_id": "creation_cosmology",
        "name_ar": "الخلق والكون",
        "name_en": "Creation and Cosmology",
        "description": "Words related to creation, heavens, earth, and the universe",
        "roots": ["خ ل ق", "س م و", "أ ر ض", "ب ر ء", "ف ط ر"],
        "words": [
            {"word": "خلق", "meaning": "creation"},
            {"word": "خالق", "meaning": "Creator"},
            {"word": "مخلوق", "meaning": "created being"},
            {"word": "سماء", "meaning": "heaven, sky"},
            {"word": "سماوات", "meaning": "heavens"},
            {"word": "أرض", "meaning": "earth"},
            {"word": "برية", "meaning": "creation"},
            {"word": "فاطر", "meaning": "Originator"},
        ],
        "quranic_occurrences": 800,
        "related_fields": ["divine_names", "nature", "life"]
    },
    
    # ===== PARADISE AND HELL =====
    "paradise_hell": {
        "field_id": "paradise_hell",
        "name_ar": "الجنة والنار",
        "name_en": "Paradise and Hell",
        "description": "Words related to the Hereafter, Paradise, and Hell",
        "roots": ["ج ن ن", "ن و ر", "ج ح م", "س ع ر", "ف ر د و س"],
        "words": [
            {"word": "جنة", "meaning": "paradise, garden"},
            {"word": "جنات", "meaning": "gardens of Paradise"},
            {"word": "فردوس", "meaning": "Firdaws (highest Paradise)"},
            {"word": "نار", "meaning": "fire, Hell"},
            {"word": "جهنم", "meaning": "Jahannam (Hell)"},
            {"word": "جحيم", "meaning": "blazing fire"},
            {"word": "سعير", "meaning": "blaze"},
            {"word": "حور", "meaning": "houris of Paradise"},
            {"word": "ولدان", "meaning": "youths of Paradise"},
            {"word": "أنهار", "meaning": "rivers"},
        ],
        "quranic_occurrences": 300,
        "related_fields": ["resurrection", "judgment", "reward_punishment"]
    },
    
    # ===== RESURRECTION AND HEREAFTER =====
    "resurrection": {
        "field_id": "resurrection",
        "name_ar": "البعث والقيامة",
        "name_en": "Resurrection and Hereafter",
        "description": "Words related to the Day of Judgment and resurrection",
        "roots": ["ق و م", "ب ع ث", "ن ش ر", "ح ش ر", "ي و م"],
        "words": [
            {"word": "قيامة", "meaning": "Resurrection"},
            {"word": "يوم القيامة", "meaning": "Day of Resurrection"},
            {"word": "بعث", "meaning": "resurrection, sending"},
            {"word": "نشر", "meaning": "revival"},
            {"word": "حشر", "meaning": "gathering"},
            {"word": "يوم الدين", "meaning": "Day of Judgment"},
            {"word": "ساعة", "meaning": "the Hour"},
            {"word": "آخرة", "meaning": "Hereafter"},
        ],
        "quranic_occurrences": 400,
        "related_fields": ["paradise_hell", "judgment", "death"]
    },
    
    # ===== HEART AND SOUL =====
    "heart_soul": {
        "field_id": "heart_soul",
        "name_ar": "القلب والروح",
        "name_en": "Heart and Soul",
        "description": "Words related to the heart, soul, and inner self",
        "roots": ["ق ل ب", "ر و ح", "ن ف س", "ف ؤ د", "ص د ر"],
        "words": [
            {"word": "قلب", "meaning": "heart"},
            {"word": "قلوب", "meaning": "hearts"},
            {"word": "روح", "meaning": "spirit, soul"},
            {"word": "نفس", "meaning": "soul, self"},
            {"word": "فؤاد", "meaning": "heart, inner self"},
            {"word": "صدر", "meaning": "chest, heart"},
            {"word": "أفئدة", "meaning": "hearts"},
            {"word": "أرواح", "meaning": "spirits"},
        ],
        "quranic_occurrences": 450,
        "related_fields": ["spiritual_states", "faith", "knowledge"]
    },
    
    # ===== SPIRITUAL STATES =====
    "spiritual_states": {
        "field_id": "spiritual_states",
        "name_ar": "الأحوال الروحية",
        "name_en": "Spiritual States",
        "description": "Words related to spiritual conditions and states of the soul",
        "roots": ["خ و ف", "ح ب ب", "ر ج ا", "ي ء س", "ط م ئ ن", "ص ب ر"],
        "words": [
            {"word": "خوف", "meaning": "fear"},
            {"word": "خشية", "meaning": "awe, fear of Allah"},
            {"word": "حب", "meaning": "love"},
            {"word": "رجاء", "meaning": "hope"},
            {"word": "يأس", "meaning": "despair"},
            {"word": "طمأنينة", "meaning": "tranquility"},
            {"word": "صبر", "meaning": "patience"},
            {"word": "سكينة", "meaning": "peace, serenity"},
            {"word": "خشوع", "meaning": "humility"},
            {"word": "تضرع", "meaning": "supplication"},
        ],
        "quranic_occurrences": 350,
        "related_fields": ["heart_soul", "worship", "faith"]
    },
    
    # ===== PROPHETS AND MESSENGERS =====
    "prophets_messengers": {
        "field_id": "prophets_messengers",
        "name_ar": "الأنبياء والرسل",
        "name_en": "Prophets and Messengers",
        "description": "Words related to prophets, messengers, and divine revelation",
        "roots": ["ر س ل", "ن ب أ", "و ح ي", "ك ت ب", "ن ز ل"],
        "words": [
            {"word": "نبي", "meaning": "prophet"},
            {"word": "أنبياء", "meaning": "prophets"},
            {"word": "رسول", "meaning": "messenger"},
            {"word": "رسل", "meaning": "messengers"},
            {"word": "وحي", "meaning": "revelation"},
            {"word": "كتاب", "meaning": "book, scripture"},
            {"word": "كتب", "meaning": "books"},
            {"word": "تنزيل", "meaning": "revelation"},
            {"word": "ذكر", "meaning": "reminder, Quran"},
        ],
        "quranic_occurrences": 500,
        "related_fields": ["revelation", "divine_names", "guidance"]
    },
    
    # ===== LAW AND JUDGMENT =====
    "law_judgment": {
        "field_id": "law_judgment",
        "name_ar": "الشريعة والحكم",
        "name_en": "Law and Judgment",
        "description": "Words related to Islamic law, judgment, and justice",
        "roots": ["ح ك م", "ق ض ي", "ع د ل", "ق س ط", "ش ر ع"],
        "words": [
            {"word": "حكم", "meaning": "judgment, ruling"},
            {"word": "حاكم", "meaning": "judge"},
            {"word": "قضاء", "meaning": "judgment, decree"},
            {"word": "قاضي", "meaning": "judge"},
            {"word": "عدل", "meaning": "justice"},
            {"word": "عادل", "meaning": "just"},
            {"word": "قسط", "meaning": "equity"},
            {"word": "شريعة", "meaning": "Islamic law"},
            {"word": "فريضة", "meaning": "obligation"},
            {"word": "حدود", "meaning": "limits, prescribed punishments"},
        ],
        "quranic_occurrences": 350,
        "related_fields": ["knowledge", "divine_names", "worship"]
    },
    
    # ===== TIME AND ETERNITY =====
    "time_eternity": {
        "field_id": "time_eternity",
        "name_ar": "الزمن والأبد",
        "name_en": "Time and Eternity",
        "description": "Words related to time, eternity, and temporal concepts",
        "roots": ["ي و م", "ل ي ل", "ن هـ ر", "أ ب د", "خ ل د", "د هـ ر"],
        "words": [
            {"word": "يوم", "meaning": "day"},
            {"word": "أيام", "meaning": "days"},
            {"word": "ليل", "meaning": "night"},
            {"word": "نهار", "meaning": "daytime"},
            {"word": "أبد", "meaning": "eternity"},
            {"word": "أبدي", "meaning": "eternal"},
            {"word": "خلود", "meaning": "eternity, permanence"},
            {"word": "ساعة", "meaning": "hour, moment"},
            {"word": "حين", "meaning": "time, moment"},
            {"word": "أمد", "meaning": "term, period"},
        ],
        "quranic_occurrences": 600,
        "related_fields": ["resurrection", "creation_cosmology"]
    },
    
    # ===== NATURE AND ELEMENTS =====
    "nature_elements": {
        "field_id": "nature_elements",
        "name_ar": "الطبيعة والعناصر",
        "name_en": "Nature and Elements",
        "description": "Words related to natural phenomena and elements",
        "roots": ["م اء", "ن و ر", "ظ ل م", "ر ي ح", "ب ح ر", "ج ب ل"],
        "words": [
            {"word": "ماء", "meaning": "water"},
            {"word": "نور", "meaning": "light"},
            {"word": "ظلام", "meaning": "darkness"},
            {"word": "ريح", "meaning": "wind"},
            {"word": "بحر", "meaning": "sea"},
            {"word": "جبل", "meaning": "mountain"},
            {"word": "شمس", "meaning": "sun"},
            {"word": "قمر", "meaning": "moon"},
            {"word": "نجوم", "meaning": "stars"},
            {"word": "سحاب", "meaning": "clouds"},
        ],
        "quranic_occurrences": 400,
        "related_fields": ["creation_cosmology", "divine_names"]
    },
    
    # ===== HUMAN RELATIONS =====
    "human_relations": {
        "field_id": "human_relations",
        "name_ar": "العلاقات الإنسانية",
        "name_en": "Human Relations",
        "description": "Words related to family, society, and human relationships",
        "roots": ["أ هـ ل", "ب ي ت", "ق و م", "أ س ر", "ن س ل"],
        "words": [
            {"word": "أهل", "meaning": "family, people"},
            {"word": "بيت", "meaning": "house"},
            {"word": "قوم", "meaning": "people, nation"},
            {"word": "أسرة", "meaning": "family"},
            {"word": "والدان", "meaning": "parents"},
            {"word": "أولاد", "meaning": "children"},
            {"word": "زوج", "meaning": "spouse"},
            {"word": "أقارب", "meaning": "relatives"},
            {"word": "جيران", "meaning": "neighbors"},
            {"word": "أصدقاء", "meaning": "friends"},
        ],
        "quranic_occurrences": 500,
        "related_fields": ["social_ethics", "law_judgment"]
    },
    
    # ===== SOCIAL ETHICS =====
    "social_ethics": {
        "field_id": "social_ethics",
        "name_ar": "الأخلاق الاجتماعية",
        "name_en": "Social Ethics",
        "description": "Words related to moral conduct and social behavior",
        "roots": ["ب ر ر", "إ ح س ن", "ص ل ح", "ف س د", "ظ ل م"],
        "words": [
            {"word": "بر", "meaning": "righteousness"},
            {"word": "إحسان", "meaning": "excellence, kindness"},
            {"word": "صلاح", "meaning": "righteousness"},
            {"word": "فساد", "meaning": "corruption"},
            {"word": "ظلم", "meaning": "injustice"},
            {"word": "عدل", "meaning": "justice"},
            {"word": "صدق", "meaning": "truthfulness"},
            {"word": "أمانة", "meaning": "trustworthiness"},
            {"word": "وفاء", "meaning": "fulfillment"},
            {"word": "عفاف", "meaning": "chastity"},
        ],
        "quranic_occurrences": 400,
        "related_fields": ["law_judgment", "faith", "spiritual_states"]
    },
}


def generate_morphology_and_semantic():
    """Generate morphological database and semantic fields."""
    print("=" * 70)
    print("Morphological Database and Semantic Fields Generator")
    print("=" * 70)
    
    # Create output directory
    output_dir = Path(__file__).parent.parent / "data" / "comprehensive"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate Morphological Database
    print("\nGenerating Morphological Database...")
    morph_output = {
        "metadata": {
            "generated_at": datetime.now().isoformat(),
            "title": "Comprehensive Arabic Morphological Database",
            "description": "Root-based morphological analysis with derivation rules",
            "total_roots": len(MORPHOLOGICAL_DATABASE["roots"]),
            "sources": [
                "Classical Arabic Morphology (Sarf)",
                "Quranic Arabic Corpus",
                "Traditional Arabic Grammatical Tradition"
            ]
        },
        **MORPHOLOGICAL_DATABASE
    }
    
    morph_path = output_dir / "complete_morphological_database.json"
    with open(morph_path, 'w', encoding='utf-8') as f:
        json.dump(morph_output, f, ensure_ascii=False, indent=2)
    print(f"  Saved: {morph_path}")
    print(f"  Total roots: {len(MORPHOLOGICAL_DATABASE['roots'])}")
    print(f"  Derivation forms: {len(MORPHOLOGICAL_DATABASE['derivation_rules'])}")
    
    # Generate Semantic Fields
    print("\nGenerating Semantic Field Dataset...")
    semantic_output = {
        "metadata": {
            "generated_at": datetime.now().isoformat(),
            "title": "Semantic Field Dataset",
            "description": "Semantic categorization based on Lisan al-Arab and classical Arabic lexicography",
            "total_fields": len(SEMANTIC_FIELDS),
            "sources": [
                "Lisan al-Arab by Ibn Manzur",
                "Al-Qamus al-Muhit by Al-Fayruzabadi",
                "Taj al-Arus by Al-Zabidi"
            ]
        },
        "semantic_fields": SEMANTIC_FIELDS,
        "root_to_field_mapping": {}
    }
    
    # Create reverse mapping
    for field_id, field_data in SEMANTIC_FIELDS.items():
        for root in field_data.get("roots", []):
            if root not in semantic_output["root_to_field_mapping"]:
                semantic_output["root_to_field_mapping"][root] = []
            semantic_output["root_to_field_mapping"][root].append(field_id)
    
    semantic_path = output_dir / "complete_semantic_fields.json"
    with open(semantic_path, 'w', encoding='utf-8') as f:
        json.dump(semantic_output, f, ensure_ascii=False, indent=2)
    print(f"  Saved: {semantic_path}")
    print(f"  Total semantic fields: {len(SEMANTIC_FIELDS)}")
    
    # Print summary
    print("\n" + "=" * 70)
    print("GENERATION COMPLETE")
    print("=" * 70)
    print(f"Morphological Database: {morph_path}")
    print(f"  - Roots: {len(MORPHOLOGICAL_DATABASE['roots'])}")
    print(f"  - Derivation forms: {len(MORPHOLOGICAL_DATABASE['derivation_rules'])}")
    print(f"\nSemantic Fields: {semantic_path}")
    print(f"  - Fields: {len(SEMANTIC_FIELDS)}")
    print(f"  - Root mappings: {len(semantic_output['root_to_field_mapping'])}")
    print("=" * 70)


if __name__ == "__main__":
    generate_morphology_and_semantic()
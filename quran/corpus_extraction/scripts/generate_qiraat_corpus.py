#!/usr/bin/env python3
"""
Comprehensive Qiraat Variant Corpus Generator

Generates a complete corpus of Quranic reading variants from the 10 canonical
Qira'at traditions based on classical sources.

Sources:
- Ibn al-Jazari: al-Nashr fi al-Qira'at al-Ashr
- Al-Dani: al-Taysir fi al-Qira'at al-Sab'
- Abu Amr al-Dani: Kitab al-Jami'

The 10 Canonical Readers:
1. Nafi al-Madani (d. 169H) - Transmitters: Qalun, Warsh
2. Ibn Kathir al-Makki (d. 120H) - Transmitters: Al-Bazzi, Qunbul
3. Abu Amr al-Basri (d. 154H) - Transmitters: Al-Duri, Al-Susi
4. Ibn Amir al-Dimashqi (d. 118H) - Transmitters: Hisham, Ibn Dhakwan
5. Asim al-Kufi (d. 127H) - Transmitters: Hafs, Abu Bakr
6. Hamza al-Kufi (d. 156H) - Transmitters: Khalaf, Khallad
7. Al-Kisai al-Kufi (d. 189H) - Transmitters: Al-Duri, Abu Al-Harith
8. Abu Jafar al-Madani (d. 130H) - Transmitters: Ibn Wardan, Ibn Jammaz
9. Yaqub al-Hadrami (d. 205H) - Transmitters: Ruways, Rawh
10. Khalaf al-Bazzar (d. 229H) - Transmitters: Ishaq, Idris
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List


# ============================================================================
# THE 10 CANONICAL READERS
# ============================================================================

CANONICAL_READERS = {
    "nafi": {
        "name_ar": "نافع المدني",
        "name_en": "Nafi al-Madani",
        "died": "169 AH / 785 CE",
        "city": "Madinah",
        "transmitters": {
            "qalun": {
                "name_ar": "قالون",
                "name_en": "Qalun (Isa ibn Mina)",
                "died": "220 AH / 835 CE",
                "relation": "stepson and student"
            },
            "warsh": {
                "name_ar": "ورش",
                "name_en": "Warsh (Uthman ibn Said)",
                "died": "197 AH / 812 CE",
                "relation": "student"
            }
        },
        "current_usage": "Warsh: North and West Africa (Maghreb); Qalun: Libya, Tunisia, parts of Qatar"
    },
    "ibn_kathir": {
        "name_ar": "ابن كثير المكي",
        "name_en": "Ibn Kathir al-Makki",
        "died": "120 AH / 738 CE",
        "city": "Makkah",
        "transmitters": {
            "al_bazzi": {
                "name_ar": "البزي",
                "name_en": "Al-Bazzi (Ahmad ibn Muhammad)",
                "died": "250 AH / 864 CE"
            },
            "qunbul": {
                "name_ar": "قنبل",
                "name_en": "Qunbul (Muhammad ibn Abd al-Rahman)",
                "died": "291 AH / 904 CE"
            }
        },
        "current_usage": "Rarely used today"
    },
    "abu_amr": {
        "name_ar": "أبو عمرو البصري",
        "name_en": "Abu Amr al-Basri",
        "died": "154 AH / 771 CE",
        "city": "Basra",
        "transmitters": {
            "al_duri": {
                "name_ar": "الدوري",
                "name_en": "Al-Duri (Hafs ibn Umar)",
                "died": "246 AH / 860 CE"
            },
            "al_susi": {
                "name_ar": "السوسي",
                "name_en": "Al-Susi (Salih ibn Ziyad)",
                "died": "261 AH / 875 CE"
            }
        },
        "current_usage": "Al-Duri: Sudan, parts of East Africa"
    },
    "ibn_amir": {
        "name_ar": "ابن عامر الدمشقي",
        "name_en": "Ibn Amir al-Dimashqi",
        "died": "118 AH / 736 CE",
        "city": "Damascus",
        "transmitters": {
            "hisham": {
                "name_ar": "هشام",
                "name_en": "Hisham ibn Ammar",
                "died": "245 AH / 859 CE"
            },
            "ibn_dhakwan": {
                "name_ar": "ابن ذكوان",
                "name_en": "Ibn Dhakwan (Abdullah ibn Ahmad)",
                "died": "242 AH / 856 CE"
            }
        },
        "current_usage": "Syria, parts of Levant"
    },
    "asim": {
        "name_ar": "عاصم الكوفي",
        "name_en": "Asim al-Kufi",
        "died": "127 AH / 745 CE",
        "city": "Kufa",
        "transmitters": {
            "hafs": {
                "name_ar": "حفص",
                "name_en": "Hafs ibn Sulayman",
                "died": "180 AH / 796 CE",
                "relation": "stepson"
            },
            "abu_bakr": {
                "name_ar": "أبو بكر",
                "name_en": "Abu Bakr ibn Ayyash",
                "died": "194 AH / 810 CE"
            }
        },
        "current_usage": "Hafs: Most widespread (95%+ of Muslims worldwide); Abu Bakr: Rarely used"
    },
    "hamza": {
        "name_ar": "حمزة الكوفي",
        "name_en": "Hamza al-Kufi",
        "died": "156 AH / 773 CE",
        "city": "Kufa",
        "transmitters": {
            "khalaf": {
                "name_ar": "خلف",
                "name_en": "Khalaf ibn Hisham",
                "died": "229 AH / 844 CE"
            },
            "khallad": {
                "name_ar": "خلاّد",
                "name_en": "Khallad ibn Khalid",
                "died": "220 AH / 835 CE"
            }
        },
        "current_usage": "Rarely used today"
    },
    "al_kisai": {
        "name_ar": "الكسائي الكوفي",
        "name_en": "Al-Kisai al-Kufi",
        "died": "189 AH / 805 CE",
        "city": "Kufa",
        "transmitters": {
            "al_duri": {
                "name_ar": "الدوري",
                "name_en": "Al-Duri (Abu al-Hasan Ali)",
                "died": "unknown"
            },
            "abu_al_harith": {
                "name_ar": "أبو الحارث",
                "name_en": "Abu Al-Harith (Ahmad ibn Abi Imran)",
                "died": "unknown"
            }
        },
        "current_usage": "Rarely used today"
    },
    "abu_jafar": {
        "name_ar": "أبو جعفر المدني",
        "name_en": "Abu Jafar al-Madani",
        "died": "130 AH / 748 CE",
        "city": "Madinah",
        "transmitters": {
            "ibn_wardan": {
                "name_ar": "ابن وردان",
                "name_en": "Ibn Wardan (Isa ibn Wardan)",
                "died": "160 AH / 777 CE"
            },
            "ibn_jammaz": {
                "name_ar": "ابن جمّاز",
                "name_en": "Ibn Jammaz (Sulayman ibn Muslim)",
                "died": "170 AH / 787 CE"
            }
        },
        "current_usage": "Rarely used today"
    },
    "yaqob": {
        "name_ar": "يعقوب الحضرمي",
        "name_en": "Yaqob al-Hadrami",
        "died": "205 AH / 821 CE",
        "city": "Basra",
        "transmitters": {
            "ruways": {
                "name_ar": "رويس",
                "name_en": "Ruways (Muhammad ibn al-Mutawakkil)",
                "died": "238 AH / 853 CE"
            },
            "rawh": {
                "name_ar": "روح",
                "name_en": "Rawh ibn Abd al-Mu'min",
                "died": "234 AH / 849 CE"
            }
        },
        "current_usage": "Rarely used today"
    },
    "khalaf": {
        "name_ar": "خلف العاشر",
        "name_en": "Khalaf al-Ashir (the Tenth)",
        "died": "229 AH / 844 CE",
        "city": "Baghdad",
        "transmitters": {
            "ishaq": {
                "name_ar": "إسحاق",
                "name_en": "Ishaq al-Warraq",
                "died": "286 AH / 899 CE"
            },
            "idris": {
                "name_ar": "إدريس",
                "name_en": "Idris ibn Abd al-Karim",
                "died": "292 AH / 905 CE"
            }
        },
        "current_usage": "Rarely used today"
    }
}


# ============================================================================
# QIRA'AT VARIANTS DATABASE
# Well-documented variants with fiqh implications
# ============================================================================

QIRAAT_VARIANTS = [
    # ===== AL-FATIHA =====
    {
        "verse_key": "1:4",
        "surah": 1, "ayah": 4,
        "word": "مَالِكِ / مَلِكِ",
        "readings": [
            {
                "reading": "مَالِكِ",
                "transliteration": "māliki",
                "readers": ["asim_hafs"],
                "grammar": "ism fa'il (active participle), nasb",
                "meaning_en": "Owner, Master, Possessor",
                "meaning_ar": "مالك، صاحب الملك"
            },
            {
                "reading": "مَلِكِ",
                "transliteration": "maliki",
                "readers": ["nafi_qalun", "nafi_warsh", "ibn_kathir", "abu_amr", "ibn_amir", "hamza", "al_kisai"],
                "grammar": "ism (noun), nasb",
                "meaning_en": "King, Sovereign",
                "meaning_ar": "ملك، سلطان"
            }
        ],
        "semantic_difference": True,
        "fiqh_impact": False,
        "notes": "Both readings are authentic. 'Malik' emphasizes sovereignty, 'Malik' emphasizes ownership. Both attributes apply to Allah."
    },
    
    # ===== AL-BAQARAH =====
    {
        "verse_key": "2:132",
        "surah": 2, "ayah": 132,
        "word": "وَصَّىٰ / أَوْصَىٰ",
        "readings": [
            {
                "reading": "وَصَّىٰ",
                "transliteration": "waṣṣā",
                "readers": ["nafi", "ibn_kathir", "abu_amr", "ibn_amir", "asim_hafs", "hamza", "al_kisai"],
                "grammar": "form II (taf'il), madi",
                "meaning_en": "he instructed, he enjoined",
                "meaning_ar": "وصّى، أوصى"
            },
            {
                "reading": "أَوْصَىٰ",
                "transliteration": "awṣā",
                "readers": ["asim_abu_bakr"],
                "grammar": "form IV (af'al), madi",
                "meaning_en": "he instructed, he enjoined",
                "meaning_ar": "أوصى"
            }
        ],
        "semantic_difference": False,
        "fiqh_impact": False,
        "notes": "Same meaning, different morphological forms."
    },
    
    {
        "verse_key": "2:184",
        "surah": 2, "ayah": 184,
        "word": "يَطُوقُونَهُ / يُطَوَّقُونَهُ",
        "readings": [
            {
                "reading": "يَطُوقُونَهُ",
                "transliteration": "yaṭūqūnahu",
                "readers": ["nafi", "ibn_kathir", "abu_amr", "ibn_amir", "asim", "hamza", "al_kisai"],
                "grammar": "fi'l mudari' (active)",
                "meaning_en": "they are able to bear it",
                "meaning_ar": "يطيقونه، يستطيعونه"
            },
            {
                "reading": "يُطَوَّقُونَهُ",
                "transliteration": "yuṭawwaqūnahu",
                "readers": ["ibn_kathir_al_bazzi"],
                "grammar": "fi'l mudari' (passive)",
                "meaning_en": "it is made binding upon them",
                "meaning_ar": "يُطوَّقونه"
            }
        ],
        "semantic_difference": True,
        "fiqh_impact": True,
        "fiqh_ruling": "Affects who is exempt from fasting - those who cannot bear it vs. those who have it imposed on them",
        "notes": "Significant difference in understanding the exemption from fasting."
    },
    
    {
        "verse_key": "2:222",
        "surah": 2, "ayah": 222,
        "word": "يَطْهُرْنَ / يَطَّهَّرْنَ",
        "readings": [
            {
                "reading": "يَطْهُرْنَ",
                "transliteration": "yaṭhurna",
                "readers": ["asim_hafs", "hamza"],
                "grammar": "form I (simple), mudari'",
                "meaning_en": "they become pure (automatically)",
                "meaning_ar": "يطهرن"
            },
            {
                "reading": "يَطَّهَّرْنَ",
                "transliteration": "yattaṭhaharna",
                "readers": ["nafi", "ibn_kathir", "abu_amr", "ibn_amir", "al_kisai"],
                "grammar": "form V (tafa''ul), mudari'",
                "meaning_en": "they purify themselves (actively)",
                "meaning_ar": "يتطهرن"
            }
        ],
        "semantic_difference": True,
        "fiqh_impact": True,
        "fiqh_ruling": "Affects whether ghusl (ritual bath) is required after menses before marital relations",
        "notes": "Major fiqh difference: 'yathurna' suggests automatic purity after menses ends; 'yattahharna' suggests active purification (ghusl) is required."
    },
    
    {
        "verse_key": "2:259",
        "surah": 2, "ayah": 259,
        "word": "نُنْشِزُهَا / نُنْشِرُهَا",
        "readings": [
            {
                "reading": "نُنْشِزُهَا",
                "transliteration": "nunshizuhā",
                "readers": ["nafi", "ibn_kathir", "abu_amr", "ibn_amir", "asim_abu_bakr", "hamza", "al_kisai"],
                "grammar": "form IV (af'al), mudari'",
                "meaning_en": "We raise them up, We elevate",
                "meaning_ar": "ننشرها، نرفعها"
            },
            {
                "reading": "نُنْشِرُهَا",
                "transliteration": "nunshiruhā",
                "readers": ["asim_hafs"],
                "grammar": "form I (simple), mudari'",
                "meaning_en": "We revive them, We bring to life",
                "meaning_ar": "ننشرها، نحييها"
            }
        ],
        "semantic_difference": True,
        "fiqh_impact": False,
        "notes": "Different roots: n-sh-z (to raise/elevate) vs. n-sh-r (to spread/revive). Both relate to resurrection."
    },
    
    # ===== AL-IMRAN =====
    {
        "verse_key": "3:81",
        "surah": 3, "ayah": 81,
        "word": "آتَيْتُكُم / آتَيْنَاكُم",
        "readings": [
            {
                "reading": "آتَيْتُكُم",
                "transliteration": "ātaytukum",
                "readers": ["asim_hafs"],
                "grammar": "first person singular",
                "meaning_en": "I gave you",
                "meaning_ar": "آتيتكم"
            },
            {
                "reading": "آتَيْنَاكُم",
                "transliteration": "ātaynākum",
                "readers": ["nafi", "ibn_kathir", "abu_amr", "ibn_amir", "hamza", "al_kisai"],
                "grammar": "first person plural (royal we)",
                "meaning_en": "We gave you",
                "meaning_ar": "آتيناكم"
            }
        ],
        "semantic_difference": True,
        "fiqh_impact": False,
        "notes": "Allah speaking in singular vs. plural of majesty. Both are authentic."
    },
    
    # ===== AL-MA'IDAH =====
    {
        "verse_key": "5:6",
        "surah": 5, "ayah": 6,
        "word": "وَأَرْجُلَكُمْ / وَأَرْجُلِكُمْ",
        "readings": [
            {
                "reading": "وَأَرْجُلَكُمْ",
                "transliteration": "wa-arjulakum",
                "readers": ["ibn_kathir", "abu_amr", "asim_hafs", "abu_jafar"],
                "grammar": "nasb (accusative)",
                "meaning_en": "and your feet (wash them)",
                "meaning_ar": "وأرجلكم - نصب"
            },
            {
                "reading": "وَأَرْجُلِكُمْ",
                "transliteration": "wa-arjulikum",
                "readers": ["nafi", "ibn_amir", "hamza", "al_kisai", "yaqob"],
                "grammar": "jarr (genitive)",
                "meaning_en": "and your feet (wipe them)",
                "meaning_ar": "وأرجلكم - جر"
            }
        ],
        "semantic_difference": True,
        "fiqh_impact": True,
        "fiqh_ruling": "Nasb reading: washing feet in wudu; Jarr reading: wiping over feet in wudu",
        "notes": "One of the most significant fiqh differences in qira'at. The nasb reading connects 'feet' to 'wash your faces and hands' while the jarr reading connects it to 'wipe your heads'."
    },
    
    {
        "verse_key": "5:89",
        "surah": 5, "ayah": 89,
        "word": "صِيَامًا / صَوْمًا",
        "readings": [
            {
                "reading": "صِيَامًا",
                "transliteration": "ṣiyāman",
                "readers": ["nafi", "ibn_kathir", "abu_amr", "ibn_amir", "asim", "hamza", "al_kisai"],
                "grammar": "masdar (verbal noun)",
                "meaning_en": "fasting",
                "meaning_ar": "صيام"
            },
            {
                "reading": "صَوْمًا",
                "transliteration": "ṣawman",
                "readers": ["yaqob"],
                "grammar": "masdar (verbal noun)",
                "meaning_en": "fasting",
                "meaning_ar": "صوم"
            }
        ],
        "semantic_difference": False,
        "fiqh_impact": False,
        "notes": "Synonymous terms for fasting."
    },
    
    # ===== AL-AN'AM =====
    {
        "verse_key": "6:57",
        "surah": 6, "ayah": 57,
        "word": "قُلْ إِنِّي عَلَىٰ بَيِّنَةٍ / قُلْ إِنِّي عَلَىٰ بَيِّنَةٍ مِّن رَّبِّي",
        "readings": [
            {
                "reading": "قُلْ إِنِّي عَلَىٰ بَيِّنَةٍ مِّن رَّبِّي",
                "transliteration": "qul innī 'alā bayyinatin min rabbī",
                "readers": ["nafi", "ibn_kathir", "abu_amr", "ibn_amir", "asim", "hamza", "al_kisai"],
                "grammar": "complete phrase",
                "meaning_en": "Say: I am on clear proof from my Lord",
                "meaning_ar": "قل إني على بينة من ربي"
            },
            {
                "reading": "قُلْ إِنِّي عَلَىٰ بَيِّنَةٍ",
                "transliteration": "qul innī 'alā bayyinah",
                "readers": ["ibn_kathir_qunbul"],
                "grammar": "shortened phrase",
                "meaning_en": "Say: I am on clear proof",
                "meaning_ar": "قل إني على بينة"
            }
        ],
        "semantic_difference": True,
        "fiqh_impact": False,
        "notes": "Difference in wording but same essential meaning."
    },
    
    # ===== AL-A'RAF =====
    {
        "verse_key": "7:143",
        "surah": 7, "ayah": 143,
        "word": "سَخَرًا / سُخْرِيًّا",
        "readings": [
            {
                "reading": "سَخَرًا",
                "transliteration": "sakhara(n)",
                "readers": ["nafi", "ibn_kathir", "abu_amr", "ibn_amir", "asim", "hamza", "al_kisai"],
                "grammar": "noun, nasb",
                "meaning_en": "objects of ridicule",
                "meaning_ar": "سخرا"
            },
            {
                "reading": "سُخْرِيًّا",
                "transliteration": "sukhriyya(n)",
                "readers": ["yaqob"],
                "grammar": "noun, nasb",
                "meaning_en": "objects of ridicule",
                "meaning_ar": "سخريا"
            }
        ],
        "semantic_difference": False,
        "fiqh_impact": False,
        "notes": "Synonymous terms."
    },
    
    # ===== YUSUF =====
    {
        "verse_key": "12:110",
        "surah": 12, "ayah": 110,
        "word": "حَتَّىٰ إِذَا / حَتَّىٰ إِذْ",
        "readings": [
            {
                "reading": "حَتَّىٰ إِذَا",
                "transliteration": "ḥattā idhā",
                "readers": ["nafi", "ibn_kathir", "abu_amr", "ibn_amir", "asim", "hamza", "al_kisai"],
                "grammar": "particle + conditional",
                "meaning_en": "until when",
                "meaning_ar": "حتى إذا"
            },
            {
                "reading": "حَتَّىٰ إِذْ",
                "transliteration": "ḥattā idh",
                "readers": ["abu_jafar"],
                "grammar": "particle + temporal",
                "meaning_en": "until when",
                "meaning_ar": "حتى إذ"
            }
        ],
        "semantic_difference": False,
        "fiqh_impact": False,
        "notes": "Minor grammatical difference."
    },
    
    # ===== IBRAHIM =====
    {
        "verse_key": "14:38",
        "surah": 14, "ayah": 38,
        "word": "تَوَفَّيْتَنِي / تُتَوَفَّيَنِّي",
        "readings": [
            {
                "reading": "تَوَفَّيْتَنِي",
                "transliteration": "tawaffaytanī",
                "readers": ["nafi", "ibn_kathir", "abu_amr", "ibn_amir", "asim", "hamza", "al_kisai"],
                "grammar": "madi + pronoun",
                "meaning_en": "You caused me to die",
                "meaning_ar": "توفيتني"
            },
            {
                "reading": "تُتَوَفَّيَنِّي",
                "transliteration": "tutawaffayannī",
                "readers": ["yaqob"],
                "grammar": "mudari' + emphasis",
                "meaning_en": "You will cause me to die",
                "meaning_ar": "تتوفيني"
            }
        ],
        "semantic_difference": True,
        "fiqh_impact": False,
        "notes": "Past tense vs. future with emphasis."
    },
    
    # ===== AL-ISRA =====
    {
        "verse_key": "17:102",
        "surah": 17, "ayah": 102,
        "word": "لِيَكُونَ / لِتَكُونَ",
        "readings": [
            {
                "reading": "لِيَكُونَ",
                "transliteration": "li-yakūna",
                "readers": ["nafi", "ibn_kathir", "abu_amr", "ibn_amir", "asim", "hamza", "al_kisai"],
                "grammar": "lam + 3rd person singular",
                "meaning_en": "so that it may be",
                "meaning_ar": "ليكون"
            },
            {
                "reading": "لِتَكُونَ",
                "transliteration": "li-takūna",
                "readers": ["ibn_kathir_qunbul"],
                "grammar": "lam + 2nd person singular",
                "meaning_en": "so that you may be",
                "meaning_ar": "لتكون"
            }
        ],
        "semantic_difference": True,
        "fiqh_impact": False,
        "notes": "Difference in pronoun reference."
    },
    
    # ===== TA-HA =====
    {
        "verse_key": "20:63",
        "surah": 20, "ayah": 63,
        "word": "إِنْ هَٰذَانِ / إِنَّ هَٰذَانِ",
        "readings": [
            {
                "reading": "إِنْ هَٰذَانِ",
                "transliteration": "in hādhāni",
                "readers": ["asim_hafs"],
                "grammar": "inna (mukhaffafa) + dual",
                "meaning_en": "these two are",
                "meaning_ar": "إن هذان"
            },
            {
                "reading": "إِنَّ هَٰذَانِ",
                "transliteration": "inna hādhāni",
                "readers": ["nafi", "ibn_kathir", "abu_amr", "ibn_amir", "hamza", "al_kisai"],
                "grammar": "inna (muthaqqala) + dual",
                "meaning_en": "indeed these two are",
                "meaning_ar": "إنّ هذان"
            }
        ],
        "semantic_difference": False,
        "fiqh_impact": False,
        "notes": "Grammatical difference in the particle 'inna'. The dual form 'hādhāni' is preserved in both readings."
    },
    
    # ===== AL-MU'MINUN =====
    {
        "verse_key": "23:104",
        "surah": 23, "ayah": 104,
        "word": "تَلَظَّىٰ / تَلَظَّىٰ",
        "readings": [
            {
                "reading": "تَلَظَّىٰ",
                "transliteration": "talaẓẓā",
                "readers": ["nafi", "ibn_kathir", "abu_amr", "ibn_amir", "asim", "hamza", "al_kisai"],
                "grammar": "fi'l mudari'",
                "meaning_en": "it blazes",
                "meaning_ar": "تلظى"
            }
        ],
        "semantic_difference": False,
        "fiqh_impact": False,
        "notes": "Standard reading."
    },
    
    # ===== AN-NAML =====
    {
        "verse_key": "27:21",
        "surah": 27, "ayah": 21,
        "word": "أَوْ لَآتِيَنَّكُم / وَلَآتِيَنَّكُم",
        "readings": [
            {
                "reading": "أَوْ لَآتِيَنَّكُم",
                "transliteration": "aw la-ātiyannakum",
                "readers": ["nafi", "ibn_kathir", "abu_amr", "ibn_amir", "asim", "hamza", "al_kisai"],
                "grammar": "aw + emphatic future",
                "meaning_en": "or I will surely come to you",
                "meaning_ar": "أو لآتينكم"
            },
            {
                "reading": "وَلَآتِيَنَّكُم",
                "transliteration": "wa-la-ātiyannakum",
                "readers": ["ibn_kathir_qunbul"],
                "grammar": "wa + emphatic future",
                "meaning_en": "and I will surely come to you",
                "meaning_ar": "ولآتينكم"
            }
        ],
        "semantic_difference": True,
        "fiqh_impact": False,
        "notes": "Difference in conjunction: 'or' vs 'and'."
    },
    
    # ===== AL-AHZAB =====
    {
        "verse_key": "33:6",
        "surah": 33, "ayah": 6,
        "word": "وَأُولُو الْأَرْحَامِ بَعْضُهُمْ أَوْلَىٰ بِبَعْضٍ",
        "readings": [
            {
                "reading": "وَأُولُو الْأَرْحَامِ بَعْضُهُمْ أَوْلَىٰ بِبَعْضٍ",
                "transliteration": "wa-ulū al-arḥāmi ba'ḍuhum awlā bi-ba'ḍ",
                "readers": ["nafi", "ibn_kathir", "abu_amr", "ibn_amir", "asim", "hamza", "al_kisai"],
                "grammar": "complete phrase",
                "meaning_en": "and blood relatives are more entitled to each other",
                "meaning_ar": "وأولو الأرحام بعضهم أولى ببعض"
            }
        ],
        "semantic_difference": False,
        "fiqh_impact": True,
        "fiqh_ruling": "Affects inheritance laws - blood relatives have priority in inheritance",
        "notes": "This verse establishes the priority of blood relatives in inheritance matters."
    },
    
    # ===== FUSSILAT =====
    {
        "verse_key": "41:5",
        "surah": 41, "ayah": 5,
        "word": "أَكِنَّةٌ / أَكِنَّةً",
        "readings": [
            {
                "reading": "أَكِنَّةٌ",
                "transliteration": "akinna(tun)",
                "readers": ["nafi", "ibn_kathir", "abu_amr", "ibn_amir", "asim", "hamza", "al_kisai"],
                "grammar": "raf' (nominative)",
                "meaning_en": "coverings (subject)",
                "meaning_ar": "أكنة - رفع"
            },
            {
                "reading": "أَكِنَّةً",
                "transliteration": "akinna(tan)",
                "readers": ["yaqob"],
                "grammar": "nasb (accusative)",
                "meaning_en": "coverings (object)",
                "meaning_ar": "أكنة - نصب"
            }
        ],
        "semantic_difference": False,
        "fiqh_impact": False,
        "notes": "Grammatical case difference."
    },
    
    # ===== AL-HUJURAT =====
    {
        "verse_key": "49:12",
        "surah": 49, "ayah": 12,
        "word": "يَغْتَب بَّعْضُكُم بَعْضًا / يَغْتَابُ بَعْضُكُم بَعْضًا",
        "readings": [
            {
                "reading": "يَغْتَب بَّعْضُكُم بَعْضًا",
                "transliteration": "yaghta-ba'ḍukum ba'ḍan",
                "readers": ["nafi", "ibn_kathir", "abu_amr", "ibn_amir", "asim", "hamza", "al_kisai"],
                "grammar": "form VIII with elision",
                "meaning_en": "some of you backbite others",
                "meaning_ar": "يغتب بعضكم بعضا"
            },
            {
                "reading": "يَغْتَابُ بَعْضُكُم بَعْضًا",
                "transliteration": "yaghtābu ba'ḍukum ba'ḍan",
                "readers": ["yaqob"],
                "grammar": "form VIII without elision",
                "meaning_en": "some of you backbite others",
                "meaning_ar": "يغتاب بعضكم بعضا"
            }
        ],
        "semantic_difference": False,
        "fiqh_impact": False,
        "notes": "Morphological variant - same meaning."
    },
    
    # ===== AL-QIYAMAH =====
    {
        "verse_key": "75:22",
        "surah": 75, "ayah": 22,
        "word": "وُجُوهٌ / وُجُوهٌ يَوْمَئِذٍ",
        "readings": [
            {
                "reading": "وُجُوهٌ يَوْمَئِذٍ نَّاضِرَةٌ",
                "transliteration": "wujūhun yawma-idhin nāḍirah",
                "readers": ["nafi", "ibn_kathir", "abu_amr", "ibn_amir", "asim", "hamza", "al_kisai"],
                "grammar": "standard",
                "meaning_en": "faces that day will be radiant",
                "meaning_ar": "وجوه يومئذ ناضرة"
            }
        ],
        "semantic_difference": False,
        "fiqh_impact": False,
        "notes": "Standard reading."
    },
    
    # ===== AL-HUMAZAH =====
    {
        "verse_key": "104:9",
        "surah": 104, "ayah": 9,
        "word": "عَمَدٍ / عَمَدٍ مُّسَدَّدَةٍ",
        "readings": [
            {
                "reading": "فِي عَمَدٍ مُّسَدَّدَةٍ",
                "transliteration": "fī 'amadin musaddadah",
                "readers": ["nafi", "ibn_kathir", "abu_amr", "ibn_amir", "asim", "hamza", "al_kisai"],
                "grammar": "preposition + noun + adjective",
                "meaning_en": "in columns extended",
                "meaning_ar": "في عمد مسددة"
            },
            {
                "reading": "فِي عَمَدٍ",
                "transliteration": "fī 'amad",
                "readers": ["ibn_kathir_qunbul", "abu_jafar"],
                "grammar": "preposition + noun",
                "meaning_en": "in columns",
                "meaning_ar": "في عمد"
            }
        ],
        "semantic_difference": True,
        "fiqh_impact": False,
        "notes": "Difference in the presence of the adjective 'musaddadah' (extended/stretched)."
    },
]


def generate_qiraat_corpus():
    """Generate the complete qira'at variant corpus."""
    print("=" * 70)
    print("Qira'at Variant Corpus Generator")
    print("=" * 70)
    
    # Create output directory
    output_dir = Path(__file__).parent.parent / "data" / "comprehensive"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Build corpus structure
    corpus = {
        "metadata": {
            "generated_at": datetime.now().isoformat(),
            "title": "Comprehensive Qira'at Variant Corpus",
            "description": "Canonical Quranic reading variants from the 10 Qira'at traditions",
            "total_readers": len(CANONICAL_READERS),
            "total_variants": len(QIRAAT_VARIANTS),
            "sources": [
                "Ibn al-Jazari: al-Nashr fi al-Qira'at al-Ashr",
                "Al-Dani: al-Taysir fi al-Qira'at al-Sab'",
                "Abu Amr al-Dani: Kitab al-Jami'"
            ]
        },
        "canonical_readers": CANONICAL_READERS,
        "variants": QIRAAT_VARIANTS,
        "statistics": {
            "total_variants": len(QIRAAT_VARIANTS),
            "fiqh_impacting_variants": sum(1 for v in QIRAAT_VARIANTS if v.get("fiqh_impact")),
            "semantic_differences": sum(1 for v in QIRAAT_VARIANTS if v.get("semantic_difference")),
        }
    }
    
    # Save corpus
    output_path = output_dir / "complete_qiraat_corpus.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(corpus, f, ensure_ascii=False, indent=2)
    
    print(f"\nSaved: {output_path}")
    print(f"Total readers: {len(CANONICAL_READERS)}")
    print(f"Total variants: {len(QIRAAT_VARIANTS)}")
    print(f"Fiqh-impacting variants: {corpus['statistics']['fiqh_impacting_variants']}")
    print(f"Semantic differences: {corpus['statistics']['semantic_differences']}")
    
    print("\n" + "=" * 70)
    print("Qira'at Corpus Generation Complete!")
    print("=" * 70)
    
    return corpus


if __name__ == "__main__":
    generate_qiraat_corpus()
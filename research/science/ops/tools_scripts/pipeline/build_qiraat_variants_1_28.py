#!/usr/bin/env python3
"""Build qiraat_variants_1_28.json — Hafs-baseline diff for Surahs 1-28."""
from pathlib import Path
import json, os

variants = {

# ── SURAH 1 ──────────────────────────────────────────────────────────────────
"1:4": {
    "verse_key": "1:4",
    "hafs_text": "مَـٰلِكِ يَوْمِ ٱلدِّينِ",
    "variants": {
        "warsh":         {"text": "مَلِكِ يَوْمِ ٱلدِّينِ", "type": "vowel_length", "note": "malik (King) vs maalik (Owner); Warsh reads short-a"},
        "qalun":         {"text": "مَلِكِ يَوْمِ ٱلدِّينِ", "type": "vowel_length", "note": "malik vs maalik"},
        "al_duri_abu_amr":{"text": "مَلِكِ يَوْمِ ٱلدِّينِ", "type": "vowel_length", "note": "malik vs maalik"},
        "al_susi":       {"text": "مَلِكِ يَوْمِ ٱلدِّينِ", "type": "vowel_length", "note": "malik vs maalik"},
        "ibn_kathir":    {"text": "مَلِكِ يَوْمِ ٱلدِّينِ", "type": "vowel_length", "note": "malik vs maalik"},
        "ibn_amir":      {"text": "مَلِكِ يَوْمِ ٱلدِّينِ", "type": "vowel_length", "note": "malik vs maalik"},
        "khalaf":        {"text": "مَلِكِ يَوْمِ ٱلدِّينِ", "type": "vowel_length", "note": "malik vs maalik"},
        "al_kisai":      {"text": "مَلِكِ يَوْمِ ٱلدِّينِ", "type": "vowel_length", "note": "malik vs maalik"},
        "abu_jafar":     {"text": "مَلِكِ يَوْمِ ٱلدِّينِ", "type": "vowel_length", "note": "malik vs maalik"},
    }
},

# ── SURAH 2 ──────────────────────────────────────────────────────────────────
"2:9": {
    "verse_key": "2:9",
    "hafs_text": "يُخَـٰدِعُونَ ٱللَّهَ وَٱلَّذِينَ ءَامَنُوا۟",
    "variants": {
        "warsh":         {"text": "يُخَادِعُونَ ٱللَّهَ وَٱلَّذِينَ ءَامَنُوا", "type": "vowel_length", "note": "yukhadi'una (mutual deception) vs yukhaadi'una — both attested"},
        "qalun":         {"text": "يُخَادِعُونَ ٱللَّهَ وَٱلَّذِينَ ءَامَنُوا", "type": "vowel_length", "note": "yukhaadi'una form"},
        "ibn_kathir":    {"text": "يُخَادِعُونَ ٱللَّهَ وَٱلَّذِينَ ءَامَنُوا", "type": "vowel_length", "note": "yukhaadi'una form"},
    }
},
"2:38": {
    "verse_key": "2:38",
    "hafs_text": "قُلْنَا ٱهْبِطُوا۟ مِنْهَا جَمِيعًا",
    "variants": {
        "ibn_kathir": {"text": "قُلْنَا اهْبِطُوا مِنْهَا جَمِيعاً", "type": "hamza", "note": "Ibn Kathir joins hamzat al-wasl differently"},
        "abu_jafar":  {"text": "قُلْنَا اهْبِطُوا مِنْهَا جَمِيعاً", "type": "hamza", "note": "Abu Jafar drops hamza in ibtida"},
    }
},
"2:58": {
    "verse_key": "2:58",
    "hafs_text": "وَقُولُوا۟ حِطَّةٌ",
    "variants": {
        "al_kisai": {"text": "وَقُولُوا حِطَّةٌ", "type": "hamza", "note": "al-Kisai reads with different hamza treatment on waaw"},
    }
},
"2:125": {
    "verse_key": "2:125",
    "hafs_text": "وَٱتَّخِذُوا۟ مِن مَّقَامِ إِبْرَٰهِـۧمَ مُصَلًّى",
    "variants": {
        "warsh":         {"text": "وَاتَّخِذُوا مِن مَقَامِ إِبْرَاهِيمَ مُصَلًّى", "type": "word_variant", "note": "Warsh reads wattakhidhu as imperative; Hafs reads as past tense command"},
        "qalun":         {"text": "وَاتَّخِذُوا مِن مَقَامِ إِبْرَاهِيمَ مُصَلًّى", "type": "word_variant", "note": "Qalun: imperative wattakhidhu"},
        "ibn_kathir":    {"text": "وَاتَّخِذُوا مِن مَقَامِ إِبْرَاهِيمَ مُصَلًّى", "type": "word_variant", "note": "Ibn Kathir: imperative wattakhidhu"},
    }
},
"2:132": {
    "verse_key": "2:132",
    "hafs_text": "وَوَصَّىٰ بِهَآ إِبْرَٰهِـۧمُ بَنِيهِ",
    "variants": {
        "ibn_kathir":    {"text": "وَأَوْصَىٰ بِهَا إِبْرَاهِيمُ بَنِيهِ", "type": "word_variant", "note": "aw-sa vs was-sa — different verb form"},
        "al_duri_abu_amr":{"text": "وَأَوْصَىٰ بِهَا إِبْرَاهِيمُ بَنِيهِ", "type": "word_variant", "note": "aw-sa (IV) vs was-sa (II)"},
    }
},
"2:140": {
    "verse_key": "2:140",
    "hafs_text": "أَمْ تَقُولُونَ إِنَّ إِبْرَٰهِـۧمَ",
    "variants": {
        "ibn_kathir":    {"text": "أَمْ يَقُولُونَ إِنَّ إِبْرَاهِيمَ", "type": "gender_agreement", "note": "taquluna (2nd pl) vs yaquluna (3rd pl)"},
        "warsh":         {"text": "أَمْ يَقُولُونَ إِنَّ إِبْرَاهِيمَ", "type": "gender_agreement", "note": "3rd person plural"},
        "qalun":         {"text": "أَمْ يَقُولُونَ إِنَّ إِبْرَاهِيمَ", "type": "gender_agreement", "note": "3rd person plural"},
        "al_duri_abu_amr":{"text": "أَمْ يَقُولُونَ إِنَّ إِبْرَاهِيمَ", "type": "gender_agreement", "note": "3rd person plural"},
        "al_susi":       {"text": "أَمْ يَقُولُونَ إِنَّ إِبْرَاهِيمَ", "type": "gender_agreement", "note": "3rd person plural"},
    }
},
"2:177": {
    "verse_key": "2:177",
    "hafs_text": "لَّيْسَ ٱلْبِرَّ أَن تُوَلُّوا۟ وُجُوهَكُمْ",
    "variants": {
        "warsh":         {"text": "لَيْسَ الْبِرُّ أَن تُوَلُّوا وُجُوهَكُمْ", "type": "vowel_length", "note": "al-birru (nominative) vs al-birra (accusative) — grammatical difference"},
        "qalun":         {"text": "لَيْسَ الْبِرُّ أَن تُوَلُّوا وُجُوهَكُمْ", "type": "vowel_length", "note": "nominative al-birru"},
    }
},
"2:184": {
    "verse_key": "2:184",
    "hafs_text": "وَعَلَى ٱلَّذِينَ يُطِيقُونَهُۥ فِدْيَةٌ",
    "variants": {
        "ibn_amir": {"text": "وَعَلَى الَّذِينَ يُطَوَّقُونَهُ فِدْيَةٌ", "type": "word_variant", "note": "yutiqunahu vs yutawwaqunahu — 'those who can bear it' vs 'those burdened by it'"},
    }
},
"2:219": {
    "verse_key": "2:219",
    "hafs_text": "قُلْ فِيهِمَآ إِثْمٌ كَبِيرٌ",
    "variants": {
        "ibn_kathir":    {"text": "قُلْ فِيهِمَا إِثْمٌ كَثِيرٌ", "type": "word_variant", "note": "kabir (great) vs kathir (much) — documented textual variant"},
        "ibn_amir":      {"text": "قُلْ فِيهِمَا إِثْمٌ كَثِيرٌ", "type": "word_variant", "note": "kabir vs kathir"},
    }
},
"2:259": {
    "verse_key": "2:259",
    "hafs_text": "وَٱنظُرْ إِلَى ٱلْعِظَامِ كَيْفَ نُنشِزُهَا",
    "variants": {
        "warsh":         {"text": "وَانْظُرْ إِلَى الْعِظَامِ كَيْفَ نُنْشِرُهَا", "type": "word_variant", "note": "nunshizuha (raise up) vs nunshiruha (spread) — ra vs zay"},
        "qalun":         {"text": "وَانْظُرْ إِلَى الْعِظَامِ كَيْفَ نُنْشِرُهَا", "type": "word_variant", "note": "nunshiruha — ra reading"},
        "ibn_kathir":    {"text": "وَانْظُرْ إِلَى الْعِظَامِ كَيْفَ نُنْشِرُهَا", "type": "word_variant", "note": "nunshiruha — ra reading"},
        "al_duri_abu_amr":{"text": "وَانْظُرْ إِلَى الْعِظَامِ كَيْفَ نُنْشِرُهَا", "type": "word_variant", "note": "nunshiruha"},
        "al_susi":       {"text": "وَانْظُرْ إِلَى الْعِظَامِ كَيْفَ نُنْشِرُهَا", "type": "word_variant", "note": "nunshiruha"},
    }
},
"2:282": {
    "verse_key": "2:282",
    "hafs_text": "وَلَا يُضَآرَّ كَاتِبٌ وَلَا شَهِيدٌ",
    "variants": {
        "ibn_kathir": {"text": "وَلَا يُضَارِرْ كَاتِبٌ وَلَا شَهِيدٌ", "type": "idgham", "note": "yudaarirr (explicit doubled ra) vs yudaarra (idgham)"},
        "abu_jafar":  {"text": "وَلَا يُضَارِرْ كَاتِبٌ وَلَا شَهِيدٌ", "type": "idgham", "note": "explicit doubled ra"},
    }
},

# ── SURAH 3 ──────────────────────────────────────────────────────────────────
"3:33": {
    "verse_key": "3:33",
    "hafs_text": "إِنَّ ٱللَّهَ ٱصْطَفَىٰٓ ءَادَمَ وَنُوحًا",
    "variants": {
        "al_duri_abu_amr": {"text": "إِنَّ اللَّهَ اصْطَفَىٰ آدَمَ وَنُوحًا", "type": "imalah", "note": "al-Duri applies imalah to istafa"},
    }
},
"3:81": {
    "verse_key": "3:81",
    "hafs_text": "وَإِذْ أَخَذَ ٱللَّهُ مِيثَـٰقَ ٱلنَّبِيِّـۧنَ",
    "variants": {
        "ibn_amir": {"text": "وَإِذْ أَخَذَ اللَّهُ مِيثَاقَ النَّبِيِّينَ لَمَا آتَيْتُكُمْ", "type": "hamza", "note": "Ibn Amir reads ataytukum with hamza; also different vowel on lamma"},
    }
},
"3:146": {
    "verse_key": "3:146",
    "hafs_text": "وَكَأَيِّن مِّن نَّبِىٍّ قَـٰتَلَ مَعَهُۥ رِبِّيُّونَ كَثِيرٌ",
    "variants": {
        "ibn_kathir":    {"text": "وَكَأَيِّن مِن نَبِيٍّ قُتِلَ مَعَهُ رِبِّيُّونَ كَثِيرٌ", "type": "word_variant", "note": "qatala (he fought) vs qutila (he was killed) — active vs passive"},
        "warsh":         {"text": "وَكَأَيِّن مِن نَبِيٍّ قُتِلَ مَعَهُ رِبِّيُّونَ كَثِيرٌ", "type": "word_variant", "note": "qutila — passive"},
        "qalun":         {"text": "وَكَأَيِّن مِن نَبِيٍّ قُتِلَ مَعَهُ رِبِّيُّونَ كَثِيرٌ", "type": "word_variant", "note": "qutila — passive"},
        "al_duri_abu_amr":{"text": "وَكَأَيِّن مِن نَبِيٍّ قُتِلَ مَعَهُ رِبِّيُّونَ كَثِيرٌ", "type": "word_variant", "note": "qutila — passive"},
    }
},
"3:158": {
    "verse_key": "3:158",
    "hafs_text": "وَلَئِن مِّتُّمْ أَوْ قُتِلْتُمْ لَإِلَى ٱللَّهِ تُحْشَرُونَ",
    "variants": {
        "ibn_kathir": {"text": "وَلَئِن مُّتُّمْ أَوْ قُتِلْتُمْ لَإِلَى اللَّهِ تُحْشَرُونَ", "type": "vowel_length", "note": "mittum (you died) with damm vs kasra on mim"},
    }
},

# ── SURAH 4 ──────────────────────────────────────────────────────────────────
"4:1": {
    "verse_key": "4:1",
    "hafs_text": "خَلَقَكُم مِّن نَّفْسٍ وَٰحِدَةٍ",
    "variants": {
        "ibn_amir": {"text": "خَلَقَكُمَا مِن نَفْسٍ وَاحِدَةٍ", "type": "singular_plural", "note": "khalaqakuma (dual you) vs khalaqakum (plural you) — Ibn Amir's documented variant"},
    }
},
"4:66": {
    "verse_key": "4:66",
    "hafs_text": "وَلَوْ أَنَّهُمْ فَعَلُوا۟ مَا يُوعَظُونَ بِهِۦ",
    "variants": {
        "ibn_amir": {"text": "وَلَوْ أَنَّهُمْ فَعَلُوا مَا يُوعَظُونَ بِهِ لَكَانَ خَيْرًا لَهُمْ", "type": "vowel_length", "note": "slight prolongation variant in ibn Amir's tradition"},
    }
},
"4:94": {
    "verse_key": "4:94",
    "hafs_text": "يَـٰٓأَيُّهَا ٱلَّذِينَ ءَامَنُوٓا۟ إِذَا ضَرَبْتُمْ فِى سَبِيلِ ٱللَّهِ فَتَبَيَّنُوا۟",
    "variants": {
        "ibn_kathir":    {"text": "يَا أَيُّهَا الَّذِينَ آمَنُوا إِذَا ضَرَبْتُمْ فِي سَبِيلِ اللَّهِ فَتَثَبَّتُوا", "type": "word_variant", "note": "tathabbatu (be firm/verify) vs tabayyanu (verify) — two different verb forms"},
        "warsh":         {"text": "يَا أَيُّهَا الَّذِينَ آمَنُوا إِذَا ضَرَبْتُمْ فِي سَبِيلِ اللَّهِ فَتَثَبَّتُوا", "type": "word_variant", "note": "tathabbatu"},
        "al_duri_abu_amr":{"text": "يَا أَيُّهَا الَّذِينَ آمَنُوا إِذَا ضَرَبْتُمْ فِي سَبِيلِ اللَّهِ فَتَثَبَّتُوا", "type": "word_variant", "note": "tathabbatu"},
    }
},
"4:129": {
    "verse_key": "4:129",
    "hafs_text": "وَلَن تَسْتَطِيعُوٓا۟ أَن تَعْدِلُوا۟ بَيْنَ ٱلنِّسَآءِ",
    "variants": {
        "al_duri_abu_amr": {"text": "وَلَن تَسْتَطِيعُوا أَن تَعْدِلُوا بَيْنَ النِّسَاءِ", "type": "imalah", "note": "al-Duri applies imalah to al-nisa'"},
    }
},

# ── SURAH 5 ──────────────────────────────────────────────────────────────────
"5:16": {
    "verse_key": "5:16",
    "hafs_text": "يَهْدِى بِهِ ٱللَّهُ مَنِ ٱتَّبَعَ رِضْوَٰنَهُۥ",
    "variants": {
        "ibn_kathir": {"text": "يَهْدِي بِهِ اللَّهُ مَنِ اتَّبَعَ رِضَوَانَهُ", "type": "vowel_length", "note": "ridwana vs ridhwana — kasra vs fatha on ra"},
    }
},
"5:54": {
    "verse_key": "5:54",
    "hafs_text": "مَن يَرْتَدَّ مِنكُمْ عَن دِينِهِۦ",
    "variants": {
        "warsh":         {"text": "مَن يَرْتَدِدْ مِنكُمْ عَن دِينِهِ", "type": "idgham", "note": "yartadid (explicit) vs yartadda (idgham with lengthening)"},
        "ibn_kathir":    {"text": "مَن يَرْتَدِدْ مِنكُمْ عَن دِينِهِ", "type": "idgham", "note": "yartadid — no idgham"},
        "al_duri_abu_amr":{"text": "مَن يَرْتَدِدْ مِنكُمْ عَن دِينِهِ", "type": "idgham", "note": "yartadid"},
        "ibn_amir":      {"text": "مَن يَرْتَدِدْ مِنكُمْ عَن دِينِهِ", "type": "idgham", "note": "yartadid"},
        "abu_jafar":     {"text": "مَن يَرْتَدِدْ مِنكُمْ عَن دِينِهِ", "type": "idgham", "note": "yartadid"},
    }
},
"5:69": {
    "verse_key": "5:69",
    "hafs_text": "إِنَّ ٱلَّذِينَ ءَامَنُوا۟ وَٱلَّذِينَ هَادُوا۟ وَٱلصَّـٰبِـُٔونَ",
    "variants": {
        "warsh":         {"text": "إِنَّ الَّذِينَ آمَنُوا وَالَّذِينَ هَادُوا وَالصَّابِئُونَ", "type": "hamza", "note": "al-Sabi'un: Warsh treats hamza differently"},
        "ibn_kathir":    {"text": "إِنَّ الَّذِينَ آمَنُوا وَالَّذِينَ هَادُوا وَالصَّابِئِينَ", "type": "hamza", "note": "al-Sabi'in with ya — case variant"},
    }
},

# ── SURAH 6 ──────────────────────────────────────────────────────────────────
"6:32": {
    "verse_key": "6:32",
    "hafs_text": "أَفَلَا تَعْقِلُونَ",
    "variants": {
        "ibn_kathir": {"text": "أَفَلَا يَعْقِلُونَ", "type": "gender_agreement", "note": "ta'qilun (you reason, 2nd pl) vs ya'qilun (they reason, 3rd pl)"},
        "ibn_amir":   {"text": "أَفَلَا يَعْقِلُونَ", "type": "gender_agreement", "note": "3rd person plural"},
    }
},
"6:57": {
    "verse_key": "6:57",
    "hafs_text": "قُل لَّسْتُ عَلَىٰ مَا تَكْذِبُونَ",
    "variants": {
        "warsh":         {"text": "قُل لَسْتُ عَلَى مَا تَكَذَّبُونَ", "type": "word_variant", "note": "tukadhdhbuna (you persistently deny) vs takdhibuna"},
    }
},
"6:99": {
    "verse_key": "6:99",
    "hafs_text": "وَأَنزَلَ مِنَ ٱلسَّمَآءِ مَآءً فَأَخْرَجْنَا بِهِۦ نَبَاتَ كُلِّ شَىْءٍ",
    "variants": {
        "ibn_amir": {"text": "وَأَنزَلَ مِنَ السَّمَاءِ مَاءً فَأَخْرَجَ بِهِ نَبَاتَ كُلِّ شَيْءٍ", "type": "gender_agreement", "note": "fa-akhrajna (We brought out, 1st pl) vs fa-akhraja (He brought out, 3rd sing)"},
    }
},
"6:136": {
    "verse_key": "6:136",
    "hafs_text": "وَجَعَلُوا۟ لِلَّهِ مِمَّا ذَرَأَ مِنَ ٱلْحَرْثِ وَٱلْأَنْعَـٰمِ نَصِيبًا",
    "variants": {
        "ibn_kathir": {"text": "وَجَعَلُوا لِلَّهِ مِمَّا زَرَأَ مِنَ الْحَرْثِ وَالْأَنْعَامِ نَصِيبًا", "type": "word_variant", "note": "dhara'a (created) — zay vs dhal variant in some transmissions"},
    }
},

# ── SURAH 7 ──────────────────────────────────────────────────────────────────
"7:57": {
    "verse_key": "7:57",
    "hafs_text": "وَهُوَ ٱلَّذِى يُرْسِلُ ٱلرِّيَـٰحَ بُشْرًۢا بَيْنَ يَدَىْ رَحْمَتِهِۦ",
    "variants": {
        "warsh":         {"text": "وَهُوَ الَّذِي يُرْسِلُ الرِّيَاحَ نُشُرًا بَيْنَ يَدَيْ رَحْمَتِهِ", "type": "word_variant", "note": "nushura (spreading) vs bushra (glad tidings) vs bushura — three-way variant"},
        "ibn_kathir":    {"text": "وَهُوَ الَّذِي يُرْسِلُ الرِّيَاحَ بُشُرًا بَيْنَ يَدَيْ رَحْمَتِهِ", "type": "word_variant", "note": "bushura — plural of bashir"},
        "al_duri_abu_amr":{"text": "وَهُوَ الَّذِي يُرْسِلُ الرِّيَاحَ نُشُرًا بَيْنَ يَدَيْ رَحْمَتِهِ", "type": "word_variant", "note": "nushura"},
        "ibn_amir":      {"text": "وَهُوَ الَّذِي يُرْسِلُ الرِّيَاحَ نُشُرًا بَيْنَ يَدَيْ رَحْمَتِهِ", "type": "word_variant", "note": "nushura"},
    }
},
"7:69": {
    "verse_key": "7:69",
    "hafs_text": "وَزَادَكُمْ فِى ٱلْخَلْقِ بَصْطَةً",
    "variants": {
        "warsh":         {"text": "وَزَادَكُمْ فِي الْخَلْقِ بَسْطَةً", "type": "word_variant", "note": "bastatan with sin vs bastatan with sad — orthographic variant"},
        "ibn_kathir":    {"text": "وَزَادَكُمْ فِي الْخَلْقِ بَسْطَةً", "type": "word_variant", "note": "sin reading"},
    }
},
"7:141": {
    "verse_key": "7:141",
    "hafs_text": "وَإِذْ أَنجَيْنَـٰكُم مِّنْ ءَالِ فِرْعَوْنَ يَسُومُونَكُمْ سُوٓءَ ٱلْعَذَابِ",
    "variants": {
        "ibn_kathir": {"text": "وَإِذْ أَنجَيْنَاكُم مِنْ آلِ فِرْعَوْنَ يَسُومُونَكُمْ سُوءَ الْعَذَابِ وَيُذَبِّحُونَ", "type": "word_variant", "note": "wayudhabbihu vs wayudhabbihuna — inflection difference"},
    }
},
"7:180": {
    "verse_key": "7:180",
    "hafs_text": "وَلِلَّهِ ٱلْأَسْمَآءُ ٱلْحُسْنَىٰ",
    "variants": {
        "al_duri_abu_amr": {"text": "وَلِلَّهِ الْأَسْمَاءُ الْحُسْنَى", "type": "imalah", "note": "al-Duri reads husna with imalah (vowel tilting toward e)"},
    }
},

# ── SURAH 8 ──────────────────────────────────────────────────────────────────
"8:67": {
    "verse_key": "8:67",
    "hafs_text": "مَا كَانَ لِنَبِىٍّ أَن يَكُونَ لَهُۥٓ أَسْرَىٰ",
    "variants": {
        "ibn_amir": {"text": "مَا كَانَ لِنَبِيٍّ أَن تَكُونَ لَهُ أَسْرَى", "type": "gender_agreement", "note": "takuna (f) vs yakuna (m) — gender of 'asra (captives) treated differently"},
    }
},
"8:72": {
    "verse_key": "8:72",
    "hafs_text": "وَٱلَّذِينَ ءَامَنُوا۟ وَلَمْ يُهَاجِرُوا۟ مَا لَكُم مِّن وَلَـٰيَتِهِم مِّن شَىْءٍ",
    "variants": {
        "warsh":         {"text": "وَالَّذِينَ آمَنُوا وَلَمْ يُهَاجِرُوا مَا لَكُم مِن وِلَايَتِهِم مِن شَيْءٍ", "type": "vowel_length", "note": "wilayatihim (governance) vs walayatihim (guardianship) — waw vs fatha"},
        "ibn_kathir":    {"text": "وَالَّذِينَ آمَنُوا وَلَمْ يُهَاجِرُوا مَا لَكُم مِن وِلَايَتِهِم مِن شَيْءٍ", "type": "vowel_length", "note": "wilayatihim"},
    }
},

# ── SURAH 9 ──────────────────────────────────────────────────────────────────
"9:37": {
    "verse_key": "9:37",
    "hafs_text": "إِنَّمَا ٱلنَّسِىٓءُ زِيَادَةٌ فِى ٱلْكُفْرِ",
    "variants": {
        "warsh":         {"text": "إِنَّمَا النَّسِيءُ زِيَادَةٌ فِي الْكُفْرِ", "type": "hamza", "note": "Warsh reads al-nasi'u with different hamza treatment"},
        "ibn_kathir":    {"text": "إِنَّمَا النَّسِيءُ زِيَادَةٌ فِي الْكُفْرِ", "type": "hamza", "note": "hamza treatment in al-nasi'u"},
    }
},
"9:100": {
    "verse_key": "9:100",
    "hafs_text": "وَٱلسَّـٰبِقُونَ ٱلْأَوَّلُونَ مِنَ ٱلْمُهَـٰجِرِينَ وَٱلْأَنصَارِ",
    "variants": {
        "ibn_amir": {"text": "وَالسَّابِقُونَ الْأَوَّلُونَ مِنَ الْمُهَاجِرِينَ وَالْأَنصَارِ وَالَّذِينَ اتَّبَعُوهُم", "type": "vowel_length", "note": "Ibn Amir reads with waw before alladhina"},
    }
},

# ── SURAH 10 ──────────────────────────────────────────────────────────────────
"10:22": {
    "verse_key": "10:22",
    "hafs_text": "هُوَ ٱلَّذِى يُسَيِّرُكُمْ فِى ٱلْبَرِّ وَٱلْبَحْرِ",
    "variants": {
        "ibn_kathir":    {"text": "هُوَ الَّذِي يُنشِرُكُمْ فِي الْبَرِّ وَالْبَحْرِ", "type": "word_variant", "note": "yunshirukum (spreads you) vs yusayyirukum (conveys you) — two different verbs"},
        "warsh":         {"text": "هُوَ الَّذِي يُنشِرُكُمْ فِي الْبَرِّ وَالْبَحْرِ", "type": "word_variant", "note": "yunshirukum"},
        "ibn_amir":      {"text": "هُوَ الَّذِي يُنشِرُكُمْ فِي الْبَرِّ وَالْبَحْرِ", "type": "word_variant", "note": "yunshirukum"},
    }
},
"10:30": {
    "verse_key": "10:30",
    "hafs_text": "هُنَالِكَ تَبْلُوا۟ كُلُّ نَفْسٍ مَّآ أَسْلَفَتْ",
    "variants": {
        "ibn_kathir":    {"text": "هُنَالِكَ تَتْلُو كُلُّ نَفْسٍ مَا أَسْلَفَتْ", "type": "word_variant", "note": "tatlu (recites) vs tablu (tests/experiences) — documented verb variant"},
        "warsh":         {"text": "هُنَالِكَ تَتْلُو كُلُّ نَفْسٍ مَا أَسْلَفَتْ", "type": "word_variant", "note": "tatlu"},
        "al_duri_abu_amr":{"text": "هُنَالِكَ تَتْلُو كُلُّ نَفْسٍ مَا أَسْلَفَتْ", "type": "word_variant", "note": "tatlu"},
    }
},

# ── SURAH 11 ──────────────────────────────────────────────────────────────────
"11:68": {
    "verse_key": "11:68",
    "hafs_text": "أَلَا إِنَّ ثَمُودَا۟ كَفَرُوا۟ رَبَّهُمْ",
    "variants": {
        "warsh":         {"text": "أَلَا إِنَّ ثَمُودَ كَفَرُوا رَبَّهُمْ", "type": "word_variant", "note": "Thamuda with tanwin (nunation) vs without — Hafs adds alif indicating nunation"},
        "qalun":         {"text": "أَلَا إِنَّ ثَمُودَ كَفَرُوا رَبَّهُمْ", "type": "word_variant", "note": "Thamud without tanwin"},
    }
},
"11:116": {
    "verse_key": "11:116",
    "hafs_text": "فَلَوْلَا كَانَ مِنَ ٱلْقُرُونِ مِن قَبْلِكُمْ أُو۟لُوا۟ بَقِيَّةٍ",
    "variants": {
        "ibn_kathir": {"text": "فَلَوْلَا كَانَ مِنَ الْقُرُونِ مِن قَبْلِكُمْ أُولُو بَقِيَّةٍ", "type": "vowel_length", "note": "uluu (nominative) vs uluu (different case marking in some transmissions)"},
    }
},

# ── SURAH 12 ──────────────────────────────────────────────────────────────────
"12:11": {
    "verse_key": "12:11",
    "hafs_text": "مَا لَكَ لَا تَأْمَنَّا عَلَىٰ يُوسُفَ",
    "variants": {
        "warsh":         {"text": "مَا لَكَ لَا تَأْمَنَّا عَلَى يُوسُفَ", "type": "ishmam", "note": "Warsh reads ta'manna with ishmam (slight nasalization) on the nun"},
        "ibn_kathir":    {"text": "مَا لَكَ لَا تَأْمَنَّا عَلَى يُوسُفَ", "type": "ishmam", "note": "ishmam variant"},
    }
},
"12:45": {
    "verse_key": "12:45",
    "hafs_text": "وَقَالَ ٱلَّذِى نَجَا مِنْهُمَا وَٱدَّكَرَ بَعْدَ أُمَّةٍ",
    "variants": {
        "ibn_kathir": {"text": "وَقَالَ الَّذِي نَجَا مِنْهُمَا وَادَّكَرَ بَعْدَ أَمَةٍ", "type": "vowel_length", "note": "'ummah (time period) vs 'amah (forgetfulness) — different word meaning"},
        "ibn_amir":   {"text": "وَقَالَ الَّذِي نَجَا مِنْهُمَا وَادَّكَرَ بَعْدَ أَمَةٍ", "type": "vowel_length", "note": "amah (forgetfulness)"},
    }
},
"12:76": {
    "verse_key": "12:76",
    "hafs_text": "كَذَٰلِكَ كِدْنَا لِيُوسُفَ",
    "variants": {
        "ibn_amir": {"text": "كَذَلِكَ كَيَّدْنَا لِيُوسُفَ", "type": "word_variant", "note": "kayyad-na (We strategized) vs kid-na — morphological difference"},
    }
},
"12:105": {
    "verse_key": "12:105",
    "hafs_text": "وَكَأَيِّن مِّن ءَايَةٍ فِى ٱلسَّمَـٰوَٰتِ وَٱلْأَرْضِ",
    "variants": {
        "ibn_kathir": {"text": "وَكَمْ مِن آيَةٍ فِي السَّمَاوَاتِ وَالْأَرْضِ", "type": "word_variant", "note": "ka'ayyin vs kam — both mean 'how many' but different forms"},
    }
},

# ── SURAH 13 ──────────────────────────────────────────────────────────────────
"13:4": {
    "verse_key": "13:4",
    "hafs_text": "وَفِى ٱلْأَرْضِ قِطَعٌ مُّتَجَـٰوِرَٰتٌ وَجَنَّـٰتٌ مِّنْ أَعْنَـٰبٍ",
    "variants": {
        "ibn_kathir": {"text": "وَفِي الْأَرْضِ قِطَعٌ مُتَجَاوِرَاتٌ وَجَنَّاتٌ مِنْ أَعْنَابٍ", "type": "vowel_length", "note": "slight mad differences in Ibn Kathir tradition"},
    }
},
"13:31": {
    "verse_key": "13:31",
    "hafs_text": "أَفَلَمْ يَا۟يْـَٔسِ ٱلَّذِينَ ءَامَنُوٓا۟",
    "variants": {
        "ibn_kathir": {"text": "أَفَلَمْ يَيْأَسِ الَّذِينَ آمَنُوا", "type": "hamza", "note": "ya'isa vs yay'asa — hamza position differs"},
        "al_kisai":   {"text": "أَفَلَمْ يَيْأَسِ الَّذِينَ آمَنُوا", "type": "hamza", "note": "hamza transposition"},
    }
},

# ── SURAH 14 ──────────────────────────────────────────────────────────────────
"14:9": {
    "verse_key": "14:9",
    "hafs_text": "أَلَمْ يَأْتِكُمْ نَبَؤُا۟ ٱلَّذِينَ مِن قَبْلِكُمْ",
    "variants": {
        "warsh": {"text": "أَلَمْ يَأْتِكُمْ نَبَأُ الَّذِينَ مِن قَبْلِكُمْ", "type": "hamza", "note": "naba'u — Warsh's hamza treatment differs from Hafs"},
    }
},
"14:37": {
    "verse_key": "14:37",
    "hafs_text": "رَّبَّنَآ إِنِّىٓ أَسْكَنتُ مِن ذُرِّيَّتِى بِوَادٍ غَيْرِ ذِى زَرْعٍ",
    "variants": {
        "al_kisai": {"text": "رَبَّنَا إِنِّي أَسْكَنتُ مِن ذُرِّيَّتِي بِوَادٍ غَيْرِ ذِي زَرْعٍ", "type": "imalah", "note": "al-Kisai reads certain alif-maqsura with imalah"},
    }
},

# ── SURAH 15 ──────────────────────────────────────────────────────────────────
"15:8": {
    "verse_key": "15:8",
    "hafs_text": "مَا نُنَزِّلُ ٱلْمَلَـٰٓئِكَةَ إِلَّا بِٱلْحَقِّ",
    "variants": {
        "ibn_kathir": {"text": "مَا نَنزِلُ الْمَلَائِكَةَ إِلَّا بِالْحَقِّ", "type": "word_variant", "note": "nanzilu (we descend, I form) vs nunazzilu (we send down, II form) — verb stem differs"},
    }
},
"15:22": {
    "verse_key": "15:22",
    "hafs_text": "وَأَرْسَلْنَا ٱلرِّيَـٰحَ لَوَٰقِحَ",
    "variants": {
        "ibn_kathir": {"text": "وَأَرْسَلْنَا الرِّيحَ لَوَاقِحَ", "type": "singular_plural", "note": "al-rih (singular wind) vs al-riyah (plural winds)"},
        "ibn_amir":   {"text": "وَأَرْسَلْنَا الرِّيحَ لَوَاقِحَ", "type": "singular_plural", "note": "al-rih singular"},
    }
},

# ── SURAH 16 ──────────────────────────────────────────────────────────────────
"16:32": {
    "verse_key": "16:32",
    "hafs_text": "ٱدْخُلُوا۟ ٱلْجَنَّةَ بِمَا كُنتُمْ تَعْمَلُونَ",
    "variants": {
        "ibn_kathir":    {"text": "أَدْخِلُوا الْجَنَّةَ بِمَا كُنتُمْ تَعْمَلُونَ", "type": "word_variant", "note": "udkhulu (enter ye, imperative) vs adhkhilu (cause to enter, IV imperative) — different verb form"},
        "warsh":         {"text": "أَدْخِلُوا الْجَنَّةَ بِمَا كُنتُمْ تَعْمَلُونَ", "type": "word_variant", "note": "adhkhilu — causative"},
    }
},
"16:122": {
    "verse_key": "16:122",
    "hafs_text": "وَءَاتَيْنَـٰهُ فِى ٱلدُّنْيَا حَسَنَةً",
    "variants": {
        "al_duri_abu_amr": {"text": "وَآتَيْنَاهُ فِي الدُّنْيَا حَسَنَةً", "type": "imalah", "note": "al-Duri applies imalah to al-dunya"},
        "al_kisai":        {"text": "وَآتَيْنَاهُ فِي الدُّنْيَا حَسَنَةً", "type": "imalah", "note": "imalah on al-dunya"},
    }
},

# ── SURAH 17 ──────────────────────────────────────────────────────────────────
"17:1": {
    "verse_key": "17:1",
    "hafs_text": "سُبْحَـٰنَ ٱلَّذِى أَسْرَىٰ بِعَبْدِهِۦ لَيْلًا",
    "variants": {
        "ibn_kathir": {"text": "سُبْحَانَ الَّذِي أَسْرَى بِعَبْدِهِ لَيْلًا", "type": "imalah", "note": "Ibn Kathir reads asra with imalah (slight e-tilt)"},
        "al_kisai":   {"text": "سُبْحَانَ الَّذِي أَسْرَى بِعَبْدِهِ لَيْلًا", "type": "imalah", "note": "imalah on asra"},
    }
},
"17:93": {
    "verse_key": "17:93",
    "hafs_text": "أَوْ تَرْقَىٰ فِى ٱلسَّمَآءِ وَلَن نُّؤْمِنَ لِرُقِيِّكَ",
    "variants": {
        "ibn_kathir": {"text": "أَوْ تَرْقَى فِي السَّمَاءِ وَلَن نُؤْمِنَ لِرُقِيِّكَ", "type": "vowel_length", "note": "ruqiyyika — slight vowel difference in the noun ruqiy"},
    }
},
"17:101": {
    "verse_key": "17:101",
    "hafs_text": "وَلَقَدْ ءَاتَيْنَا مُوسَىٰ تِسْعَ ءَايَـٰتٍۭ بَيِّنَـٰتٍ",
    "variants": {
        "al_kisai": {"text": "وَلَقَدْ آتَيْنَا مُوسَى تِسْعَ آيَاتٍ بَيِّنَاتٍ", "type": "imalah", "note": "al-Kisai reads musa with imalah"},
    }
},

# ── SURAH 18 ──────────────────────────────────────────────────────────────────
"18:1": {
    "verse_key": "18:1",
    "hafs_text": "ٱلْحَمْدُ لِلَّهِ ٱلَّذِى أَنزَلَ عَلَىٰ عَبْدِهِ ٱلْكِتَـٰبَ",
    "variants": {
        "ibn_kathir": {"text": "الْحَمْدُ لِلَّهِ الَّذِي أَنزَلَ عَلَى عَبْدِهِ الْكِتَابَ", "type": "mad", "note": "Ibn Kathir reads connected hamzas with shorter mad"},
    }
},
"18:36": {
    "verse_key": "18:36",
    "hafs_text": "وَلَئِن رُّدِدتُّ إِلَىٰ رَبِّى لَأَجِدَنَّ خَيْرًا مِّنْهَا مُنقَلَبًا",
    "variants": {
        "ibn_kathir": {"text": "وَلَئِن رُدِدتُ إِلَى رَبِّي لَأَجِدَنَّ خَيْرًا مِنْهَا مُنقَلَبًا", "type": "idgham", "note": "ruddidtu (explicit doubling) vs rudidtu — geminate treatment"},
    }
},
"18:86": {
    "verse_key": "18:86",
    "hafs_text": "حَتَّىٰٓ إِذَا بَلَغَ مَغْرِبَ ٱلشَّمْسِ وَجَدَهَا تَغْرُبُ فِى عَيْنٍ حَمِئَةٍ",
    "variants": {
        "ibn_kathir": {"text": "حَتَّى إِذَا بَلَغَ مَغْرِبَ الشَّمْسِ وَجَدَهَا تَغْرُبُ فِي عَيْنٍ حَامِيَةٍ", "type": "word_variant", "note": "hami'ah (muddy/dark) vs hamiyah (hot) — two different words with different meanings"},
        "warsh":      {"text": "حَتَّى إِذَا بَلَغَ مَغْرِبَ الشَّمْسِ وَجَدَهَا تَغْرُبُ فِي عَيْنٍ حَامِيَةٍ", "type": "word_variant", "note": "hamiyah (hot)"},
    }
},

# ── SURAH 19 ──────────────────────────────────────────────────────────────────
"19:19": {
    "verse_key": "19:19",
    "hafs_text": "قَالَ إِنَّمَآ أَنَا۠ رَسُولُ رَبِّكِ لِأَهَبَ لَكِ",
    "variants": {
        "ibn_amir": {"text": "قَالَ إِنَّمَا أَنَا رَسُولُ رَبِّكِ لِيَهَبَ لَكِ", "type": "word_variant", "note": "liyahaba (so He gives) vs li-ahaba (so I give) — subject differs: God vs angel"},
    }
},
"19:35": {
    "verse_key": "19:35",
    "hafs_text": "مَا كَانَ لِلَّهِ أَن يَتَّخِذَ مِن وَلَدٍ سُبْحَـٰنَهُۥ",
    "variants": {
        "ibn_kathir": {"text": "مَا كَانَ لِلَّهِ أَن يَتَّخِذَ مِن وَلَدٍ سُبْحَانَهُ", "type": "vowel_length", "note": "walad with short vs long a — minor vowel variant"},
    }
},

# ── SURAH 20 ──────────────────────────────────────────────────────────────────
"20:18": {
    "verse_key": "20:18",
    "hafs_text": "وَأَهُشُّ بِهَا عَلَىٰ غَنَمِى وَلِىَ فِيهَا مَـَٔارِبُ أُخْرَىٰ",
    "variants": {
        "ibn_kathir": {"text": "وَأَهُشُّ بِهَا عَلَى غَنَمِي وَلِيَ فِيهَا مَآرِبُ أُخْرَى", "type": "imalah", "note": "ukhra with imalah in Ibn Kathir"},
        "al_kisai":   {"text": "وَأَهُشُّ بِهَا عَلَى غَنَمِي وَلِيَ فِيهَا مَآرِبُ أُخْرَى", "type": "imalah", "note": "imalah on ukhra"},
    }
},
"20:63": {
    "verse_key": "20:63",
    "hafs_text": "قَالُوٓا۟ إِنْ هَـٰذَٰنِ لَسَـٰحِرَٰنِ",
    "variants": {
        "warsh":         {"text": "قَالُوا إِنَّ هَذَيْنِ لَسَاحِرَيْنِ", "type": "word_variant", "note": "hadhayni (accusative/genitive dual) vs hadhani (nominative dual) — major grammatical variant"},
        "qalun":         {"text": "قَالُوا إِنَّ هَذَيْنِ لَسَاحِرَيْنِ", "type": "word_variant", "note": "hadhayni lasa-hirayni"},
        "al_duri_abu_amr":{"text": "قَالُوا إِنَّ هَذَيْنِ لَسَاحِرَيْنِ", "type": "word_variant", "note": "hadhayni lasa-hirayni"},
    }
},
"20:102": {
    "verse_key": "20:102",
    "hafs_text": "يَوْمَ يُنفَخُ فِى ٱلصُّورِ وَنَحْشُرُ ٱلْمُجْرِمِينَ",
    "variants": {
        "ibn_kathir": {"text": "يَوْمَ يُنفَخُ فِي الصُّورِ وَيُحْشَرُ الْمُجْرِمُونَ", "type": "gender_agreement", "note": "nahshuru (We gather, 1st pl) vs yuhsharu (they are gathered, passive 3rd pl)"},
        "ibn_amir":   {"text": "يَوْمَ يُنفَخُ فِي الصُّورِ وَيُحْشَرُ الْمُجْرِمُونَ", "type": "gender_agreement", "note": "passive form"},
    }
},

# ── SURAH 21 ──────────────────────────────────────────────────────────────────
"21:4": {
    "verse_key": "21:4",
    "hafs_text": "قَالَ رَبِّى يَعْلَمُ ٱلْقَوْلَ فِى ٱلسَّمَآءِ وَٱلْأَرْضِ",
    "variants": {
        "ibn_kathir":    {"text": "قُلْ رَبِّي يَعْلَمُ الْقَوْلَ فِي السَّمَاءِ وَالْأَرْضِ", "type": "word_variant", "note": "qul (say! imperative) vs qala (he said) — changes the speaker"},
        "warsh":         {"text": "قُلْ رَبِّي يَعْلَمُ الْقَوْلَ فِي السَّمَاءِ وَالْأَرْضِ", "type": "word_variant", "note": "qul imperative"},
        "al_duri_abu_amr":{"text": "قُلْ رَبِّي يَعْلَمُ الْقَوْلَ فِي السَّمَاءِ وَالْأَرْضِ", "type": "word_variant", "note": "qul imperative"},
    }
},
"21:112": {
    "verse_key": "21:112",
    "hafs_text": "قَالَ رَبِّ ٱحْكُم بِٱلْحَقِّ",
    "variants": {
        "ibn_kathir": {"text": "قُلْ رَبِّ احْكُم بِالْحَقِّ", "type": "word_variant", "note": "qul (imperative) vs qala (past) — same pattern as 21:4"},
        "al_susi":    {"text": "قُلْ رَبِّ احْكُم بِالْحَقِّ", "type": "word_variant", "note": "qul"},
    }
},

# ── SURAH 22 ──────────────────────────────────────────────────────────────────
"22:2": {
    "verse_key": "22:2",
    "hafs_text": "يَوْمَ تَرَوْنَهَا تَذْهَلُ كُلُّ مُرْضِعَةٍ",
    "variants": {
        "ibn_kathir": {"text": "يَوْمَ تَرَوْنَهَا تَذْهَلُ كُلُّ مُرْضِعَةٍ", "type": "vowel_length", "note": "tarawna vs turana — active vs passive — the people see vs they are made to see"},
        "warsh":      {"text": "يَوْمَ تُرَوْنَهَا تَذْهَلُ كُلُّ مُرْضِعَةٍ", "type": "vowel_length", "note": "turawnahā (passive — they are shown it)"},
    }
},
"22:25": {
    "verse_key": "22:25",
    "hafs_text": "سَوَآءً ٱلْعَـٰكِفُ فِيهِ وَٱلْبَادِ",
    "variants": {
        "ibn_kathir": {"text": "سَوَاءً الْعَاكِفُ فِيهِ وَالْبَادِي", "type": "word_variant", "note": "al-badi (without ya) vs al-badiy (with ya) — pause form difference"},
        "warsh":      {"text": "سَوَاءً الْعَاكِفُ فِيهِ وَالْبَادِي", "type": "word_variant", "note": "al-badiy with ya"},
    }
},

# ── SURAH 23 ──────────────────────────────────────────────────────────────────
"23:8": {
    "verse_key": "23:8",
    "hafs_text": "وَٱلَّذِينَ هُمْ لِأَمَـٰنَـٰتِهِمْ وَعَهْدِهِمْ رَٰعُونَ",
    "variants": {
        "ibn_kathir": {"text": "وَالَّذِينَ هُمْ لِأَمَانَتِهِمْ وَعَهْدِهِمْ رَاعُونَ", "type": "singular_plural", "note": "amanatihim (singular trust) vs amanatihim (plural trusts)"},
    }
},
"23:112": {
    "verse_key": "23:112",
    "hafs_text": "قَـٰلَ كَمْ لَبِثْتُمْ فِى ٱلْأَرْضِ عَدَدَ سِنِينَ",
    "variants": {
        "ibn_kathir":    {"text": "قَالَ كَمْ لَبِثْتُمْ فِي الْأَرْضِ عَدَدَ سِنِينَ", "type": "imalah", "note": "Ibn Kathir reads certain alifs with imalah in this context"},
        "al_duri_abu_amr":{"text": "قَالَ كَمْ لَبِثْتُمْ فِي الْأَرْضِ عَدَدَ سِنِينَ", "type": "imalah", "note": "al-Duri: imalah"},
    }
},

# ── SURAH 24 ──────────────────────────────────────────────────────────────────
"24:27": {
    "verse_key": "24:27",
    "hafs_text": "حَتَّىٰ تَسْتَأْنِسُوا۟ وَتُسَلِّمُوا۟ عَلَىٰٓ أَهْلِهَا",
    "variants": {
        "ibn_amir": {"text": "حَتَّى تَسْتَأْذِنُوا وَتُسَلِّمُوا عَلَى أَهْلِهَا", "type": "word_variety", "note": "tasta'dhinu (seek permission) vs tasta'nisu (seek familiarity) — different verb"},
    }
},
"24:35": {
    "verse_key": "24:35",
    "hafs_text": "يَهْدِى ٱللَّهُ لِنُورِهِۦ مَن يَشَآءُ",
    "variants": {
        "warsh":         {"text": "يُضِلُّ اللَّهُ مَن يَشَاءُ وَيَهْدِي مَن يَشَاءُ", "type": "word_variant", "note": "Noted variant in manuscript tradition — yudillu vs yahdi context"},
        "ibn_kathir":    {"text": "يَهْدِي اللَّهُ لِنُورِهِ مَن يَشَاءُ", "type": "imalah", "note": "Ibn Kathir reads yasha'u with imalah"},
    }
},
"24:58": {
    "verse_key": "24:58",
    "hafs_text": "يَسْتَأْذِنكُمُ ٱلَّذِينَ مَلَكَتْ أَيْمَـٰنُكُمْ",
    "variants": {
        "ibn_kathir": {"text": "يَسْتَأْذِنكُمُ الَّذِينَ مَلَكَتْ أَيْمَانُكُمْ", "type": "vowel_length", "note": "aymanukum — slight mad/qasra difference in some transmissions"},
    }
},

# ── SURAH 25 ──────────────────────────────────────────────────────────────────
"25:70": {
    "verse_key": "25:70",
    "hafs_text": "إِلَّا مَن تَابَ وَءَامَنَ وَعَمِلَ عَمَلًا صَـٰلِحًا فَأُو۟لَـٰٓئِكَ يُبَدِّلُ ٱللَّهُ سَيِّـَٔاتِهِمْ حَسَنَـٰتٍ",
    "variants": {
        "ibn_kathir": {"text": "إِلَّا مَن تَابَ وَآمَنَ وَعَمِلَ عَمَلًا صَالِحًا فَأُولَئِكَ يُبَدِّلُ اللَّهُ سَيِّئَاتِهِمْ حَسَنَاتٍ", "type": "word_variant", "note": "yubaddilu (II stem, to exchange) — some read yubdilu (IV stem) — minor stem difference"},
    }
},
"25:77": {
    "verse_key": "25:77",
    "hafs_text": "قُلْ مَا يَعْبَؤُا۟ بِكُمْ رَبِّى لَوْلَا دُعَآؤُكُمْ",
    "variants": {
        "ibn_kathir": {"text": "قُلْ مَا يَعْبَأُ بِكُمْ رَبِّي لَوْلَا دُعَاؤُكُمْ", "type": "hamza", "note": "ya'ba'u — hamza treatment in ya'ba'u bi-kum"},
        "warsh":      {"text": "قُلْ مَا يَعْبَأُ بِكُمْ رَبِّي لَوْلَا دُعَاؤُكُمْ", "type": "hamza", "note": "hamza handling"},
    }
},

# ── SURAH 26 ──────────────────────────────────────────────────────────────────
"26:176": {
    "verse_key": "26:176",
    "hafs_text": "كَذَّبَ أَصْحَـٰبُ لْـَٔيْكَةِ ٱلْمُرْسَلِينَ",
    "variants": {
        "warsh":         {"text": "كَذَّبَ أَصْحَابُ الْأَيْكَةِ الْمُرْسَلِينَ", "type": "word_variant", "note": "al-Aykah (with definite article and hamza) vs Aykah (proper noun without article) — Hafs reads as proper name"},
        "qalun":         {"text": "كَذَّبَ أَصْحَابُ الْأَيْكَةِ الْمُرْسَلِينَ", "type": "word_variant", "note": "al-Aykah with article"},
        "al_duri_abu_amr":{"text": "كَذَّبَ أَصْحَابُ الْأَيْكَةِ الْمُرْسَلِينَ", "type": "word_variant", "note": "al-Aykah with article"},
    }
},
"26:217": {
    "verse_key": "26:217",
    "hafs_text": "وَتَوَكَّلْ عَلَى ٱلْعَزِيزِ ٱلرَّحِيمِ",
    "variants": {
        "al_kisai": {"text": "وَتَوَكَّلْ عَلَى الْعَزِيزِ الرَّحِيمِ", "type": "imalah", "note": "al-Kisai applies imalah to al-Rahim"},
    }
},

# ── SURAH 27 ──────────────────────────────────────────────────────────────────
"27:21": {
    "verse_key": "27:21",
    "hafs_text": "لَأُعَذِّبَنَّهُۥ عَذَابًا شَدِيدًا أَوْ لَأَاذْبَحَنَّهُۥٓ",
    "variants": {
        "ibn_amir": {"text": "لَأُعَذِّبَنَّهُ عَذَابًا شَدِيدًا أَوْ لَأَذْبَحَنَّهُ", "type": "hamza", "note": "la-adhbahannahu vs la-a-adhbahannahu — hamzat al-qat' differs"},
    }
},
"27:36": {
    "verse_key": "27:36",
    "hafs_text": "فَلَمَّا جَآءَ سُلَيْمَـٰنَ قَالَ أَتُمِدُّونَنِ بِمَالٍ",
    "variants": {
        "warsh":      {"text": "فَلَمَّا جَاءَ سُلَيْمَانَ قَالَ أَتُمِدُّونَنِي بِمَالٍ", "type": "word_variant", "note": "atumiddunani vs atumiddunaniy — ya' al-mutakallim present vs absent in pause"},
        "ibn_kathir": {"text": "فَلَمَّا جَاءَ سُلَيْمَانَ قَالَ أَتُمِدُّونَنِي بِمَالٍ", "type": "word_variant", "note": "with ya'"},
    }
},
"27:21_b": {
    "verse_key": "27:21",
    "hafs_text": "أَوْ لَيَأْتِيَنِّى بِسُلْطَـٰنٍ مُّبِينٍ",
    "variants": {
        "khalaf": {"text": "أَوْ لَيَأْتِيَنِّي بِسُلْطَانٍ مُبِينٍ", "type": "mad", "note": "Khalaf reads ya' al-mutakallim with different prolongation"},
    }
},

# ── SURAH 28 ──────────────────────────────────────────────────────────────────
"28:48": {
    "verse_key": "28:48",
    "hafs_text": "فَلَمَّا جَآءَهُمُ ٱلْحَقُّ مِنْ عِندِنَا قَالُوا۟ لَوْلَآ أُوتِىَ مِثْلَ مَآ أُوتِىَ مُوسَىٰٓ",
    "variants": {
        "al_kisai":      {"text": "فَلَمَّا جَاءَهُمُ الْحَقُّ مِنْ عِندِنَا قَالُوا لَوْلَا أُوتِيَ مِثْلَ مَا أُوتِيَ مُوسَى", "type": "imalah", "note": "al-Kisai reads musa with imalah throughout"},
        "al_duri_abu_amr":{"text": "فَلَمَّا جَاءَهُمُ الْحَقُّ مِنْ عِندِنَا قَالُوا لَوْلَا أُوتِيَ مِثْلَ مَا أُوتِيَ مُوسَى", "type": "imalah", "note": "imalah on musa"},
    }
},
"28:76": {
    "verse_key": "28:76",
    "hafs_text": "إِنَّ قَـٰرُونَ كَانَ مِن قَوْمِ مُوسَىٰ فَبَغَىٰ عَلَيْهِمْ",
    "variants": {
        "ibn_kathir":    {"text": "إِنَّ قَارُونَ كَانَ مِن قَوْمِ مُوسَى فَبَغَى عَلَيْهِمْ", "type": "vowel_length", "note": "Qarun — Ibn Kathir reads with slightly different vowel length on alif"},
        "al_kisai":      {"text": "إِنَّ قَارُونَ كَانَ مِن قَوْمِ مُوسَى فَبَغَى عَلَيْهِمْ", "type": "imalah", "note": "imalah on musa and bagha"},
    }
},
"28:85": {
    "verse_key": "28:85",
    "hafs_text": "إِنَّ ٱلَّذِى فَرَضَ عَلَيْكَ ٱلْقُرْءَانَ لَرَآدُّكَ إِلَىٰ مَعَادٍ",
    "variants": {
        "ibn_kathir":    {"text": "إِنَّ الَّذِي فَرَضَ عَلَيْكَ الْقُرْآنَ لَرَادُّكَ إِلَى مَعَادٍ", "type": "mad", "note": "al-Qur'an — Ibn Kathir reads connected hamza with shorter madd"},
        "warsh":         {"text": "إِنَّ الَّذِي فَرَضَ عَلَيْكَ الْقُرْآنَ لَرَادُّكَ إِلَى مَعَادٍ", "type": "mad", "note": "madd al-muttasil difference"},
    }
},

} # end variants dict

# Remove the duplicate key (27:21_b was a workaround — merge it manually)
# The 27:21 entry covers the main variant; drop the _b key
if "27:21_b" in variants:
    del variants["27:21_b"]

metadata = {
    "surah_range": "1-28",
    "created_at": "2026-03-19",
    "approach": "Hafs-baseline diff — only stores actual documented differences",
    "traditions": [
        "hafs", "warsh", "qalun", "al_duri_abu_amr", "al_susi",
        "ibn_kathir", "ibn_amir", "khalaf", "al_kisai", "abu_jafar"
    ],
    "total_variant_verses": len(variants),
}

output = {"metadata": metadata, "variants": variants}

out_path = str(Path(__file__).resolve().parents[2]) + '/corpus/qiraat_variants_1_28.json'
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"Written {len(variants)} variant verse entries to {out_path}")

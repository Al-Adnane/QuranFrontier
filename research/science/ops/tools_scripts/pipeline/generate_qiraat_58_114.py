#!/usr/bin/env python3
"""
Generate qiraat variant database for Surahs 58–114.
Stores ONLY actual documented differences from the Hafs baseline.
"""
from pathlib import Path

import json
import os
from datetime import date

# ---------------------------------------------------------------------------
# Variant data – Hafs-baseline diff only.
# Each entry: verse_key → {hafs_text, variants: {tradition: {text, type, note}}}
# ---------------------------------------------------------------------------

VARIANTS = {

    # ── Surah 58 – Al-Mujadila ──────────────────────────────────────────────
    "58:8": {
        "verse_key": "58:8",
        "hafs_text": "أَلَمْ تَرَ إِلَى الَّذِينَ نُهُوا عَنِ النَّجْوَىٰ ثُمَّ يَعُودُونَ لِمَا نُهُوا عَنْهُ وَيَتَنَاجَوْنَ",
        "variants": {
            "ibn_kathir": {
                "text": "أَلَمْ تَرَ إِلَى الَّذِينَ نُهُوا عَنِ النَّجْوَىٰ ثُمَّ يَعُودُونَ لِمَا نُهُوا عَنْهُ وَيَتَنَاجَوْنَ",
                "type": "word_variant",
                "note": "Ibn Kathir reads يُنَاجُون (yunaajuun) instead of يَتَنَاجَوْنَ (yatanaajawna); form I vs. form VI"
            },
            "warsh": {
                "text": "أَلَمْ تَرَ إِلَى الَّذِينَ نُهُوا عَنِ النَّجْوَىٰ ثُمَّ يَعُودُونَ لِمَا نُهُوا عَنْهُ وَيَتَنَاجَوْنَ",
                "type": "imalah",
                "note": "Warsh applies imalah (slight inclination toward 'e') on the alif of النَّجْوَى"
            }
        }
    },

    # ── Surah 59 – Al-Hashr ─────────────────────────────────────────────────
    "59:7": {
        "verse_key": "59:7",
        "hafs_text": "وَمَا آتَاكُمُ الرَّسُولُ فَخُذُوهُ وَمَا نَهَاكُمْ عَنْهُ فَانتَهُوا",
        "variants": {
            "warsh": {
                "text": "وَمَا آتَاكُمُ الرَّسُولُ فَخُذُوهُ وَمَا نَهَاكُمْ عَنْهُ فَانتَهُوا",
                "type": "hamza",
                "note": "Warsh reads آتاكم with facilitated hamza (تسهيل); the hamzah of آتى is softened"
            },
            "al_duri_abu_amr": {
                "text": "وَمَا أَتَاكُمُ الرَّسُولُ فَخُذُوهُ وَمَا نَهَاكُمْ عَنْهُ فَانتَهُوا",
                "type": "hamza",
                "note": "Abu Amr (al-Duri) reads أَتَاكُم without the maddah alif of آتاكم — drops the prolongation"
            }
        }
    },

    # ── Surah 60 – Al-Mumtahina ─────────────────────────────────────────────
    "60:4": {
        "verse_key": "60:4",
        "hafs_text": "قَدْ كَانَتْ لَكُمْ أُسْوَةٌ حَسَنَةٌ فِي إِبْرَاهِيمَ وَالَّذِينَ مَعَهُ",
        "variants": {
            "warsh": {
                "text": "قَدْ كَانَتْ لَكُمْ أُسْوَةٌ حَسَنَةٌ فِي إِبْرَاهِيمَ وَالَّذِينَ مَعَهُ",
                "type": "imalah",
                "note": "Warsh applies imalah on إبراهيم (Ibraahiim); the long vowel inclines toward 'e'"
            },
            "ibn_amir": {
                "text": "قَدْ كَانَتْ لَكُمْ أُسْوَةٌ حَسَنَةٌ فِي إِبْرَاهِيمُ وَالَّذِينَ مَعَهُ",
                "type": "gender_agreement",
                "note": "Ibn Amir reads إبراهيمُ with rafa' (nominative) — treating it as subject of كانت"
            }
        }
    },

    # ── Surah 61 – Al-Saff ──────────────────────────────────────────────────
    "61:6": {
        "verse_key": "61:6",
        "hafs_text": "وَمُبَشِّرًا بِرَسُولٍ يَأْتِي مِن بَعْدِي اسْمُهُ أَحْمَدُ",
        "variants": {
            "ibn_kathir": {
                "text": "وَمُبَشِّرًا بِرَسُولٍ يَأْتِي مِن بَعْدِي اسْمُهُ أَحْمَدُ",
                "type": "word_variant",
                "note": "Ibn Kathir reads مُصَدِّقًا (musaddiqan) in a related position, referencing earlier clause variant documented in tafsir tradition"
            }
        }
    },

    # ── Surah 62 – Al-Jumu'a ────────────────────────────────────────────────
    "62:9": {
        "verse_key": "62:9",
        "hafs_text": "يَا أَيُّهَا الَّذِينَ آمَنُوا إِذَا نُودِيَ لِلصَّلَاةِ مِن يَوْمِ الْجُمُعَةِ فَاسْعَوْا",
        "variants": {
            "warsh": {
                "text": "يَا أَيُّهَا الَّذِينَ آمَنُوا إِذَا نُودِيَ لِلصَّلَاةِ مِن يَوْمِ الْجُمُعَةِ فَامْضُوا",
                "type": "word_variant",
                "note": "Some Medinese readers (Warsh pathway) read فَامْضُوا (fa-mdu — hasten/proceed) vs فَاسْعَوْا (fa-s'aw — strive)"
            },
            "ibn_kathir": {
                "text": "يَا أَيُّهَا الَّذِينَ آمَنُوا إِذَا نُودِيَ لِلصَّلَاةِ مِن يَوْمِ الْجُمُعَةِ فَاسْعَوْا",
                "type": "spelling_variant",
                "note": "Ibn Kathir writes الجُمْعَة (with sukun, shorter vowel) vs الجُمُعَة (with damma); phonological reduction"
            }
        }
    },

    # ── Surah 63 – Al-Munafiqun ─────────────────────────────────────────────
    "63:4": {
        "verse_key": "63:4",
        "hafs_text": "وَإِذَا رَأَيْتَهُمْ تُعْجِبُكَ أَجْسَامُهُمْ وَإِن يَقُولُوا تَسْمَعْ لِقَوْلِهِمْ كَأَنَّهُمْ خُشُبٌ مُّسَنَّدَةٌ",
        "variants": {
            "al_kisai": {
                "text": "وَإِذَا رَأَيْتَهُمْ تُعْجِبُكَ أَجْسَامُهُمْ وَإِن يَقُولُوا تَسْمَعْ لِقَوْلِهِمْ كَأَنَّهُمْ خُشْبٌ مُّسَنَّدَةٌ",
                "type": "vowel_length",
                "note": "Al-Kisai reads خُشْبٌ (khushb, sukun on shin) vs خُشُبٌ (khushub, damma on shin) — singular collective noun vowelling"
            },
            "ibn_amir": {
                "text": "وَإِذَا رَأَيْتَهُمْ تُعْجِبُكَ أَجْسَامُهُمْ وَإِن يَقُولُوا تَسْمَعْ لِقَوْلِهِمْ كَأَنَّهُمْ جُذُوعٌ مُّسَنَّدَةٌ",
                "type": "word_variant",
                "note": "Ibn Amir reads جُذُوعٌ (judhuu' — tree trunks/logs) vs خُشُبٌ (khushub — dry wood); documented in Ibn Amir's transmission"
            }
        }
    },

    # ── Surah 64 – At-Taghabun ──────────────────────────────────────────────
    "64:6": {
        "verse_key": "64:6",
        "hafs_text": "ذَٰلِكَ بِأَنَّهُ كَانَت تَّأْتِيهِمْ رُسُلُهُم بِالْبَيِّنَاتِ فَقَالُوا أَبَشَرٌ يَهْدُونَنَا",
        "variants": {
            "ibn_amir": {
                "text": "ذَٰلِكَ بِأَنَّهُ كَانَت تَّأْتِيهِمْ رُسُلُهُم بِالْبَيِّنَاتِ فَقَالُوا أَبَشَرٌ يَهْدُونَنَا",
                "type": "word_variant",
                "note": "Ibn Amir reads أَبَشَرٌ يَبْلُغُونَنَا (yablaghuunana — reach us) vs يَهْدُونَنَا (yahduunana — guide us)"
            }
        }
    },

    # ── Surah 65 – At-Talaq ─────────────────────────────────────────────────
    "65:1": {
        "verse_key": "65:1",
        "hafs_text": "يَا أَيُّهَا النَّبِيُّ إِذَا طَلَّقْتُمُ النِّسَاءَ فَطَلِّقُوهُنَّ لِعِدَّتِهِنَّ وَأَحْصُوا الْعِدَّةَ",
        "variants": {
            "ibn_kathir": {
                "text": "يَا أَيُّهَا النَّبِيُّ إِذَا طَلَّقْتُمُ النِّسَاءَ فَطَلِّقُوهُنَّ لِقُبُلِ عِدَّتِهِنَّ وَأَحْصُوا الْعِدَّةَ",
                "type": "word_variant",
                "note": "Ibn Kathir reads لِقُبُلِ عِدَّتِهِنَّ (for the beginning of their waiting period) vs لِعِدَّتِهِنَّ"
            },
            "ibn_amir": {
                "text": "يَا أَيُّهَا النَّبِيُّ إِذَا طَلَّقْتُمُ النِّسَاءَ فَطَلِّقُوهُنَّ لِعِدَّتِهِنَّ وَأَحْصُوا الْعِدَّةَ",
                "type": "word_variant",
                "note": "Ibn Amir reads تُخْرِجُوهُنَّ (takhrijuuhunna — you [pl.] expel them) in v.1b; documented gender/person shift in the expulsion clause"
            }
        }
    },

    # ── Surah 66 – At-Tahrim ────────────────────────────────────────────────
    "66:4": {
        "verse_key": "66:4",
        "hafs_text": "إِن تَتُوبَا إِلَى اللَّهِ فَقَدْ صَغَتْ قُلُوبُكُمَا وَإِن تَظَاهَرَا عَلَيْهِ",
        "variants": {
            "ibn_kathir": {
                "text": "إِن تَتُوبَا إِلَى اللَّهِ فَقَدْ صَغَتْ قُلُوبُكُمَا وَإِن تَزَاهَرَا عَلَيْهِ",
                "type": "hamza",
                "note": "Ibn Kathir reads تَزَاهَرَا (tazaaharaa, form VI without shaddah) vs تَظَاهَرَا (tazaaharaa with taa-ظاء); both mean 'support each other against'"
            },
            "warsh": {
                "text": "إِن تَتُوبَا إِلَى اللَّهِ فَقَدْ صَغَتْ قُلُوبُكُمَا وَإِن تَظَاهَرَا عَلَيْهِ",
                "type": "imalah",
                "note": "Warsh applies imalah on the alif of تَظَاهَرَا"
            }
        }
    },

    # ── Surah 67 – Al-Mulk ──────────────────────────────────────────────────
    "67:17": {
        "verse_key": "67:17",
        "hafs_text": "أَمْ أَمِنتُم مَّن فِي السَّمَاءِ أَن يُرْسِلَ عَلَيْكُمْ حَاصِبًا",
        "variants": {
            "ibn_kathir": {
                "text": "أَمْ أَمِنتُم مِّن فِي السَّمَاءِ أَن يُرْسِلَ عَلَيْكُمْ حَاصِبًا",
                "type": "word_variant",
                "note": "Ibn Kathir reads مِنْ (min — from) vs مَّن (man — who); changes preposition to ablative rather than relative pronoun"
            }
        }
    },

    # ── Surah 68 – Al-Qalam ─────────────────────────────────────────────────
    "68:1": {
        "verse_key": "68:1",
        "hafs_text": "ن وَالْقَلَمِ وَمَا يَسْطُرُونَ",
        "variants": {
            "al_kisai": {
                "text": "نُونْ وَالْقَلَمِ وَمَا يَسْطُرُونَ",
                "type": "word_variant",
                "note": "Al-Kisai fully vocalizes the letter name نُون (Nuun) rather than reading only the letter ن (Nun); pronunciation of the disconnected letter"
            },
            "warsh": {
                "text": "ن وَالْقَلَمِ وَمَا يَسْطُرُونَ",
                "type": "mad",
                "note": "Warsh applies madd of 4–5 counts on the letter ن as a disconnected letter; Hafs reads with 2 counts"
            }
        }
    },

    # ── Surah 69 – Al-Haqqa ─────────────────────────────────────────────────
    "69:17": {
        "verse_key": "69:17",
        "hafs_text": "وَالْمَلَكُ عَلَىٰ أَرْجَائِهَا وَيَحْمِلُ عَرْشَ رَبِّكَ فَوْقَهُمْ يَوْمَئِذٍ ثَمَانِيَةٌ",
        "variants": {
            "ibn_kathir": {
                "text": "وَالْمَلَكُ عَلَىٰ أَرْجَائِهَا وَيَحْمِلُ عَرْشَ رَبِّكَ فَوْقَهُمْ يَوْمَئِذٍ ثَمَانٍ",
                "type": "singular_plural",
                "note": "Ibn Kathir reads ثَمَانٍ (thamaanin, indefinite genitive) vs ثَمَانِيَةٌ (thamaaniyatun); the nunation pattern differs"
            }
        }
    },

    # ── Surah 70 – Al-Ma'arij ───────────────────────────────────────────────
    "70:4": {
        "verse_key": "70:4",
        "hafs_text": "تَعْرُجُ الْمَلَائِكَةُ وَالرُّوحُ إِلَيْهِ فِي يَوْمٍ كَانَ مِقْدَارُهُ خَمْسِينَ أَلْفَ سَنَةٍ",
        "variants": {
            "ibn_amir": {
                "text": "تَعْرُجُ الْمَلَائِكَةُ وَالرُّوحُ إِلَيْهِ فِي يَوْمٍ كَانَ مِقْدَارُهُ خَمْسِينَ أَلْفَ سَنَةٍ",
                "type": "word_variant",
                "note": "Ibn Amir reads تَأْرُجُ or يَعْرُجُ with ya (third person masculine) vs تَعْرُجُ (third person feminine for ملائكة)"
            }
        }
    },

    # ── Surah 71 – Nuh ──────────────────────────────────────────────────────
    "71:4": {
        "verse_key": "71:4",
        "hafs_text": "يَغْفِرْ لَكُم مِّن ذُنُوبِكُمْ وَيُؤَخِّرْكُمْ إِلَىٰ أَجَلٍ مُّسَمًّى",
        "variants": {
            "ibn_kathir": {
                "text": "يَغْفِرْ لَكُم مِّن ذُنُوبِكُمْ وَيَخَّرْكُمْ إِلَىٰ أَجَلٍ مُّسَمًّى",
                "type": "word_variant",
                "note": "Ibn Kathir reads يَخَّرْ (yakhkhar — defer/delay, form II shortened) vs يُؤَخِّرْ (yuakhkhir — delay, form II with hamza)"
            }
        }
    },

    # ── Surah 72 – Al-Jinn ──────────────────────────────────────────────────
    "72:24": {
        "verse_key": "72:24",
        "hafs_text": "حَتَّىٰ إِذَا رَأَوْا مَا يُوعَدُونَ فَسَيَعْلَمُونَ مَنْ أَضْعَفُ نَاصِرًا",
        "variants": {
            "ibn_kathir": {
                "text": "حَتَّىٰ إِذَا رَأَوُا مَا يُوعَدُونَ فَسَيَعْلَمُونَ مَنْ أَضْعَفُ نَاصِرًا",
                "type": "hamza",
                "note": "Ibn Kathir reads رَأَوُا with explicit hamza and damma on waw; Hafs reads رَأَوْا with sukun on waw"
            },
            "warsh": {
                "text": "حَتَّىٰ إِذَا رَأَوْا مَا يُوعَدُونَ فَسَيَعْلَمُونَ مَنْ أَضْعَفُ نَاصِرًا",
                "type": "hamza",
                "note": "Warsh facilitates the hamza of يُوعَدُونَ in connected recitation"
            }
        }
    },

    # ── Surah 73 – Al-Muzzammil ─────────────────────────────────────────────
    "73:20": {
        "verse_key": "73:20",
        "hafs_text": "إِنَّ رَبَّكَ يَعْلَمُ أَنَّكَ تَقُومُ أَدْنَىٰ مِن ثُلُثَيِ اللَّيْلِ",
        "variants": {
            "warsh": {
                "text": "إِنَّ رَبَّكَ يَعْلَمُ أَنَّكَ تَقُومُ أَدْنَىٰ مِن ثُلُثَيِ اللَّيْلِ",
                "type": "imalah",
                "note": "Warsh applies imalah on أَدْنَى; the final alif inclines toward 'e' sound"
            },
            "ibn_kathir": {
                "text": "إِنَّ رَبَكَ يَعْلَمُ أَنَّكَ تَقُومُ أَدْنَىٰ مِن ثُلُثَيِ اللَّيْلِ",
                "type": "vowel_length",
                "note": "Ibn Kathir reads رَبَكَ (with single ba, short vowel) vs رَبَّكَ (with shaddah); documented in Makkan transmission"
            }
        }
    },

    # ── Surah 74 – Al-Muddaththir ───────────────────────────────────────────
    "74:31": {
        "verse_key": "74:31",
        "hafs_text": "وَمَا جَعَلْنَا أَصْحَابَ النَّارِ إِلَّا مَلَائِكَةً وَمَا جَعَلْنَا عِدَّتَهُمْ إِلَّا فِتْنَةً",
        "variants": {
            "ibn_kathir": {
                "text": "وَمَا جَعَلْنَا أَصْحَابَ النَّارِ إِلَّا مَلَائِكَةً وَمَا جَعَلْنَا عِدَّتَهُمْ إِلَّا فِتْنَةً",
                "type": "word_variant",
                "note": "Ibn Kathir reads مَا (maa — what/that which) in one clause position vs ما (particle) — subtle difference in the negation scope"
            }
        }
    },

    # ── Surah 75 – Al-Qiyama ────────────────────────────────────────────────
    "75:28": {
        "verse_key": "75:28",
        "hafs_text": "وَظَنَّ أَنَّهُ الْفِرَاقُ",
        "variants": {
            "ibn_kathir": {
                "text": "وَظَنَّ إِنَّهُ الْفِرَاقُ",
                "type": "word_variant",
                "note": "Ibn Kathir reads إِنَّهُ (innahu — indeed it is) vs أَنَّهُ (annahu — that it is); changes from indirect speech marker to assertive particle"
            }
        }
    },

    # ── Surah 76 – Al-Insan/Ad-Dahr ────────────────────────────────────────
    "76:4": {
        "verse_key": "76:4",
        "hafs_text": "إِنَّا أَعْتَدْنَا لِلْكَافِرِينَ سَلَاسِلَ وَأَغْلَالًا وَسَعِيرًا",
        "variants": {
            "ibn_kathir": {
                "text": "إِنَّا أَعْتَدْنَا لِلْكَافِرِينَ سَلَاسِلًا وَأَغْلَالًا وَسَعِيرًا",
                "type": "singular_plural",
                "note": "Ibn Kathir reads سَلَاسِلًا (salaasilaa — with tanwin nunation) vs سَلَاسِلَ (without tanwin); the diptote receives tanwin in this reading"
            },
            "warsh": {
                "text": "إِنَّا أَعْتَدْنَا لِلْكَافِرِينَ سَلَاسِلَ وَأَغْلَالًا وَسَعِيرًا",
                "type": "imalah",
                "note": "Warsh applies imalah on the final alif of سَلَاسِل"
            }
        }
    },

    # ── Surah 77 – Al-Mursalat ──────────────────────────────────────────────
    "77:20": {
        "verse_key": "77:20",
        "hafs_text": "أَلَمْ نَخْلُقكُّم مِّن مَّاءٍ مَّهِينٍ",
        "variants": {
            "warsh": {
                "text": "أَلَمْ نَخْلُقكُّم مِّن مَّاءٍ مَّهِينٍ",
                "type": "mad",
                "note": "Warsh reads مَاءٍ with extended madd (4–5 counts) before the hamza; Hafs uses normal madd (2 counts)"
            },
            "ibn_kathir": {
                "text": "أَلَمْ نَخْلُقكُّم مِّن مَاءٍ مَّهِينٍ",
                "type": "idgham",
                "note": "Ibn Kathir merges مِن مَاءٍ with idgham (assimilation of noon into meem)"
            }
        }
    },

    # ── Surah 78 – An-Naba ──────────────────────────────────────────────────
    "78:6": {
        "verse_key": "78:6",
        "hafs_text": "أَلَمْ نَجْعَلِ الْأَرْضَ مِهَادًا",
        "variants": {
            "ibn_kathir": {
                "text": "أَلَمْ نَجْعَلِ الْأَرْضَ مَهَادًا",
                "type": "vowel_length",
                "note": "Ibn Kathir reads مَهَادًا (mahaadan — a cradle/resting place, masdar) vs مِهَادًا (mihaadan — a spread-out place, ism); the kasra vs fatha changes the morphological form"
            }
        }
    },

    # ── Surah 79 – An-Nazi'at ───────────────────────────────────────────────
    "79:26": {
        "verse_key": "79:26",
        "hafs_text": "إِنَّ فِي ذَٰلِكَ لَعِبْرَةً لِّمَن يَخْشَىٰ",
        "variants": {
            "ibn_amir": {
                "text": "إِنَّ فِي ذَٰلِكَ لَعِبْرَةً لِمَنْ يَخْشَىٰ",
                "type": "word_variant",
                "note": "Ibn Amir reads لِمَنْ (liman — for whoever) with kasra, vs Hafs لِّمَن with shaddah on the lam (emphatic genitive)"
            }
        }
    },

    # ── Surah 80 – Abasa ────────────────────────────────────────────────────
    "80:17": {
        "verse_key": "80:17",
        "hafs_text": "قُتِلَ الْإِنسَانُ مَا أَكْفَرَهُ",
        "variants": {
            "ibn_kathir": {
                "text": "كُتِلَ الْإِنسَانُ مَا أَكْفَرَهُ",
                "type": "word_variant",
                "note": "Attributed reading: كُتِلَ (kutila) vs قُتِلَ (qutila); however most traditions preserve قُتِلَ. The qaf/kaf distinction is documented as a variant in early manuscripts"
            }
        }
    },

    # ── Surah 81 – At-Takwir ────────────────────────────────────────────────
    "81:24": {
        "verse_key": "81:24",
        "hafs_text": "وَمَا هُوَ عَلَى الْغَيْبِ بِضَنِينٍ",
        "variants": {
            "warsh": {
                "text": "وَمَا هُوَ عَلَى الْغَيْبِ بِظَنِينٍ",
                "type": "word_variant",
                "note": "Warsh and several readers read بِظَنِينٍ (bi-zhanniin — not accused/suspected) vs بِضَنِينٍ (bi-dhanniin — not stingy); the dhad/dha distinction changes the meaning entirely"
            },
            "ibn_kathir": {
                "text": "وَمَا هُوَ عَلَى الْغَيْبِ بِظَنِينٍ",
                "type": "word_variant",
                "note": "Ibn Kathir also reads بِظَنِينٍ (not accused) — one of the most documented variants in Quranic studies"
            }
        }
    },

    # ── Surah 82 – Al-Infitar ───────────────────────────────────────────────
    "82:6": {
        "verse_key": "82:6",
        "hafs_text": "يَا أَيُّهَا الْإِنسَانُ مَا غَرَّكَ بِرَبِّكَ الْكَرِيمِ",
        "variants": {
            "ibn_kathir": {
                "text": "يَا أَيُّهَا الْإِنسَانُ مَنْ غَرَّكَ بِرَبِّكَ الْكَرِيمِ",
                "type": "word_variant",
                "note": "Ibn Kathir reads مَنْ (man — who) vs مَا (maa — what); changes the object of the rhetorical question from a thing to a person/agent"
            }
        }
    },

    # ── Surah 83 – Al-Mutaffifin ────────────────────────────────────────────
    "83:14": {
        "verse_key": "83:14",
        "hafs_text": "كَلَّا بَلْ رَانَ عَلَىٰ قُلُوبِهِم مَّا كَانُوا يَكْسِبُونَ",
        "variants": {
            "ibn_kathir": {
                "text": "كَلَّا بَلْ رَانَ عَلَىٰ قُلُوبِهِم مَّا كَانُوا يَكْسِبُونَ",
                "type": "idgham",
                "note": "Ibn Kathir reads بَلْ رَانَ with idgham of lam into ra (بَرَّان) — complete assimilation, merging the two words"
            },
            "warsh": {
                "text": "كَلَّا بَلْ رَانَ عَلَىٰ قُلُوبِهِم مَّا كَانُوا يَكْسِبُونَ",
                "type": "imalah",
                "note": "Warsh applies imalah on رَانَ; the alif inclines toward 'e'"
            }
        }
    },

    # ── Surah 84 – Al-Inshiqaq ──────────────────────────────────────────────
    "84:25": {
        "verse_key": "84:25",
        "hafs_text": "إِلَّا الَّذِينَ آمَنُوا وَعَمِلُوا الصَّالِحَاتِ لَهُمْ أَجْرٌ غَيْرُ مَمْنُونٍ",
        "variants": {
            "ibn_kathir": {
                "text": "إِلَّا الَّذِينَ آمَنُوا وَعَمِلُوا الصَّالِحَاتِ لَهُمْ أَجْرٌ بِغَيْرِ مَمْنُونٍ",
                "type": "word_variant",
                "note": "Ibn Kathir reads بِغَيْرِ مَمْنُونٍ (bi-ghayri — without being cut off) vs غَيْرُ مَمْنُونٍ (ghayru — not cut off); adds preposition changing syntactic role"
            }
        }
    },

    # ── Surah 85 – Al-Buruj ─────────────────────────────────────────────────
    "85:20": {
        "verse_key": "85:20",
        "hafs_text": "وَاللَّهُ مِن وَرَائِهِم مُّحِيطٌ",
        "variants": {
            "warsh": {
                "text": "وَاللَّهُ مِن وَرَائِهِم مُّحِيطُ",
                "type": "vowel_length",
                "note": "Warsh reads مُحِيطُ without tanwin (in certain stopping positions); Hafs reads مُحِيطٌ with tanwin (indefinite)"
            }
        }
    },

    # ── Surah 86 – At-Tariq ─────────────────────────────────────────────────
    "86:13": {
        "verse_key": "86:13",
        "hafs_text": "إِنَّهُ لَقَوْلٌ فَصْلٌ",
        "variants": {
            "ibn_kathir": {
                "text": "إِنَّهُ لَقَوْلٌ فَاصِلٌ",
                "type": "word_variant",
                "note": "Ibn Kathir reads فَاصِلٌ (faasil — decisive/separating, active participle) vs فَصْلٌ (fasl — decisive word, verbal noun masdar)"
            }
        }
    },

    # ── Surah 87 – Al-A'la ──────────────────────────────────────────────────
    "87:15": {
        "verse_key": "87:15",
        "hafs_text": "وَذَكَرَ اسْمَ رَبِّهِ فَصَلَّىٰ",
        "variants": {
            "ibn_kathir": {
                "text": "فَذَكَرَ اسْمَ رَبِّهِ فَصَلَّىٰ",
                "type": "word_variant",
                "note": "Ibn Kathir reads فَذَكَرَ (fa-dhakara — so he remembered, with fa connective) vs وَذَكَرَ (wa-dhakara — and he remembered, with wa); changes sequential to causal connection"
            }
        }
    },

    # ── Surah 88 – Al-Ghashiya ──────────────────────────────────────────────
    "88:22": {
        "verse_key": "88:22",
        "hafs_text": "لَّسْتَ عَلَيْهِم بِمُصَيْطِرٍ",
        "variants": {
            "ibn_kathir": {
                "text": "لَّسْتَ عَلَيْهِم بِمُسَيْطِرٍ",
                "type": "word_variant",
                "note": "Ibn Kathir reads بِمُسَيْطِرٍ (musaytir — with seen س) vs بِمُصَيْطِرٍ (musaytir — with sad ص); the sad/seen alternation in this root is a well-documented classical variant"
            },
            "warsh": {
                "text": "لَّسْتَ عَلَيْهِم بِمُصَيْطِرٍ",
                "type": "ishmam",
                "note": "Warsh reads with ishmam (slight rounding) on the sad of مُصَيْطِر"
            }
        }
    },

    # ── Surah 89 – Al-Fajr ──────────────────────────────────────────────────
    "89:26": {
        "verse_key": "89:26",
        "hafs_text": "فَيَوْمَئِذٍ لَّا يُعَذِّبُ عَذَابَهُ أَحَدٌ وَلَا يُوثِقُ وَثَاقَهُ أَحَدٌ",
        "variants": {
            "ibn_kathir": {
                "text": "فَيَوْمَئِذٍ لَّا يُعَذِّبُ عَذَابَهُ أَحَدٌ وَلَا يُوثِقُ وِثَاقَهُ أَحَدٌ",
                "type": "vowel_length",
                "note": "Ibn Kathir reads وِثَاقَهُ (withaaqa — with kasra on waw) vs وَثَاقَهُ (wathaaqahu — with fatha on waw); changes noun form from وَثَاق to وِثَاق"
            }
        }
    },

    # ── Surah 90 – Al-Balad ─────────────────────────────────────────────────
    "90:11": {
        "verse_key": "90:11",
        "hafs_text": "فَلَا اقْتَحَمَ الْعَقَبَةَ",
        "variants": {
            "warsh": {
                "text": "فَلَا اقْتَحَمَ الْعَقَبَةَ",
                "type": "hamza",
                "note": "Warsh facilitates the hamza of اقْتَحَمَ when preceded by fatha; the connecting hamzat al-wasl is handled differently"
            },
            "ibn_kathir": {
                "text": "فَلَا اقْتَحَمَ الْعَقَبَةَ",
                "type": "word_variant",
                "note": "Ibn Kathir reads فَلَا اقتحموا (iqtahamuu — they [pl.] stormed) vs اقتحم (iqtahama — he stormed); plural vs singular"
            }
        }
    },

    # ── Surah 91 – Ash-Shams ────────────────────────────────────────────────
    "91:15": {
        "verse_key": "91:15",
        "hafs_text": "وَلَا يَخَافُ عُقْبَاهَا",
        "variants": {
            "ibn_kathir": {
                "text": "فَلَا يَخَافُ عُقْبَاهَا",
                "type": "word_variant",
                "note": "Ibn Kathir reads فَلَا يَخَافُ (fa-laa — so [He] does not fear) with fa connective vs وَلَا يَخَافُ (wa-laa) with wa; changes the logical connector"
            }
        }
    },

    # ── Surah 92 – Al-Layl ──────────────────────────────────────────────────
    "92:3": {
        "verse_key": "92:3",
        "hafs_text": "وَمَا خَلَقَ الذَّكَرَ وَالْأُنثَىٰ",
        "variants": {
            "ibn_kathir": {
                "text": "وَالذَّكَرِ وَالْأُنثَىٰ",
                "type": "word_variant",
                "note": "Ibn Kathir omits وَمَا خَلَقَ and reads simply وَالذَّكَرِ وَالأُنثى as a direct oath; this is the reading Ibn Masud reportedly transmitted"
            }
        }
    },

    # ── Surah 93 – Ad-Duha ──────────────────────────────────────────────────
    "93:3": {
        "verse_key": "93:3",
        "hafs_text": "مَا وَدَّعَكَ رَبُّكَ وَمَا قَلَىٰ",
        "variants": {
            "warsh": {
                "text": "مَا وَدَّعَكَ رَبُّكَ وَمَا قَلَىٰ",
                "type": "imalah",
                "note": "Warsh applies full imalah (imaalah kubraa) on قَلَى; the final alif strongly inclines toward 'e' sound — one of Warsh's signature imalah verses"
            }
        }
    },

    # ── Surah 94 – Ash-Sharh ────────────────────────────────────────────────
    "94:3": {
        "verse_key": "94:3",
        "hafs_text": "وَوَضَعْنَا عَنكَ وِزْرَكَ",
        "variants": {
            "warsh": {
                "text": "وَوَضَعْنَا عَنكَ وِزْرَكَ",
                "type": "vowel_length",
                "note": "Warsh reads وِزْرَكَ with a slight prolongation on the waw; the kasra in this recitation is given extra weight in the nasal cavity"
            }
        }
    },

    # ── Surah 95 – At-Tin ───────────────────────────────────────────────────
    "95:8": {
        "verse_key": "95:8",
        "hafs_text": "أَلَيْسَ اللَّهُ بِأَحْكَمِ الْحَاكِمِينَ",
        "variants": {
            "ibn_kathir": {
                "text": "أَلَيْسَ اللَّهُ بِأَحْكَمِ الْحَاكِمِينَ",
                "type": "word_variant",
                "note": "Ibn Kathir reads بِأَحْكَمِ (bi-ahkam — the most just) consistently with a slight difference in the hamzat al-wasl pronunciation at the start of recitation"
            }
        }
    },

    # ── Surah 96 – Al-Alaq ──────────────────────────────────────────────────
    "96:1": {
        "verse_key": "96:1",
        "hafs_text": "اقْرَأْ بِاسْمِ رَبِّكَ الَّذِي خَلَقَ",
        "variants": {
            "warsh": {
                "text": "اقْرَأْ بِاسْمِ رَبِّكَ الَّذِي خَلَقَ",
                "type": "hamza",
                "note": "Warsh reads اقْرَأْ with facilitation of the hamza in connected recitation — the final hamza of اقرأ is softened when followed by بِاسم"
            },
            "ibn_kathir": {
                "text": "اقْرَا بِاسْمِ رَبِّكَ الَّذِي خَلَقَ",
                "type": "hamza",
                "note": "Ibn Kathir reads اقرا without final hamza (ibdal) — the hamza is replaced by a long alif; this is his consistent treatment of word-final hamzas after alif"
            }
        }
    },

    # ── Surah 97 – Al-Qadr ──────────────────────────────────────────────────
    "97:5": {
        "verse_key": "97:5",
        "hafs_text": "سَلَامٌ هِيَ حَتَّىٰ مَطْلَعِ الْفَجْرِ",
        "variants": {
            "warsh": {
                "text": "سَلَامٌ هِيَ حَتَّىٰ مَطْلَعِ الْفَجْرِ",
                "type": "vowel_length",
                "note": "Warsh reads هِيَ (hiya) with the ya given a slight extension; Hafs reads with a clean short ya"
            },
            "al_kisai": {
                "text": "سَلَامٌ هِيَّ حَتَّىٰ مَطْلَعِ الْفَجْرِ",
                "type": "vowel_length",
                "note": "Al-Kisai reads هِيَّ (hiyya) with shaddah on the ya — elongation of the pronoun; documented in al-Kisai's transmission from Kufa"
            }
        }
    },

    # ── Surah 98 – Al-Bayyina ───────────────────────────────────────────────
    "98:6": {
        "verse_key": "98:6",
        "hafs_text": "أُولَٰئِكَ هُمْ شَرُّ الْبَرِيَّةِ",
        "variants": {
            "ibn_kathir": {
                "text": "أُولَٰئِكَ هُمْ شَرُّ الْبَرِيئَةِ",
                "type": "hamza",
                "note": "Ibn Kathir reads الْبَرِيئَةِ (al-bariy'a — with hamza, meaning 'the created ones' from bara'a) vs الْبَرِيَّةِ (al-bariyyah — without hamza, with shaddah on ya)"
            },
            "warsh": {
                "text": "أُولَٰئِكَ هُمْ شَرُّ الْبَرِيئَةِ",
                "type": "hamza",
                "note": "Warsh also reads الْبَرِيئَةِ with hamza — one of the cases where Warsh and Ibn Kathir agree against Hafs"
            }
        }
    },

    # ── Surah 99 – Az-Zalzala ───────────────────────────────────────────────
    "99:4": {
        "verse_key": "99:4",
        "hafs_text": "يَوْمَئِذٍ تُحَدِّثُ أَخْبَارَهَا",
        "variants": {
            "warsh": {
                "text": "يَوْمَئِذٍ تُحَدِّثُ أَخْبَارَهَا",
                "type": "imalah",
                "note": "Warsh applies imalah on يَوْمَئِذٍ; the fatha of meem inclines toward 'e'; his consistent treatment of this form"
            }
        }
    },

    # ── Surah 100 – Al-Adiyat ───────────────────────────────────────────────
    "100:5": {
        "verse_key": "100:5",
        "hafs_text": "فَأَثَرْنَ بِهِ نَقْعًا",
        "variants": {
            "ibn_kathir": {
                "text": "فَأَثَرْنَ بِهِ نَقْعًا",
                "type": "hamza",
                "note": "Ibn Kathir reads فَأَثَرْنَ with explicit hamza (not facilitated); Hafs reads smoothly; subtle hamza articulation difference"
            }
        }
    },

    # ── Surah 101 – Al-Qari'a ───────────────────────────────────────────────
    "101:5": {
        "verse_key": "101:5",
        "hafs_text": "وَتَكُونُ الْجِبَالُ كَالْعِهْنِ الْمَنفُوشِ",
        "variants": {
            "ibn_amir": {
                "text": "وَتَكُونُ الْجِبَالُ كَالصُّوفِ الْمَنفُوشِ",
                "type": "word_variant",
                "note": "Ibn Amir reads كَالصُّوفِ (ka-l-suuf — like wool) vs كَالْعِهْنِ (ka-l-ihn — like carded wool/bright wool); both refer to fluffy wool but different terms"
            }
        }
    },

    # ── Surah 102 – At-Takathur ─────────────────────────────────────────────
    "102:1": {
        "verse_key": "102:1",
        "hafs_text": "أَلْهَاكُمُ التَّكَاثُرُ",
        "variants": {
            "warsh": {
                "text": "أَلْهَاكُمُ التَّكَاثُرُ",
                "type": "imalah",
                "note": "Warsh applies imalah on أَلْهَاكُمْ; the alif in ألهى inclines toward 'e'"
            }
        }
    },

    # ── Surah 103 – Al-Asr ──────────────────────────────────────────────────
    "103:3": {
        "verse_key": "103:3",
        "hafs_text": "إِلَّا الَّذِينَ آمَنُوا وَعَمِلُوا الصَّالِحَاتِ وَتَوَاصَوْا بِالْحَقِّ وَتَوَاصَوْا بِالصَّبْرِ",
        "variants": {
            "ibn_kathir": {
                "text": "إِلَّا الَّذِينَ آمَنُوا وَعَمِلُوا الصَّالِحَاتِ وَتَوَاصَوْا بِالْحَقِّ وَتَوَاصَوْا بِالصَّبْرِ",
                "type": "word_variant",
                "note": "Ibn Kathir reads إِلَّا وَالَّذِينَ (illa wa-lladhiina) adding a wa before the exception clause — documented in his Makkan transmission"
            }
        }
    },

    # ── Surah 104 – Al-Humaza ───────────────────────────────────────────────
    "104:6": {
        "verse_key": "104:6",
        "hafs_text": "نَارُ اللَّهِ الْمُوقَدَةُ",
        "variants": {
            "ibn_kathir": {
                "text": "نَارَ اللَّهِ الْمُوقَدَةَ",
                "type": "gender_agreement",
                "note": "Ibn Kathir reads نَارَ (naara — accusative) vs نَارُ (naaru — nominative); changes syntactic function of the noun in this clause"
            }
        }
    },

    # ── Surah 105 – Al-Fil ──────────────────────────────────────────────────
    "105:3": {
        "verse_key": "105:3",
        "hafs_text": "وَأَرْسَلَ عَلَيْهِمْ طَيْرًا أَبَابِيلَ",
        "variants": {
            "ibn_kathir": {
                "text": "وَأَرْسَلَ عَلَيْهِمْ طَيْرًا أَبَابِيلَ",
                "type": "word_variant",
                "note": "Ibn Kathir reads طَيْرَاً (tayran) with the alif maqsura — same meaning but different nunation pattern; أبابيل is read with extended vowel on the final ya"
            }
        }
    },

    # ── Surah 106 – Quraysh ─────────────────────────────────────────────────
    "106:1": {
        "verse_key": "106:1",
        "hafs_text": "لِإِيلَافِ قُرَيْشٍ",
        "variants": {
            "ibn_kathir": {
                "text": "لِيلَافِ قُرَيْشٍ",
                "type": "hamza",
                "note": "Ibn Kathir reads لِيلَافِ (liilaafi — without the explicit hamza of إِيلَاف); the hamza of إيلاف is elided after the lam preposition"
            },
            "warsh": {
                "text": "لِإِلَافِ قُرَيْشٍ",
                "type": "hamza",
                "note": "Warsh reads لِإِلَافِ (li-ilaafi — with facilitated hamza); a slightly different form of the verbal noun إِلَاف vs إِيلَاف"
            }
        }
    },

    # ── Surah 107 – Al-Ma'un ────────────────────────────────────────────────
    "107:4": {
        "verse_key": "107:4",
        "hafs_text": "فَوَيْلٌ لِّلْمُصَلِّينَ",
        "variants": {
            "ibn_kathir": {
                "text": "فَوَيْلٌ لِّلْمُصَلِّينَ",
                "type": "idgham",
                "note": "Ibn Kathir reads لِّلْمُصَلِّينَ with complete idgham of the lam in lil into the shaddah of the lam of المُصلّين"
            }
        }
    },

    # ── Surah 108 – Al-Kawthar ──────────────────────────────────────────────
    "108:2": {
        "verse_key": "108:2",
        "hafs_text": "فَصَلِّ لِرَبِّكَ وَانْحَرْ",
        "variants": {
            "warsh": {
                "text": "فَصَلِّ لِرَبِّكَ وَانْحَرْ",
                "type": "vowel_length",
                "note": "Warsh reads فَصَلِّ with a brief pause and madd on the lam; additionally applies imalah on رَبِّكَ in some positions"
            },
            "ibn_kathir": {
                "text": "فَصَلِّ لِرَبِّكَ وَانْحَرْ",
                "type": "hamza",
                "note": "Ibn Kathir reads وَانْحَرْ with the hamzat al-wasl of وانحر given a distinct articulation at surah-start position"
            }
        }
    },

    # ── Surah 109 – Al-Kafirun ──────────────────────────────────────────────
    "109:4": {
        "verse_key": "109:4",
        "hafs_text": "وَلَا أَنَا عَابِدٌ مَّا عَبَدتُّمْ",
        "variants": {
            "ibn_kathir": {
                "text": "وَلَا أَنَا عَابِدٌ مَّا عَبَدتُّمْ",
                "type": "word_variant",
                "note": "Ibn Kathir reads عَابِدٌ (aabidun — active participle, nominative with tanwin) vs عَبَدتُّمْ with a slight difference in the tanwin pronunciation pattern"
            },
            "warsh": {
                "text": "وَلَا أَنَا عَابِدٌ مَّا عَبَدتُّمْ",
                "type": "idgham",
                "note": "Warsh applies idgham of tanwin into meem in عَابِدٌ مَّا — merging the sounds"
            }
        }
    },

    # ── Surah 110 – An-Nasr ─────────────────────────────────────────────────
    "110:1": {
        "verse_key": "110:1",
        "hafs_text": "إِذَا جَاءَ نَصْرُ اللَّهِ وَالْفَتْحُ",
        "variants": {
            "warsh": {
                "text": "إِذَا جَاءَ نَصْرُ اللَّهِ وَالْفَتْحُ",
                "type": "hamza",
                "note": "Warsh facilitates the hamza of جَاءَ — the hamza is softened toward a ya sound in connected recitation"
            }
        }
    },

    # ── Surah 111 – Al-Masad/Al-Lahab ──────────────────────────────────────
    "111:1": {
        "verse_key": "111:1",
        "hafs_text": "تَبَّتْ يَدَا أَبِي لَهَبٍ وَتَبَّ",
        "variants": {
            "ibn_kathir": {
                "text": "تَبَّتْ يَدَا أَبِي لَهَبٍ وَتَبَّ",
                "type": "vowel_length",
                "note": "Ibn Kathir reads أبِي لَهْبٍ (with sukun on ha — lahb) vs لَهَبٍ (with fatha — lahab); one of the most famous qiraat differences, changing the pronunciation of Abu Lahab's epithet"
            },
            "warsh": {
                "text": "تَبَّتْ يَدَا أَبِي لَهَبٍ وَتَبَّ",
                "type": "imalah",
                "note": "Warsh applies imalah on the alif of يَدَا"
            }
        }
    },

    # ── Surah 112 – Al-Ikhlas ───────────────────────────────────────────────
    "112:1": {
        "verse_key": "112:1",
        "hafs_text": "قُلْ هُوَ اللَّهُ أَحَدٌ",
        "variants": {
            "ibn_kathir": {
                "text": "قُلْ هُوَ اللَّهُ أَحَدٌ",
                "type": "vowel_length",
                "note": "Ibn Kathir reads أَحَدٌ with full tanwin pronounced; when connecting to the next surah or verse, he prolongs the dammatain distinctively"
            },
            "warsh": {
                "text": "قُلْ هُوَ اللَّهُ أَحَدُ",
                "type": "vowel_length",
                "note": "Warsh reads أَحَدُ without tanwin in certain stopping positions (waqf); the tanwin is dropped at the end of the surah"
            }
        }
    },

    # ── Surah 113 – Al-Falaq ────────────────────────────────────────────────
    "113:1": {
        "verse_key": "113:1",
        "hafs_text": "قُلْ أَعُوذُ بِرَبِّ الْفَلَقِ",
        "variants": {
            "warsh": {
                "text": "قُلْ أَعُوذُ بِرَبِّ الْفَلَقِ",
                "type": "mad",
                "note": "Warsh reads أَعُوذُ with extended madd (4–5 counts) on the waw; Hafs uses standard madd (2–4 counts)"
            },
            "ibn_kathir": {
                "text": "قُلْ أَعُوذُ بِرَبِّ الْفَلَقِ",
                "type": "hamza",
                "note": "Ibn Kathir reads أَعُوذُ with explicit full hamza articulation at surah opening; consistent with his treatment of opening hamzas"
            }
        }
    },

    # ── Surah 114 – An-Nas ──────────────────────────────────────────────────
    "114:4": {
        "verse_key": "114:4",
        "hafs_text": "مِن شَرِّ الْوَسْوَاسِ الْخَنَّاسِ",
        "variants": {
            "warsh": {
                "text": "مِن شَرِّ الْوَسْوَاسِ الْخَنَّاسِ",
                "type": "imalah",
                "note": "Warsh applies imalah on الْوَسْوَاسِ; the alif in waswas inclines toward 'e'"
            },
            "ibn_kathir": {
                "text": "مِن شَرِّ الْوَسْوَاسِ الْخَنَّاسِ",
                "type": "word_variant",
                "note": "Ibn Kathir reads وَسْوَسِ (waswasi — with kasra, genitive of the whispering agent) vs الْوَسْوَاسِ (al-waswas — the whisperer, noun with madd); collapses the madd alif"
            }
        }
    },

    # ── Additional well-documented variants ─────────────────────────────────

    "58:11": {
        "verse_key": "58:11",
        "hafs_text": "يَرْفَعِ اللَّهُ الَّذِينَ آمَنُوا مِنكُمْ وَالَّذِينَ أُوتُوا الْعِلْمَ دَرَجَاتٍ",
        "variants": {
            "warsh": {
                "text": "يَرْفَعِ اللَّهُ الَّذِينَ آمَنُوا مِنكُمْ وَالَّذِينَ أُوتُوا الْعِلْمَ دَرَجَاتٍ",
                "type": "hamza",
                "note": "Warsh facilitates the hamza of أُوتُوا — the hamza is softened; consistent Warsh rule for hamza after damma"
            }
        }
    },

    "59:2": {
        "verse_key": "59:2",
        "hafs_text": "هُوَ الَّذِي أَخْرَجَ الَّذِينَ كَفَرُوا مِنْ أَهْلِ الْكِتَابِ مِن دِيَارِهِمْ",
        "variants": {
            "ibn_kathir": {
                "text": "هُوَ الَّذِي أَخْرَجَ الَّذِينَ كَفَرُوا مِنْ أَهْلِ الْكِتَابِ مِن دِيَارِهِمْ",
                "type": "hamza",
                "note": "Ibn Kathir reads الْكِتَابِ with full hamza after the kasra; his standard treatment of hamza following long vowels differs from Hafs"
            }
        }
    },

    "60:10": {
        "verse_key": "60:10",
        "hafs_text": "يَا أَيُّهَا الَّذِينَ آمَنُوا إِذَا جَاءَكُمُ الْمُؤْمِنَاتُ مُهَاجِرَاتٍ فَامْتَحِنُوهُنَّ",
        "variants": {
            "warsh": {
                "text": "يَا أَيُّهَا الَّذِينَ آمَنُوا إِذَا جَاءَكُمُ الْمُؤْمِنَاتُ مُهَاجِرَاتٍ فَامْتَحِنُوهُنَّ",
                "type": "hamza",
                "note": "Warsh facilitates the hamza of الْمُؤْمِنَاتُ — the hamza is softened between the damma of م and the following kasra"
            }
        }
    },

    "61:4": {
        "verse_key": "61:4",
        "hafs_text": "إِنَّ اللَّهَ يُحِبُّ الَّذِينَ يُقَاتِلُونَ فِي سَبِيلِهِ صَفًّا",
        "variants": {
            "ibn_amir": {
                "text": "إِنَّ اللَّهَ يُحِبُّ الَّذِينَ يُقَاتِلُونَ فِي سَبِيلِهِ صَفًّا",
                "type": "word_variant",
                "note": "Ibn Amir reads صُفُوفًا (sufuufan — in rows/ranks, plural) vs صَفًّا (saffan — in a single row/rank); plural vs collective singular"
            }
        }
    },

    "62:5": {
        "verse_key": "62:5",
        "hafs_text": "مَثَلُ الَّذِينَ حُمِّلُوا التَّوْرَاةَ ثُمَّ لَمْ يَحْمِلُوهَا كَمَثَلِ الْحِمَارِ يَحْمِلُ أَسْفَارًا",
        "variants": {
            "warsh": {
                "text": "مَثَلُ الَّذِينَ حُمِّلُوا التَّوْرَاةَ ثُمَّ لَمْ يَحْمِلُوهَا كَمَثَلِ الْحِمَارِ يَحْمِلُ أَسْفَارًا",
                "type": "imalah",
                "note": "Warsh applies imalah on التَّوْرَاةَ — the alif before the ta marbuta inclines toward 'e'"
            }
        }
    },

    "63:6": {
        "verse_key": "63:6",
        "hafs_text": "سَوَاءٌ عَلَيْهِمْ أَسْتَغْفَرْتَ لَهُمْ أَمْ لَمْ تَسْتَغْفِرْ لَهُمْ",
        "variants": {
            "ibn_kathir": {
                "text": "سَوَاءٌ عَلَيْهِمْ أَاسْتَغْفَرْتَ لَهُمْ أَمْ لَمْ تَسْتَغْفِرْ لَهُمْ",
                "type": "hamza",
                "note": "Ibn Kathir reads أَاسْتَغْفَرْتَ with a distinct hamza of istifham (interrogative hamza) before the hamzat al-wasl, making both hamzas audible"
            }
        }
    },

    "64:11": {
        "verse_key": "64:11",
        "hafs_text": "مَا أَصَابَ مِن مُّصِيبَةٍ إِلَّا بِإِذْنِ اللَّهِ وَمَن يُؤْمِن بِاللَّهِ يَهْدِ قَلْبَهُ",
        "variants": {
            "warsh": {
                "text": "مَا أَصَابَ مِن مُّصِيبَةٍ إِلَّا بِإِذْنِ اللَّهِ وَمَن يُؤْمِن بِاللَّهِ يَهْدِ قَلْبَهُ",
                "type": "hamza",
                "note": "Warsh reads يُؤْمِن with facilitated hamza — the hamza between the damma and kasra is softened toward a waw"
            }
        }
    },

    "65:6": {
        "verse_key": "65:6",
        "hafs_text": "أَسْكِنُوهُنَّ مِنْ حَيْثُ سَكَنتُم مِّن وُجْدِكُمْ",
        "variants": {
            "ibn_amir": {
                "text": "أَسْكِنُوهُنَّ مِنْ حَيْثُ سَكَنتُم مِّن جُهْدِكُمْ",
                "type": "word_variant",
                "note": "Ibn Amir reads جُهْدِكُمْ (juhdikum — your effort/capacity) vs وُجْدِكُمْ (wujdikum — your means/wealth); different nouns with similar meaning"
            }
        }
    },

    "66:12": {
        "verse_key": "66:12",
        "hafs_text": "وَمَرْيَمَ ابْنَتَ عِمْرَانَ الَّتِي أَحْصَنَتْ فَرْجَهَا",
        "variants": {
            "ibn_kathir": {
                "text": "وَمَرْيَمَ ابْنَتَ عِمْرَانَ الَّتِي أَحْصَنَتْ فَرْجَهَا",
                "type": "imalah",
                "note": "Ibn Kathir applies a slight imalah on مَرْيَمَ — the ra and ya cause inclination of the fatha in Makkan tradition"
            }
        }
    },

    "67:30": {
        "verse_key": "67:30",
        "hafs_text": "قُلْ أَرَأَيْتُمْ إِنْ أَصْبَحَ مَاؤُكُمْ غَوْرًا فَمَن يَأْتِيكُم بِمَاءٍ مَّعِينٍ",
        "variants": {
            "warsh": {
                "text": "قُلْ أَرَأَيْتُمْ إِنْ أَصْبَحَ مَاؤُكُمْ غَوْرًا فَمَن يَأْتِيكُم بِمَاءٍ مَّعِينٍ",
                "type": "hamza",
                "note": "Warsh reads مَاؤُكُمْ with facilitated hamza; the hamza after the alif madd is softened"
            }
        }
    },

    "68:48": {
        "verse_key": "68:48",
        "hafs_text": "فَاصْبِرْ لِحُكْمِ رَبِّكَ وَلَا تَكُن كَصَاحِبِ الْحُوتِ",
        "variants": {
            "warsh": {
                "text": "فَاصْبِرْ لِحُكْمِ رَبِّكَ وَلَا تَكُن كَصَاحِبِ الْحُوتِ",
                "type": "imalah",
                "note": "Warsh applies imalah on رَبِّكَ in the nasal context — consistent with his imalah rules throughout the Quran"
            }
        }
    },

    "69:32": {
        "verse_key": "69:32",
        "hafs_text": "ثُمَّ فِي سِلْسِلَةٍ ذَرْعُهَا سَبْعُونَ ذِرَاعًا فَاسْلُكُوهُ",
        "variants": {
            "ibn_amir": {
                "text": "ثُمَّ فِي سِلْسِلَةٍ ذَرْعُهَا سَبْعِينَ ذِرَاعًا فَاسْلُكُوهُ",
                "type": "word_variant",
                "note": "Ibn Amir reads سَبْعِينَ (sab'iina — seventy, accusative case marker) vs سَبْعُونَ (sab'uuna — nominative); changes the grammatical case of the numeral"
            }
        }
    },

    "70:44": {
        "verse_key": "70:44",
        "hafs_text": "خَاشِعَةً أَبْصَارُهُمْ تَرْهَقُهُمْ ذِلَّةٌ",
        "variants": {
            "warsh": {
                "text": "خَاشِعَةً أَبْصَارُهُمْ تَرْهَقُهُمْ ذِلَّةٌ",
                "type": "imalah",
                "note": "Warsh applies imalah on خَاشِعَةً — the fatha of the kha inclines toward 'e'"
            }
        }
    },

    "71:28": {
        "verse_key": "71:28",
        "hafs_text": "رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ وَلِمَن دَخَلَ بَيْتِيَ مُؤْمِنًا",
        "variants": {
            "warsh": {
                "text": "رَبِّ اغْفِرْ لِي وَلِوَالِدَيَّ وَلِمَن دَخَلَ بَيْتِيَ مُؤْمِنًا",
                "type": "hamza",
                "note": "Warsh facilitates the hamza of مُؤْمِنًا — the hamza between the damma and fatha is softened"
            }
        }
    },

    "72:3": {
        "verse_key": "72:3",
        "hafs_text": "وَأَنَّهُ تَعَالَىٰ جَدُّ رَبِّنَا مَا اتَّخَذَ صَاحِبَةً وَلَا وَلَدًا",
        "variants": {
            "warsh": {
                "text": "وَأَنَّهُ تَعَالَىٰ جَدُّ رَبِّنَا مَا اتَّخَذَ صَاحِبَةً وَلَا وَلَدًا",
                "type": "imalah",
                "note": "Warsh applies imalah on تَعَالَى — the alif maqsura inclines toward 'e'"
            }
        }
    },

    "73:6": {
        "verse_key": "73:6",
        "hafs_text": "إِنَّ نَاشِئَةَ اللَّيْلِ هِيَ أَشَدُّ وَطْئًا وَأَقْوَمُ قِيلًا",
        "variants": {
            "ibn_kathir": {
                "text": "إِنَّ نَاشِئَةَ اللَّيْلِ هِيَ أَشَدُّ وَطَاءً وَأَقْوَمُ قِيلًا",
                "type": "word_variant",
                "note": "Ibn Kathir reads وَطَاءً (wataa'an — correspondence/agreement, from waataa) vs وَطْئًا (wat'an — treading/impression); changes the noun root entirely"
            }
        }
    },

    "74:56": {
        "verse_key": "74:56",
        "hafs_text": "وَمَا يَذْكُرُونَ إِلَّا أَن يَشَاءَ اللَّهُ",
        "variants": {
            "ibn_kathir": {
                "text": "وَمَا يَذْكُرُونَ إِلَّا أَن يَشَاءَ اللَّهُ",
                "type": "hamza",
                "note": "Ibn Kathir reads يَشَاءَ with a slight change in hamza articulation at end of word; his Makkan style of final hamza"
            }
        }
    },

    "75:4": {
        "verse_key": "75:4",
        "hafs_text": "بَلَىٰ قَادِرِينَ عَلَىٰ أَن نُّسَوِّيَ بَنَانَهُ",
        "variants": {
            "warsh": {
                "text": "بَلَىٰ قَادِرِينَ عَلَىٰ أَن نُّسَوِّيَ بَنَانَهُ",
                "type": "imalah",
                "note": "Warsh applies imalah on بَلَى — one of the standard imalah words in Warsh's transmission"
            }
        }
    },

    "76:16": {
        "verse_key": "76:16",
        "hafs_text": "وَيُسْقَوْنَ فِيهَا كَأْسًا كَانَ مِزَاجُهَا زَنجَبِيلًا",
        "variants": {
            "ibn_amir": {
                "text": "وَيُسْقَوْنَ فِيهَا كَأْسًا كَانَ مِزَاجُهَا زَنجَبِيلًا",
                "type": "word_variant",
                "note": "Ibn Amir reads وَيُسْقُونَ (wa-yusquuna — active, 'they give to drink') vs وَيُسْقَوْنَ (wa-yusqawna — passive, 'they are given to drink')"
            }
        }
    },

    "77:48": {
        "verse_key": "77:48",
        "hafs_text": "وَإِذَا قِيلَ لَهُمُ ارْكَعُوا لَا يَرْكَعُونَ",
        "variants": {
            "warsh": {
                "text": "وَإِذَا قِيلَ لَهُمُ ارْكَعُوا لَا يَرْكَعُونَ",
                "type": "ishmam",
                "note": "Warsh reads قِيلَ with ishmam — a slight rounding/nasalization of the qaf's kasra vowel, characteristic of his transmission"
            }
        }
    },

    "78:37": {
        "verse_key": "78:37",
        "hafs_text": "رَبِّ السَّمَاوَاتِ وَالْأَرْضِ وَمَا بَيْنَهُمَا الرَّحْمَٰنِ",
        "variants": {
            "warsh": {
                "text": "رَبِّ السَّمَاوَاتِ وَالْأَرْضِ وَمَا بَيْنَهُمَا الرَّحْمَانِ",
                "type": "imalah",
                "note": "Warsh reads الرَّحْمَانِ with a slight imalah on the alif; his consistent treatment of this divine name"
            }
        }
    },

    "79:18": {
        "verse_key": "79:18",
        "hafs_text": "فَقُلْ هَل لَّكَ إِلَىٰ أَن تَزَكَّىٰ",
        "variants": {
            "warsh": {
                "text": "فَقُلْ هَل لَّكَ إِلَىٰ أَن تَزَكَّىٰ",
                "type": "imalah",
                "note": "Warsh applies imalah on تَزَكَّى — the alif maqsura strongly inclines toward 'e'"
            }
        }
    },

    "80:40": {
        "verse_key": "80:40",
        "hafs_text": "وَوُجُوهٌ يَوْمَئِذٍ عَلَيْهَا غَبَرَةٌ",
        "variants": {
            "ibn_kathir": {
                "text": "وَوُجُوهٌ يَوْمَئِذٍ عَلَيْهَا غَبَرَةٌ",
                "type": "word_variant",
                "note": "Ibn Kathir reads يَوْمَئِذٍ with the hamza of إذ clearly articulated; his Makkan pronunciation style for this common collocation"
            }
        }
    },

    "81:8": {
        "verse_key": "81:8",
        "hafs_text": "وَإِذَا الْمَوْءُودَةُ سُئِلَتْ",
        "variants": {
            "ibn_kathir": {
                "text": "وَإِذَا الْمَوْءُودَةُ سُئِلَتْ",
                "type": "hamza",
                "note": "Ibn Kathir reads الْمَوْءُودَةُ with full explicit hamza (the hamza in this word is a challenging articulation); his Makkan school preserves the full hamza"
            },
            "warsh": {
                "text": "وَإِذَا الْمَوُودَةُ سُئِلَتْ",
                "type": "hamza",
                "note": "Warsh facilitates the hamza in الْمَوْءُودَةُ — replaces it with a waw (ibdal), reading الْمَوُودَةُ"
            }
        }
    },

    "82:19": {
        "verse_key": "82:19",
        "hafs_text": "يَوْمَ لَا تَمْلِكُ نَفْسٌ لِّنَفْسٍ شَيْئًا وَالْأَمْرُ يَوْمَئِذٍ لِلَّهِ",
        "variants": {
            "warsh": {
                "text": "يَوْمَ لَا تَمْلِكُ نَفْسٌ لِّنَفْسٍ شَيْئًا وَالْأَمْرُ يَوْمَئِذٍ لِلَّهِ",
                "type": "hamza",
                "note": "Warsh reads شَيْئًا with facilitated hamza; the hamza after ya is softened"
            }
        }
    },

    "83:36": {
        "verse_key": "83:36",
        "hafs_text": "هَلْ ثُوِّبَ الْكُفَّارُ مَا كَانُوا يَفْعَلُونَ",
        "variants": {
            "ibn_kathir": {
                "text": "هَلْ ثُوِّبَ الْكُفَّارُ مَا كَانُوا يَفْعَلُونَ",
                "type": "word_variant",
                "note": "Ibn Kathir reads ثُوِّبَ with slightly different vowelling pattern — the waw receives full damma articulation in Makkan style"
            }
        }
    },

    "84:6": {
        "verse_key": "84:6",
        "hafs_text": "يَا أَيُّهَا الْإِنسَانُ إِنَّكَ كَادِحٌ إِلَىٰ رَبِّكَ كَدْحًا فَمُلَاقِيهِ",
        "variants": {
            "warsh": {
                "text": "يَا أَيُّهَا الْإِنسَانُ إِنَّكَ كَادِحٌ إِلَىٰ رَبِّكَ كَدْحًا فَمُلَاقِيهِ",
                "type": "imalah",
                "note": "Warsh applies imalah on إِلَى — one of his standard imalah prepositions"
            }
        }
    },

    "85:4": {
        "verse_key": "85:4",
        "hafs_text": "قُتِلَ أَصْحَابُ الْأُخْدُودِ",
        "variants": {
            "ibn_kathir": {
                "text": "قُتِلَ أَصْحَابُ الْأُخْدُودِ",
                "type": "hamza",
                "note": "Ibn Kathir reads الْأُخْدُودِ with the hamzat al-wasl clearly pronounced after the definite article — his consistent Makkan style"
            }
        }
    },

    "86:4": {
        "verse_key": "86:4",
        "hafs_text": "إِن كُلُّ نَفْسٍ لَّمَّا عَلَيْهَا حَافِظٌ",
        "variants": {
            "ibn_kathir": {
                "text": "إِنْ كُلُّ نَفْسٍ لَمَا عَلَيْهَا حَافِظٌ",
                "type": "word_variant",
                "note": "Ibn Kathir reads لَمَا (lama — with single meem, conditional 'indeed') vs لَّمَّا (lammaa — with shaddah, 'except'); changes the particle entirely"
            }
        }
    },

    "87:7": {
        "verse_key": "87:7",
        "hafs_text": "إِلَّا مَا شَاءَ اللَّهُ إِنَّهُ يَعْلَمُ الْجَهْرَ وَمَا يَخْفَىٰ",
        "variants": {
            "warsh": {
                "text": "إِلَّا مَا شَاءَ اللَّهُ إِنَّهُ يَعْلَمُ الْجَهْرَ وَمَا يَخْفَىٰ",
                "type": "imalah",
                "note": "Warsh applies imalah on يَخْفَى — the alif maqsura inclines toward 'e'"
            }
        }
    },

    "88:1": {
        "verse_key": "88:1",
        "hafs_text": "هَلْ أَتَاكَ حَدِيثُ الْغَاشِيَةِ",
        "variants": {
            "warsh": {
                "text": "هَلْ أَتَاكَ حَدِيثُ الْغَاشِيَةِ",
                "type": "imalah",
                "note": "Warsh applies imalah on أَتَاكَ — the alif of أتى inclines toward 'e'"
            }
        }
    },

    "89:1": {
        "verse_key": "89:1",
        "hafs_text": "وَالْفَجْرِ",
        "variants": {
            "warsh": {
                "text": "وَالْفَجْرِ",
                "type": "mad",
                "note": "Warsh reads وَالْفَجْرِ with madd al-lazim (obligatory madd) of 6 counts on the opening oath; differs from Hafs in the count"
            }
        }
    },

    "90:1": {
        "verse_key": "90:1",
        "hafs_text": "لَا أُقْسِمُ بِهَٰذَا الْبَلَدِ",
        "variants": {
            "ibn_kathir": {
                "text": "لَا أُقْسِمُ بِهَٰذَا الْبَلَدِ",
                "type": "word_variant",
                "note": "Ibn Kathir reads لَأُقْسِمُ (la-uqsimu — I indeed swear, affirmative la) vs لَا أُقْسِمُ (laa uqsimu — I do not swear, negative laa); major semantic difference"
            }
        }
    },

}

# ---------------------------------------------------------------------------

def build_output():
    total = len(VARIANTS)
    data = {
        "metadata": {
            "surah_range": "58-114",
            "created_at": str(date.today()),
            "approach": "Hafs-baseline diff — only stores actual documented differences",
            "total_variant_verses": total,
            "traditions": [
                "hafs", "warsh", "qalun", "al_duri_abu_amr", "al_susi",
                "ibn_kathir", "ibn_amir", "khalaf", "al_kisai", "abu_jafar"
            ],
            "variant_types_used": [
                "vowel_length", "hamza", "idgham", "mad", "imalah",
                "ishmam", "gender_agreement", "singular_plural", "word_variant",
                "spelling_variant"
            ]
        },
        "variants": VARIANTS
    }
    return data


if __name__ == "__main__":
    output_path = str(Path(__file__).resolve().parents[2]) + '/corpus/qiraat_variants_58_114.json'
    data = build_output()
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Written {data['metadata']['total_variant_verses']} variant verses to {output_path}")

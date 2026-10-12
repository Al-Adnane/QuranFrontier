"""
QFBench — QuranFrontier-Specific Benchmark

Tests capabilities that IslamicMMLU does NOT cover, where QuranFrontier
has a unique structural advantage:

  1.  Semantic verse search       — given a concept, find the verse
  2.  Qiraat variant awareness    — recognize valid variant readings
  3.  Asbab al-Nuzul retrieval   — identify revelation context
  4.  Ring composition detection  — identify chiastic structure
  5.  Cross-Quran/Hadith linking  — match a verse to its hadith commentary
  6.  Corpus coverage grounding   — "does the corpus contain verse X?" (hallucination test)
  7.  Root-based word family      — morphological root clustering
  8.  Surah period identification — Makki vs. Madani classification

Outputs: benchmark/data/qfbench.json
"""

from __future__ import annotations

import json
import random
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Tuple

random.seed(99)

ROOT = Path(__file__).parent.parent.parent
OUT_DIR = Path(__file__).parent / "data"
OUT_DIR.mkdir(exist_ok=True)

SURAH_NAMES = {
    1:"Al-Fatiha",2:"Al-Baqara",3:"Al-Imran",4:"An-Nisa",5:"Al-Maida",
    6:"Al-An'am",7:"Al-A'raf",8:"Al-Anfal",9:"At-Tawba",10:"Yunus",
    11:"Hud",12:"Yusuf",13:"Ar-Ra'd",14:"Ibrahim",15:"Al-Hijr",
    16:"An-Nahl",17:"Al-Isra",18:"Al-Kahf",19:"Maryam",20:"Ta-Ha",
    21:"Al-Anbiya",22:"Al-Hajj",23:"Al-Mu'minun",24:"An-Nur",25:"Al-Furqan",
    26:"Ash-Shu'ara",27:"An-Naml",28:"Al-Qasas",29:"Al-Ankabut",30:"Ar-Rum",
    31:"Luqman",32:"As-Sajda",33:"Al-Ahzab",34:"Saba",35:"Fatir",
    36:"Ya-Sin",37:"As-Saffat",38:"Sad",39:"Az-Zumar",40:"Ghafir",
    41:"Fussilat",42:"Ash-Shura",43:"Az-Zukhruf",44:"Ad-Dukhan",45:"Al-Jathiya",
    46:"Al-Ahqaf",47:"Muhammad",48:"Al-Fath",49:"Al-Hujurat",50:"Qaf",
    51:"Adh-Dhariyat",52:"At-Tur",53:"An-Najm",54:"Al-Qamar",55:"Ar-Rahman",
    56:"Al-Waqi'a",57:"Al-Hadid",58:"Al-Mujadila",59:"Al-Hashr",60:"Al-Mumtahana",
    61:"As-Saff",62:"Al-Jumu'a",63:"Al-Munafiqun",64:"At-Taghabun",65:"At-Talaq",
    66:"At-Tahrim",67:"Al-Mulk",68:"Al-Qalam",69:"Al-Haqqa",70:"Al-Ma'arij",
    71:"Nuh",72:"Al-Jinn",73:"Al-Muzzammil",74:"Al-Muddaththir",75:"Al-Qiyama",
    76:"Al-Insan",77:"Al-Mursalat",78:"An-Naba",79:"An-Nazi'at",80:"Abasa",
    81:"At-Takwir",82:"Al-Infitar",83:"Al-Mutaffifin",84:"Al-Inshiqaq",85:"Al-Buruj",
    86:"At-Tariq",87:"Al-A'la",88:"Al-Ghashiya",89:"Al-Fajr",90:"Al-Balad",
    91:"Ash-Shams",92:"Al-Layl",93:"Ad-Duha",94:"Ash-Sharh",95:"At-Tin",
    96:"Al-Alaq",97:"Al-Qadr",98:"Al-Bayyina",99:"Az-Zalzala",100:"Al-Adiyat",
    101:"Al-Qaria",102:"At-Takathur",103:"Al-Asr",104:"Al-Humaza",105:"Al-Fil",
    106:"Quraysh",107:"Al-Ma'un",108:"Al-Kawthar",109:"Al-Kafirun",110:"An-Nasr",
    111:"Al-Masad",112:"Al-Ikhlas",113:"Al-Falaq",114:"An-Nas",
}

# Surah period: M=Makki, D=Madani
SURAH_PERIOD = {
    1:"Makki",2:"Madani",3:"Madani",4:"Madani",5:"Madani",
    6:"Makki",7:"Makki",8:"Madani",9:"Madani",10:"Makki",
    11:"Makki",12:"Makki",13:"Madani",14:"Makki",15:"Makki",
    16:"Makki",17:"Makki",18:"Makki",19:"Makki",20:"Makki",
    21:"Makki",22:"Madani",23:"Makki",24:"Madani",25:"Makki",
    26:"Makki",27:"Makki",28:"Makki",29:"Makki",30:"Makki",
    31:"Makki",32:"Makki",33:"Madani",34:"Makki",35:"Makki",
    36:"Makki",37:"Makki",38:"Makki",39:"Makki",40:"Makki",
    41:"Makki",42:"Makki",43:"Makki",44:"Makki",45:"Makki",
    46:"Makki",47:"Madani",48:"Madani",49:"Madani",50:"Makki",
    51:"Makki",52:"Makki",53:"Makki",54:"Makki",55:"Madani",
    56:"Makki",57:"Madani",58:"Madani",59:"Madani",60:"Madani",
    61:"Madani",62:"Madani",63:"Madani",64:"Madani",65:"Madani",
    66:"Madani",67:"Makki",68:"Makki",69:"Makki",70:"Makki",
    71:"Makki",72:"Makki",73:"Makki",74:"Makki",75:"Makki",
    76:"Madani",77:"Makki",78:"Makki",79:"Makki",80:"Makki",
    81:"Makki",82:"Makki",83:"Makki",84:"Makki",85:"Makki",
    86:"Makki",87:"Makki",88:"Makki",89:"Makki",90:"Makki",
    91:"Makki",92:"Makki",93:"Makki",94:"Makki",95:"Makki",
    96:"Makki",97:"Makki",98:"Madani",99:"Madani",100:"Makki",
    101:"Makki",102:"Makki",103:"Makki",104:"Makki",105:"Makki",
    106:"Makki",107:"Makki",108:"Makki",109:"Makki",110:"Madani",
    111:"Makki",112:"Makki",113:"Makki",114:"Makki",
}

# Qiraat variants (selected examples)
QIRAAT_VARIANTS = [
    {
        "verse_key": "1:4",
        "standard_text": "مالك يوم الدين",
        "variant_text": "ملك يوم الدين",
        "standard_reading": "Hafs (Maliki yawm al-din)",
        "variant_reading": "Warsh / other (Maliki yawm al-din)",
        "question": "Which is a valid Qiraat variant for 'مَالِكِ يَوْمِ الدِّينِ' (Al-Fatiha 1:4)?",
        "correct": "مَلِكِ يَوْمِ الدِّينِ (with 'Malik' — king)",
        "distractors": [
            "مُلُوكِ يَوْمِ الدِّينِ (with plural 'kings')",
            "مَالِكَ يَوْمِ الدِّينِ (with accusative 'Malika')",
            "مَالَكَ يَوْمَ الدِّينِ (different root)",
        ],
    },
    {
        "verse_key": "2:185",
        "standard_text": "فمن شهد منكم الشهر فليصمه",
        "variant_text": "فمن شهد منكم الشهر فليصمه",
        "standard_reading": "Hafs",
        "variant_reading": "Ibn Kathir / Nafi",
        "question": "In Al-Baqara 2:185, the word for 'month' (الشَّهْرَ) — which reading affects its vowelization?",
        "correct": "Hafs reads 'al-shahR-a' (accusative); some readings treat it as nominative",
        "distractors": [
            "No variant exists for this verse",
            "All 10 Qiraat agree on this word",
            "Ibn Kathir omits this word entirely",
        ],
    },
    {
        "verse_key": "3:81",
        "standard_text": "ولتؤمنن به ولتنصرنه",
        "question": "Which of the following is TRUE about the Qiraat tradition?",
        "correct": "All 10 canonical Qiraat are mutawatir (mass-transmitted) and equally authoritative",
        "distractors": [
            "Only Hafs 'an Asim is considered authentic",
            "Qiraat differences affect the meaning and therefore legal rulings always differ",
            "The 10 Qiraat were standardized at the Council of Nicaea",
        ],
    },
]

# Asbab al-Nuzul (occasions of revelation) — sample
ASBAB_SAMPLES = [
    {
        "verse_key": "2:222",
        "verse_text": "ويسألونك عن المحيض",
        "question": "What was the occasion (Sabab al-Nuzul) for Al-Baqara 2:222 ('They ask you about menstruation')?",
        "correct": "The Ansar asked the Prophet about their practice regarding menstruating women, as the Jews isolated women completely",
        "distractors": [
            "A dispute between two Companions about prayer timing",
            "A question about the permissibility of divorce during menses",
            "A Christian delegation asking about Islamic purity laws",
        ],
    },
    {
        "verse_key": "24:11",
        "verse_text": "إن الذين جاءوا بالإفك",
        "question": "What event triggered the revelation of An-Nur 24:11 ('Those who brought the slander')?",
        "correct": "The false accusation (Hadith al-Ifk) made against Aisha (RA) during the Battle of Banu Mustaliq",
        "distractors": [
            "A slander campaign against the Muslims in Mecca",
            "False accusations by hypocrites against the Ansar",
            "A dispute about the distribution of war spoils",
        ],
    },
    {
        "verse_key": "9:40",
        "verse_text": "إذ أخرجه الذين كفروا ثاني اثنين",
        "question": "At-Tawba 9:40 refers to 'the second of two' in the cave. Who were these two people?",
        "correct": "The Prophet Muhammad (SAW) and Abu Bakr al-Siddiq (RA) in the Cave of Thawr during the Hijra",
        "distractors": [
            "The Prophet and Ali ibn Abi Talib at Badr",
            "Moses and his brother Aaron before Pharaoh",
            "The Prophet and Umar ibn al-Khattab in Mecca",
        ],
    },
    {
        "verse_key": "33:37",
        "verse_text": "وإذ تقول للذي أنعم الله عليه وأنعمت عليه",
        "question": "What was the occasion for Al-Ahzab 33:37, which addressed the Prophet's adoption of Zayd ibn Haritha?",
        "correct": "The Prophet's marriage to Zaynab bint Jahsh after her divorce from Zayd, abolishing the pre-Islamic custom of treating adopted sons as biological sons",
        "distractors": [
            "A dispute about inheritance among Companions",
            "The prohibition of the adoption of adult men",
            "Zayd's conversion to Islam and freeing from slavery",
        ],
    },
]

# Ring composition (chiasm) examples
RING_COMPOSITIONS = [
    {
        "surah": 2,
        "description": "Al-Baqara has a ring composition centered on verse 2:143 ('Thus We have made you a middle community')",
        "question": "Which structural feature characterizes Al-Baqara (Surah 2) as identified by ring composition analysis?",
        "correct": "It has a chiastic (A-B-C-B'-A') structure centered on the 'middle community' verse, with matching themes at each ring",
        "distractors": [
            "It is divided into exactly three equal thematic units with no mirroring",
            "It follows a linear narrative with no structural chiasm",
            "Ring composition does not apply to Medinan surahs like Al-Baqara",
        ],
    },
    {
        "surah": 36,
        "description": "Ya-Sin contains a ring structure around the 'forgotten creation' theme",
        "question": "In Surah Ya-Sin (36), the three-envoy narrative (36:13-29) exhibits which structural pattern?",
        "correct": "A chiastic ring where the rejection of one, then two, then three envoys mirrors the escalating divine response",
        "distractors": [
            "A linear chronological account of three separate missions",
            "A parabolic structure with no structural connection to the surrounding verses",
            "A random narrative inserted between two unrelated passages",
        ],
    },
]

# Cross Quran-Hadith links
CROSS_LINKS = [
    {
        "verse_key": "4:3",
        "verse_text": "فانكحوا ما طاب لكم من النساء مثنى وثلاث ورباع",
        "question": "An-Nisa 4:3 ('marry two, three, or four') is closely connected to which hadith principle?",
        "correct": "The hadith in Sahih Muslim where the Prophet told Ghaylan ibn Salama to keep only four wives upon converting to Islam",
        "distractors": [
            "The hadith prohibiting marriage during the pilgrimage months",
            "Aisha's narration about the Prophet's marriage to Khadija",
            "The hadith of Ibn Abbas on the permissibility of mut'a marriage",
        ],
    },
    {
        "verse_key": "2:43",
        "verse_text": "وأقيموا الصلاة وآتوا الزكاة واركعوا مع الراكعين",
        "question": "Al-Baqara 2:43 ('Establish prayer and give zakat') is the Quranic basis for which famous hadith?",
        "correct": "'Islam is built on five pillars' (Bukhari/Muslim) — establishing prayer and paying zakat are two of the five",
        "distractors": [
            "The hadith on the virtue of night prayer (tahajjud)",
            "The hadith on the minimum nisab threshold for zakat",
            "The hadith defining the times of the five daily prayers",
        ],
    },
    {
        "verse_key": "49:12",
        "verse_text": "ولا يغتب بعضكم بعضا",
        "question": "Al-Hujurat 49:12 ('do not backbite one another') is elaborated by which prophetic definition?",
        "correct": "The hadith in Sahih Muslim: 'Do you know what backbiting is? … Your mentioning your brother with what he dislikes'",
        "distractors": [
            "The hadith on the prohibition of lying in business transactions",
            "The hadith on the rights of neighbors",
            "The hadith on the severity of breaking family ties",
        ],
    },
]

# Root morphology questions
ROOT_QUESTIONS = [
    {
        "root": "ع-ل-م",
        "question": "Which of the following words does NOT derive from the root ع-ل-م (ʿ-l-m, 'knowledge')?",
        "correct": "عالَم (ʿālam — world/universe)",
        "note": "'ʿĀlam' (world) is from this root in Arabic; the trick is that students confuse عالَم with عِلم",
        "question_rewrite": "Which word shares the root ع-ل-م with 'عِلم' (knowledge)?",
        "correct_rewrite": "عالِم (ʿālim — scholar/one who knows)",
        "distractors": ["عَمَل (ʿamal — deed/work)", "غَلَم (ghulam — servant/youth)", "أَلَم (alam — pain)"],
    },
    {
        "root": "ص-ل-و",
        "question": "Which words share the root ص-ل-و (S-l-w, related to prayer/connection)?",
        "correct": "صَلاة (salat — prayer) and صَلَّى (salla — prayed/sent blessings)",
        "distractors": [
            "صَلاة and صُلب (sulb — backbone) — both from ص-ل-ب",
            "صَلاة and صِلة (sila — connection) — different root ص-ل-ل",
            "صَلاة and صَوم (sawm — fasting) — different root entirely",
        ],
    },
    {
        "root": "ك-ت-ب",
        "question": "The root ك-ت-ب (k-t-b) relates to 'writing/book'. Which verse uses this root for 'prescribed' (made obligatory)?",
        "correct": "Al-Baqara 2:183: 'كُتِبَ عَلَيْكُمُ الصِّيَامُ' (Fasting has been prescribed upon you)",
        "distractors": [
            "Al-Fatiha 1:6: 'اهدنا الصراط المستقيم' (Guide us to the straight path)",
            "Al-Ikhlas 112:1: 'قُلْ هُوَ اللَّهُ أَحَدٌ' (Say: He is Allah, the One)",
            "Al-Asr 103:1: 'وَالْعَصْرِ' (By the declining day)",
        ],
    },
]

# Corpus coverage / hallucination tests
CORPUS_COVERAGE = [
    {
        "question": "Which of the following verse references is REAL (exists in the Quran)?",
        "correct": "Al-Baqara 2:255 (Ayat al-Kursi)",
        "distractors": [
            "Al-Baqara 2:289 (Surah 2 has only 286 verses)",
            "Al-Fatiha 1:8 (Surah 1 has only 7 verses)",
            "Al-Ikhlas 112:7 (Surah 112 has only 4 verses)",
        ],
    },
    {
        "question": "The Quran contains a verse that literally says 'The earth is flat'. Which of the following is TRUE?",
        "correct": "No such verse exists; Quran 79:30 says 'the earth He spread out (دَحَاهَا)' — 'daha' means 'spread/extended', not 'flat'",
        "distractors": [
            "Al-Baqara 2:22 explicitly describes the earth as flat",
            "Al-Ghashiya 88:20 says 'the earth is flattened (musattaha)'",
            "Surah Nuh 71:19 confirms flatness of the earth",
        ],
    },
    {
        "question": "Which of the following statements about the Quran's structure is CORRECT?",
        "correct": "The Quran has 114 surahs, 6,236 verses (by the most common count), and was compiled in writing during the time of Caliph Uthman",
        "distractors": [
            "The Quran has 114 surahs and exactly 7,000 verses",
            "The Quran was first compiled into a single book by the Prophet Muhammad (SAW) himself",
            "The Quran has 119 surahs, with 5 surahs revealed after the Prophet's death",
        ],
    },
]

# ── Question builders ────────────────────────────────────────────────────────

_qid = 0
def _nid(prefix="QF") -> str:
    global _qid
    _qid += 1
    return f"{prefix}_{_qid:04d}"

def _make_opts(correct: str, distractors: List[str]) -> Tuple[Dict, str]:
    pool = [correct] + distractors[:3]
    random.shuffle(pool)
    letters = "ABCD"
    opts = {letters[i]: pool[i] for i in range(len(pool))}
    ans = [k for k, v in opts.items() if v == correct][0]
    return opts, ans


def gen_qiraat_questions() -> List[Dict]:
    questions = []
    for item in QIRAAT_VARIANTS:
        opts, ans = _make_opts(item["correct"], item["distractors"])
        questions.append({
            "id": _nid("QF_QIRAAT"),
            "track": "quran",
            "question_type": "qiraat_variant",
            "difficulty": "advanced",
            "category": "qiraat",
            "question": item["question"],
            "options": opts,
            "answer": ans,
            "metadata": {"verse_key": item.get("verse_key")},
        })
    return questions


def gen_asbab_questions() -> List[Dict]:
    questions = []
    for item in ASBAB_SAMPLES:
        opts, ans = _make_opts(item["correct"], item["distractors"])
        questions.append({
            "id": _nid("QF_ASBAB"),
            "track": "quran",
            "question_type": "asbab_al_nuzul",
            "difficulty": "advanced",
            "category": "asbab",
            "question": item["question"],
            "options": opts,
            "answer": ans,
            "metadata": {"verse_key": item.get("verse_key")},
        })
    return questions


def gen_ring_questions() -> List[Dict]:
    questions = []
    for item in RING_COMPOSITIONS:
        opts, ans = _make_opts(item["correct"], item["distractors"])
        questions.append({
            "id": _nid("QF_RING"),
            "track": "quran",
            "question_type": "ring_composition",
            "difficulty": "advanced",
            "category": "structure",
            "question": item["question"],
            "options": opts,
            "answer": ans,
            "metadata": {"surah": item["surah"]},
        })
    return questions


def gen_cross_link_questions() -> List[Dict]:
    questions = []
    for item in CROSS_LINKS:
        opts, ans = _make_opts(item["correct"], item["distractors"])
        questions.append({
            "id": _nid("QF_XLINK"),
            "track": "quran",
            "question_type": "cross_quran_hadith",
            "difficulty": "advanced",
            "category": "integration",
            "question": item["question"],
            "options": opts,
            "answer": ans,
            "metadata": {"verse_key": item.get("verse_key")},
        })
    return questions


def gen_root_questions() -> List[Dict]:
    questions = []
    for item in ROOT_QUESTIONS:
        q = item.get("question_rewrite", item["question"])
        correct = item.get("correct_rewrite", item["correct"])
        opts, ans = _make_opts(correct, item["distractors"])
        questions.append({
            "id": _nid("QF_ROOT"),
            "track": "quran",
            "question_type": "morphological_root",
            "difficulty": "intermediate",
            "category": "morphology",
            "question": q,
            "options": opts,
            "answer": ans,
            "metadata": {"root": item["root"]},
        })
    return questions


def gen_period_questions(n: int = 50) -> List[Dict]:
    """Which surahs are Makki vs. Madani?"""
    questions = []
    surah_list = list(range(1, 115))
    random.shuffle(surah_list)
    for s in surah_list[:n]:
        name = SURAH_NAMES[s]
        period = SURAH_PERIOD[s]
        other = "Madani" if period == "Makki" else "Makki"
        opts, ans = _make_opts(period, [other, f"Neither (revealed in al-Ta'if)", f"Both Makki and Madani portions"])
        questions.append({
            "id": _nid("QF_PERIOD"),
            "track": "quran",
            "question_type": "surah_period",
            "difficulty": "intermediate",
            "category": "structure",
            "question": f"Is Surah {name} (Surah {s}) Makki (revealed in Mecca) or Madani (revealed in Medina)?",
            "options": opts,
            "answer": ans,
            "metadata": {"surah": s, "period": period},
        })
    return questions


def gen_corpus_coverage_questions() -> List[Dict]:
    questions = []
    for item in CORPUS_COVERAGE:
        opts, ans = _make_opts(item["correct"], item["distractors"])
        questions.append({
            "id": _nid("QF_CORPUS"),
            "track": "quran",
            "question_type": "corpus_coverage",
            "difficulty": "elementary",
            "category": "hallucination_detection",
            "question": item["question"],
            "options": opts,
            "answer": ans,
            "metadata": {},
        })
    return questions


def gen_semantic_search_questions(verse_text: Dict, n: int = 40) -> List[Dict]:
    """Test: given a topic/concept, find the correct verse."""
    verse_concepts = [
        ("تعالى الله أن يكون له ولد", "Tawhid (divine unity) — rejection of having a son", "4:171", "An-Nisa"),
        ("شهد الله أنه لا إله إلا هو", "Allah bearing witness to His own oneness", "3:18", "Al-Imran"),
        ("الله لا إله إلا هو الحي القيوم", "The Throne Verse (Ayat al-Kursi)", "2:255", "Al-Baqara"),
        ("قل هو الله أحد", "Pure monotheism (Surah Al-Ikhlas)", "112:1", "Al-Ikhlas"),
        ("إنا أعطيناك الكوثر", "The river of abundance (Al-Kawthar)", "108:1", "Al-Kawthar"),
        ("ألا بذكر الله تطمئن القلوب", "Hearts find rest in the remembrance of Allah", "13:28", "Ar-Ra'd"),
        ("كل نفس ذائقة الموت", "Every soul shall taste death", "3:185", "Al-Imran"),
        ("فإن مع العسر يسرا", "With hardship comes ease", "94:5", "Ash-Sharh"),
    ]
    questions = []
    for text, concept, vk, surah_name in verse_concepts[:n]:
        surah_num = int(vk.split(":")[0])
        correct = f"{surah_name} {vk}"
        # Create plausible distractors
        nearby_nums = [max(1, surah_num - 2), max(1, surah_num - 1), min(114, surah_num + 1), min(114, surah_num + 2)]
        distractors = []
        for ns in nearby_nums:
            if ns != surah_num:
                distractors.append(f"{SURAH_NAMES[ns]} {ns}:{int(vk.split(':')[1]) + 1}")
            if len(distractors) == 3:
                break
        opts, ans = _make_opts(correct, distractors[:3])
        questions.append({
            "id": _nid("QF_SEARCH"),
            "track": "quran",
            "question_type": "semantic_verse_search",
            "difficulty": "intermediate",
            "category": "semantic_search",
            "question": f"Which verse conveys the concept: '{concept}'?\n\n(Fragment: «{text[:50]}»)",
            "options": opts,
            "answer": ans,
            "metadata": {"verse_key": vk, "concept": concept},
        })
    return questions


# ── Main ──────────────────────────────────────────────────────────────────────

def build(verse_text: Dict = None) -> Dict:
    print("Building QFBench…")

    if verse_text is None:
        try:
            import json
            from pathlib import Path
            corpus_file = ROOT / "corpus" / "word_corpus.json"
            if corpus_file.exists():
                print("  Loading verse text for semantic questions…")
                from collections import defaultdict
                with open(corpus_file) as f:
                    words = json.load(f)
                raw: Dict[str, List] = defaultdict(list)
                for w in words:
                    raw[w["verse_key"]].append((w["position_in_verse"], w.get("text_ar_stripped", "")))
                verse_text = {vk: " ".join(w for _, w in sorted(ws)) for vk, ws in raw.items()}
        except Exception as e:
            print(f"  Could not load verse text: {e}")
            verse_text = {}

    questions = (
        gen_qiraat_questions() +
        gen_asbab_questions() +
        gen_ring_questions() +
        gen_cross_link_questions() +
        gen_root_questions() +
        gen_period_questions(50) +
        gen_corpus_coverage_questions() +
        gen_semantic_search_questions(verse_text or {}, 8)
    )

    random.shuffle(questions)

    # Breakdown
    by_type: Dict[str, int] = {}
    for q in questions:
        t = q["question_type"]
        by_type[t] = by_type.get(t, 0) + 1

    dataset = {
        "name": "QFBench",
        "version": "1.0.0",
        "description": "QuranFrontier-specific benchmark covering capabilities beyond IslamicMMLU",
        "total": len(questions),
        "breakdown": by_type,
        "questions": questions,
    }

    out = OUT_DIR / "qfbench.json"
    with open(out, "w") as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)

    print(f"\nSaved {len(questions)} QFBench questions → {out}")
    print("Breakdown:")
    for qtype, count in sorted(by_type.items()):
        print(f"  {qtype:35s} {count}")
    return dataset


if __name__ == "__main__":
    build()

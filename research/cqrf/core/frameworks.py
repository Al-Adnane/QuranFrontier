"""The classical frameworks of ʿulūm al-Qurʾān, and where this index stands in each.

A model of the Qurʾānic sciences is only as complete as the map it is measured against, and
that map should be the tradition's own. Two classical maps are read here **from the printed
editions**, not from memory:

    al-Suyūṭī (d. 911), *al-Itqān fī ʿUlūm al-Qurʾān* — 80 anwāʿ
        ed. Muḥammad Abū al-Faḍl Ibrāhīm, al-Hayʾa al-Miṣriyya, 1394/1974 (turath.io book 11728)
    al-Zarkashī (d. 794), *al-Burhān fī ʿUlūm al-Qurʾān* — 47 anwāʿ
        (turath.io book 11436)

The headings, with volume and page, were collected from turath.io's per-book search
(`data/frameworks/{id}_heads.json`). Ansari was asked for these lists first and declined,
saying it had no access to the texts. That refusal is the right answer, and it is why the
lists come from the editions.

Each nawʿ then gets **one status** for this index, chosen by hand and auditable in
`STATUS` below:

    held        verse-level evidence from a named source is in the stores
    computed    derived from the text by a stated method, without a verdict
    cited       present only as citations inside the tafsīr works held
    partial     some of it is held, the rest is not
    absent      not held; the source that would close it is named where known
    not_indexable   a judgement or practice no index can hold (adab, khawāṣṣ, …)
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Tuple

DATA = Path(__file__).resolve().parents[1] / "data" / "frameworks"

WORKS = {
    "itqan": {"bookId": 11728, "titleAr": "الإتقان في علوم القرآن", "authorAr": "جلال الدين السيوطي (ت ٩١١هـ)",
              "edition": "تحقيق محمد أبو الفضل إبراهيم، الهيئة المصرية العامة للكتاب، ١٣٩٤هـ/١٩٧٤م",
              "count": 80},
    "burhan": {"bookId": 11436, "titleAr": "البرهان في علوم القرآن", "authorAr": "بدر الدين الزركشي (ت ٧٩٤هـ)",
               "edition": "turath.io book 11436", "count": 47},
}

_UNITS = {"الأول": 1, "الحادي": 1, "الثاني": 2, "الثالث": 3, "الثاث": 3, "الرابع": 4,
          "الخامس": 5, "السادس": 6, "السابع": 7, "الثامن": 8, "التاسع": 9, "العاشر": 10}
_TENS = {"العشرون": 20, "الثلاثون": 30, "الأربعون": 40, "الخمسون": 50, "الستون": 60,
         "السبعون": 70, "الثمانون": 80}


def ordinals(heading: str) -> List[int]:
    """'النوع السابع والأربعون: …' → [47]; 'النوع الثاني … والسابع والعشرون: …' → [22…27]."""
    head = re.sub(r"^\s*النوع\s*", "", heading.split(":")[0])
    toks = [t[1:] if t.startswith("و") and t[1:] in {**_UNITS, **_TENS, "عشر": 0} else t
            for t in head.split()]
    pending: List[int] = []
    out: List[int] = []
    for t in toks:
        if t in _UNITS:
            pending.append(_UNITS[t])
        elif t == "عشر" and pending:
            pending[-1] += 10
        elif t in _TENS:
            out += [u + _TENS[t] for u in pending] if pending else [_TENS[t]]
            pending = []
    return out + pending


@lru_cache(maxsize=2)
def anwa(work: str) -> List[Dict[str, Any]]:
    """Every nawʿ of one work: number, Arabic title, volume and page of the edition."""
    w = WORKS[work]
    heads: Dict[str, Tuple[str, int]] = json.loads(
        (DATA / f"{w['bookId']}_heads.json").read_text("utf-8"))
    by_n: Dict[int, Dict[str, Any]] = {}
    for h, (vol, page) in heads.items():
        if not re.match(r"\s*النوع", h):
            continue
        title = h.split(":", 1)[1].strip() if ":" in h else h
        for n in ordinals(h):
            by_n.setdefault(n, {"n": n, "titleAr": title, "heading": h.strip(),
                                "volume": vol, "page": page})
    return [by_n[n] for n in sorted(by_n)]


# ── where this index stands, per nawʿ of al-Itqān (keyed by title fragment) ───────────────
# (fragment of the Arabic title, status, the module or source that holds it / closes it)
STATUS: List[Tuple[str, str, str]] = [
    ("المكي والمدني", "held", "chapters.json revelationPlace (sūrah level); verse-level exceptions not held"),
    ("الحضري والسفري", "absent", "no structured source; al-Suyūṭī's own lists"),
    ("النهاري والليلي", "absent", "no structured source"),
    ("الصيفي والشتائي", "absent", "no structured source"),
    ("الفراشي والنومي", "absent", "no structured source"),
    ("الأرضي والسمائي", "absent", "no structured source"),
    ("أول ما نزل", "cited", "inside the tafsīr works held"),
    ("آخر ما نزل", "cited", "inside the tafsīr works held"),
    ("سبب النزول", "held", "ayah_content_nozool (201 verses) + al-Wāḥidī spans"),
    ("لسان بعض الصحابة", "cited", "inside the tafsīr works held"),
    ("تكرر نزوله", "cited", "inside the tafsīr works held"),
    ("تأخر حكمه", "cited", "inside the tafsīr works held"),
    ("مفرقا وما نزل جمعا", "cited", "inside the tafsīr works held"),
    ("مشيعا وما نزل مفردا", "cited", "inside the tafsīr works held"),
    ("على بعض الأنبياء", "cited", "inside the tafsīr works held"),
    ("كيفية إنزاله", "cited", "inside the tafsīr works held"),
    ("أسمائه وأسماء سوره", "partial", "surah_content.surahNameInfo"),
    ("جمعه وترتيبه", "absent", "a history of the muṣḥaf, not a per-verse layer"),
    ("عدد سوره وآياته", "held", "core/fawasil.py — al-Dānī's al-Bayān, six schools"),
    ("حفاظه ورواته", "absent", "ṭabaqāt al-qurrāʾ not held"),
    ("العالي والنازل", "absent", "asānīd of the qirāʾāt not held"),
    ("المتواتر والمشهور", "partial", "the ten readings held (qeraat_info); shādhdh readings not held"),
    ("المدرج", "absent", "not held"),
    ("الوقف والابتداء", "partial", "core/waqf_marks.py — the printed muṣḥaf's six marks at 4,359 places; core/waqf_tiers.py — al-Sarrāj, Manāzil al-Qurʾān fī al-Wuqūf, read in full: 6,315 pauses at 3,739 verses"),
    ("الموصول لفظا", "absent", "not held"),
    ("الإمالة والفتح", "held", "qeraat_info (uṣūl) → core/record_layers.riwayat"),
    ("الإدغام والإظهار", "held", "qeraat_info + ayah_content_tajweed"),
    ("المد والقصر", "held", "qeraat_info + ayah_content_tajweed"),
    ("تخفيف الهمز", "held", "qeraat_info"),
    ("كيفية تحمله", "not_indexable", "a practice of transmission (talaqqī)"),
    ("آداب تلاوته", "not_indexable", "adab of recitation"),
    ("غريبه", "held", "word_content_meaning + four lexicons + al-Rāghib"),
    ("بغير لغة الحجاز", "cited", "inside the lexicons and tafsīr works"),
    ("بغير لغة العرب", "cited", "inside the lexicons and tafsīr works"),
    ("الوجوه والنظائر", "partial", "al-Dāmghānī (OCR-damaged; 2 verses confirmed)"),
    ("الأدوات التي يحتاج", "held", "word-level iʿrāb (word_content_irab)"),
    ("إعرابه", "held", "ayah_content_irab + word_content_irab (6,236 verses)"),
    ("قواعد مهمة", "cited", "uṣūl al-tafsīr, inside the works held"),
    ("المحكم والمتشابه", "cited", "semantic mutashābih (3:7) only as cited; not derived"),
    ("مقدمه ومؤخره", "computed", "core/mutashabih.py taqdīm/taʾkhīr between verse pairs (partial)"),
    ("عامه وخاصه", "computed", "core/usul_signals.py ʿumūm/istithnāʾ form signals; no verdict"),
    ("مجمله ومبينه", "absent", "a per-claim uṣūlī judgement"),
    ("ناسخه ومنسوخه", "partial", "Makkī al-Īḍāḥ + audited Ibn Ḥazm; 'discussed', never 'mansūkh'"),
    ("مشكله وموهم", "absent", "mushkil al-Qurʾān works not held"),
    ("مطلقه ومقيده", "computed", "core/usul_signals.py sharṭ/ghāya form signals; no verdict"),
    ("منطوقه ومفهومه", "absent", "a per-claim uṣūlī judgement"),
    ("وجوه مخاطباته", "absent", "not held"),
    ("حقيقته ومجازه", "cited", "balāgha works held (al-Kashshāf, al-Bayḍāwī)"),
    ("تشبيهه واستعاراته", "cited", "balāgha works held"),
    ("كناياته وتعريضه", "cited", "balāgha works held"),
    ("الحصر والاختصاص", "cited", "balāgha works held"),
    ("الإيجاز والإطناب", "cited", "balāgha works held"),
    ("الخبر والإنشاء", "cited", "balāgha works held"),
    ("بدائع القرآن", "cited", "balāgha works held"),
    ("فواصل الآي", "held", "core/fawasil.py — al-Dānī + computed fāṣila per verse"),
    ("فواتح السور", "cited", "inside the tafsīr works held"),
    ("خواتم السور", "cited", "inside the tafsīr works held"),
    ("مناسبة الآيات", "held", "al-Biqāʿī, Naẓm al-Durar (6,236 verses)"),
    ("الآيات المشتبهات", "computed", "core/mutashabih.py — 406 pairs, 96 repeat groups; no explanation"),
    ("إعجاز القرآن", "not_indexable", "blocked: no index may score iʿjāz (guardrails)"),
    ("العلوم المستنبطة", "absent", "not held"),
    ("أمثال القرآن", "partial", "ʿAlī Fikrī (1 verse confirmed)"),
    ("أقسام القرآن", "absent", "Ibn al-Qayyim's al-Tibyān fī Aqsām al-Qurʾān not held"),
    ("جدل القرآن", "absent", "not held"),
    ("الأسماء والكنى", "absent", "not held"),
    ("المبهمات", "absent", "mubhamāt works not held"),
    ("من نزل فيهم", "cited", "asbāb sources held"),
    ("فضائل القرآن", "absent", "graded ḥadīth not held (Kalimat access pending)"),
    ("أفضل القرآن", "absent", "graded ḥadīth not held"),
    ("مفردات القرآن", "held", "al-Rāghib, Mufradāt (1,412 roots)"),
    ("خواص القرآن", "not_indexable", "khawāṣṣ are not an index field"),
    ("مرسوم الخط", "held", "word_content_rasm (77,432 words)"),
    ("تفسيره وتأويله", "held", "17 tafsīr works, 81,050 spans"),
    ("شروط المفسر", "not_indexable", "a condition on persons"),
    ("غرائب التفسير", "absent", "not held"),
    ("طبقات المفسرين", "absent", "not held"),
]


def status_of(title: str) -> Dict[str, str]:
    for frag, st, by in STATUS:
        if frag in title:
            return {"status": st, "by": by}
    return {"status": "unmapped", "by": ""}


def catalogue() -> Dict[str, Any]:
    from collections import Counter
    itq = [{**n, **status_of(n["titleAr"])} for n in anwa("itqan")]
    bur = anwa("burhan")
    return {
        "works": WORKS,
        "itqan": itq,
        "burhan": bur,
        "itqanFound": len(itq), "itqanMissing": [i for i in range(1, 81)
                                                if i not in {n["n"] for n in itq}],
        "burhanFound": len(bur), "burhanMissing": [i for i in range(1, 48)
                                                  if i not in {n["n"] for n in bur}],
        "itqanStatus": dict(Counter(n["status"] for n in itq)),
        "note": ("anwāʿ read from the printed editions via turath.io; statuses are this "
                 "index's own, auditable in core/frameworks.STATUS"),
    }

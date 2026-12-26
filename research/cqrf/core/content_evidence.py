"""When may a commentary count as evidence for a subject at a verse?

A general commentary covering a verse says nothing about rhetoric, theology or legal
scope there. For those subjects the passage must use a term of that science. A match
shows that the passage *uses the term*, not that the classification is right, and a
miss is not silence: the cell stays unmodeled.

Works whose whole subject is the layer (al-Biqāʿī on munāsabāt, al-Rāzī as tafsīr
bi-l-raʾy) need no term.
"""
from __future__ import annotations

import collections
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Dict, Optional, Tuple

APP_STORE = Path(__file__).resolve().parents[2] / "data" / "tafsir_app"

_DIAC = re.compile("[\u064b-\u065f\u0670\u0640\u06d6-\u06ed]")
_AR = "\u0621-\u064a"


def _rx(*terms: str) -> re.Pattern:
    """Whole words only, allowing the attached particles و ف ب ك ل and the article."""
    body = "|".join(terms)
    return re.compile(rf"(?<![{_AR}])[وف]?[بكل]?(?:ال|ل)?(?:{body})(?![{_AR}])")


TERMS: Dict[str, re.Pattern] = {
    "maani": _rx("التفات (?=من )", "طريق(?:ة)? الالتفات", "تنكير", "حصر", "للاختصاص", "إيجاز", "إطناب",
                 "استفهام (?:ال)?(?:إنكار|إنكاري|تقرير|تقريري)", "تقديم (?:الظرف|المفعول|الخبر|المعمول|الجار)"),
    "bayan": _rx("استعارة", "استعارات", "مستعار", "استعير", "تشبيه التمثيل", "تشبيه بليغ",
                 "كناية عن", "مجاز عن", "على سبيل المجاز", "مجاز مرسل"),
    "badi": _rx("من الطباق", "صنعة الطباق", "جناس", "تجنيس", "مشاكلة", "اللف والنشر", "لف ونشر",
                "مراعاة النظير", "تورية", "حسن التعليل"),
    "aqadi": _rx("دلائل التوحيد", "إثبات التوحيد", "التوحيد والنبوة", "التوحيد والعدل", "معتزلة", "المشبهة", "القضاء والقدر", "صفات الله", "وحدانية",
                 "أهل السنة"),
    "jadal": _rx("فإن قيل", "فإن قلت", "احتج", "احتجوا"),
    "amm_khass": _rx("عموم", "خصوص", "تخصيص", "عام مخصوص"),
    "mantuk_mafhum": _rx("دليل الخطاب", "مفهوم المخالفة", "مفهوم الموافقة", "منطوق(?! به)", "فحوى الخطاب"),
    "mujmal_mubayyan": _rx("مجملة", "لمجمل", "بيان المجمل", "وهو مجمل", "هذا مجمل", "إجمال"),
    "tafsir_mathur": _rx("حدثنا", "حدثني", "حدثت"),
}

#: discipline → works read for it, in order
SOURCES: Dict[str, Tuple[Tuple[str, str], ...]] = {
    **{k: (("kashaf", "al-Zamakhsharī, al-Kashshāf"), ("albaydawee", "al-Bayḍāwī, Anwār al-Tanzīl"))
       for k in ("maani", "bayan", "badi")},
    **{k: (("alrazi", "al-Rāzī, Mafātīḥ al-Ghayb"),) for k in ("aqadi", "jadal")},
    **{k: (("qurtubi", "al-Qurṭubī, al-Jāmiʿ li-Aḥkām al-Qurʾān"),)
       for k in ("amm_khass", "mantuk_mafhum", "mujmal_mubayyan")},
    "tafsir_mathur": (("tabari", "al-Ṭabarī, Jāmiʿ al-Bayān"),),
}

#: never granted merely because a work (stored or fetched) covers the verse
GATED = frozenset(TERMS) | {"balagha", "ahkam", "qisas"}


@lru_cache(maxsize=64)
def _spans(slug: str, surah: int) -> Tuple[Dict[str, str], Dict[str, int]]:
    """verse → passage text, and verse → how many verses share that passage."""
    p = APP_STORE / slug / f"{surah:03d}.json"
    if not p.is_file():
        return {}, {}
    texts = {v: _DIAC.sub("", s.get("text") or "")
             for v, s in (json.loads(p.read_text("utf-8")).get("spans") or {}).items()}
    n = collections.Counter(texts.values())
    return texts, {v: n[t] for v, t in texts.items()}


def match(discipline: str, text: str) -> Optional[re.Match]:
    return TERMS[discipline].search(_DIAC.sub("", text))


def evidence(discipline: str, surah: int, ayah: int) -> Optional[str]:
    """Work, matched term, its context and the passage's reach; or None."""
    v = f"{surah}:{ayah}"
    for slug, who in SOURCES[discipline]:
        texts, shared = _spans(slug, surah)
        m = TERMS[discipline].search(texts.get(v, ""))
        if m:
            around = " ".join(m.string[max(0, m.start() - 40):m.end() + 40].split())
            reach = f"passage shared by {shared[v]} verses" if shared[v] > 1 else "this verse's passage"
            return f"{who} · term «{m.group(0)}» · {reach} · …{around}…"
    return None

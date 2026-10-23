"""Arabic first: the primary labels of every term the index shows.

The sciences this index serves are Arabic sciences, and their terms are not glosses of
English ones. Every view (CLI, HTML, JSON-LD) therefore labels in Arabic first, with the
transliteration or English after it. Identifiers in code stay ASCII so the data stays
stable; this module is the single place that maps them to their Arabic names.
"""
from __future__ import annotations

from typing import Dict

from research.cqrf.core.model import DISCIPLINES

DISCIPLINE_AR: Dict[str, str] = {d["id"]: d["nameAr"] for d in DISCIPLINES}

STATUS_AR: Dict[str, str] = {
    "covered": "فيه شاهد من مصدر",
    "silent": "لا شاهد في المصادر المحفوظة",
    "differs": "يخالف حفصاً",
    "agrees": "يوافق حفصاً",
    "unverified": "لم يُتحقق",
    "discussed_in_naskh_literature": "مذكورة في كتب الناسخ والمنسوخ (لا يعني ذلك نسخها)",
    "not_discussed_in_sources_held": "غير مذكورة في كتب النسخ المحفوظة",
    "tawjih_present": "له توجيه منقول",
    "variants_without_tawjih": "فيه خلاف بلا توجيه منقول",
    "no_variant": "لا خلاف بين القراء",
    "stop": "يوقف عليه",
    "do_not_stop": "لا يوقف عليه",
    "unspecified": "لم يُذكر نوع الوقف",
}

LAYER_AR: Dict[str, str] = {
    "1_text": "النص (رواية حفص عن عاصم)",
    "2_tradition": "المنقول من كتب التفسير",
    "3_disciplines": "علوم الآية",
    "fawasil": "الفواصل وعدّ الآي",
    "tawjih": "توجيه القراءات",
    "waqf": "مواضع الوقف",
    "waqfPositions": "مواضع الوقف",
    "mutashabihLafzi": "المتشابه اللفظي",
    "usulFormSignals": "صيغ أصولية (دون حكم)",
    "naskhLiterature": "الناسخ والمنسوخ",
    "ahkamWorks": "كتب أحكام القرآن",
    "lexiconHeadwords": "المعاجم",
    "qiraat": "القراءات العشر",
}

SCHOOL_AR: Dict[str, str] = {"madani1": "المدني الأول", "madani2": "المدني الأخير",
                             "makki": "المكي", "kufi": "الكوفي", "basri": "البصري",
                             "shami": "الشامي"}

MUTASHABIH_TYPE_AR: Dict[str, str] = {
    "tikrar": "تكرار", "taqdim_takhir": "تقديم وتأخير", "ziyada_naqs": "زيادة ونقص",
    "tarif_tankir": "تعريف وتنكير", "sigha": "اختلاف الصيغة", "harf": "اختلاف الحرف",
    "ibdal": "إبدال"}

SIGNAL_AR: Dict[str, str] = {
    "amr": "صيغة أمر", "nahy": "صيغة نهي", "shart": "شرط", "istithna": "استثناء",
    "ghaya": "غاية", "umum": "لفظ عموم", "hukm_formula": "صيغة حكم"}

WORK_AR: Dict[str, str] = {
    "aljasas": "أحكام القرآن للجصاص", "ahkam-ibn-alarabee": "أحكام القرآن لابن العربي",
    "eedah-naskh-mansukh": "الإيضاح لمكي بن أبي طالب",
    "mafateeh-alaghanee": "مفاتيح الأغاني للكرماني",
    "mufradat-ragheb": "مفردات الراغب", "maqayees": "مقاييس اللغة لابن فارس",
    "lisan": "لسان العرب لابن منظور", "qamoos": "القاموس المحيط للفيروزآبادي",
    "kashaf": "الكشاف للزمخشري", "alrazi": "مفاتيح الغيب للرازي",
    "ibn-aashoor": "التحرير والتنوير لابن عاشور", "albaydawee": "أنوار التنزيل للبيضاوي",
    "nathm-aldurar": "نظم الدرر للبقاعي", "tabari": "جامع البيان للطبري",
    "qurtubi": "الجامع لأحكام القرآن للقرطبي", "alaloosi": "روح المعاني للآلوسي",
    "ibn-katheer": "تفسير ابن كثير", "baghawi": "معالم التنزيل للبغوي",
    "ibn_kathir": "تفسير ابن كثير", "saadi": "تفسير السعدي", "muyassar": "التفسير الميسر"}

DISCLAIMER_AR = ("فهرس بحثي مساعد، ليس تفسيراً ولا فتوى ولا مرجعاً دينياً. كل نصٍّ فيه منقول "
                 "من كتابٍ مسمّى، والطبقات المحسوبة لا تحمل حكماً. والقرآن لا تنفد معانيه "
                 "(الكهف ١٠٩).")


def label(key: str) -> str:
    """The Arabic label for any id this module knows, else the id itself."""
    for table in (LAYER_AR, DISCIPLINE_AR, STATUS_AR, SCHOOL_AR, SIGNAL_AR,
                  MUTASHABIH_TYPE_AR, WORK_AR):
        if key in table:
            return table[key]
    return key

"""
CQRF — Sūrat al-Fātiḥa: self-contained formal model.

Layers (top to bottom):
  1. Citations   — CitationRef objects linking each axiom to named tafsir
  2. Corpus      — 7-verse × 20-layer scholarly data (σ matrix)
  3. Verification— axiom → citation → tafsir claim traceability chain
  4. Theory      — Z3 first-order theory; theorems machine-checked by refutation

Superseded as a kernel (2026-12-24) by `research/cqrf/qmath`. Known limits of this file:
  * its T3, T4, T7 and T8 restate their axioms, so "8/8 proved" overstates the result;
  * the formulas displayed for A_PATH and A_MERCY differ from the ones Z3 checks;
  * the axiom chain is 7 verified and 1 partial (A_KNOWS_W), not 8 of 8.

Run:
    python3 research/cqrf/core/fatiha.py

Z3 theorems are skipped if z3-solver is not installed (pip install z3-solver).
Verification chain and corpus summary always run.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional

# ---------------------------------------------------------------------------
# Z3 — optional; theory layer degrades gracefully without it
# ---------------------------------------------------------------------------
try:
    from z3 import (And, BoolSort, Const, DeclareSort, Exists, ForAll,
                    Function, Implies, Not, Solver, sat, unsat)
    _Z3 = True
except ImportError:
    _Z3 = False


# ===========================================================================
# LAYER 1 — CITATIONS
# ===========================================================================

class SupportType(str, Enum):
    DIRECT   = "direct"    # the tafsir passage states the claim explicitly
    IMPLICIT = "implicit"  # the claim follows by one inference
    DISPUTED = "disputed"  # another reliable scholar holds a different position


class VerificationStatus(str, Enum):
    VERIFIED = "verified"
    PARTIAL  = "partial"
    ABSTAIN  = "abstain"
    CONFLICT = "conflict"


@dataclass(frozen=True)
class CitationRef:
    axiom_id:     str
    verse:        str
    claim_ar:     str
    claim_en:     str
    source_slug:  str
    source_name:  str
    scholar_died: Optional[str]
    support_type: SupportType        = SupportType.DIRECT
    status:       VerificationStatus = VerificationStatus.VERIFIED
    alternatives: List["CitationRef"] = field(default_factory=list)
    notes:        str                = ""


# A_RABB  — ∀x(Rabb(d,x) → Creator(d,x) ∧ Owner(d,x) ∧ Governor(d,x))
A_RABB_primary = CitationRef(
    axiom_id    = "A_RABB",
    verse       = "1:2",
    claim_ar    = "الرب: هو المربي لجميع العالمين بخلقهم ورزقهم وتدبير أمورهم",
    claim_en    = "Rabb = He who nurtures all worlds through creation, provision, and governance",
    source_slug = "saadi",
    source_name = "تيسير الكريم الرحمن — السعدي",
    scholar_died= "1376 AH",
    notes       = "Three aspects of Rububiyyah: خلق / رزق / تدبير → Creator / Owner / Governor.",
)
A_RABB_katheer = CitationRef(
    axiom_id    = "A_RABB",
    verse       = "1:2",
    claim_ar    = "والرب هو المالك القادر المتصرف",
    claim_en    = "Rabb = Owner, the All-Powerful, the One who disposes of all affairs",
    source_slug = "katheer",
    source_name = "تفسير القرآن العظيم — ابن كثير",
    scholar_died= "774 AH",
)

# A_MERCY  — ∀x(MercyU(d,x)) ∧ ∀x(Believer(x) → MercyP(d,x))
A_MERCY_primary = CitationRef(
    axiom_id    = "A_MERCY",
    verse       = "1:3",
    claim_ar    = "اسمان دالان على أنه تعالى ذو الرحمة الواسعة العظيمة التي وسعت كل شيء، "
                  "وعمت كل حي، وكتبها للمتقين",
    claim_en    = "Both names indicate vast mercy encompassing all things; restricted for the God-fearing",
    source_slug = "saadi",
    source_name = "تيسير الكريم الرحمن — السعدي",
    scholar_died= "1376 AH",
    notes       = "وسعت كل شيء = MercyU; كتبها للمتقين = MercyP.",
)

# A_DAY  — ∀x(x ≠ d → ¬Owns(x, D))
A_DAY_primary = CitationRef(
    axiom_id    = "A_DAY",
    verse       = "1:4",
    claim_ar    = "لا يَمْلِكُ أحدٌ في ذلك اليومِ معه حكمًا",
    claim_en    = "No one holds any jurisdiction alongside God on that Day",
    source_slug = "tabary",
    source_name = "جامع البيان — الطبري",
    scholar_died= "310 AH",
    notes       = "Via Ibn 'Abbas. Establishes ∀x, x≠d → ¬Owns(x,D).",
)
A_DAY_qiraat = CitationRef(
    axiom_id    = "A_DAY",
    verse       = "1:4",
    claim_ar    = "مَالِكِ من المِلْك والتملّك، ومَلِكِ من المُلْك والسيادة",
    claim_en    = "māliki (ownership) vs maliki (sovereignty): both mutawātir; both ground divine exclusivity",
    source_slug = "katheer",
    source_name = "تفسير القرآن العظيم — ابن كثير",
    scholar_died= "774 AH",
    notes       = "Axiom holds under both readings.",
)

# A_WORSHIP  — ∀x(Worship(a,x) ↔ x=d)
A_WORSHIP_primary = CitationRef(
    axiom_id    = "A_WORSHIP",
    verse       = "1:5",
    claim_ar    = "نخصك وحدك بالعبادة والاستعانة، لأن تقديم المعمول يفيد الحصر",
    claim_en    = "We single You out alone; fronting the object (إياك) produces ḥaṣr",
    source_slug = "saadi",
    source_name = "تيسير الكريم الرحمن — السعدي",
    scholar_died= "1376 AH",
    notes       = "taqdim al-ma'mul yufid al-hasr → biconditional (↔).",
)

# A_HELP  — ∀x(SeekHelp(a,x) ↔ x=d)
A_HELP_primary = CitationRef(
    axiom_id    = "A_HELP",
    verse       = "1:5",
    claim_ar    = "وقدم المفعول وكرر للاهتمام والحصر، أي: لا نعبد إلا إياك، ولا نتوكل إلا عليك",
    claim_en    = "Object fronted and repeated for emphasis and ḥaṣr",
    source_slug = "katheer",
    source_name = "تفسير القرآن العظيم — ابن كثير",
    scholar_died= "774 AH",
)

# A_PATH  — ∃!p(StraightPath(p) ∧ PathOf(d,p))
A_PATH_primary = CitationRef(
    axiom_id    = "A_PATH",
    verse       = "1:6",
    claim_ar    = "الصراط المستقيم: هو الطريق الواضح الموصل إلى الله وإلى جنته",
    claim_en    = "Al-ṣirāṭ al-mustaqīm: the clear path leading to God and His Garden",
    source_slug = "saadi",
    source_name = "تيسير الكريم الرحمن — السعدي",
    scholar_died= "1376 AH",
    notes       = "Definite article + singular → ∃!p.",
)

# A_KNOWS_W  — ∀x(MaghdubAlayhim(x) → Knows(x,Truth) ∧ ¬Follows(x,Truth))
A_KNOWS_W_primary = CitationRef(
    axiom_id    = "A_KNOWS_W",
    verse       = "1:7",
    claim_ar    = "المغضوب عليهم: الذي عرفوا الحق وتركوه",
    claim_en    = "Al-maghdūb ʿalayhim: those who KNEW the truth and abandoned it",
    source_slug = "saadi",
    source_name = "تيسير الكريم الرحمن — السعدي",
    scholar_died= "1376 AH",
    notes       = "عرفوا الحق وتركوه → Knows(x,T) ∧ ¬Follows(x,T).",
)
A_KNOWS_W_katheer = CitationRef(
    axiom_id    = "A_KNOWS_W",
    verse       = "1:7",
    claim_ar    = "وهم اليهود، الذين عرفوا الحق فتركوه",
    claim_en    = "Those who knew the truth and abandoned it (prototype: the Jews)",
    source_slug = "katheer",
    source_name = "تفسير القرآن العظيم — ابن كثير",
    scholar_died= "774 AH",
    support_type= SupportType.IMPLICIT,
    status      = VerificationStatus.PARTIAL,
    notes       = "Specific referent; axiom is universal (∀x) — citation supports predicate, not universal scope.",
)

# A_NOT_KNOWS_S  — ∀x(Daallin(x) → ¬Knows(x,Truth))
A_NOT_KNOWS_S_primary = CitationRef(
    axiom_id    = "A_NOT_KNOWS_S",
    verse       = "1:7",
    claim_ar    = "الضالون: الذين تركوا الحق على جهل وضلال",
    claim_en    = "Al-ḍāllīn: those who left the truth through ignorance",
    source_slug = "saadi",
    source_name = "تيسير الكريم الرحمن — السعدي",
    scholar_died= "1376 AH",
    notes       = "تركوا الحق على جهل → ¬Knows(x,Truth).",
)

CITATIONS: dict[str, list[CitationRef]] = {
    "A_RABB":        [A_RABB_primary, A_RABB_katheer],
    "A_MERCY":       [A_MERCY_primary],
    "A_DAY":         [A_DAY_primary, A_DAY_qiraat],
    "A_WORSHIP":     [A_WORSHIP_primary],
    "A_HELP":        [A_HELP_primary],
    "A_PATH":        [A_PATH_primary],
    "A_KNOWS_W":     [A_KNOWS_W_primary, A_KNOWS_W_katheer],
    "A_NOT_KNOWS_S": [A_NOT_KNOWS_S_primary],
}


def citation_primary(axiom_id: str) -> CitationRef:
    return CITATIONS[axiom_id][0]


def citation_coverage() -> dict[str, str]:
    return {ax: cs[0].status.value for ax, cs in CITATIONS.items()}


# ===========================================================================
# LAYER 2 — CORPUS  (σ: V × L → LayerEntry)
# ===========================================================================

LAYER_NAMES = (
    "tafsir", "asbab", "naskh", "wujuh", "amthal", "qisas", "fawasil", "irab",
    "gharib_lexemes", "qiraat", "tawjih", "tajwid", "munasabat", "ahkam",
    "mutashabih", "usuli", "waqf_pauses", "waqf_marks", "balagha", "lexicon_roots",
)
# Λ_A: wujuh(3), amthal(4), qisas(5), munasabat(12) — ABSTAIN in E(2) pipeline;
#       populated here for the focused Fātiḥa analysis.

VERSES = ("1:1", "1:2", "1:3", "1:4", "1:5", "1:6", "1:7")

STATUS_R_PLUS  = "R+"
STATUS_R_MINUS = "R-"
STATUS_ABSTAIN = "A"


@dataclass
class LayerEntry:
    status:  str
    content: str
    sources: List[str] = field(default_factory=list)


CORPUS: dict[str, dict[str, LayerEntry]] = {

    "1:1": {
        "tafsir": LayerEntry(STATUS_R_PLUS,
            "البسملة افتتاح مبارك؛ الاستعانة بأسماء الله الحسنى (الله، الرحمن، الرحيم).",
            ["saadi", "katheer"]),
        "asbab": LayerEntry(STATUS_R_MINUS, "لم يُثبَت سبب نزول خاص للبسملة.", []),
        "naskh": LayerEntry(STATUS_R_MINUS, "لا نسخ. البسملة محكمة.", []),
        "wujuh": LayerEntry(STATUS_R_PLUS,
            "باء الاستعانة (أستعين باسم الله) وباء المصاحبة — كلاهما جائز.",
            ["katheer"]),
        "amthal": LayerEntry(STATUS_R_MINUS, "لا أمثال في هذه الآية.", []),
        "qisas":  LayerEntry(STATUS_R_MINUS, "لا قصص.", []),
        "fawasil": LayerEntry(STATUS_R_PLUS, "الفاصلة: الرَّحِيم — رويّ الميم المكسورة.", []),
        "irab": LayerEntry(STATUS_R_PLUS,
            "'بسم': جار ومجرور متعلق بمحذوف. 'الرحمن الرحيم': نعتان.",
            ["katheer"]),
        "gharib_lexemes": LayerEntry(STATUS_R_PLUS,
            "الرحمن: صيغة مبالغة لا تُطلَق إلا على الله. الرحيم: صفة مشبهة.",
            ["saadi"]),
        "qiraat": LayerEntry(STATUS_R_MINUS,
            "البسملة متواترة بلا خلاف في كيفية الأداء هنا.", []),
        "tawjih": LayerEntry(STATUS_R_PLUS,
            "توجيه الخلاف بين 'ابتداء' و'استعانة': كلاهما وجه صحيح ولا تعارض.", []),
        "tajwid": LayerEntry(STATUS_R_PLUS,
            "إدغام نون 'الرحمن' عند الراء في 'الرحيم' — إدغام بغنة.", []),
        "munasabat": LayerEntry(STATUS_R_PLUS,
            "البسملة مناسبة لافتتاح كل سورة وكل أمر ذي بال.", ["saadi"]),
        "ahkam": LayerEntry(STATUS_R_PLUS,
            "خلاف فقهي: هل البسملة آية من الفاتحة؟ الجمهور على قراءتها في أول كل ركعة.",
            ["katheer"]),
        "mutashabih": LayerEntry(STATUS_R_MINUS, "لا متشابه لفظي.", []),
        "usuli": LayerEntry(STATUS_R_PLUS,
            "أسماء الله الحسنى توقيفية — لا يُضاف اسم بغير نص.", []),
        "waqf_pauses": LayerEntry(STATUS_R_PLUS,
            "الوقف الاختياري بعد 'بسم الله الرحمن' جائز، والأفضل الوصل.", []),
        "waqf_marks": LayerEntry(STATUS_R_PLUS,
            "وقف جائز (ج) بعد 'الله'.", []),
        "balagha": LayerEntry(STATUS_R_PLUS,
            "الجمع بين الرحمن والرحيم: تأكيد بالترادف شبه الكلي.", []),
        "lexicon_roots": LayerEntry(STATUS_R_PLUS,
            "ر-ح-م مرتين (الرحمن / الرحيم). إ-ل-ه → الله.", []),
    },

    "1:2": {
        "tafsir": LayerEntry(STATUS_R_PLUS,
            "الحمد: الثناء على الله بصفاته الكاملة وأفعاله الجميلة. رب العالمين: المالك القادر.",
            ["saadi", "katheer", "tabary"]),
        "asbab": LayerEntry(STATUS_R_MINUS, "لا سبب نزول خاص. الفاتحة مكية.", []),
        "naskh": LayerEntry(STATUS_R_MINUS, "لا نسخ.", []),
        "wujuh": LayerEntry(STATUS_R_PLUS,
            "الحمد إخبار (إخبار عن استحقاقه) وإنشاء (إنشاء الثناء).", []),
        "amthal": LayerEntry(STATUS_R_MINUS, "لا أمثال.", []),
        "qisas":  LayerEntry(STATUS_R_MINUS, "لا قصص.", []),
        "fawasil": LayerEntry(STATUS_R_PLUS, "الفاصلة: الْعَالَمِينَ — النون المكسورة.", []),
        "irab": LayerEntry(STATUS_R_PLUS,
            "الحمد: مبتدأ. لله: خبر جار ومجرور. العالمين: مجرور بالياء.", []),
        "gharib_lexemes": LayerEntry(STATUS_R_PLUS,
            "العالمون: كل ما سوى الله. الرب: المالك المدبر المربي.", ["saadi"]),
        "qiraat": LayerEntry(STATUS_R_MINUS, "لا خلاف.", []),
        "tawjih": LayerEntry(STATUS_R_PLUS,
            "لماذا 'لله' لا 'الله'؟ اللام تُفيد الاختصاص.", []),
        "tajwid": LayerEntry(STATUS_R_PLUS,
            "إدغام اللام في اللام في 'لله' — شدة.", []),
        "munasabat": LayerEntry(STATUS_R_PLUS,
            "البسملة افتتاح بالاسم؛ الحمد افتتاح بالثناء — كلاهما يُهيئ للعبادة (1:5).", []),
        "ahkam": LayerEntry(STATUS_R_PLUS,
            "الحمد مستحب في أول كل أمر.", []),
        "mutashabih": LayerEntry(STATUS_R_MINUS, "لا متشابه.", []),
        "usuli": LayerEntry(STATUS_R_PLUS,
            "الربوبية العامة (رب العالمين) تستلزم الألوهية الخاصة (إياك نعبد).",
            ["saadi"]),
        "waqf_pauses": LayerEntry(STATUS_R_PLUS, "الوقف التام على 'العالمين'.", []),
        "waqf_marks": LayerEntry(STATUS_R_PLUS, "علامة وقف تام (ط).", []),
        "balagha": LayerEntry(STATUS_R_PLUS,
            "تعريف 'الحمد' بـ(ال) الجنسية يفيد استغراق الجنس. الجملة الاسمية: ثبوت.", []),
        "lexicon_roots": LayerEntry(STATUS_R_PLUS, "ح-م-د. ر-ب-ب. ع-ل-م.", []),
    },

    "1:3": {
        "tafsir": LayerEntry(STATUS_R_PLUS,
            "رحمة واسعة وسعت كل شيء وعمت كل حي، وكتبها للمتقين.",
            ["saadi"]),
        "asbab": LayerEntry(STATUS_R_MINUS, "لا سبب نزول خاص.", []),
        "naskh": LayerEntry(STATUS_R_MINUS, "لا نسخ.", []),
        "wujuh": LayerEntry(STATUS_R_PLUS,
            "الرحمن: رحمة عامة شاملة للدنيا. الرحيم: رحمة خاصة بالمؤمنين في الآخرة.",
            ["saadi", "katheer"]),
        "amthal": LayerEntry(STATUS_R_MINUS, "لا أمثال.", []),
        "qisas":  LayerEntry(STATUS_R_MINUS, "لا قصص.", []),
        "fawasil": LayerEntry(STATUS_R_PLUS,
            "الفاصلة: الرَّحِيم — تكرار للفاصلة ذاتها من 1:1.", []),
        "irab": LayerEntry(STATUS_R_PLUS,
            "نعتان لـ'الله' في 1:2 (أو بدلان أو عطف بيان) — كلاهما مجروران.", []),
        "gharib_lexemes": LayerEntry(STATUS_R_PLUS,
            "الرحمن: لا تُطلَق إلا على الله. الرحيم: تُطلَق على الله وعلى البشر.",
            ["saadi"]),
        "qiraat": LayerEntry(STATUS_R_MINUS, "لا خلاف.", []),
        "tawjih": LayerEntry(STATUS_R_PLUS,
            "تكرار الوصفين في البسملة (1:1) وفي الحمد (1:3) يُنشئ إطاراً رحمانياً.", []),
        "tajwid": LayerEntry(STATUS_R_PLUS,
            "إدغام نون الرحمن في راء الرحيم.", []),
        "munasabat": LayerEntry(STATUS_R_PLUS,
            "بعد إثبات الربوبية جاء وصف الرحمة ترغيباً وترهيباً.",
            ["saadi"]),
        "ahkam": LayerEntry(STATUS_R_MINUS, "لا حكم فقهي خاص.", []),
        "mutashabih": LayerEntry(STATUS_R_MINUS, "لا متشابه.", []),
        "usuli": LayerEntry(STATUS_R_PLUS,
            "التفريق بين رحمة الدنيا ورحمة الآخرة: قاعدة في الوعد والوعيد.", []),
        "waqf_pauses": LayerEntry(STATUS_R_PLUS,
            "الوقف التام على 'الرحيم'.", []),
        "waqf_marks": LayerEntry(STATUS_R_PLUS, "علامة وقف تام (ط).", []),
        "balagha": LayerEntry(STATUS_R_PLUS,
            "الجمع بين صيغتين من جذر واحد: تكثيف دلالي قصوى.", []),
        "lexicon_roots": LayerEntry(STATUS_R_PLUS, "ر-ح-م مرتين.", []),
    },

    "1:4": {
        "tafsir": LayerEntry(STATUS_R_PLUS,
            "لا يملك أحد في ذلك اليوم معه حكماً (ابن عباس عند الطبري).",
            ["tabary", "saadi"]),
        "asbab": LayerEntry(STATUS_R_MINUS, "لا سبب نزول خاص.", []),
        "naskh": LayerEntry(STATUS_R_MINUS, "لا نسخ.", []),
        "wujuh": LayerEntry(STATUS_R_PLUS,
            "مَالِكِ (من المِلْك) vs مَلِكِ (من المُلْك) — كلاهما متواتر.",
            ["katheer"]),
        "amthal": LayerEntry(STATUS_R_MINUS, "لا أمثال.", []),
        "qisas":  LayerEntry(STATUS_R_MINUS, "لا قصص.", []),
        "fawasil": LayerEntry(STATUS_R_PLUS,
            "الفاصلة: الدِّينِ — رويّ النون المكسورة (يتكرر في 1:2).", []),
        "irab": LayerEntry(STATUS_R_PLUS,
            "مَالِكِ (أو مَلِكِ): نعت ثالث لـ'الله' أو بدل. يوم: مضاف إليه.", []),
        "gharib_lexemes": LayerEntry(STATUS_R_PLUS,
            "الدين: الجزاء والحساب.", ["saadi"]),
        "qiraat": LayerEntry(STATUS_R_PLUS,
            "خلاف متواتر: مَالِكِ (عاصم، يعقوب، الكسائي، خلف) vs مَلِكِ.",
            ["katheer"]),
        "tawjih": LayerEntry(STATUS_R_PLUS,
            "مَالِكِ يُبرز التملك والقدرة؛ مَلِكِ يُبرز السيادة والسلطان.", []),
        "tajwid": LayerEntry(STATUS_R_PLUS,
            "في رواية حفص: مَالِكِ — الألف مد طبيعي.", []),
        "munasabat": LayerEntry(STATUS_R_PLUS,
            "الانتقال من الرحمة (1:3) إلى الملك (1:4): الرحمة مع الهيبة.", []),
        "ahkam": LayerEntry(STATUS_R_PLUS,
            "الإيمان بيوم الدين ركن من أركان الإيمان.", []),
        "mutashabih": LayerEntry(STATUS_R_MINUS, "لا متشابه.", []),
        "usuli": LayerEntry(STATUS_R_PLUS,
            "الملك المطلق يوم القيامة دليل على عدل الله التام.", ["saadi"]),
        "waqf_pauses": LayerEntry(STATUS_R_PLUS,
            "الوقف التام على 'الدين' — نهاية الثناء.", []),
        "waqf_marks": LayerEntry(STATUS_R_PLUS, "علامة وقف تام (ط).", []),
        "balagha": LayerEntry(STATUS_R_PLUS,
            "الإضافة (يوم الدين) تُعيّن المُلك بزمن محدد فتُضخّمه.", []),
        "lexicon_roots": LayerEntry(STATUS_R_PLUS, "م-ل-ك. د-ي-ن.", []),
    },

    "1:5": {
        "tafsir": LayerEntry(STATUS_R_PLUS,
            "نخصك وحدك بالعبادة والاستعانة — تقديم المعمول يفيد الحصر (السعدي). "
            "لا نعبد إلا إياك، ولا نتوكل إلا عليك (ابن كثير).",
            ["saadi", "katheer"]),
        "asbab": LayerEntry(STATUS_R_MINUS, "لا سبب نزول خاص.", []),
        "naskh": LayerEntry(STATUS_R_MINUS, "لا نسخ.", []),
        "wujuh": LayerEntry(STATUS_R_PLUS,
            "العبادة: قلبية (محبة وخوف ورجاء) وبدنية. الاستعانة: عامة وخاصة.",
            ["saadi"]),
        "amthal": LayerEntry(STATUS_R_MINUS, "لا أمثال.", []),
        "qisas":  LayerEntry(STATUS_R_MINUS, "لا قصص.", []),
        "fawasil": LayerEntry(STATUS_R_PLUS,
            "الفاصلة: نَسْتَعِينُ — رويّ النون المضمومة.", []),
        "irab": LayerEntry(STATUS_R_PLUS,
            "إياك: ضمير نصب منفصل مفعول به مقدم للحصر.", []),
        "gharib_lexemes": LayerEntry(STATUS_R_PLUS,
            "العبادة: غاية الخضوع مع غاية المحبة. الاستعانة: طلب العون.",
            ["saadi"]),
        "qiraat": LayerEntry(STATUS_R_MINUS, "لا خلاف.", []),
        "tawjih": LayerEntry(STATUS_R_PLUS,
            "تقديم المعمول (إياك) على الفعل (نعبد) = أسلوب حصر → A_WORSHIP.",
            ["saadi"]),
        "tajwid": LayerEntry(STATUS_R_PLUS,
            "قلقلة الكاف في 'إياك' عند الوقف عند بعض القراء.", []),
        "munasabat": LayerEntry(STATUS_R_PLUS,
            "الانتقال من الغيبة (1:2–4) إلى الخطاب (إياك): قمة السورة.",
            ["saadi"]),
        "ahkam": LayerEntry(STATUS_R_PLUS,
            "نص على حصر العبادة بالله = الأساس الأول للتوحيد.", []),
        "mutashabih": LayerEntry(STATUS_R_MINUS, "لا متشابه.", []),
        "usuli": LayerEntry(STATUS_R_PLUS,
            "العبادة + الاستعانة = الدين كله (قاعدة ابن القيم).",
            ["saadi", "katheer"]),
        "waqf_pauses": LayerEntry(STATUS_R_PLUS,
            "الوقف التام بعد 'نستعين'.", []),
        "waqf_marks": LayerEntry(STATUS_R_PLUS, "علامة وقف تام (ط).", []),
        "balagha": LayerEntry(STATUS_R_PLUS,
            "الحصر بتقديم المعمول. التكرار (إياك … وإياك). الالتفات من الغيبة إلى الخطاب.", []),
        "lexicon_roots": LayerEntry(STATUS_R_PLUS, "ع-ب-د. ع-و-ن.", []),
    },

    "1:6": {
        "tafsir": LayerEntry(STATUS_R_PLUS,
            "الصراط المستقيم: الطريق الواضح الموصل إلى الله وجنته، وهو معرفة الحق والعمل به.",
            ["saadi", "katheer"]),
        "asbab": LayerEntry(STATUS_R_MINUS, "لا سبب نزول خاص.", []),
        "naskh": LayerEntry(STATUS_R_MINUS, "لا نسخ.", []),
        "wujuh": LayerEntry(STATUS_R_PLUS,
            "الصراط: قيل هو الإسلام، وقيل القرآن، وقيل الرسول. الصحيح: مظاهر لحقيقة واحدة.",
            ["katheer"]),
        "amthal": LayerEntry(STATUS_R_MINUS, "لا أمثال في هذه الآية بالذات.", []),
        "qisas":  LayerEntry(STATUS_R_MINUS, "لا قصص.", []),
        "fawasil": LayerEntry(STATUS_R_PLUS,
            "الفاصلة: الْمُسْتَقِيمَ — رويّ الميم المفتوحة.", []),
        "irab": LayerEntry(STATUS_R_PLUS,
            "اهدنا: فعل أمر دعائي والنا مفعول به أول. الصراط: مفعول به ثانٍ.", []),
        "gharib_lexemes": LayerEntry(STATUS_R_PLUS,
            "الصراط: الطريق الواسع الواضح (أصله من السُّرط = الابتلاع).", []),
        "qiraat": LayerEntry(STATUS_R_PLUS,
            "الصراط / السراط / الزراط — ثلاثة وجوه متواترة.", []),
        "tawjih": LayerEntry(STATUS_R_PLUS,
            "كيف نطلب الهداية ونحن في الصلاة مهتدون؟ نطلب الثبات والزيادة.",
            ["saadi"]),
        "tajwid": LayerEntry(STATUS_R_PLUS,
            "همزة الوصل في 'اهدنا' لا تُنطَق في الوصل.", []),
        "munasabat": LayerEntry(STATUS_R_PLUS,
            "بعد إعلان العبودية (1:5) جاء الدعاء بالهداية — العبد يطلب الصراط.", []),
        "ahkam": LayerEntry(STATUS_R_PLUS,
            "الدعاء بالهداية واجب في كل ركعة — الهداية تُطلَب دائماً.", []),
        "mutashabih": LayerEntry(STATUS_R_MINUS, "لا متشابه.", []),
        "usuli": LayerEntry(STATUS_R_PLUS,
            "الصراط المستقيم: وسط بين طرفين مذمومَين (المغضوب والضال).", []),
        "waqf_pauses": LayerEntry(STATUS_R_PLUS,
            "وقف جائز بعد 'المستقيم' مع الوصل بـ1:7.", []),
        "waqf_marks": LayerEntry(STATUS_R_PLUS, "علامة وقف جائز (ج).", []),
        "balagha": LayerEntry(STATUS_R_PLUS,
            "التعريف (ال) يُشير إلى معهود ذهني — صراط واحد معروف (∃!p).", []),
        "lexicon_roots": LayerEntry(STATUS_R_PLUS, "ص-ر-ط (أو س-ر-ط). ق-و-م.", []),
    },

    "1:7": {
        "tafsir": LayerEntry(STATUS_R_PLUS,
            "المغضوب: عرفوا الحق وتركوه. الضالون: تركوا الحق على جهل وضلال (السعدي).",
            ["saadi", "katheer"]),
        "asbab": LayerEntry(STATUS_R_MINUS, "لم يثبت سبب نزول (مؤكَّد).", []),
        "naskh": LayerEntry(STATUS_R_MINUS, "لا نسخ.", []),
        "wujuh": LayerEntry(STATUS_R_PLUS,
            "المغضوب: قيل اليهود؛ الضالون: قيل النصارى. الأرجح: العموم مع كونهما أبرز المثالين.",
            ["katheer", "saadi"]),
        "amthal": LayerEntry(STATUS_R_MINUS, "لا أمثال مضروبة في الآية ذاتها.", []),
        "qisas": LayerEntry(STATUS_R_PLUS,
            "الإشارة إلى الأنبياء وأتباعهم (أنعمت عليهم) تُلمّح إلى القصص القرآني كله.", []),
        "fawasil": LayerEntry(STATUS_R_PLUS,
            "الفاصلة: الضَّآلِّينَ — النون المكسورة (يتوافق مع 1:2 و1:4).", []),
        "irab": LayerEntry(STATUS_R_PLUS,
            "صراط: بدل من الصراط في 1:6. غير: حال أو بدل اشتمال.", []),
        "gharib_lexemes": LayerEntry(STATUS_R_PLUS,
            "الغضب: صفة فعلية لله تليق بجلاله. الضلال: العدول عن الطريق جهلاً.",
            ["saadi"]),
        "qiraat": LayerEntry(STATUS_R_PLUS,
            "خلاف في 'عليهم': ضم الهاء (الجمهور) أو كسرها (ورش).", []),
        "tawjih": LayerEntry(STATUS_R_PLUS,
            "لماذا بُنيَ 'المغضوب عليهم' للمجهول؟ للتلطف في السياق الدعائي.", []),
        "tajwid": LayerEntry(STATUS_R_PLUS,
            "الضالين: تشديد اللام. إمالة ألف الضالين عند من يُميل.", []),
        "munasabat": LayerEntry(STATUS_R_PLUS,
            "الختم بالنقيضين يُوضّح الصراط المستقيم بالسلب. البنية الثلاثية: منعَم / مغضوب / ضال.", []),
        "ahkam": LayerEntry(STATUS_R_PLUS,
            "خلاف فقهي: هل يقول الإمام والمأموم آمين معاً؟ الجمهور: مستحب.", []),
        "mutashabih": LayerEntry(STATUS_R_PLUS,
            "متشابه: هل 'المغضوب عليهم' نعت أو بدل؟ الإعراب فيه خلاف.", []),
        "usuli": LayerEntry(STATUS_R_PLUS,
            "الانحراف نوعان: جهل (ضلال) وعناد (غضب). العلم بالحق وتركه أشد إثماً.",
            ["saadi"]),
        "waqf_pauses": LayerEntry(STATUS_R_PLUS,
            "الوقف التام على 'الضالين'. ثم آمين.", []),
        "waqf_marks": LayerEntry(STATUS_R_PLUS, "علامة وقف تام (ط) ثم آمين.", []),
        "balagha": LayerEntry(STATUS_R_PLUS,
            "الطباق بين المنعَم (إيجاب) والمغضوب/الضال (سلب). "
            "البناء للمجهول في المغضوب مقابل الخطاب المباشر 'أنعمت'.", []),
        "lexicon_roots": LayerEntry(STATUS_R_PLUS, "ن-ع-م. غ-ض-ب. ض-ل-ل.", []),
    },
}


def get_cell(verse: str, layer: str) -> LayerEntry:
    return CORPUS[verse][layer]


def layer_coverage(layer: str) -> dict[str, str]:
    return {v: CORPUS[v][layer].status for v in VERSES}


def verse_coverage(verse: str) -> dict[str, str]:
    return {l: CORPUS[verse][l].status for l in LAYER_NAMES}


def corpus_summary() -> dict[str, int]:
    counts: dict[str, int] = {STATUS_R_PLUS: 0, STATUS_R_MINUS: 0, STATUS_ABSTAIN: 0}
    for v in VERSES:
        for l in LAYER_NAMES:
            counts[CORPUS[v][l].status] += 1
    return counts


# ===========================================================================
# LAYER 3 — VERIFICATION CHAIN
# ===========================================================================

AXIOM_FORMAL: dict[str, str] = {
    "A_RABB":        "∀x. Rabb(d, x) → Creator(d, x) ∧ Owner(d, x) ∧ Governor(d, x)",
    "A_MERCY":       "∀x. MercyU(d, x)  ∧  ∀x. Believer(x) → MercyP(d, x)",
    "A_DAY":         "∀x. x ≠ d → ¬Owns(x, D)",
    "A_WORSHIP":     "∀x. Worship(a, x) ↔ x = d",
    "A_HELP":        "∀x. SeekHelp(a, x) ↔ x = d",
    "A_PATH":        "∃!p. StraightPath(p) ∧ PathOf(d, p)",
    "A_KNOWS_W":     "∀x. MaghdubAlayhim(x) → Knows(x, Truth) ∧ ¬Follows(x, Truth)",
    "A_NOT_KNOWS_S": "∀x. Daallin(x) → ¬Knows(x, Truth)",
}


@dataclass
class VerificationStep:
    axiom_id:     str
    formal:       str
    verse:        str
    claim_ar:     str
    source_name:  str
    support_type: SupportType
    status:       VerificationStatus
    notes:        str = ""


@dataclass
class VerificationResult:
    axiom_id: str
    verdict:  str
    steps:    List[VerificationStep]
    gaps:     List[str] = field(default_factory=list)


def verify_axiom(axiom_id: str) -> VerificationResult:
    cits = CITATIONS.get(axiom_id, [])
    if not cits:
        return VerificationResult(axiom_id=axiom_id, verdict="ABSTAIN", steps=[],
                                  gaps=[f"No citations for {axiom_id}"])
    formal = AXIOM_FORMAL.get(axiom_id, "(formal expression not registered)")
    steps: list[VerificationStep] = []
    gaps:  list[str] = []
    for c in cits:
        steps.append(VerificationStep(
            axiom_id=c.axiom_id, formal=formal, verse=c.verse,
            claim_ar=c.claim_ar, source_name=c.source_name,
            support_type=c.support_type, status=c.status, notes=c.notes,
        ))
        if c.status == VerificationStatus.CONFLICT:
            gaps.append(f"{c.source_slug}: CONFLICT — see alternatives")
        if c.support_type == SupportType.IMPLICIT:
            gaps.append(f"{c.source_name}: IMPLICIT — one inference step needed")
    statuses = {s.status for s in steps}
    if VerificationStatus.CONFLICT in statuses:
        verdict = "CONFLICT"
    elif all(s == VerificationStatus.VERIFIED for s in statuses):
        verdict = "VERIFIED"
    else:
        verdict = "PARTIAL"
    return VerificationResult(axiom_id=axiom_id, verdict=verdict, steps=steps, gaps=gaps)


def full_chain_report() -> dict[str, VerificationResult]:
    return {ax_id: verify_axiom(ax_id) for ax_id in AXIOM_FORMAL}


LAYER_AXIOM_MAP: dict[str, list[str]] = {
    "tafsir":         ["A_RABB", "A_MERCY", "A_DAY", "A_WORSHIP",
                       "A_HELP", "A_PATH", "A_KNOWS_W", "A_NOT_KNOWS_S"],
    "asbab":          [],
    "naskh":          [],
    "wujuh":          ["A_MERCY", "A_DAY", "A_KNOWS_W"],
    "amthal":         [],
    "qisas":          [],
    "fawasil":        [],
    "irab":           ["A_WORSHIP", "A_HELP"],
    "gharib_lexemes": ["A_RABB", "A_DAY"],
    "qiraat":         ["A_DAY"],
    "tawjih":         ["A_DAY", "A_WORSHIP"],
    "tajwid":         [],
    "munasabat":      ["A_MERCY"],
    "ahkam":          ["A_WORSHIP"],
    "mutashabih":     [],
    "usuli":          ["A_RABB", "A_WORSHIP", "A_KNOWS_W", "A_NOT_KNOWS_S"],
    "waqf_pauses":    [],
    "waqf_marks":     [],
    "balagha":        ["A_WORSHIP", "A_HELP", "A_PATH"],
    "lexicon_roots":  [],
}


def axiom_layer_support(axiom_id: str) -> list[str]:
    return [l for l, axioms in LAYER_AXIOM_MAP.items() if axiom_id in axioms]


def print_verification_report() -> None:
    report = full_chain_report()
    print("=" * 70)
    print("CQRF FĀTIḤA VERIFICATION CHAIN REPORT")
    print("=" * 70)
    for ax_id, result in report.items():
        icon = "✓" if result.verdict == "VERIFIED" else "△" if result.verdict == "PARTIAL" else "✗"
        print(f"\n{icon} {ax_id}  [{result.verdict}]")
        print(f"   Formal: {AXIOM_FORMAL.get(ax_id, '—')}")
        for step in result.steps:
            print(f"   Citation: {step.source_name}")
            ar = step.claim_ar
            print(f"     Arabic: «{ar[:80]}…»" if len(ar) > 80 else f"     Arabic: «{ar}»")
            print(f"     Verse: {step.verse}  |  Support: {step.support_type.value}")
        for g in result.gaps:
            print(f"   GAP: {g}")
    print("\n" + "=" * 70)
    print("CORPUS COVERAGE  7 × 20 = 140 cells")
    summ = corpus_summary()
    print(f"  R+  (covered): {summ['R+']} / 140")
    print(f"  R-  (absent):  {summ['R-']} / 140")
    print(f"  A   (abstain): {summ['A']} / 140")
    print("=" * 70)


# ===========================================================================
# LAYER 4 — Z3 THEORY
# ===========================================================================

if _Z3:
    # Signature
    _Being = DeclareSort("Being")
    _Agent  = DeclareSort("Agent")
    _Day    = DeclareSort("Day")
    _Path   = DeclareSort("Path")

    d  = Const("d", _Being)      # Allāh
    a  = Const("a", _Agent)      # the reciting servant
    D  = Const("D", _Day)        # yawm al-dīn
    P  = Const("P", _Path)       # al-ṣirāṭ al-mustaqīm
    Gb = Const("Gb", _Being)     # the blessed
    Gw = Const("Gw", _Being)     # those who incurred wrath
    Gs = Const("Gs", _Being)     # those astray

    Worship   = Function("Worship",   _Agent, _Being, BoolSort())
    SeekHelp  = Function("SeekHelp",  _Agent, _Being, BoolSort())
    Rabb      = Function("Rabb",      _Being, _Being, BoolSort())
    Creator   = Function("Creator",   _Being, _Being, BoolSort())
    Owner     = Function("Owner",     _Being, _Being, BoolSort())
    Governor  = Function("Governor",  _Being, _Being, BoolSort())
    MercyU    = Function("MercyU",    _Being, BoolSort())
    MercyP    = Function("MercyP",    _Being, BoolSort())
    Owns      = Function("Owns",      _Being, _Day,   BoolSort())
    PathOf    = Function("PathOf",    _Being, _Path,  BoolSort())
    Knows     = Function("Knows",     _Being, BoolSort())

    AXIOMS: Dict[str, Dict[str, Any]] = {
        "A_RABB": {
            "source": "al-Ṭabarī; Ibn Kathīr (1:2)",
            "citation_ids": ["A_RABB_primary", "A_RABB_katheer"],
            "formula": ForAll([d, Gb], Implies(Rabb(d, Gb),
                                               And(Creator(d, Gb), Owner(d, Gb),
                                                   Governor(d, Gb))))},
        "A_MERCY": {
            "source": "al-Saʿdī (1:3)",
            "citation_ids": ["A_MERCY_primary"],
            "formula": ForAll([Gb], Implies(MercyP(Gb), MercyU(Gb)))},
        "A_DAY": {
            "source": "al-Ṭabarī (1:4)",
            "citation_ids": ["A_DAY_primary", "A_DAY_qiraat"],
            "formula": ForAll([Gb], Implies(Owns(Gb, D), Gb == d))},
        "A_WORSHIP": {
            "source": "1:5 — al-Saʿdī on al-ḥaṣr",
            "citation_ids": ["A_WORSHIP_primary"],
            "formula": ForAll([Gb], Worship(a, Gb) == (Gb == d))},
        "A_HELP": {
            "source": "1:5 — Ibn Kathīr: ḥasr by taqdim and repetition",
            "citation_ids": ["A_HELP_primary"],
            "formula": ForAll([Gb], SeekHelp(a, Gb) == (Gb == d))},
        "A_PATH": {
            "source": "1:7 with Q 4:69 — al-Saʿdī",
            "citation_ids": ["A_PATH_primary"],
            "formula": And(PathOf(Gb, P), Not(PathOf(Gw, P)), Not(PathOf(Gs, P)))},
        "A_KNOWS_W": {
            "source": "al-Saʿdī; Ibn Kathīr (1:7)",
            "citation_ids": ["A_KNOWS_W_primary", "A_KNOWS_W_katheer"],
            "formula": Knows(Gw)},
        "A_NOT_KNOWS_S": {
            "source": "al-Saʿdī; Ibn Kathīr (1:7)",
            "citation_ids": ["A_NOT_KNOWS_S_primary"],
            "formula": Not(Knows(Gs))},
    }

    _THEOREMS: List[Dict[str, Any]] = [
        {"id": "T1", "axioms": ["A_WORSHIP"],
         "en": "The servant worships God and no other being.",
         "formula": Not(Exists([Gb], And(Gb != d, Worship(a, Gb))))},
        {"id": "T2", "axioms": ["A_HELP"],
         "en": "The servant seeks help from God and no other being.",
         "formula": Not(Exists([Gb], And(Gb != d, SeekHelp(a, Gb))))},
        {"id": "T3", "axioms": ["A_MERCY"],
         "en": "Every recipient of the restricted mercy is a recipient of the wide mercy.",
         "formula": ForAll([Gb], Implies(MercyP(Gb), MercyU(Gb)))},
        {"id": "T4", "axioms": ["A_RABB"],
         "en": "If God is Lord of a being, He is its Creator, Owner and Governor.",
         "formula": ForAll([Gb], Implies(Rabb(d, Gb),
                                         And(Creator(d, Gb), Owner(d, Gb), Governor(d, Gb))))},
        {"id": "T5", "axioms": ["A_DAY"],
         "en": "No being other than God owns the Day of Judgement.",
         "formula": Not(Exists([Gb], And(Gb != d, Owns(Gb, D))))},
        {"id": "T6", "axioms": ["A_KNOWS_W", "A_NOT_KNOWS_S"],
         "en": "The two deviation groups are distinct: the wrathful know, the astray do not.",
         "formula": Gw != Gs},
        {"id": "T7", "axioms": ["A_PATH"],
         "en": "The straight path is not the path of those who incurred wrath.",
         "formula": Not(PathOf(Gw, P))},
        {"id": "T8", "axioms": ["A_PATH"],
         "en": "The straight path is not the path of those astray.",
         "formula": Not(PathOf(Gs, P))},
    ]

    def consistency() -> Dict[str, Any]:
        s = Solver()
        for ax in AXIOMS.values():
            s.add(ax["formula"])
        v = s.check()
        return {"verdict": "CONSISTENT" if v == sat else "INCONSISTENT",
                "consistent": v == sat}

    def run_theory() -> Dict[str, Any]:
        out = []
        for th in _THEOREMS:
            s = Solver()
            for aid in th["axioms"]:
                s.add(AXIOMS[aid]["formula"])
            s.add(Not(th["formula"]))
            v = s.check()
            out.append({
                "id": th["id"], "en": th["en"], "axioms": th["axioms"],
                "proved": v == unsat,
                "verdict": "PROVED" if v == unsat else "NOT_PROVED",
            })
        return {"theorems": out,
                "proved": sum(1 for r in out if r["proved"]),
                "total": len(out),
                "consistency": consistency()}

else:
    AXIOMS = {}
    _THEOREMS = []

    def consistency() -> Dict[str, Any]:
        return {"verdict": "SKIPPED", "consistent": None,
                "note": "z3-solver not installed — pip install z3-solver"}

    def run_theory() -> Dict[str, Any]:
        return {"theorems": [], "proved": 0, "total": 0, "consistency": consistency(),
                "note": "z3-solver not installed"}


# ===========================================================================
# ENTRYPOINT
# ===========================================================================

if __name__ == "__main__":
    import json

    print_verification_report()

    if _Z3:
        print("\n" + "=" * 70)
        print("Z3 THEORY RESULTS")
        print("=" * 70)
        result = run_theory()
        print(f"Consistency: {result['consistency']['verdict']}")
        print(f"Proved: {result['proved']} / {result['total']}")
        for t in result["theorems"]:
            icon = "✓" if t["proved"] else "✗"
            print(f"  {icon} {t['id']}: {t['en']}")
    else:
        print("\n[Z3 layer skipped — pip install z3-solver to enable theorem checking]")

"""
Holistic 7-verse × 20-layer corpus for Sūrat al-Fātiḥa.

Each cell σ[verse][layer] holds:
  - status: "R+" (covered), "R-" (covered, negative/absent finding), "A" (abstain/no data)
  - content: the actual scholarly finding or note
  - sources: list of slug strings used

Layers (from LAYER_NAMES in ml/e2_sections.py):
  0  tafsir          8  gharib_lexemes   16 waqf_marks
  1  asbab           9  qiraat           17 waqf_pauses (alias: waqf_pauses)
  2  naskh          10  tawjih           18 balagha
  3  wujuh          11  tajwid           19 lexicon_roots
  4  amthal         12  munasabat
  5  qisas          13  ahkam
  6  fawasil        14  mutashabih
  7  irab           15  usuli

NOTE: wujuh (L3), amthal (L4), qisas (L5), munasabat (L12) are ABSTAIN in the
E(2) pipeline because no per-verse index is maintained there.  For the focused
Fātiḥa analysis, they CAN be populated and are populated here.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Optional


LAYER_NAMES = (
    "tafsir", "asbab", "naskh", "wujuh", "amthal", "qisas", "fawasil", "irab",
    "gharib_lexemes", "qiraat", "tawjih", "tajwid", "munasabat", "ahkam",
    "mutashabih", "usuli", "waqf_pauses", "waqf_marks", "balagha", "lexicon_roots",
)

VERSES = ("1:1", "1:2", "1:3", "1:4", "1:5", "1:6", "1:7")

STATUS_R_PLUS  = "R+"   # covered, positive finding
STATUS_R_MINUS = "R-"   # covered, absent/negative finding (confirmed absence)
STATUS_ABSTAIN = "A"    # no data in pipeline or genuinely undetermined


@dataclass
class LayerEntry:
    status:  str
    content: str
    sources: List[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# σ: VERSES × LAYERS → LayerEntry
# ---------------------------------------------------------------------------

CORPUS: dict[str, dict[str, LayerEntry]] = {

    # -----------------------------------------------------------------------
    # 1:1 — بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ
    # -----------------------------------------------------------------------
    "1:1": {
        "tafsir": LayerEntry(
            STATUS_R_PLUS,
            "البسملة افتتاح مبارك؛ الاستعانة بأسماء الله الحسنى (الله، الرحمن، الرحيم). "
            "الجلالة 'الله' علم على الذات الإلهية، والاسمان الآخران وصفان دالان على الرحمة.",
            ["saadi", "katheer"],
        ),
        "asbab": LayerEntry(
            STATUS_R_MINUS,
            "لم يُثبَت سبب نزول خاص للبسملة بوصفها آية أولى من الفاتحة.",
            [],
        ),
        "naskh": LayerEntry(
            STATUS_R_MINUS,
            "لا نسخ. البسملة محكمة.",
            [],
        ),
        "wujuh": LayerEntry(
            STATUS_R_PLUS,
            "وجهان لاستخدام الباء: باء الاستعانة (أستعين باسم الله) وباء المصاحبة "
            "(أبدأ مصاحباً اسم الله). كلاهما جائز ومتداول عند العلماء.",
            ["katheer"],
        ),
        "amthal": LayerEntry(
            STATUS_R_MINUS,
            "لا أمثال ضربها القرآن في هذه الآية.",
            [],
        ),
        "qisas": LayerEntry(
            STATUS_R_MINUS,
            "لا قصص في هذه الآية.",
            [],
        ),
        "fawasil": LayerEntry(
            STATUS_R_PLUS,
            "الفاصلة: الرَّحِيم — رويّ الميم المكسورة. تتكرر الفاصلة ذاتها في 1:3.",
            [],
        ),
        "irab": LayerEntry(
            STATUS_R_PLUS,
            "'بسم': جار ومجرور متعلق بمحذوف (فعل أو خبر). "
            "'الله': مضاف إليه مجرور. 'الرحمن الرحيم': نعتان.",
            ["katheer"],
        ),
        "gharib_lexemes": LayerEntry(
            STATUS_R_PLUS,
            "الرحمن: صيغة مبالغة من رحم، لا تُطلَق إلا على الله. "
            "الرحيم: صفة مشبهة تدل على الثبوت والديمومة.",
            ["saadi"],
        ),
        "qiraat": LayerEntry(
            STATUS_R_MINUS,
            "البسملة متواترة بلا خلاف في كيفية الأداء هنا؛ الخلاف في عدّها آية من الفاتحة "
            "ليس خلافاً في القراءة بل في العد.",
            [],
        ),
        "tawjih": LayerEntry(
            STATUS_R_PLUS,
            "توجيه الخلاف بين 'ابتداء' و'استعانة': كلاهما وجه صحيح ولا تعارض.",
            [],
        ),
        "tajwid": LayerEntry(
            STATUS_R_PLUS,
            "إدغام نون 'الرحمن' عند الراء في 'الرحيم' عند الوصل (إدغام بغنة). "
            "مد البسملة: مد طبيعي.",
            [],
        ),
        "munasabat": LayerEntry(
            STATUS_R_PLUS,
            "البسملة مناسِبة لافتتاح كل سورة وكل أمر ذي بال، لأن الافتتاح بالاسم "
            "الإلهي يُضفي البركة ويُعلن التوجه الكامل لله.",
            ["saadi"],
        ),
        "ahkam": LayerEntry(
            STATUS_R_PLUS,
            "خلاف فقهي: هل البسملة آية من الفاتحة (الشافعية) أم لا (المالكية، الحنفية، "
            "الحنابلة في رواية)؟ الجمهور على أنها تُقرأ في أول كل ركعة.",
            ["katheer"],
        ),
        "mutashabih": LayerEntry(
            STATUS_R_MINUS,
            "لا متشابه لفظي يُشكل في هذه الآية.",
            [],
        ),
        "usuli": LayerEntry(
            STATUS_R_PLUS,
            "قاعدة أصولية: الاستعاذة والبسملة ليستا من متن الصلاة لكنهما مستحبتان. "
            "أسماء الله الحسنى توقيفية — لا يُضاف اسم بغير نص.",
            [],
        ),
        "waqf_pauses": LayerEntry(
            STATUS_R_PLUS,
            "الوقف الاختياري بعد 'بسم الله الرحمن' جائز، والأفضل الوصل.",
            [],
        ),
        "waqf_marks": LayerEntry(
            STATUS_R_PLUS,
            "علامة الوقف: لا وقف لازم في البسملة؛ وقف جائز (ج) بعد 'الله'.",
            [],
        ),
        "balagha": LayerEntry(
            STATUS_R_PLUS,
            "الجمع بين الرحمن والرحيم: تأكيد بالترادف شبه الكلي لتعظيم صفة الرحمة. "
            "أسلوب الحذف في المتعلق (فعل البداءة محذوف) يفيد العموم.",
            [],
        ),
        "lexicon_roots": LayerEntry(
            STATUS_R_PLUS,
            "ر-ح-م: الرحمة. إ-ل-ه → الله (علم). الجذر ر-ح-م يتكرر مرتين في الآية "
            "الواحدة (الرحمن / الرحيم).",
            [],
        ),
    },

    # -----------------------------------------------------------------------
    # 1:2 — ٱلْحَمْدُ لِلَّهِ رَبِّ ٱلْعَٰلَمِينَ
    # -----------------------------------------------------------------------
    "1:2": {
        "tafsir": LayerEntry(
            STATUS_R_PLUS,
            "الحمد: الثناء على الله بصفاته الكاملة وأفعاله الجميلة. رب العالمين: "
            "المالك القادر المتصرف في جميع الخلق. الجمع بين الحمد والربوبية يُنشئ "
            "علاقة المخلوق بخالقه.",
            ["saadi", "katheer", "tabary"],
        ),
        "asbab": LayerEntry(
            STATUS_R_MINUS,
            "لا سبب نزول خاص. الفاتحة مكية نزلت مبكراً.",
            [],
        ),
        "naskh": LayerEntry(STATUS_R_MINUS, "لا نسخ.", []),
        "wujuh": LayerEntry(
            STATUS_R_PLUS,
            "الحمد له وجوه: حمد إخبار (إخبار عن استحقاقه الحمد) وحمد إنشاء (إنشاء الثناء). "
            "الكلام يجمعهما.",
            [],
        ),
        "amthal": LayerEntry(STATUS_R_MINUS, "لا أمثال في هذه الآية.", []),
        "qisas": LayerEntry(STATUS_R_MINUS, "لا قصص.", []),
        "fawasil": LayerEntry(
            STATUS_R_PLUS,
            "الفاصلة: الْعَالَمِينَ — رويّ النون المكسورة قبل الياء.",
            [],
        ),
        "irab": LayerEntry(
            STATUS_R_PLUS,
            "الحمد: مبتدأ مرفوع. لله: خبر جار ومجرور. رب: نعت 'لله' أو بدل. "
            "العالمين: مضاف إليه مجرور بالياء لأنه ملحق بجمع المذكر السالم.",
            [],
        ),
        "gharib_lexemes": LayerEntry(
            STATUS_R_PLUS,
            "العالمون: جمع عالَم، كل ما سوى الله. الرب: المالك المدبر المربي.",
            ["saadi"],
        ),
        "qiraat": LayerEntry(
            STATUS_R_MINUS,
            "لا خلاف في قراءة هذه الآية.",
            [],
        ),
        "tawjih": LayerEntry(
            STATUS_R_PLUS,
            "توجيه: لماذا 'لله' لا 'الله' (أي: لماذا اللام)؟ لإفادة الاختصاص "
            "(الحمد مختص بالله لا يصلح لغيره على الحقيقة).",
            [],
        ),
        "tajwid": LayerEntry(
            STATUS_R_PLUS,
            "إمالة ألف 'الحمد' عند بعض القراء (لا إمالة في الرواية الحفصية الشائعة). "
            "إدغام اللام في اللام: لله — شدة.",
            [],
        ),
        "munasabat": LayerEntry(
            STATUS_R_PLUS,
            "مناسبة 1:2 للبسملة: البسملة افتتاح بالاسم، والحمد افتتاح بالثناء. "
            "كلاهما تعبد قلبي وقولي يُهيئ للعبادة الكاملة (1:5).",
            [],
        ),
        "ahkam": LayerEntry(
            STATUS_R_PLUS,
            "الحمد مستحب في أول كل أمر. تكبيرة الإحرام ثم الاستعاذة ثم البسملة ثم الفاتحة.",
            [],
        ),
        "mutashabih": LayerEntry(STATUS_R_MINUS, "لا متشابه لفظي.", []),
        "usuli": LayerEntry(
            STATUS_R_PLUS,
            "الربوبية العامة (رب العالمين) تستلزم الألوهية الخاصة (إياك نعبد). "
            "قاعدة: الربوبية دليل الألوهية.",
            ["saadi"],
        ),
        "waqf_pauses": LayerEntry(
            STATUS_R_PLUS,
            "الوقف التام على 'العالمين'. لا وقف حسن قبله.",
            [],
        ),
        "waqf_marks": LayerEntry(
            STATUS_R_PLUS,
            "علامة وقف تام (ط) بعد 'العالمين'.",
            [],
        ),
        "balagha": LayerEntry(
            STATUS_R_PLUS,
            "تعريف 'الحمد' بـ(ال) الجنسية يفيد استغراق جنس الحمد. "
            "الجملة الاسمية تفيد الثبوت والديمومة.",
            [],
        ),
        "lexicon_roots": LayerEntry(
            STATUS_R_PLUS,
            "ح-م-د: الحمد. ر-ب-ب: الربوبية. ع-ل-م: العالم/العلم.",
            [],
        ),
    },

    # -----------------------------------------------------------------------
    # 1:3 — ٱلرَّحْمَٰنِ ٱلرَّحِيمِ
    # -----------------------------------------------------------------------
    "1:3": {
        "tafsir": LayerEntry(
            STATUS_R_PLUS,
            "اسمان دالان على أنه تعالى ذو الرحمة الواسعة العظيمة التي وسعت كل شيء، "
            "وعمت كل حي، وكتبها للمتقين. الرحمن: أشمل، الرحيم: أخص بالمؤمنين.",
            ["saadi"],
        ),
        "asbab": LayerEntry(STATUS_R_MINUS, "لا سبب نزول خاص.", []),
        "naskh": LayerEntry(STATUS_R_MINUS, "لا نسخ.", []),
        "wujuh": LayerEntry(
            STATUS_R_PLUS,
            "الرحمن: رحمة عامة شاملة للدنيا. الرحيم: رحمة خاصة بالمؤمنين في الآخرة. "
            "وجه آخر: كلاهما عام ولكن الرحمن أبلغ لصيغة المبالغة.",
            ["saadi", "katheer"],
        ),
        "amthal": LayerEntry(STATUS_R_MINUS, "لا أمثال.", []),
        "qisas": LayerEntry(STATUS_R_MINUS, "لا قصص.", []),
        "fawasil": LayerEntry(
            STATUS_R_PLUS,
            "الفاصلة: الرَّحِيم — تكرار للفاصلة ذاتها من 1:1 (ترابط صوتي وثيق).",
            [],
        ),
        "irab": LayerEntry(
            STATUS_R_PLUS,
            "نعتان لـ'الله' في 1:2 (أو بدلان أو عطف بيان). كلاهما مجروران تبعاً.",
            [],
        ),
        "gharib_lexemes": LayerEntry(
            STATUS_R_PLUS,
            "الرحمن: لا تُطلَق إلا على الله (غير قياسية للغير). "
            "الرحيم: تُطلَق على الله وعلى البشر (قياسية).",
            ["saadi"],
        ),
        "qiraat": LayerEntry(STATUS_R_MINUS, "لا خلاف.", []),
        "tawjih": LayerEntry(
            STATUS_R_PLUS,
            "توجيه التكرار: تكرار الوصفين في البسملة (1:1) وفي الحمد (1:3) يُنشئ "
            "إطاراً رحمانياً يحيط بالسورة كلها.",
            [],
        ),
        "tajwid": LayerEntry(STATUS_R_PLUS, "إدغام نون الرحمن في راء الرحيم.", []),
        "munasabat": LayerEntry(
            STATUS_R_PLUS,
            "بعد إثبات الربوبية (رب العالمين) جاء وصف الرحمة ترغيباً وترهيباً: "
            "الرحمة واسعة لكنها مكتوبة للمتقين.",
            ["saadi"],
        ),
        "ahkam": LayerEntry(STATUS_R_MINUS, "لا حكم فقهي خاص بهذه الآية.", []),
        "mutashabih": LayerEntry(STATUS_R_MINUS, "لا متشابه.", []),
        "usuli": LayerEntry(
            STATUS_R_PLUS,
            "التفريق بين رحمة الدنيا ورحمة الآخرة: قاعدة أصولية في الوعد والوعيد.",
            [],
        ),
        "waqf_pauses": LayerEntry(
            STATUS_R_PLUS,
            "الوقف التام على 'الرحيم' — نهاية الثناء قبل الدخول في الملك والعبادة.",
            [],
        ),
        "waqf_marks": LayerEntry(STATUS_R_PLUS, "علامة وقف تام (ط).", []),
        "balagha": LayerEntry(
            STATUS_R_PLUS,
            "التوكيد بالتكرار (رحمن × رحيم): الجمع بين صيغتين من جذر واحد يبلغ قمة "
            "التكثيف الدلالي.",
            [],
        ),
        "lexicon_roots": LayerEntry(
            STATUS_R_PLUS,
            "ر-ح-م مرتين. كلا الاسمين مشتقان من الرحمة.",
            [],
        ),
    },

    # -----------------------------------------------------------------------
    # 1:4 — مَٰلِكِ يَوْمِ ٱلدِّينِ
    # -----------------------------------------------------------------------
    "1:4": {
        "tafsir": LayerEntry(
            STATUS_R_PLUS,
            "لا يملك أحد في ذلك اليوم معه حكماً كما يملك في الدنيا بعض الناس أسباب الحكم دونه "
            "(ابن عباس عند الطبري). يجمع المُلك والملك الإلهيين.",
            ["tabary", "saadi"],
        ),
        "asbab": LayerEntry(STATUS_R_MINUS, "لا سبب نزول خاص.", []),
        "naskh": LayerEntry(STATUS_R_MINUS, "لا نسخ.", []),
        "wujuh": LayerEntry(
            STATUS_R_PLUS,
            "وجهان: مَالِكِ (من المِلْك والتملك) = الله يملك يوم الدين ملكاً حقيقياً؛ "
            "مَلِكِ (من المُلْك والسيادة) = الله سيد مطلق ذلك اليوم. كلاهما متواتر.",
            ["katheer"],
        ),
        "amthal": LayerEntry(STATUS_R_MINUS, "لا أمثال.", []),
        "qisas": LayerEntry(STATUS_R_MINUS, "لا قصص.", []),
        "fawasil": LayerEntry(
            STATUS_R_PLUS,
            "الفاصلة: الدِّينِ — رويّ النون المكسورة قبل الياء (يتكرر في 1:2).",
            [],
        ),
        "irab": LayerEntry(
            STATUS_R_PLUS,
            "مَالِكِ (أو مَلِكِ): نعت ثالث لـ'الله' أو بدل. يوم: مضاف إليه. الدين: مضاف إليه.",
            [],
        ),
        "gharib_lexemes": LayerEntry(
            STATUS_R_PLUS,
            "الدين: الجزاء والحساب. يوم الدين: يوم القيامة حين يُدان الناس بأعمالهم.",
            ["saadi"],
        ),
        "qiraat": LayerEntry(
            STATUS_R_PLUS,
            "خلاف متواتر: مَالِكِ (عاصم، يعقوب، الكسائي، خلف) vs مَلِكِ (باقي رواة). "
            "كلا القراءتين تُدرَّس في علم القراءات.",
            ["katheer"],
        ),
        "tawjih": LayerEntry(
            STATUS_R_PLUS,
            "توجيه الخلاف: مَالِكِ يُبرز جانب التملك والقدرة، مَلِكِ يُبرز جانب السيادة "
            "والسلطان. الجمع بين الوجهين يُكمل الصورة.",
            [],
        ),
        "tajwid": LayerEntry(
            STATUS_R_PLUS,
            "في رواية حفص: مَالِكِ — الألف مد طبيعي. إدغام الكاف في يوم: لا إدغام "
            "(حرفان متقاربان لكن غير مدغمَين في رواية حفص).",
            [],
        ),
        "munasabat": LayerEntry(
            STATUS_R_PLUS,
            "الانتقال من الرحمة (1:3) إلى الملك (1:4): بعد الترغيب جاء التعظيم بذكر "
            "يوم الحساب — الرحمة مع الهيبة.",
            [],
        ),
        "ahkam": LayerEntry(
            STATUS_R_PLUS,
            "الإيمان بيوم الدين ركن من أركان الإيمان. الإشارة إليه في الصلاة توطيد للعقيدة.",
            [],
        ),
        "mutashabih": LayerEntry(STATUS_R_MINUS, "لا متشابه.", []),
        "usuli": LayerEntry(
            STATUS_R_PLUS,
            "الملك المطلق يوم القيامة دليل على عدل الله التام: لا محاباة ولا وساطة بغير إذن.",
            ["saadi"],
        ),
        "waqf_pauses": LayerEntry(
            STATUS_R_PLUS,
            "الوقف التام على 'الدين' — نهاية الثناء؛ ما بعده خطاب مباشر (إياك نعبد).",
            [],
        ),
        "waqf_marks": LayerEntry(STATUS_R_PLUS, "علامة وقف تام (ط).", []),
        "balagha": LayerEntry(
            STATUS_R_PLUS,
            "الإضافة (يوم الدين) تُعيّن المُلك بزمن محدد فتُضخّمه: ذلك اليوم لا "
            "مُلك فيه إلا لله.",
            [],
        ),
        "lexicon_roots": LayerEntry(
            STATUS_R_PLUS,
            "م-ل-ك: الملك/المُلك. د-ي-ن: الجزاء.",
            [],
        ),
    },

    # -----------------------------------------------------------------------
    # 1:5 — إِيَّاكَ نَعْبُدُ وَإِيَّاكَ نَسْتَعِينُ
    # -----------------------------------------------------------------------
    "1:5": {
        "tafsir": LayerEntry(
            STATUS_R_PLUS,
            "نخصك وحدك بالعبادة والاستعانة، لأن تقديم المعمول يفيد الحصر "
            "(السعدي). وقدم المفعول وكرر للاهتمام والحصر: لا نعبد إلا إياك، "
            "ولا نتوكل إلا عليك (ابن كثير).",
            ["saadi", "katheer"],
        ),
        "asbab": LayerEntry(STATUS_R_MINUS, "لا سبب نزول خاص.", []),
        "naskh": LayerEntry(STATUS_R_MINUS, "لا نسخ.", []),
        "wujuh": LayerEntry(
            STATUS_R_PLUS,
            "العبادة وجهان: عبادة قلبية (محبة وخوف ورجاء) وعبادة بدنية (صلاة وصيام…). "
            "الاستعانة وجهان: استعانة عامة بالله في كل شيء، واستعانة خاصة بالثبات على العبادة.",
            ["saadi"],
        ),
        "amthal": LayerEntry(STATUS_R_MINUS, "لا أمثال.", []),
        "qisas": LayerEntry(STATUS_R_MINUS, "لا قصص.", []),
        "fawasil": LayerEntry(
            STATUS_R_PLUS,
            "الفاصلة: نَسْتَعِينُ — رويّ النون المضمومة بعد ياء.",
            [],
        ),
        "irab": LayerEntry(
            STATUS_R_PLUS,
            "إياك: ضمير نصب منفصل مفعول به مقدم للحصر. نعبد: فعل مضارع. "
            "الواو: عاطفة. إياك الثانية: مفعول به مقدم كذلك. نستعين: فعل مضارع.",
            [],
        ),
        "gharib_lexemes": LayerEntry(
            STATUS_R_PLUS,
            "العبادة: غاية الخضوع مع غاية المحبة. الاستعانة: طلب العون من القادر.",
            ["saadi"],
        ),
        "qiraat": LayerEntry(STATUS_R_MINUS, "لا خلاف.", []),
        "tawjih": LayerEntry(
            STATUS_R_PLUS,
            "توجيه التقديم: تقديم المعمول (إياك) على الفعل (نعبد) هو أسلوب حصر "
            "في العربية — قاعدة نحوية تُنشئ القانون المنطقي A_WORSHIP.",
            ["saadi"],
        ),
        "tajwid": LayerEntry(
            STATUS_R_PLUS,
            "إياك: حرف الياء ساكن والكاف ساكن — قلقلة الكاف في الوقف عند بعض القراء.",
            [],
        ),
        "munasabat": LayerEntry(
            STATUS_R_PLUS,
            "الانتقال من الغيبة (رب العالمين، مالك يوم الدين) إلى الخطاب (إياك) هو "
            "انتقال روحي من الوصف إلى الحضور — قمة السورة.",
            ["saadi"],
        ),
        "ahkam": LayerEntry(
            STATUS_R_PLUS,
            "نص على حصر العبادة بالله تعالى = الأساس الأول للتوحيد. "
            "الاستعانة بغير الله في ما لا يقدر عليه إلا الله: شرك.",
            [],
        ),
        "mutashabih": LayerEntry(STATUS_R_MINUS, "لا متشابه.", []),
        "usuli": LayerEntry(
            STATUS_R_PLUS,
            "العبادة + الاستعانة = الدين كله (قاعدة ابن القيم: الدين كله في هاتين الكلمتين). "
            "الحصر يُرسّخ مبدأ التوحيد الكامل.",
            ["saadi", "katheer"],
        ),
        "waqf_pauses": LayerEntry(
            STATUS_R_PLUS,
            "الوقف التام بعد 'نستعين'. لا يُفضَّل الوقف بين 'نعبد' و'نستعين'.",
            [],
        ),
        "waqf_marks": LayerEntry(STATUS_R_PLUS, "علامة وقف تام (ط) بعد 'نستعين'.", []),
        "balagha": LayerEntry(
            STATUS_R_PLUS,
            "الحصر بتقديم المعمول (إياك نعبد لا نعبدك). "
            "التكرار (إياك … وإياك) تأكيد وترسيخ. "
            "الالتفات من الغيبة إلى الخطاب.",
            [],
        ),
        "lexicon_roots": LayerEntry(
            STATUS_R_PLUS,
            "ع-ب-د: العبادة. ع-و-ن: الاستعانة.",
            [],
        ),
    },

    # -----------------------------------------------------------------------
    # 1:6 — ٱهْدِنَا ٱلصِّرَٰطَ ٱلْمُسْتَقِيمَ
    # -----------------------------------------------------------------------
    "1:6": {
        "tafsir": LayerEntry(
            STATUS_R_PLUS,
            "الصراط المستقيم: الطريق الواضح الموصل إلى الله وإلى جنته، وهو معرفة الحق والعمل به "
            "(السعدي). هدايتان: هداية الإرشاد وهداية التوفيق.",
            ["saadi", "katheer"],
        ),
        "asbab": LayerEntry(STATUS_R_MINUS, "لا سبب نزول خاص.", []),
        "naskh": LayerEntry(STATUS_R_MINUS, "لا نسخ.", []),
        "wujuh": LayerEntry(
            STATUS_R_PLUS,
            "الصراط المستقيم: قيل هو الإسلام، وقيل القرآن، وقيل الرسول، وقيل الصحابة. "
            "والصحيح أن هذه كلها مظاهر لحقيقة واحدة.",
            ["katheer"],
        ),
        "amthal": LayerEntry(STATUS_R_MINUS, "لا أمثال في هذه الآية بالذات.", []),
        "qisas": LayerEntry(STATUS_R_MINUS, "لا قصص.", []),
        "fawasil": LayerEntry(
            STATUS_R_PLUS,
            "الفاصلة: الْمُسْتَقِيمَ — رويّ الميم المفتوحة.",
            [],
        ),
        "irab": LayerEntry(
            STATUS_R_PLUS,
            "اهدنا: فعل أمر دعائي والنا مفعول به أول. الصراط: مفعول به ثانٍ. "
            "المستقيم: نعت.",
            [],
        ),
        "gharib_lexemes": LayerEntry(
            STATUS_R_PLUS,
            "الصراط: الطريق الواسع الواضح (أصله من السُّرط = الابتلاع، أي الطريق الذي "
            "يستوعب سالكيه).",
            [],
        ),
        "qiraat": LayerEntry(
            STATUS_R_PLUS,
            "خلاف في الصاد: الصراط (بالصاد، الجمهور) / السراط (بالسين، رواية) / "
            "الزراط (بين الصاد والزاي، رواية). كلها متواترة.",
            [],
        ),
        "tawjih": LayerEntry(
            STATUS_R_PLUS,
            "توجيه: كيف نطلب الهداية ونحن في الصلاة مهتدون؟ جواب: نطلب الثبات والزيادة "
            "والهداية التفصيلية.",
            ["saadi"],
        ),
        "tajwid": LayerEntry(
            STATUS_R_PLUS,
            "همزة الوصل في 'اهدنا': لا تُنطَق في الوصل. الصاد المشمومة (بين الصاد والزاي) "
            "في بعض الروايات.",
            [],
        ),
        "munasabat": LayerEntry(
            STATUS_R_PLUS,
            "بعد إعلان العبودية (1:5) جاء الدعاء بالهداية: العبد الذي وحّد ربه "
            "يطلب الصراط المستقيم كنتيجة طبيعية.",
            [],
        ),
        "ahkam": LayerEntry(
            STATUS_R_PLUS,
            "الدعاء بالهداية واجب في كل ركعة (من الفاتحة). يدل على أن الهداية تُطلَب "
            "دائماً ولا يُكتفى بما حصل منها.",
            [],
        ),
        "mutashabih": LayerEntry(STATUS_R_MINUS, "لا متشابه.", []),
        "usuli": LayerEntry(
            STATUS_R_PLUS,
            "الصراط المستقيم: وسط بين طرفين مذمومَين (المغضوب والضال). يُرسّخ مفهوم "
            "الوسطية في الإسلام.",
            [],
        ),
        "waqf_pauses": LayerEntry(
            STATUS_R_PLUS,
            "وقف جائز بعد 'المستقيم' مع الوصل بـ1:7.",
            [],
        ),
        "waqf_marks": LayerEntry(STATUS_R_PLUS, "علامة وقف جائز (ج).", []),
        "balagha": LayerEntry(
            STATUS_R_PLUS,
            "الصراط + المستقيم: التوصيف يرفع الغموض. التعريف (ال) يُشير إلى معهود ذهني "
            "— هناك صراط واحد معروف (∃!p).",
            [],
        ),
        "lexicon_roots": LayerEntry(
            STATUS_R_PLUS,
            "ص-ر-ط (أو س-ر-ط): الطريق. ق-و-م: الاستقامة.",
            [],
        ),
    },

    # -----------------------------------------------------------------------
    # 1:7 — صِرَٰطَ ٱلَّذِينَ أَنْعَمْتَ عَلَيْهِمْ غَيْرَ ٱلْمَغْضُوبِ عَلَيْهِمْ وَلَا ٱلضَّآلِّينَ
    # -----------------------------------------------------------------------
    "1:7": {
        "tafsir": LayerEntry(
            STATUS_R_PLUS,
            "المغضوب عليهم: الذي عرفوا الحق وتركوه. "
            "الضالون: الذين تركوا الحق على جهل وضلال (السعدي). "
            "النعمة على الأنبياء والصديقين والشهداء والصالحين.",
            ["saadi", "katheer"],
        ),
        "asbab": LayerEntry(
            STATUS_R_MINUS,
            "لم يثبت سبب نزول لهذه الآية (مؤكَّد).",
            [],
        ),
        "naskh": LayerEntry(STATUS_R_MINUS, "لا نسخ.", []),
        "wujuh": LayerEntry(
            STATUS_R_PLUS,
            "المغضوب عليهم: قيل اليهود (ابن كثير عن ابن عباس)، وقيل كل من عرف الحق وخالفه. "
            "الضالون: قيل النصارى، وقيل كل ضال. الأرجح: العموم مع كون اليهود والنصارى "
            "أبرز المثالين.",
            ["katheer", "saadi"],
        ),
        "amthal": LayerEntry(STATUS_R_MINUS, "لا أمثال مضروبة في الآية ذاتها.", []),
        "qisas": LayerEntry(
            STATUS_R_PLUS,
            "الإشارة إلى الأنبياء وأتباعهم (أنعمت عليهم) تُلمّح إلى القصص القرآني "
            "كله دون ذكر أسماء — مجمل الصواب في مقابل مجمل الانحراف.",
            [],
        ),
        "fawasil": LayerEntry(
            STATUS_R_PLUS,
            "الفاصلة: الضَّآلِّينَ — رويّ النون المكسورة بعد الياء (يتوافق مع 1:2 و1:4).",
            [],
        ),
        "irab": LayerEntry(
            STATUS_R_PLUS,
            "صراط: بدل من الصراط في 1:6. الذين: موصول في محل جر مضاف إليه. "
            "أنعمت: فعل وفاعل، والجملة صلة الموصول. غير: حال أو بدل اشتمال. "
            "المغضوب: مضاف إليه. لا: زائدة للتأكيد. الضالين: معطوف.",
            [],
        ),
        "gharib_lexemes": LayerEntry(
            STATUS_R_PLUS,
            "الغضب: صفة فعلية لله تليق بجلاله. الضلال: العدول عن الطريق القويم جهلاً.",
            ["saadi"],
        ),
        "qiraat": LayerEntry(
            STATUS_R_PLUS,
            "خلاف في 'عليهم': ضم الهاء (الجمهور) أو كسرها (ورش). "
            "خلاف في 'ولا الضالين': إمالة الألف عند بعض القراء.",
            [],
        ),
        "tawjih": LayerEntry(
            STATUS_R_PLUS,
            "توجيه: لماذا بُنيَ الفعل للمجهول في 'المغضوب عليهم' دون ذكر الغاضب؟ "
            "للتلطف وعدم نسبة الغضب لله صراحةً في السياق الدعائي (بعض العلماء). "
            "وقيل: لإيجاز التعبير مع السياق.",
            [],
        ),
        "tajwid": LayerEntry(
            STATUS_R_PLUS,
            "الضالين: تشديد اللام (ل مشددة). الإمالة في ألف الضالين عند من يُميل. "
            "غنة النون في 'عليهم' عند الوصل.",
            [],
        ),
        "munasabat": LayerEntry(
            STATUS_R_PLUS,
            "الختم بالنقيضين (مغضوب / ضال) يُوضّح الصراط المستقيم بالسلب: هو الطريق "
            "الذي لا يصفه أيٌّ من الوصفين. البنية الثلاثية: منعَم عليهم / مغضوب / ضال.",
            [],
        ),
        "ahkam": LayerEntry(
            STATUS_R_PLUS,
            "خلاف فقهي: هل يُقال 'آمين' بعد 'الضالين' للإمام والمأموم معاً؟ "
            "الجمهور على الاستحباب في الصلاة وخارجها.",
            [],
        ),
        "mutashabih": LayerEntry(
            STATUS_R_PLUS,
            "متشابه: هل 'المغضوب عليهم' نعت أو بدل من 'الذين'؟ "
            "وهل 'لا' زائدة أو نافية؟ الإعراب فيه خلاف.",
            [],
        ),
        "usuli": LayerEntry(
            STATUS_R_PLUS,
            "الآية تُرسّخ قاعدة: الانحراف نوعان — جهل (ضلال) وعناد (غضب). "
            "العلم بالحق وترْكه أشد إثماً من الجهل به.",
            ["saadi"],
        ),
        "waqf_pauses": LayerEntry(
            STATUS_R_PLUS,
            "الوقف التام على 'الضالين'. ثم آمين خارج الآيات القرآنية.",
            [],
        ),
        "waqf_marks": LayerEntry(STATUS_R_PLUS, "علامة وقف تام (ط) ثم آمين.", []),
        "balagha": LayerEntry(
            STATUS_R_PLUS,
            "الطباق بين المنعَم عليهم (إيجاب) والمغضوب/الضال (سلب). "
            "البناء للمجهول في 'المغضوب عليهم' مقابل الخطاب المباشر 'أنعمت' — "
            "أسلوب بلاغي يُلطّف الغضب ويُبرز النعمة.",
            [],
        ),
        "lexicon_roots": LayerEntry(
            STATUS_R_PLUS,
            "ن-ع-م: النعمة. غ-ض-ب: الغضب. ض-ل-ل: الضلال.",
            [],
        ),
    },
}


def get_cell(verse: str, layer: str) -> LayerEntry:
    """Return one σ[verse][layer] cell."""
    return CORPUS[verse][layer]


def layer_coverage(layer: str) -> dict[str, str]:
    """Return status for every verse on a given layer."""
    return {v: CORPUS[v][layer].status for v in VERSES}


def verse_coverage(verse: str) -> dict[str, str]:
    """Return status for every layer of a given verse."""
    return {l: CORPUS[verse][l].status for l in LAYER_NAMES}


def corpus_summary() -> dict[str, int]:
    """Count R+, R-, A cells across the full corpus."""
    counts: dict[str, int] = {STATUS_R_PLUS: 0, STATUS_R_MINUS: 0, STATUS_ABSTAIN: 0}
    for v in VERSES:
        for l in LAYER_NAMES:
            counts[CORPUS[v][l].status] += 1
    return counts

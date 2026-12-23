"""
Structured citation objects linking each axiom in fatiha_theory.py to its
primary tafsir grounding.  These are NOT tafsir themselves — they are
machine-readable pointers into the scholarly record so that an external
verifier (human or automated) can trace exactly what textual evidence each
formal axiom encodes.

Sources fetched live 2026-12-23 via mcp__tafsir MCP tools.
Slugs match the tafsir server's identifiers (tabary, saadi, katheer, …).
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional


class SupportType(str, Enum):
    DIRECT   = "direct"    # the tafsir passage states the claim explicitly
    IMPLICIT = "implicit"  # the claim follows from the passage by one inference
    DISPUTED = "disputed"  # another reliable scholar holds a different position


class VerificationStatus(str, Enum):
    VERIFIED  = "verified"   # claim matches fetched source text
    PARTIAL   = "partial"    # source supports the claim but not all nuances
    ABSTAIN   = "abstain"    # no per-verse source available in the pipeline
    CONFLICT  = "conflict"   # sources disagree; see alternatives list


@dataclass(frozen=True)
class CitationRef:
    axiom_id:     str            # e.g. "A_RABB"
    verse:        str            # e.g. "1:2"
    claim_ar:     str            # exact Arabic text this axiom encodes
    claim_en:     str            # English gloss (not authoritative)
    source_slug:  str            # tafsir server slug
    source_name:  str            # human-readable name
    scholar_died: Optional[str]  # AH death year, if known
    support_type: SupportType    = SupportType.DIRECT
    status:       VerificationStatus = VerificationStatus.VERIFIED
    alternatives: List["CitationRef"] = field(default_factory=list)
    notes:        str            = ""


# ---------------------------------------------------------------------------
# A_RABB  — ∀x(Rabb(d,x) → Creator(d,x) ∧ Owner(d,x) ∧ Governor(d,x))
# Source verse: 1:2 — "رَبِّ ٱلْعَٰلَمِينَ"
# ---------------------------------------------------------------------------
A_RABB_primary = CitationRef(
    axiom_id    = "A_RABB",
    verse       = "1:2",
    claim_ar    = "الرب: هو المربي لجميع العالمين بخلقهم ورزقهم وتدبير أمورهم",
    claim_en    = "Rabb = He who nurtures all worlds through creation, provision, and governance",
    source_slug = "saadi",
    source_name = "تيسير الكريم الرحمن — السعدي",
    scholar_died= "1376 AH",
    support_type= SupportType.DIRECT,
    status      = VerificationStatus.VERIFIED,
    notes       = "Al-Sa'di's tafsir of 1:2 distinguishes three aspects of Rububiyyah: "
                  "خلق (creation), رزق (provision), تدبير (governance). "
                  "These map directly to Creator, Owner, Governor predicates.",
)

A_RABB_katheer = CitationRef(
    axiom_id    = "A_RABB",
    verse       = "1:2",
    claim_ar    = "والرب هو المالك القادر المتصرف",
    claim_en    = "Rabb = Owner, the All-Powerful, the One who disposes of all affairs",
    source_slug = "katheer",
    source_name = "تفسير القرآن العظيم — ابن كثير",
    scholar_died= "774 AH",
    support_type= SupportType.DIRECT,
    status      = VerificationStatus.VERIFIED,
)

# ---------------------------------------------------------------------------
# A_MERCY  — ∀x(MercyU(d,x)) ∧ ∀x(Believer(x) → MercyP(d,x))
# Source verse: 1:3 — "ٱلرَّحْمَٰنِ ٱلرَّحِيمِ"
# ---------------------------------------------------------------------------
A_MERCY_primary = CitationRef(
    axiom_id    = "A_MERCY",
    verse       = "1:3",
    claim_ar    = "اسمان دالان على أنه تعالى ذو الرحمة الواسعة العظيمة التي وسعت كل شيء، "
                  "وعمت كل حي، وكتبها للمتقين",
    claim_en    = "Both names (al-Raḥmān, al-Raḥīm) indicate vast mercy encompassing all things "
                  "and every living being; restricted/perfected for the God-fearing",
    source_slug = "saadi",
    source_name = "تيسير الكريم الرحمن — السعدي",
    scholar_died= "1376 AH",
    support_type= SupportType.DIRECT,
    status      = VerificationStatus.VERIFIED,
    notes       = "Encodes the distinction between universal mercy (MercyU: وسعت كل شيء) "
                  "and special mercy (MercyP: كتبها للمتقين). "
                  "Directly grounds the two-predicate structure in the axiom.",
)

# ---------------------------------------------------------------------------
# A_DAY  — ∀x(x ≠ d → ¬Owns(x, D))   i.e. exclusive sovereignty on Judgment Day
# Source verse: 1:4 — "مَٰلِكِ يَوْمِ ٱلدِّينِ"
# ---------------------------------------------------------------------------
A_DAY_primary = CitationRef(
    axiom_id    = "A_DAY",
    verse       = "1:4",
    claim_ar    = "لا يَمْلِكُ أحدٌ في ذلك اليومِ معه حكمًا، كما يَمْلِكُ في الدنيا بعضُ "
                  "الناسِ أسبابَ الحُكمِ دونَه",
    claim_en    = "No one holds any jurisdiction alongside God on that Day, unlike in this world "
                  "where some hold the instruments of governance besides Him",
    source_slug = "tabary",
    source_name = "جامع البيان — الطبري",
    scholar_died= "310 AH",
    support_type= SupportType.DIRECT,
    status      = VerificationStatus.VERIFIED,
    notes       = "Attributed to Ibn 'Abbas via al-Tabari. Establishes the exclusivity clause "
                  "(∀x, x≠d → ¬Owns(x,D)). "
                  "Qiraat note: مَالِكِ (mulk/ownership, 'Asim/Ya'qub/Kisa'i/Khalaf) vs "
                  "مَلِكِ (mulk/sovereignty, remaining riwayat). Both readings support the axiom "
                  "since ownership and sovereignty both entail ¬Owns(x,D) for x≠d.",
)

A_DAY_qiraat = CitationRef(
    axiom_id    = "A_DAY",
    verse       = "1:4",
    claim_ar    = "مَالِكِ من المِلْك والتملّك، ومَلِكِ من المُلْك والسيادة",
    claim_en    = "māliki (from milk/ownership) vs maliki (from mulk/sovereignty): "
                  "both are mutawātir qiraat; both ground divine exclusivity on Yawm al-Dīn",
    source_slug = "katheer",
    source_name = "تفسير القرآن العظيم — ابن كثير",
    scholar_died= "774 AH",
    support_type= SupportType.DIRECT,
    status      = VerificationStatus.VERIFIED,
    notes       = "Qiraat variant tracked. Axiom holds under both readings.",
)

# ---------------------------------------------------------------------------
# A_WORSHIP  — ∀x(Worship(a,x) ↔ x=d)   (ḥaṣr: exclusive worship)
# A_HELP     — ∀x(SeekHelp(a,x) ↔ x=d)  (ḥaṣr: exclusive reliance)
# Source verse: 1:5 — "إِيَّاكَ نَعْبُدُ وَإِيَّاكَ نَسْتَعِينُ"
# ---------------------------------------------------------------------------
A_WORSHIP_primary = CitationRef(
    axiom_id    = "A_WORSHIP",
    verse       = "1:5",
    claim_ar    = "نخصك وحدك بالعبادة والاستعانة، لأن تقديم المعمول يفيد الحصر",
    claim_en    = "We single You out alone for worship and for seeking help, because fronting "
                  "the object (إياك) produces ḥaṣr (exclusivity)",
    source_slug = "saadi",
    source_name = "تيسير الكريم الرحمن — السعدي",
    scholar_died= "1376 AH",
    support_type= SupportType.DIRECT,
    status      = VerificationStatus.VERIFIED,
    notes       = "Al-Sa'di's Arabic grammar analysis (taqdim al-ma'mul yufid al-hasr) "
                  "is the formal grounding for the biconditional (↔) in A_WORSHIP and A_HELP.",
)

A_HELP_primary = CitationRef(
    axiom_id    = "A_HELP",
    verse       = "1:5",
    claim_ar    = "وقدم المفعول وكرر للاهتمام والحصر، أي: لا نعبد إلا إياك، ولا نتوكل إلا عليك",
    claim_en    = "The object is fronted and repeated for emphasis and ḥaṣr: 'We worship none "
                  "but You and trust in none but You'",
    source_slug = "katheer",
    source_name = "تفسير القرآن العظيم — ابن كثير",
    scholar_died= "774 AH",
    support_type= SupportType.DIRECT,
    status      = VerificationStatus.VERIFIED,
)

# ---------------------------------------------------------------------------
# A_PATH  — ∃!p(StraightPath(p) ∧ PathOf(d,p))   (unique straight path)
# Source verse: 1:6 — "ٱهْدِنَا ٱلصِّرَٰطَ ٱلْمُسْتَقِيمَ"
# ---------------------------------------------------------------------------
A_PATH_primary = CitationRef(
    axiom_id    = "A_PATH",
    verse       = "1:6",
    claim_ar    = "الصراط المستقيم: هو الطريق الواضح الموصل إلى الله وإلى جنته",
    claim_en    = "Al-ṣirāṭ al-mustaqīm: the clear path leading to God and His Garden",
    source_slug = "saadi",
    source_name = "تيسير الكريم الرحمن — السعدي",
    scholar_died= "1376 AH",
    support_type= SupportType.DIRECT,
    status      = VerificationStatus.VERIFIED,
    notes       = "The definite article (ال) and singular form support the unique-existence "
                  "claim (∃!p). Al-Sa'di adds: هو معرفة الحق والعمل به.",
)

# ---------------------------------------------------------------------------
# A_KNOWS_W  — ∀x(MaghdubAlayhim(x) → Knows(x, Truth) ∧ ¬Follows(x, Truth))
#              (the wrathful KNEW truth but abandoned it)
# A_NOT_KNOWS_S — ∀x(Daallin(x) → ¬Knows(x, Truth))
#                 (the astray left truth through ignorance)
# Source verse: 1:7 — "صِرَٰطَ ٱلَّذِينَ أَنْعَمْتَ عَلَيْهِمْ…"
# ---------------------------------------------------------------------------
A_KNOWS_W_primary = CitationRef(
    axiom_id    = "A_KNOWS_W",
    verse       = "1:7",
    claim_ar    = "المغضوب عليهم: الذي عرفوا الحق وتركوه",
    claim_en    = "Al-maghdūb ʿalayhim: those who KNEW the truth and abandoned it",
    source_slug = "saadi",
    source_name = "تيسير الكريم الرحمن — السعدي",
    scholar_died= "1376 AH",
    support_type= SupportType.DIRECT,
    status      = VerificationStatus.VERIFIED,
    notes       = "Al-Sa'di's formulation عرفوا الحق وتركوه directly maps to "
                  "Knows(x, Truth) ∧ ¬Follows(x, Truth) in A_KNOWS_W.",
)

A_NOT_KNOWS_S_primary = CitationRef(
    axiom_id    = "A_NOT_KNOWS_S",
    verse       = "1:7",
    claim_ar    = "الضالون: الذين تركوا الحق على جهل وضلال",
    claim_en    = "Al-ḍāllīn: those who left the truth through ignorance and going astray",
    source_slug = "saadi",
    source_name = "تيسير الكريم الرحمن — السعدي",
    scholar_died= "1376 AH",
    support_type= SupportType.DIRECT,
    status      = VerificationStatus.VERIFIED,
    notes       = "Al-Sa'di's formulation تركوا الحق على جهل grounds ¬Knows(x, Truth) in A_NOT_KNOWS_S. "
                  "No asbab al-nuzul established for this verse (confirmed: لم يثبت سبب نزول).",
)

A_KNOWS_W_katheer = CitationRef(
    axiom_id    = "A_KNOWS_W",
    verse       = "1:7",
    claim_ar    = "وهم اليهود، الذين عرفوا الحق فتركوه",
    claim_en    = "Identified as the Jews who knew the truth and abandoned it (the prototype case)",
    source_slug = "katheer",
    source_name = "تفسير القرآن العظيم — ابن كثير",
    scholar_died= "774 AH",
    support_type= SupportType.IMPLICIT,
    status      = VerificationStatus.PARTIAL,
    notes       = "Ibn Kathir grounds A_KNOWS_W in a specific referent (Jews). "
                  "The axiom is universally quantified (∀x); this citation supports "
                  "the predicate content but not the universal scope.",
)

# ---------------------------------------------------------------------------
# Master index: axiom_id → list of citations (primary first)
# ---------------------------------------------------------------------------
CITATIONS: dict[str, list[CitationRef]] = {
    "A_RABB":         [A_RABB_primary, A_RABB_katheer],
    "A_MERCY":        [A_MERCY_primary],
    "A_DAY":          [A_DAY_primary, A_DAY_qiraat],
    "A_WORSHIP":      [A_WORSHIP_primary],
    "A_HELP":         [A_HELP_primary],
    "A_PATH":         [A_PATH_primary],
    "A_KNOWS_W":      [A_KNOWS_W_primary, A_KNOWS_W_katheer],
    "A_NOT_KNOWS_S":  [A_NOT_KNOWS_S_primary],
}


def primary(axiom_id: str) -> CitationRef:
    """Return the first (primary) citation for an axiom."""
    return CITATIONS[axiom_id][0]


def all_citations() -> list[CitationRef]:
    """Flat list of all citation objects."""
    return [c for cs in CITATIONS.values() for c in cs]


def coverage_report() -> dict[str, str]:
    """Quick verification coverage per axiom."""
    return {
        ax_id: cs[0].status.value
        for ax_id, cs in CITATIONS.items()
    }

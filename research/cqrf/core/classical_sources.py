"""Classical source registry (Level 2 citations only).

Learned from CQRF v1.1.1: qira'at are TEN READERS, each with TWO TRANSMISSIONS
(20 riwayat) -- a reader is not the same thing as a transmission. Warsh and Qalun
are transmissions of Nafi'; Hafs and Shu'bah are transmissions of 'Asim.

Nothing here generates content; entries cite classical works for retrieval.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class TafsirMethod(str, Enum):
    BI_L_MATHUR = "bi-l-Maʾthūr"          # transmitted
    BI_L_RAY = "bi-l-Raʾy"                # reasoned (classical)
    LINGUISTIC = "Linguistic / Grammatical"
    RHETORICAL = "Rhetorical / Balāghah"
    LEGAL = "Legal / Aḥkām"
    THEMATIC = "Thematic"


# The TEN canonical readers (al-qira'at al-'ashr) and their two transmissions each.
QIRAAT_READERS: Dict[str, List[str]] = {
    "Nāfiʿ": ["Warsh", "Qālūn"],
    "Ibn Kathīr": ["al-Bazzī", "Qunbul"],
    "Abū ʿAmr": ["al-Dūrī", "al-Sūsī"],
    "Ibn ʿĀmir": ["Hishām", "Ibn Dhakwān"],
    "ʿĀṣim": ["Ḥafṣ", "Shuʿbah"],
    "Ḥamza": ["Khalaf", "Khallād"],
    "al-Kisāʾī": ["al-Dūrī", "Abū al-Ḥārith"],
    "Abū Jaʿfar": ["Ibn Wardān", "Ibn Jammāz"],
    "Yaʿqūb": ["Ruways", "Rawḥ"],
    "Khalaf": ["Isḥāq", "Idrīs"],
}
# "al-Dūrī" appears under both Abū ʿAmr and al-Kisāʾī, and it is ONE person: Abū ʿUmar
# Ḥafṣ b. ʿUmar al-Dūrī transmitted from both readers (Ansari, 2026-10-23, claim Q1; its
# verdict label read "incorrect" but its text calls the list correct, asking only for this
# clarification). The two entries are distinct riwāyāt of the same transmitter.
# The CQRF baseline is Hafs 'an 'Asim.
BASELINE_READER, BASELINE_TRANSMISSION = "ʿĀṣim", "Ḥafṣ"


@dataclass(frozen=True)
class ClassicalTafsirEngine:
    """Registry entry for a classical tafsir work (citation only)."""
    scholar: str
    work: str
    method: TafsirMethod
    century_hijri: int
    notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {**asdict(self), "method": self.method.value,
                "role": "Level-2 citation source only — not generated content"}


CORE_TAFSIR_ENGINES: List[ClassicalTafsirEngine] = [
    ClassicalTafsirEngine("al-Ṭabarī", "Jāmiʿ al-Bayān", TafsirMethod.BI_L_MATHUR, 3,
                          "Foundational bi-l-maʾthūr compilation"),
    ClassicalTafsirEngine("Ibn Kathīr", "Tafsīr al-Qurʾān al-ʿAẓīm", TafsirMethod.BI_L_MATHUR, 8,
                          "Widely used maʾthūr work"),
    ClassicalTafsirEngine("al-Qurṭubī", "al-Jāmiʿ li-Aḥkām al-Qurʾān", TafsirMethod.LEGAL, 7,
                          "Strong legal focus"),
    ClassicalTafsirEngine("al-Zamakhsharī", "al-Kashshāf", TafsirMethod.RHETORICAL, 6,
                          "Rhetorical/linguistic; Muʿtazilī leanings noted by later critics"),
    ClassicalTafsirEngine("Fakhr al-Dīn al-Rāzī", "Mafātīḥ al-Ghayb", TafsirMethod.BI_L_RAY, 6,
                          "Extensive philosophical-theological discussion"),
    ClassicalTafsirEngine("Abū Ḥayyān", "al-Baḥr al-Muḥīṭ", TafsirMethod.LINGUISTIC, 8, ""),
    ClassicalTafsirEngine("al-Jalālayn", "Tafsīr al-Jalālayn", TafsirMethod.BI_L_RAY, 9,
                          "Concise classical summary"),
]


@dataclass
class AsbabReference:
    """Occasion of revelation — a Level-2 citation (never scored numerically)."""
    source_work: str                 # e.g. "Asbāb al-Nuzūl — al-Wāḥidī"
    narrator_chain_note: str         # classical reliability note
    summary: str
    specificity: str = "general"     # specific | general | disputed
    classical_grading_note: Optional[str] = None

    def __post_init__(self) -> None:
        if self.specificity not in ("specific", "general", "disputed"):
            raise ValueError("specificity must be specific | general | disputed")

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def list_tafsir_engines() -> List[Dict[str, Any]]:
    return [e.to_dict() for e in CORE_TAFSIR_ENGINES]


def list_qiraat_readers() -> List[Dict[str, str]]:
    return [{"reader": r, "transmissions": ts} for r, ts in QIRAAT_READERS.items()]


def all_riwayat() -> List[Dict[str, str]]:
    """The twenty riwayat as (reader, transmission) pairs."""
    return [{"reader": r, "transmission": t} for r, ts in QIRAAT_READERS.items() for t in ts]

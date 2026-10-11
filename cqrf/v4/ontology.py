"""Closed-world classical ontology — translator may only emit these labels."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Set


@dataclass(frozen=True)
class OntologyNode:
    name: str
    arabic: str
    definition: str
    source: str
    domain: str


class ClassicalOntology:
    def __init__(self) -> None:
        self._nodes: Dict[str, OntologyNode] = {}
        self._seed()

    def _seed(self) -> None:
        nodes = [
            OntologyNode("KHABAR_IBTIDAI", "خبر ابتدائي",
                         "Declarative for an addressee free of prior doubt.",
                         "al-Sakkaki, Miftah al-Ulum", "Balaghah"),
            OntologyNode("ISM_ISHARAH_BAID", "اسم إشارة للبعيد",
                         "Demonstrative of distance for exaltation.",
                         "al-Jurjani, Dala'il al-I'jaz", "Balaghah"),
            OntologyNode("TIBAAQ", "طباق", "Antithetical pairing.",
                         "al-Suyuti, al-Itqan", "Balaghah"),
            OntologyNode("AMM", "عام", "Universal textual indicant.",
                         "al-Shafi'i, al-Risala", "Usul"),
            OntologyNode("KHASS", "خاص", "Particular textual indicant.",
                         "al-Shafi'i, al-Risala", "Usul"),
            OntologyNode("MUTLAQ", "مطلق", "Unqualified indicant.",
                         "al-Ghazali, al-Mustasfa", "Usul"),
            OntologyNode("MUQAYYAD", "مقيد", "Qualified indicant.",
                         "al-Ghazali, al-Mustasfa", "Usul"),
            OntologyNode("NASIKH", "ناسخ", "Abrogating indicant (label only).",
                         "al-Nahhas", "Usul"),
            OntologyNode("MANSUKH", "منسوخ", "Abrogated indicant (label only).",
                         "al-Nahhas", "Usul"),
            OntologyNode("MUHKAM", "محكم", "Firm/clear verse label.",
                         "al-Tabari", "Tafsir"),
            OntologyNode("MUTASHABIH", "متشابه", "Ambiguous; knowledge consigned to Allah.",
                         "classical tafsir", "Tafsir"),
            OntologyNode("RING_COMPOSITION", "نظم الحلقة",
                         "Chiasmic macro-structure hypothesis label.",
                         "Farahi/Islahi tradition (structural)", "Structural"),
            OntologyNode("COVENANT", "ميثاق", "Covenant lexical/semantic field label.",
                         "al-Raghib, al-Mufradat", "Semantic"),
            OntologyNode("GUIDANCE", "هدى", "Guidance semantic field.",
                         "al-Raghib", "Semantic"),
            OntologyNode("BOOK", "كتاب", "Kitab semantic field.",
                         "al-Raghib", "Semantic"),
            OntologyNode("LETTER_METRIC", "عد الحروف", "Sigma-28 letter count observation.",
                         "CQRF L4", "Metric"),
            OntologyNode("ABJAD_METRIC", "حساب الجمل", "Historical Abjad observation.",
                         "CQRF L4", "Metric"),
            OntologyNode("DIVINE_TEXT", "النص العثماني", "Uthmani textual node.",
                         "L1", "Text"),
            OntologyNode("INDEX_LABEL", "وسم فهرسي", "Generic index label.",
                         "CQRF", "Index"),
        ]
        for n in nodes:
            self._nodes[n.name] = n

    def has(self, name: str) -> bool:
        return name in self._nodes

    def get(self, name: str) -> OntologyNode:
        return self._nodes[name]

    def names(self) -> Set[str]:
        return set(self._nodes)

    def by_domain(self, domain: str) -> List[OntologyNode]:
        return [n for n in self._nodes.values() if n.domain == domain]

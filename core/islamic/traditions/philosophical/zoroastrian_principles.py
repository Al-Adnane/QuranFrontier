"""Zoroastrian Principles — Avestan ethics and philosophy.

Source: Avesta (Gathas of Zarathustra), Denkard, Bundahishn, Zend-Avesta.
The archive zoroastrian_dualism_network.py encodes the Ahura Mazda / Angra Mainyu
dualistic framework. This module extracts ethical principles for comparison.
"""
from typing import Dict, List, Any


class ZoroastrianPrinciples:
    """Zoroastrian ethical and philosophical principles."""

    tradition = "zoroastrian"
    source_text = "Avesta (Gathas of Zarathustra), Denkard, Bundahishn"
    primary_scholars = ["Zarathustra (Zoroaster)", "Manuchihr", "Adurbad i Mahraspandan"]

    PRINCIPLES: Dict[str, List[Dict]] = {
        "ethics": [
            {
                "name": "Good Thoughts, Good Words, Good Deeds (Humata, Hukhta, Hvarshta)",
                "description": "The triple ethical formula: right thought, right speech, right action",
                "source": "Gathas, Yasna 28-34",
                "domain": "ethics"
            },
            {
                "name": "Cosmic Dualism",
                "description": "Reality is the arena of struggle between Spenta Mainyu (beneficent spirit) and Angra Mainyu (destructive spirit)",
                "source": "Gathas, Yasna 30.3-5",
                "domain": "ethics"
            },
            {
                "name": "Free Will and Choice",
                "description": "Humans must freely choose truth (asha) over falsehood (druj)",
                "source": "Gathas, Yasna 31.11",
                "domain": "ethics"
            },
        ],
        "justice": [
            {
                "name": "Asha (Cosmic Truth/Order)",
                "description": "Asha is the principle of truth, righteousness, and cosmic order — to be followed in all dealings",
                "source": "Gathas, Yasna 28.1",
                "domain": "justice"
            },
            {
                "name": "Druj (Falsehood to Be Opposed)",
                "description": "Druj (deception, injustice) must be actively combated — passive acceptance of wrong is itself wrong",
                "source": "Gathas, Yasna 30.2",
                "domain": "justice"
            },
        ],
        "ecology": [
            {
                "name": "Protection of Creation",
                "description": "Protecting the elements (fire, water, earth, air) is a religious duty; pollution is a sin",
                "source": "Vendidad (purification laws)",
                "domain": "ecology"
            },
            {
                "name": "Cattle and Agriculture",
                "description": "Caring for animals and cultivating land is a virtuous act — Geush Urvan (soul of the earth) must be protected",
                "source": "Gathas, Yasna 29 (Geush Urvan)",
                "domain": "ecology"
            },
        ],
        "medicine": [
            {
                "name": "Three Healers",
                "description": "Zarathustra recognized three forms of healing: knife, herbs, and holy word (Asha)",
                "source": "Vendidad 7.44",
                "domain": "medicine"
            },
        ],
    }

    def get_principles(self, domain: str = "ethics") -> List[Dict]:
        return self.PRINCIPLES.get(domain, self.PRINCIPLES.get("ethics", []))

    def compare_with_islamic(self, principle_name: str) -> Dict:
        comparisons = {
            "asha": {
                "parallel": "Haqq (truth/reality) in Islam; sidq (truthfulness) as core virtue; 'al-haqq' is one of Allah's names",
                "divergent": "Asha is cosmic natural law; Islamic haqq is divine command mediated through revelation",
                "unique_islamic": "Iman (faith) integrates truthfulness into a complete worldview with tawhid at center",
                "unique_tradition": "Zoroastrian asha includes ritual purity as cosmic maintenance, not just personal ethics",
                "convergence": "Truth as the foundational moral principle binding cosmos and individual"
            },
            "good_thoughts_words_deeds": {
                "parallel": "Islamic trifecta: niyyah (intention), qawl (speech), amal (deed) — very close parallel",
                "divergent": "Zoroastrian formula is self-generated; Islamic virtues require divine orientation",
                "unique_islamic": "Ikhlas (sincerity to Allah) purifies the intention — not just 'good' thoughts but God-oriented thoughts",
                "unique_tradition": "Zoroastrianism's formula predates Islam by ~1000 years — possibly earliest ethical trifecta",
                "convergence": "Thought, speech, and action must all be aligned for genuine virtue"
            },
        }
        return comparisons.get(
            principle_name,
            {"parallel": "", "divergent": "", "unique_islamic": "", "unique_tradition": "", "convergence": ""}
        )

    def get_all_domains(self) -> List[str]:
        return list(self.PRINCIPLES.keys())

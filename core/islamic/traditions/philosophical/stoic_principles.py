"""Stoic Principles — Hellenistic ethical philosophy.

Source: Marcus Aurelius (Meditations), Epictetus (Enchiridion, Discourses),
        Seneca (Letters, On the Shortness of Life), Chrysippus, Zeno of Citium.

The archive stoic_lekta_network.py encodes Stoic propositional logic (lekta —
'sayables') and the relationship between rational discourse and cosmic logos.
This module extracts the practical ethics and virtues from that tradition.
"""
from typing import Dict, List, Any


class StoicPrinciples:
    """Stoic ethical and philosophical principles."""

    tradition = "stoic"
    source_text = "Meditations (Marcus Aurelius), Enchiridion (Epictetus), Letters (Seneca)"
    primary_scholars = ["Marcus Aurelius", "Epictetus", "Seneca the Younger", "Zeno of Citium"]

    PRINCIPLES: Dict[str, List[Dict]] = {
        "ethics": [
            {
                "name": "Virtue as the Sole Good",
                "description": "Only virtue (arete) is intrinsically good; external goods are 'preferred indifferents'",
                "source": "Epictetus, Enchiridion 1",
                "domain": "ethics"
            },
            {
                "name": "Dichotomy of Control",
                "description": "Some things are in our power (will, choice, impulse), others are not (body, wealth, reputation)",
                "source": "Epictetus, Enchiridion 1",
                "domain": "ethics"
            },
            {
                "name": "Cosmopolitanism",
                "description": "All humans share logos (reason) and are citizens of one world-city (cosmopolis)",
                "source": "Marcus Aurelius, Meditations 4.4",
                "domain": "ethics"
            },
            {
                "name": "Living According to Nature",
                "description": "The highest good is to live in accordance with rational nature (kata phusin)",
                "source": "Zeno of Citium, via Diogenes Laertius 7.87",
                "domain": "ethics"
            },
        ],
        "justice": [
            {
                "name": "Natural Justice",
                "description": "Justice is a natural disposition to give each person what they deserve",
                "source": "Chrysippus, via Cicero, De Finibus 3",
                "domain": "justice"
            },
            {
                "name": "Brotherhood of Humanity",
                "description": "All humans are brothers because all share in divine logos/reason",
                "source": "Seneca, Letters 95.51-52",
                "domain": "justice"
            },
        ],
        "medicine": [
            {
                "name": "Equanimity in Illness",
                "description": "The sage maintains tranquility (ataraxia) regardless of physical suffering",
                "source": "Epictetus, Discourses 1.2",
                "domain": "medicine"
            },
            {
                "name": "Rational Diet",
                "description": "Diet should be moderate and in accordance with reason, not desire",
                "source": "Seneca, Letters 18",
                "domain": "medicine"
            },
        ],
        "ecology": [
            {
                "name": "Cosmic Logos",
                "description": "The universe is governed by divine logos (rational principle) — humans must align with it",
                "source": "Zeno/Chrysippus via Diogenes Laertius 7.134",
                "domain": "ecology"
            },
            {
                "name": "Sympathy of All Things",
                "description": "The cosmos is an interconnected whole — affecting one part affects the whole (sympatheia)",
                "source": "Chrysippus, via Cicero, De Natura Deorum 2.19",
                "domain": "ecology"
            },
        ],
        "knowledge": [
            {
                "name": "Right Reason (Orthos Logos)",
                "description": "Correct judgement derived from aligning thought with universal reason",
                "source": "Zeno, Stoicorum Veterum Fragmenta I.179",
                "domain": "knowledge"
            },
            {
                "name": "Impressions and Assent",
                "description": "Knowledge comes from kataleptic impressions (clear mental representations) to which we give rational assent",
                "source": "Epictetus, Discourses 1.28",
                "domain": "knowledge"
            },
        ],
    }

    def get_principles(self, domain: str = "ethics") -> List[Dict]:
        """Get Stoic principles for a specific domain."""
        return self.PRINCIPLES.get(domain, self.PRINCIPLES.get("ethics", []))

    def compare_with_islamic(self, principle_name: str) -> Dict:
        """Compare a named Stoic principle with Islamic equivalent."""
        comparisons = {
            "virtue_as_good": {
                "parallel": "Both prize inner virtue over external wealth; tawadu (humility) and sidq (truth) are paramount",
                "divergent": "Stoics see virtue as self-sufficient; Islam situates virtue in relation to divine command",
                "unique_islamic": "Niyyah (intention) — virtue requires conscious orientation toward Allah",
                "unique_tradition": "Stoics allow no exceptions to virtue; ataraxia (equanimity) is the goal",
                "convergence": "Inner character matters more than outward circumstance"
            },
            "cosmopolitanism": {
                "parallel": "Ummah (global Muslim community) and Islamic brotherhood (ukhuwwah) echo cosmopolitan ideal",
                "divergent": "Stoic cosmopolis is reason-based; Islamic ummah is faith-based",
                "unique_islamic": "Non-Muslims are protected by dhimma and amanah — not excluded from justice",
                "unique_tradition": "Stoic cosmopolitanism extends to all rational beings equally",
                "convergence": "Universal human dignity and common moral community"
            },
        }
        return comparisons.get(
            principle_name,
            {"parallel": "", "divergent": "", "unique_islamic": "", "unique_tradition": "", "convergence": ""}
        )

    def get_all_domains(self) -> List[str]:
        return list(self.PRINCIPLES.keys())

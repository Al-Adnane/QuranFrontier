"""Taoist Principles — Tao Te Ching, Zhuangzi, and I Ching cosmology.

Source: Tao Te Ching (Laozi), Zhuangzi, I Ching (Book of Changes), Liezi.

The archive i_ching_network.py encodes 64 hexagrams and their state transitions
as the I Ching's temporal dynamics model — this module extracts the philosophical
and ethical principles underlying that system.
"""
from typing import Dict, List, Any


class TaoistPrinciples:
    """Taoist ethical and philosophical principles from Tao Te Ching, Zhuangzi, and I Ching."""

    tradition = "taoist"
    source_text = "Tao Te Ching (Laozi), Zhuangzi, I Ching (Book of Changes), Liezi"
    primary_scholars = ["Laozi", "Zhuangzi", "Wang Bi (commentator)", "Ge Hong"]

    PRINCIPLES: Dict[str, List[Dict]] = {
        "ethics": [
            {
                "name": "Wu Wei (Non-Action / Effortless Action)",
                "description": "Acting in harmony with the natural flow of things — not forcing outcomes but allowing the Tao to work through one. "
                               "The highest leaders govern by non-interference.",
                "source": "Tao Te Ching chapters 2, 3, 17, 48, 57",
                "domain": "ethics",
            },
            {
                "name": "Pu (Uncarved Block)",
                "description": "Original simplicity and authenticity — returning to the undifferentiated state before social conditioning distorts natural virtue.",
                "source": "Tao Te Ching chapters 15, 19, 28",
                "domain": "ethics",
            },
            {
                "name": "Three Treasures (San Bao)",
                "description": "Ci (compassion/love), Jian (frugality), Bu-gan-wei-tian-xia-xian (not daring to be first in the world).",
                "source": "Tao Te Ching chapter 67",
                "domain": "ethics",
            },
            {
                "name": "Ziran (Naturalness / Spontaneity)",
                "description": "The Tao follows its own nature; humans should emulate this naturalness rather than imposing artificial structures.",
                "source": "Tao Te Ching chapter 25; Zhuangzi Inner Chapters",
                "domain": "ethics",
            },
        ],
        "medicine": [
            {
                "name": "Qi and Health",
                "description": "Vital energy (qi) flows through meridians; health is the harmonious flow of qi; disease is its blockage or imbalance.",
                "source": "Yellow Emperor's Classic (Huangdi Neijing); Daoist qi cultivation",
                "domain": "medicine",
            },
            {
                "name": "Yin-Yang Balance",
                "description": "All phenomena are composed of complementary opposites (yin/yang) that must remain in dynamic balance for health.",
                "source": "I Ching; Huangdi Neijing; Tao Te Ching chapter 42",
                "domain": "medicine",
            },
        ],
        "ecology": [
            {
                "name": "Ten Thousand Things (Wan Wu)",
                "description": "All created things arise from the Tao — their natural diversity is sacred and should not be interfered with.",
                "source": "Tao Te Ching chapters 1, 10, 42; Zhuangzi",
                "domain": "ecology",
            },
            {
                "name": "Cyclical Change (I Ching / Yijing)",
                "description": "The 64 hexagrams describe all possible states of change — each state transitions according to natural law. "
                               "Human action should align with cosmic timing (shi).",
                "source": "I Ching (Book of Changes); 64 hexagrams with changing lines",
                "domain": "ecology",
            },
            {
                "name": "Return to Simplicity",
                "description": "Ecological ethics: small communities with simple technology live closest to the Tao; overconsumption violates natural order.",
                "source": "Tao Te Ching chapters 80-81",
                "domain": "ecology",
            },
        ],
        "science": [
            {
                "name": "Tao as Cosmic Principle",
                "description": "The Tao is the source and governing principle of all existence — ineffable, preceding heaven and earth. "
                               "'The Tao that can be told is not the eternal Tao.' (TTC 1)",
                "source": "Tao Te Ching chapters 1, 4, 14, 25, 34",
                "domain": "science",
            },
            {
                "name": "Dialectical Thinking",
                "description": "Reality is constituted by complementary opposites that define each other: being/non-being, hard/soft, full/empty.",
                "source": "Tao Te Ching chapters 2, 11, 22; Zhuangzi chapter 2",
                "domain": "science",
            },
            {
                "name": "Process Ontology",
                "description": "Reality is fundamentally process and change, not fixed substances — anticipates process philosophy.",
                "source": "I Ching; Zhuangzi; Wang Bi commentary on Tao Te Ching",
                "domain": "science",
            },
        ],
        "justice": [
            {
                "name": "Non-Coercive Governance",
                "description": "The ideal ruler governs through minimal intervention; people flourish when not burdened by excessive laws and taxes.",
                "source": "Tao Te Ching chapters 17, 57, 58, 75",
                "domain": "justice",
            },
            {
                "name": "Anti-War Principle",
                "description": "War is to be regretted even in victory; weapons are instruments of ill omen. The Tao is opposed to force.",
                "source": "Tao Te Ching chapters 30, 31, 68-69",
                "domain": "justice",
            },
        ],
    }

    def get_principles(self, domain: str = "ethics") -> List[Dict]:
        """Get principles for a specific domain."""
        return self.PRINCIPLES.get(domain, self.PRINCIPLES.get("ethics", []))

    def compare_with_islamic(self, principle_name: str) -> Dict[str, Any]:
        """Compare a named principle with its Islamic equivalent."""
        comparisons = {
            "wu_wei": {
                "parallel": "Islamic tawakkul (trust in Allah) and taslim (surrender) share the spirit of non-forced action aligned with divine will.",
                "divergent": "Wu wei is impersonal cosmic alignment; tawakkul is personal trust in a knowing, willing God who commands active effort.",
                "unique_islamic": "Hadith: 'Tie your camel, then put your trust in Allah' — active effort + tawakkul; reliance does not preclude action.",
                "unique_tradition": "Wu wei as a path to political governance (rule by non-interference); aesthetic of effortlessness (ziran).",
                "convergence": "Both traditions warn against ego-driven forcing of outcomes and emphasize alignment with a higher order.",
            },
            "yin_yang": {
                "parallel": "Islamic mizan (cosmic balance, Quran 55:7-9) shares the concept that creation is maintained in a precise equilibrium.",
                "divergent": "Yin-yang is intrinsic cosmic polarity without a personal God; Islamic balance is God's active maintenance of creation.",
                "unique_islamic": "Mizan as divine justice in the cosmos and on the Day of Judgment (weighing of deeds).",
                "unique_tradition": "Yin-yang as a complete explanatory system for medicine, cosmology, and social relations; I Ching divination.",
                "convergence": "Both traditions recognize a fundamental cosmic balance that humans must respect and align with.",
            },
        }
        return comparisons.get(
            principle_name,
            {
                "parallel": "Both traditions value harmony, ethical simplicity, and alignment with the natural/divine order.",
                "divergent": "Taoism's Tao is impersonal cosmic principle; Islam's Allah is a personal, knowing, willing God who reveals commands.",
                "unique_islamic": "Prophethood; revealed shari'ah; personal relationship with Allah through prayer and supplication.",
                "unique_tradition": "I Ching as comprehensive change system; wu wei as governance philosophy; qi cultivation practices.",
                "convergence": "Both emphasize simplicity, avoiding excess, care for nature, and governance oriented to the people's welfare.",
            },
        )

    def get_all_domains(self) -> List[str]:
        """Return list of available domains."""
        return list(self.PRINCIPLES.keys())

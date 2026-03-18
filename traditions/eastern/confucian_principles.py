"""Confucian Principles — Analects, Mencius, and Neo-Confucian ethics.

Source: Analects of Confucius (Lunyu), Mencius (Mengzi), Great Learning (Daxue),
        Doctrine of the Mean (Zhongyong), Zhu Xi Neo-Confucian synthesis.

The archive analects_network.py encodes five cardinal relationships and core virtues
(Ren, Yi, Li, Zhi, Xin) — this module extracts those as structured principles.
Five cardinal relationships (wu lun): ruler-subject, father-son, husband-wife,
elder-younger, friend-friend.
"""
from typing import Dict, List, Any


class ConfucianPrinciples:
    """Confucian ethical and philosophical principles from the Analects and related classics."""

    tradition = "confucian"
    source_text = "Analects (Lunyu), Mencius, Great Learning, Doctrine of the Mean, Zhu Xi"
    primary_scholars = ["Confucius (Kongzi)", "Mencius (Mengzi)", "Zhu Xi", "Wang Yangming"]

    PRINCIPLES: Dict[str, List[Dict]] = {
        "ethics": [
            {
                "name": "Ren (Benevolence / Humaneness)",
                "description": "The supreme virtue — love and concern for others; the inner moral quality expressed through all other virtues. "
                               "'What you do not wish for yourself, do not do to others.' (Analects 12.2 — negative Golden Rule)",
                "source": "Analects 12.1, 12.2, 4.2, 6.30; Mencius 2A:6",
                "domain": "ethics",
            },
            {
                "name": "Yi (Righteousness)",
                "description": "Moral rightness; doing what is right because it is right, not for profit. Opposed to li (profit-seeking) as motivator.",
                "source": "Analects 4.16; Mencius 1A:1; Xunzi 1",
                "domain": "ethics",
            },
            {
                "name": "Li (Ritual Propriety)",
                "description": "Proper conduct in social relationships and ritual — the outer expression of inner virtue; social harmony through proper form.",
                "source": "Analects 1.12, 3.3, 12.1",
                "domain": "ethics",
            },
            {
                "name": "Zhi (Moral Wisdom)",
                "description": "The ability to distinguish right from wrong; practical wisdom in ethical judgment.",
                "source": "Mencius 2A:6; Great Learning",
                "domain": "ethics",
            },
            {
                "name": "Xin (Trustworthiness)",
                "description": "Faithfulness in speech and action; the alignment of words and deeds.",
                "source": "Analects 1.4, 1.7, 12.10",
                "domain": "ethics",
            },
            {
                "name": "Zhengming (Rectification of Names)",
                "description": "Language must correctly reflect reality; social harmony requires accurate naming of roles and relationships.",
                "source": "Analects 13.3",
                "domain": "ethics",
            },
        ],
        "medicine": [
            {
                "name": "Junzi as Physician of Society",
                "description": "The superior person (junzi) heals social disorders through education and moral example — medicine as social metaphor.",
                "source": "Analects; Mencius's theory of moral cultivation",
                "domain": "medicine",
            },
            {
                "name": "Balance and Moderation",
                "description": "Doctrine of the Mean (Zhongyong): the middle way — no excess or deficiency in any virtue or action. Applied to health as to ethics.",
                "source": "Zhongyong (Doctrine of the Mean); Analects 6.29",
                "domain": "medicine",
            },
        ],
        "ecology": [
            {
                "name": "Heaven-Earth-Human Trinity",
                "description": "Humans are co-creators with Heaven (Tian) and Earth — responsible for the harmony of the cosmos through right action.",
                "source": "Zhongyong 22; Book of Changes commentary",
                "domain": "ecology",
            },
            {
                "name": "Datong (Great Harmony)",
                "description": "Vision of a just society where resources are shared, the old are cared for, and all people live in harmony — Confucius's utopian ideal.",
                "source": "Book of Rites (Liji), Liyun chapter",
                "domain": "ecology",
            },
        ],
        "science": [
            {
                "name": "Gewu (Investigation of Things)",
                "description": "Empirical investigation of things as the foundation of knowledge and self-cultivation — from the Great Learning's eight steps.",
                "source": "Great Learning (Daxue); Zhu Xi's commentary",
                "domain": "science",
            },
            {
                "name": "Li (Principle in Things)",
                "description": "Neo-Confucian concept: every thing has an inherent principle (li) that can be investigated — proto-scientific empiricism.",
                "source": "Zhu Xi, Jinsilu; Cheng Yi and Cheng Hao",
                "domain": "science",
            },
            {
                "name": "Self-Cultivation (Xiushen)",
                "description": "Systematic self-examination and character development as the foundation of all other knowledge and action.",
                "source": "Great Learning 8 steps; Analects 1.4, 9.25",
                "domain": "science",
            },
        ],
        "justice": [
            {
                "name": "Five Cardinal Relationships (Wu Lun)",
                "description": "Ruler-subject, father-son, husband-wife, elder-younger, friend-friend — each has mutual obligations, not only hierarchy.",
                "source": "Mencius 3A:4; Zhongyong 20",
                "domain": "justice",
            },
            {
                "name": "Meritocratic Governance",
                "description": "Officials should be selected by virtue and ability (not heredity); the civil service examination as implementation.",
                "source": "Analects 13.2; historical: Tang dynasty exam system (618 CE)",
                "domain": "justice",
            },
            {
                "name": "Remonstrance (Jian)",
                "description": "Ministers and sons have a duty to respectfully remonstrate with rulers and fathers when they err — limits of hierarchy.",
                "source": "Classic of Filial Piety (Xiaojing) 15; Analects 14.7",
                "domain": "justice",
            },
        ],
        "finance": [
            {
                "name": "Yi over Li (Righteousness over Profit)",
                "description": "Profit-seeking must be subordinated to moral righteousness; merchants and rulers must not prioritize wealth over virtue.",
                "source": "Analects 4.16; Mencius 1A:1",
                "domain": "finance",
            },
            {
                "name": "Frugality in Governance",
                "description": "Rulers must minimize expenditure to avoid burdening the people; fiscal restraint as moral virtue.",
                "source": "Analects 1.5, 12.9; Doctrine of the Mean 20",
                "domain": "finance",
            },
        ],
    }

    def get_principles(self, domain: str = "ethics") -> List[Dict]:
        """Get principles for a specific domain."""
        return self.PRINCIPLES.get(domain, self.PRINCIPLES.get("ethics", []))

    def compare_with_islamic(self, principle_name: str) -> Dict[str, Any]:
        """Compare a named principle with its Islamic equivalent."""
        comparisons = {
            "ren": {
                "parallel": "Islamic rahma (mercy), hub (love), and ihsan (excellence in action) parallel ren as the supreme ethical virtue.",
                "divergent": "Ren is humanistic — grounded in human nature (xing) without divine command; Islamic ethics is theocentric.",
                "unique_islamic": "Ihsan: 'worship Allah as though you see Him' (Bukhari/Muslim) — excellence in all actions as primary motivation.",
                "unique_tradition": "Ren as the comprehensive virtue encompassing all others; negative Golden Rule (Analects 12.2) as formulation.",
                "convergence": "Both traditions hold that the highest human virtue is love/mercy toward others as the basis of social harmony.",
            },
            "knowledge_epistemology": {
                "parallel": "Islamic ilm (knowledge) and iqra (read/seek) as foundational duties parallel Confucian gewu (investigation of things).",
                "divergent": "Confucian knowledge prioritizes ethical self-cultivation (xiushen); Islamic knowledge integrates revealed (wahy) and rational (aql) sources.",
                "unique_islamic": "Fard ayn vs. fard kifaya: individual vs. communal knowledge obligations; 'ilm al-nafi' (beneficial knowledge).",
                "unique_tradition": "Gewu (investigation of things) as empirical methodology; civil service exams institutionalizing merit-based knowledge.",
                "convergence": "Both traditions regard knowledge-seeking as a sacred duty and the foundation of individual and societal improvement.",
            },
            "social_justice": {
                "parallel": "Datong (Great Harmony) vision of shared resources and universal welfare parallels Islamic Medina model and zakat system.",
                "divergent": "Confucian justice is relational (hierarchical duties); Islamic justice is based on divine command equally applicable to all.",
                "unique_islamic": "Zakat as mathematically specified redistribution; waqf (endowment) as permanent charitable institution.",
                "unique_tradition": "Datong as utopian political philosophy; meritocratic civil service; remonstrance duty.",
                "convergence": "Both traditions envision a just society where the poor are cared for and governance is accountable to moral norms.",
            },
        }
        return comparisons.get(
            principle_name,
            {
                "parallel": "Both traditions emphasize moral cultivation, social responsibility, and the importance of sincere intentions.",
                "divergent": "Confucianism is primarily humanistic ethics without a creator God; Islam is strictly theocentric.",
                "unique_islamic": "Revelation as primary source; afterlife accountability; prayer five times daily as moral discipline.",
                "unique_tradition": "Five relationships framework; filial piety as foundational virtue; ritual propriety (li) as social glue.",
                "convergence": "Both value education, honesty, justice, care for the poor, and the leader's responsibility to the community.",
            },
        )

    def get_all_domains(self) -> List[str]:
        """Return list of available domains."""
        return list(self.PRINCIPLES.keys())

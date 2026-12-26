"""Tradition Comparator for Islamic Science Principles.

Compares Islamic classical science understanding against other world traditions
across key domains: embryology, ecology, medicine, epistemology, and social justice.

Usage:
    from research.science.corpus.tradition_comparator import TraditionComparator

    tc = TraditionComparator()
    result = tc.compare("embryological_development")
    print(result["islamic"])
    print(result["jewish"])
    print(result["convergence"])

    # All available topics
    topics = tc.list_comparisons()

    # What is uniquely Islamic across all topics?
    unique = tc.get_islamic_unique()
"""
from typing import Dict, Any, List


class TraditionComparator:
    """Compare Islamic science principles with other world traditions.

    All entries cite primary sources. The 'islamic_unique' field identifies
    contributions that are documented in the Islamic tradition and are either
    earliest, most systematic, or absent in other traditions.
    """

    # Known cross-tradition comparisons for key science modules
    COMPARISONS: Dict[str, Dict[str, str]] = {
        "embryological_development": {
            "islamic": (
                "Nutfah (fertilised drop) → Alaqa (clinging clot/leech) → Mudgha (chewed lump) "
                "→ Izam (bones) → Lahm (flesh on bones). "
                "Sources: Quran 23:12-14; hadith in Bukhari/Muslim (40-day stages with ensoulment at 120 days); "
                "Ibn Sina, Qanun fi al-Tibb Book III."
            ),
            "jewish": (
                "40-day formation period until the embryo takes human form (Talmud Niddah 30b). "
                "Ensoulment debated: at conception (Ramban) vs. at birth. "
                "Maimonides: medical description follows Ibn Sina."
            ),
            "christian": (
                "Ensoulment debate: immediate at conception (Augustine) vs. delayed — 40 days for males, "
                "80 days for females (Thomas Aquinas after Aristotle). "
                "Modern Catholic position: immediate ensoulment at fertilisation."
            ),
            "buddhist": (
                "Consciousness (vinnana/gandhabba) enters at conception; five developmental stages: "
                "kalala, abbuda, pesi, ghana, pasaka (Abhidhamma Pitaka; Majjhima Nikaya 38). "
                "Full personhood from conception."
            ),
            "hindu": (
                "Month-by-month developmental sequence in Garbha Upanishad and Charaka Samhita Sharira Sthana 3. "
                "Consciousness present from conception; soul transmigrates from prior life."
            ),
            "convergence": (
                "Multi-stage embryonic development recognised across all traditions. "
                "All traditions agree that the developing embryo has moral significance."
            ),
            "islamic_unique": (
                "Five-stage named sequence (Nutfah→Alaqa→Mudgha→Izam→Lahm) with Quranic textual basis (23:12-14) "
                "and precise hadith timeline (40-day periods). Ibn Sina's Qanun systematised this into medical canon "
                "used across Eurasia for 600+ years."
            ),
        },
        "ecology_stewardship": {
            "islamic": (
                "Khilafah (vicegerency/trusteeship, Quran 2:30, 6:165): humans are trustees, not owners, of creation. "
                "Hima system (legally protected conservation zones, established by Prophet in Medina). "
                "La darar wa la dirar (no harm principle). "
                "Ihya al-mawat (land reclamation obligations). Waqf for environmental purposes."
            ),
            "jewish": (
                "Bal tashchit ('do not destroy needlessly', Deuteronomy 20:19-20) — prohibition extended to all "
                "wasteful destruction. Shabbat and Shmita (sabbatical year) provide rest for land. "
                "Talmud Bava Kamma 91b-92a extends bal tashchit beyond trees."
            ),
            "christian": (
                "Dominion (Genesis 1:28) reinterpreted as stewardship; Francis of Assisi's Canticle of the Creatures. "
                "Pope Francis, Laudato Si' (2015): integral ecology; care for earth = care for poor. "
                "Sabbath principle applied to land use."
            ),
            "buddhist": (
                "Ahimsa (non-harm to all sentient beings) as ecological ethics. "
                "Pratityasamutpada (interdependence): harm to ecosystem harms all. "
                "Monks' rules prohibit cutting trees without necessity (Vinaya Pitaka)."
            ),
            "hindu": (
                "Vasudhaiva Kutumbakam (earth is family, Maha Upanishad 6.71). "
                "Sacred groves (dev vans) associated with deities — communal conservation institutions. "
                "Prithvi Sukta (Atharvaveda 12.1): earth as mother requiring protection."
            ),
            "convergence": (
                "All traditions affirm human stewardship responsibility toward creation "
                "and prohibit wanton destruction of the natural world."
            ),
            "islamic_unique": (
                "Hima system — earliest documented legally-protected conservation zones in history "
                "(7th century CE, established by Prophet Muhammad in Medina). "
                "Fiqh al-bi'a (Islamic environmental jurisprudence) as formal legal field. "
                "Integration of conservation into property law (ihya al-mawat, hima, harim)."
            ),
        },
        "medical_ethics": {
            "islamic": (
                "Tibb al-Nabawi (Prophetic medicine). Ibn Sina, Qanun fi al-Tibb (1025 CE) — standard medical "
                "textbook in Europe and Islamic world until 18th century. "
                "Darura (necessity): prohibited things permitted to save life. "
                "La darar wa la dirar (primary bioethics principle). "
                "Maqasid: hifz al-nafs (preservation of life) as supreme objective of shari'ah."
            ),
            "jewish": (
                "Pikuach nefesh (preservation of life) overrides nearly all other commandments. "
                "Rambam (Maimonides) as both greatest halakhic authority and physician; "
                "Medical Aphorisms draws on Hippocrates, Galen, and Islamic medicine. "
                "Prohibition of witholding medical care (lo ta'amod al dam re'ekha, Lev 19:16)."
            ),
            "christian": (
                "Sanctity of life (imago Dei); Hippocratic tradition adopted by Christian physicians. "
                "Principle of double effect (Aquinas, Summa Theologiae II-II Q.64). "
                "Hospital system originated in Byzantine Christian charity (4th century CE, Basil of Caesarea). "
                "Corporal works of mercy: healing the sick as religious duty."
            ),
            "buddhist": (
                "Jivaka (the Buddha's physician) as model: compassion (karuna) as primary medical motivation, "
                "not profit. Vinaya Pitaka regulates care of sick monks. "
                "Ahimsa constrains medical procedures involving harm to animals."
            ),
            "hindu": (
                "Ayurveda (Charaka Samhita, Sushruta Samhita, c.600 BCE): holistic medicine — "
                "balance of three doshas (vata, pitta, kapha). Prevention prioritised over cure. "
                "Sushruta: surgical procedures including rhinoplasty — earliest documented surgery."
            ),
            "convergence": (
                "All traditions hold preservation of human life as the paramount medical duty "
                "and agree that compassion must motivate the healer."
            ),
            "islamic_unique": (
                "Formal integration of maqasid al-shari'ah (five necessities: life, intellect, lineage, "
                "property, religion) into medical jurisprudence. "
                "Ibn Sina's Qanun as the most comprehensive pre-modern medical encyclopaedia "
                "(translated into Latin as Canon Medicinae, used in European universities until 1650). "
                "Bimaristan (hospital) system — first public hospitals open to all faiths (Baghdad, 9th century)."
            ),
        },
        "knowledge_epistemology": {
            "islamic": (
                "Ilm (knowledge) — first revelation was 'Iqra' (Read, Quran 96:1-5). "
                "Knowledge classified: fard ayn (individual obligation) vs. fard kifaya (communal). "
                "Ilm al-yaqin (certain knowledge) via observation and reason. "
                "Isnad methodology: chain-of-transmission verification — earliest systematic source criticism. "
                "Bayt al-Hikmah (House of Wisdom, Baghdad): systematic translation and advancement of all sciences."
            ),
            "jewish": (
                "Torah study as the supreme religious obligation — 'talmud torah k'neged kulam.' "
                "Talmudic dialectical method (shakla v'tarya): rigorous argumentation preserving minority views. "
                "Maimonides integrates Aristotelian epistemology with revelation in Guide for the Perplexed."
            ),
            "christian": (
                "Logos theology (John 1:1): divine reason underlies all knowable reality. "
                "Scholasticism (Aquinas): faith and reason complementary — 'fides quaerens intellectum.' "
                "Medieval universities (Bologna 1088, Oxford, Paris) institutionalised rational inquiry. "
                "Fides et Ratio (John Paul II, 1998): faith and reason are 'two wings' to truth."
            ),
            "buddhist": (
                "Prajna (wisdom): direct experiential insight as the highest knowledge. "
                "Buddhist epistemology (Dignaga, Dharmakirti, 5th-7th c.): rigorous logic and inference theory. "
                "Three pramanas: perception (pratyaksha), inference (anumana), testimony (agama)."
            ),
            "confucian": (
                "Gewu (investigation of things) as the foundation of self-cultivation and governance. "
                "Civil service examinations: knowledge as basis of merit and governance. "
                "Wang Yangming: knowledge and action are one (zhizhi heyi) — knowing without acting is not knowing."
            ),
            "convergence": (
                "All traditions regard knowledge-seeking as a sacred or supreme duty "
                "and the foundation of individual and social flourishing."
            ),
            "islamic_unique": (
                "Integration of revealed knowledge (wahy) with rational inquiry (aql) as complementary — "
                "explicitly stated in Islamic epistemology. "
                "Isnad methodology as the world's first systematic source-criticism tradition. "
                "Translation movement (8th-10th c.): systematic preservation and advancement of Greek, "
                "Persian, Indian science — transmitted to medieval Europe."
            ),
        },
        "social_justice": {
            "islamic": (
                "Zakat (obligatory 2.5% annual wealth tax on savings, Quran 2:43, 9:60). "
                "Adl (justice, Quran 4:135): testimony must be just even against oneself or family. "
                "Maqasid al-shari'ah: protection of life, intellect, lineage, property, religion. "
                "Waqf (endowment) — perpetual charitable institutions for hospitals, schools, water. "
                "La tasadu (no monopoly); gharar prohibition against exploitation."
            ),
            "jewish": (
                "Tzedakah as righteousness obligation (not voluntary charity). "
                "Jubilee year (Leviticus 25): every 50 years — debts cancelled, slaves freed, land returned. "
                "Bal tashchit as resource justice. "
                "Maimonides' eight levels of charity (highest: enable self-sufficiency)."
            ),
            "christian": (
                "Preferential option for the poor (liberation theology; Matthew 25:31-46). "
                "Catholic social teaching: Rerum Novarum (1891) — workers' rights, just wages. "
                "Subsidiarity: decisions at lowest appropriate level. "
                "Jubilee debt cancellation movements inspired by Hebrew Bible."
            ),
            "buddhist": (
                "Dana (generosity) as the first perfection — weakens attachment, creates social bonds. "
                "Sangha equality: all monks equal regardless of caste — radical equality. "
                "Dhammaraja ideal: the just king governs through dharma not force."
            ),
            "confucian": (
                "Datong (Great Harmony) vision: shared resources, universal welfare. "
                "Ren (benevolence) as basis of social policy. "
                "Meritocratic civil service: governance by qualified virtue, not heredity. "
                "Remonstrance duty: officials must challenge unjust rulers."
            ),
            "convergence": (
                "All traditions affirm a duty to care for the poor and marginalised, "
                "and that economic systems must serve human dignity, not merely profit."
            ),
            "islamic_unique": (
                "Zakat as the world's earliest systematically specified percentage-based wealth "
                "redistribution mechanism (2.5% annually on savings above nisab). "
                "Waqf institution: perpetual charitable endowments that funded hospitals, schools, "
                "and water infrastructure across the Islamic world for 1000+ years. "
                "Formal maqasid framework integrating all five human necessities into law."
            ),
        },
    }

    def compare(self, principle: str) -> Dict[str, Any]:
        """Compare a principle across all traditions.

        Args:
            principle: One of the keys in COMPARISONS, e.g.
                       'embryological_development', 'ecology_stewardship',
                       'medical_ethics', 'knowledge_epistemology', 'social_justice'.

        Returns:
            Dict with tradition keys plus 'convergence' and 'islamic_unique'.
            If not found, returns error dict with 'available' list.
        """
        return self.COMPARISONS.get(
            principle,
            {
                "error": f"No comparison data for '{principle}'",
                "available": list(self.COMPARISONS.keys()),
            },
        )

    def list_comparisons(self) -> List[str]:
        """Return list of available comparison topics."""
        return list(self.COMPARISONS.keys())

    def get_islamic_unique(self) -> Dict[str, str]:
        """Return unique Islamic contributions across all compared principles.

        Returns:
            Dict mapping principle name -> islamic_unique string.
        """
        return {k: v.get("islamic_unique", "") for k, v in self.COMPARISONS.items()}

    def get_convergences(self) -> Dict[str, str]:
        """Return convergence points across all compared principles.

        Returns:
            Dict mapping principle name -> convergence string.
        """
        return {k: v.get("convergence", "") for k, v in self.COMPARISONS.items()}

    def get_traditions_for(self, principle: str) -> List[str]:
        """Return list of traditions that have data for a principle."""
        data = self.compare(principle)
        if "error" in data:
            return []
        return [k for k in data if k not in ("convergence", "islamic_unique", "error", "available")]

    def compare_tradition(self, principle: str, tradition: str) -> str:
        """Get a single tradition's position on a principle.

        Args:
            principle: Comparison key.
            tradition: Tradition name (e.g. 'jewish', 'buddhist').

        Returns:
            String description of that tradition's position.
        """
        data = self.compare(principle)
        return data.get(tradition, f"No data for tradition '{tradition}' on '{principle}'")

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}

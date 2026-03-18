"""Hindu Principles — Vedic, Upanishadic, and Dharmashastra ethics.

Source: Vedas (Rigveda, Atharvaveda), Upanishads (Brihadaranyaka, Chandogya),
        Bhagavad Gita, Manusmriti/Dharmashastra, Charaka Samhita.

The archive vedic_network.py encodes Brahman-Atman metaphysics via four states of
consciousness (waking/dreaming/sleeping/turiya) and Sanskrit phonological structure.
This module extracts the philosophical and ethical knowledge from that framework.
"""
from typing import Dict, List, Any


class HinduPrinciples:
    """Hindu ethical and philosophical principles from Vedic and Dharmashastra traditions."""

    tradition = "hindu"
    source_text = "Vedas, Upanishads, Bhagavad Gita, Charaka Samhita, Dharmashastra"
    primary_scholars = ["Adi Shankaracharya", "Ramanuja", "Charaka", "Manu (Dharmashastra)"]

    PRINCIPLES: Dict[str, List[Dict]] = {
        "ethics": [
            {
                "name": "Dharma",
                "description": "Righteous duty — the cosmic and moral order each being must uphold according to their nature and station (svadharma).",
                "source": "Bhagavad Gita 2:31-33; Rigveda 1.22.18",
                "domain": "ethics",
            },
            {
                "name": "Ahimsa",
                "description": "Non-harm/non-violence toward all living beings — the foundational ethical principle of Indian philosophy.",
                "source": "Chandogya Upanishad 3.17.4; Patanjali Yoga Sutras 2.30",
                "domain": "ethics",
            },
            {
                "name": "Satya",
                "description": "Truthfulness — one of the five yamas (restraints); speech, thought, and action must align with reality.",
                "source": "Patanjali Yoga Sutras 2.30; Brihadaranyaka Upanishad 1.4.14",
                "domain": "ethics",
            },
            {
                "name": "Vasudhaiva Kutumbakam",
                "description": "The world is one family — universal brotherhood and cosmopolitan ethics.",
                "source": "Maha Upanishad 6.71-75; Hitopadesha",
                "domain": "ethics",
            },
            {
                "name": "Karma",
                "description": "Law of moral causation — every action generates consequences that return to the actor across lifetimes.",
                "source": "Bhagavad Gita 3:8-9; Brihadaranyaka Upanishad 4.4.5",
                "domain": "ethics",
            },
        ],
        "medicine": [
            {
                "name": "Ayurveda (Science of Life)",
                "description": "Holistic medicine based on three doshas (vata, pitta, kapha) and balance of body-mind-spirit. Prevention prioritized over cure.",
                "source": "Charaka Samhita; Sushruta Samhita (c.600 BCE)",
                "domain": "medicine",
            },
            {
                "name": "Garbha Upanishad (Embryology)",
                "description": "Month-by-month developmental stages of the fetus described in Garbha Upanishad; consciousness present at conception.",
                "source": "Garbha Upanishad; Charaka Samhita Sharira Sthana 3",
                "domain": "medicine",
            },
            {
                "name": "Sattva, Rajas, Tamas",
                "description": "Three gunas as basis of mental health: sattva (clarity), rajas (activity), tamas (inertia). Health requires sattva dominance.",
                "source": "Bhagavad Gita 14:5-18; Charaka Samhita Sutrasthana 1",
                "domain": "medicine",
            },
        ],
        "ecology": [
            {
                "name": "Pancha Mahabhuta",
                "description": "Five great elements (earth/prithvi, water/ap, fire/tejas, air/vayu, space/akasha) as the building blocks of all matter.",
                "source": "Taittiriya Upanishad 2.1; Samkhya philosophy",
                "domain": "ecology",
            },
            {
                "name": "Sacred Groves (Dev Vans)",
                "description": "Community-protected sacred forests (dev van) associated with local deities — documented conservation practice predating modern ecology.",
                "source": "Atharvaveda 12.1 (Prithvi Sukta); documented across India",
                "domain": "ecology",
            },
            {
                "name": "Prithvi Mata",
                "description": "Earth as mother (Prithvi Mata) — reverence for earth as sacred creates obligations of stewardship.",
                "source": "Atharvaveda 12.1 (Bhoomi Sukta/Prithvi Sukta)",
                "domain": "ecology",
            },
        ],
        "science": [
            {
                "name": "Brahman-Atman Non-Duality",
                "description": "Brahman (ultimate reality) and Atman (individual self) are identical (Tat tvam asi — That thou art). "
                               "Advaita Vedanta: reality is one; plurality is maya (appearance).",
                "source": "Chandogya Upanishad 6.8.7 (Tat tvam asi); Brihadaranyaka Upanishad 1.4.10",
                "domain": "science",
            },
            {
                "name": "Four States of Consciousness",
                "description": "Jagrat (waking), Svapna (dreaming), Sushupti (deep sleep), Turiya (pure consciousness beyond the three). "
                               "Turiya is the witness state — pure awareness without object.",
                "source": "Mandukya Upanishad (entire text); Shankara's commentary",
                "domain": "science",
            },
            {
                "name": "Pramana (Epistemology)",
                "description": "Valid sources of knowledge: pratyaksha (perception), anumana (inference), shabda (testimony). "
                               "Nyaya school developed systematic logical epistemology.",
                "source": "Nyaya Sutras (Gautama); Charaka Samhita Vimana Sthana 8",
                "domain": "science",
            },
        ],
        "justice": [
            {
                "name": "Varna-Ashrama Dharma",
                "description": "Social duties organized by varna (social function) and ashrama (life stage). Contested: historically justified hierarchy, reformers sought equality.",
                "source": "Manusmriti; Bhagavad Gita 4:13",
                "domain": "justice",
            },
            {
                "name": "Danda (Just Punishment)",
                "description": "Proportionate punishment as a pillar of social order; the king's dharma includes protecting subjects through appropriate enforcement.",
                "source": "Arthashastra (Kautilya); Manusmriti 7:14-31",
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
            "ahimsa": {
                "parallel": "Islamic prohibition of oppression (zulm) and command of rahma (mercy) toward all creatures.",
                "divergent": "Ahimsa is an absolute for many Hindu schools (Jain influence); Islam permits killing animals for food with conditions (halal slaughter with minimal pain).",
                "unique_islamic": "Tibb al-Nabawi (Prophetic medicine) includes concern for animal welfare; prohibition of cruelty (la darar).",
                "unique_tradition": "Ahimsa as cosmic principle; vegetarianism in some schools; Jain influence on extending to all microorganisms.",
                "convergence": "Both traditions prohibit gratuitous cruelty and mandate compassion toward living beings.",
            },
            "dharma": {
                "parallel": "Islamic concept of fard (obligation) and the fulfillment of one's divinely-appointed role parallels svadharma.",
                "divergent": "Hindu dharma is role/caste-specific (svadharma); Islamic fard applies universally regardless of social station.",
                "unique_islamic": "Taklif (legal responsibility) begins at puberty; distinction between fard ayn (individual) and fard kifaya (communal) duties.",
                "unique_tradition": "Dharma as cosmic order (rita); differs per varna, ashrama, and individual situation; no single law for all.",
                "convergence": "Both traditions hold that humans have sacred duties whose fulfillment is the path to flourishing.",
            },
            "ecology_stewardship": {
                "parallel": "Islamic khilafah (stewardship) and Hindu Vasudhaiva Kutumbakam both frame humans as custodians of creation.",
                "divergent": "Islamic stewardship is from monotheistic creator-creature relation; Hindu sacred groves emerge from polytheistic/nature-deity veneration.",
                "unique_islamic": "Hima (legally protected conservation zones) — earliest documented conservation law in Islamic jurisprudence.",
                "unique_tradition": "Prithvi Mata (Earth as Mother); sacred rivers (Ganga, Yamuna); dev vans (sacred groves) as conservation institutions.",
                "convergence": "Both traditions recognize human responsibility for creation and prohibit wanton destruction of the natural world.",
            },
        }
        return comparisons.get(
            principle_name,
            {
                "parallel": "Both traditions emphasize moral duty, accountability, and the importance of sincere intention.",
                "divergent": "Islam is strictly monotheistic (tawhid); Hinduism encompasses monism, polytheism, and non-dualism.",
                "unique_islamic": "Absolute tawhid; prophethood culminating in Muhammad; Quran as final revelation.",
                "unique_tradition": "Brahman-Atman unity; concept of maya; karma-rebirth cycle; multiple valid paths (jnana, bhakti, karma yoga).",
                "convergence": "Both emphasize inner purification, ethical action, knowledge-seeking, and the ultimate human goal of closeness to the divine.",
            },
        )

    def get_all_domains(self) -> List[str]:
        """Return list of available domains."""
        return list(self.PRINCIPLES.keys())

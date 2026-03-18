"""Buddhist Principles — Theravada, Mahayana, and Yogacara ethics.

Source: Pali Canon (Dhammapada, Majjhima Nikaya), Mahayana sutras (Prajnaparamita,
        Vimalakirti), Abhidharma Pitaka, Patanjali Yoga Sutras (shared heritage),
        Nagarjuna (Mulamadhyamakakarika).

The archive yogasutra_network.py encodes the Yoga Sutras' eight-limbed path
(ashtanga) as a processing architecture — this module extracts the ethical content.
"""
from typing import Dict, List, Any


class BuddhistPrinciples:
    """Buddhist ethical and philosophical principles from Pali Canon and Mahayana sources."""

    tradition = "buddhist"
    source_text = "Pali Canon, Dhammapada, Majjhima Nikaya, Abhidharma Pitaka, Nagarjuna"
    primary_scholars = ["Nagarjuna", "Vasubandhu", "Buddhaghosa", "Asanga", "Shantideva"]

    PRINCIPLES: Dict[str, List[Dict]] = {
        "ethics": [
            {
                "name": "Four Noble Truths",
                "description": "Dukkha (suffering/unsatisfactoriness), Samudaya (origin in craving/tanha), Nirodha (cessation), "
                               "Magga (the Eightfold Path leading to cessation). The foundational diagnostic framework.",
                "source": "Dhammacakkappavattana Sutta (SN 56.11); Majjhima Nikaya",
                "domain": "ethics",
            },
            {
                "name": "Eightfold Path",
                "description": "Right View, Right Intention, Right Speech, Right Action, Right Livelihood, Right Effort, Right Mindfulness, Right Concentration — "
                               "the path to liberation from suffering.",
                "source": "Magga-vibhanga Sutta (SN 45.8); Dhammapada",
                "domain": "ethics",
            },
            {
                "name": "Five Precepts",
                "description": "Lay ethical code: refrain from killing, stealing, sexual misconduct, false speech, and intoxicants.",
                "source": "Pali Canon, Anguttara Nikaya 8.39",
                "domain": "ethics",
            },
            {
                "name": "Metta (Loving-Kindness)",
                "description": "Unconditional goodwill toward all beings without exception — the first of four brahmaviharas (divine abodes).",
                "source": "Metta Sutta (Sn 1.8); Visuddhimagga (Buddhaghosa)",
                "domain": "ethics",
            },
            {
                "name": "Karuna (Compassion)",
                "description": "Active compassion — the wish to relieve the suffering of all beings. Bodhisattva ideal in Mahayana.",
                "source": "Karaniya Metta Sutta; Shantideva, Bodhicaryavatara",
                "domain": "ethics",
            },
        ],
        "medicine": [
            {
                "name": "Jivaka Model (Physician Ethics)",
                "description": "Jivaka, the Buddha's physician, as the model for Buddhist medical ethics: healing motivated by compassion, not profit.",
                "source": "Vinaya Pitaka, Mahavagga VIII; Jivaka Sutta",
                "domain": "medicine",
            },
            {
                "name": "Five Stages of Fetal Development",
                "description": "Abhidharma describes consciousness entering at conception; five development stages (kalala, abbuda, pesi, ghana, pasaka).",
                "source": "Abhidharma Pitaka; Majjhima Nikaya 38 (Mahatanhasankhaya Sutta)",
                "domain": "medicine",
            },
            {
                "name": "Mental Health as Foundational",
                "description": "Mental cultivation (citta bhavana) as primary health intervention; the mind's liberation from greed, hatred, delusion is the goal.",
                "source": "Satipatthana Sutta (MN 10); Dhammapada 1:1-2",
                "domain": "medicine",
            },
        ],
        "ecology": [
            {
                "name": "Pratityasamutpada (Interdependence)",
                "description": "Dependent origination: all phenomena arise in interdependence — the ecological basis of Buddhist environmentalism.",
                "source": "Majjhima Nikaya 38; Nagarjuna, Mulamadhyamakakarika 24:19",
                "domain": "ecology",
            },
            {
                "name": "Buddha Nature in All Beings",
                "description": "Mahayana teaching: all sentient beings possess Buddha-nature — basis of universal ethical consideration.",
                "source": "Tathagatagarbha Sutra; Nirvana Sutra",
                "domain": "ecology",
            },
        ],
        "science": [
            {
                "name": "Anatman (No-Self)",
                "description": "No permanent, unchanging self exists — the illusion of self (ego) is the root cause of suffering. "
                               "The five aggregates (skandhas) are impermanent processes, not a unified soul.",
                "source": "Anattalakkhana Sutta (SN 22.59); Majjhima Nikaya 35",
                "domain": "science",
            },
            {
                "name": "Anicca (Impermanence)",
                "description": "All conditioned phenomena are impermanent — the foundational metaphysical claim of Buddhism.",
                "source": "Dhammapada 277-279; Anguttara Nikaya 3:136",
                "domain": "science",
            },
            {
                "name": "Prajna (Wisdom / Epistemology)",
                "description": "Prajna as direct, non-conceptual insight into the nature of reality. Buddhist epistemology (Dignaga, Dharmakirti) developed rigorous logic and inference theory.",
                "source": "Prajnaparamita Sutras; Dignaga, Pramanasamuccaya; Dharmakirti, Pramanavarttika",
                "domain": "science",
            },
        ],
        "justice": [
            {
                "name": "Dana (Generosity)",
                "description": "Giving as the first perfection (paramita) — generosity weakens attachment and creates meritorious social bonds.",
                "source": "Anguttara Nikaya 8.31; Jataka tales",
                "domain": "justice",
            },
            {
                "name": "Sangha Equality",
                "description": "The monastic community (sangha) is structured on equality — all monks equal regardless of caste origin, challenging Hindu caste system.",
                "source": "Vinaya Pitaka, Mahavagga; Buddha's acceptance of all castes",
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
            "metta": {
                "parallel": "Islamic rahma (compassion/mercy) and hub (love) share the aspiration for universal goodwill.",
                "divergent": "Metta is directed at all sentient beings without exception; Islam's love hierarchy places Allah first, then prophets, believers, and creation.",
                "unique_islamic": "Rahman and Rahim as divine names; hadith: 'Those who show mercy will be shown mercy by the Merciful' (Abu Dawud).",
                "unique_tradition": "Metta as a meditation practice producing measurable psychological states; brahmaviharas as systematic cultivation.",
                "convergence": "Both traditions hold that goodwill toward all beings is a spiritual virtue and ethical obligation.",
            },
            "karuna": {
                "parallel": "Islamic rahma (mercy/compassion) closely parallels karuna as motivation for action to relieve suffering.",
                "divergent": "Buddhist karuna is directed at all sentient beings (sattva); Islamic rahma is rooted in divine attribute and prophetic example.",
                "unique_islamic": "Hadith: 'He who has no mercy will receive no mercy' (Bukhari/Muslim); rahma as divine quality humans emulate.",
                "unique_tradition": "Bodhisattva ideal: delaying own liberation to help all beings achieve liberation; universal scope without theological bounds.",
                "convergence": "Compassion as the highest motivating virtue for healers, teachers, and leaders in both traditions.",
            },
            "interdependence": {
                "parallel": "Islamic concept of tawhid (unity) implies interconnection of all creation under one God; rizq (sustenance) as cosmic distribution.",
                "divergent": "Buddhist interdependence is causal/ontological (no God required); Islamic interconnection is theocentric.",
                "unique_islamic": "Mizan (cosmic balance, Quran 55:7-9); every living thing sustained by divine mercy.",
                "unique_tradition": "Pratityasamutpada as formal logical analysis of dependent origination — no first cause required.",
                "convergence": "Both traditions see all created things as interrelated and this interrelation as grounds for ethical responsibility.",
            },
        }
        return comparisons.get(
            principle_name,
            {
                "parallel": "Both traditions prioritize inner purification, ethical action, and the welfare of all sentient beings.",
                "divergent": "Buddhism is non-theistic (no God as creator/sustainer); Islam is strictly monotheistic.",
                "unique_islamic": "Tawhid; prophethood; shari'ah as divine law; accountability on the Day of Judgment.",
                "unique_tradition": "Anatman (no-self); karma-rebirth; nirvana; Buddhist logic and epistemology tradition.",
                "convergence": "Both emphasize reducing harm, cultivating virtuous character, and the importance of mindful intentional action.",
            },
        )

    def get_all_domains(self) -> List[str]:
        """Return list of available domains."""
        return list(self.PRINCIPLES.keys())

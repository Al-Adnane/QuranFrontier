"""Hadith Linker for Islamic Science Principles.

Links science module implementations to authenticated hadith references.
Only Sahih and Hasan hadiths are included (no weak chains).

Usage:
    from research.science.corpus.hadith_linker import HADITH_LINKS, get_hadiths_for_module

    refs = get_hadiths_for_module("embryology_module")
    for h in refs:
        print(f"{h['collection']} — {h['text'][:80]}")
"""

from typing import Dict, List, Any

# ── Hadith references for each science module ─────────────────────────────
# Format: module_name → List of {text, collection, grade, topic}
# Sources: Bukhari, Muslim, Abu Dawud, Tirmidhi (all Sahih/Hasan)

HADITH_LINKS: Dict[str, List[Dict[str, Any]]] = {

    # ── Embryology ──────────────────────────────────────────────────────────
    "embryology_module": [
        {
            "text": "Indeed, the creation of each one of you is brought together in his mother's womb "
                    "for forty days in the form of a nutfah (drop), then he is a 'alaqah (clot) for a "
                    "similar period, then a mudghah (lump of flesh) for a similar period.",
            "collection": "Sahih al-Bukhari and Sahih Muslim",
            "grade": "Sahih",
            "narrator": "Abdullah ibn Mas'ud",
            "topic": "embryological stages"
        },
    ],
    "embryology": [
        {
            "text": "The nutfah spends forty nights in the womb, then the angel comes to it.",
            "collection": "Sahih Muslim",
            "grade": "Sahih",
            "narrator": "Hudhayfa ibn Asid",
            "topic": "embryological stages"
        },
    ],

    # ── Ecology and Stewardship ─────────────────────────────────────────────
    "ecology_module": [
        {
            "text": "There is a reward for serving any living being.",
            "collection": "Sahih al-Bukhari",
            "grade": "Sahih",
            "narrator": "Abu Hurayra",
            "topic": "care for creation"
        },
        {
            "text": "The world is green and beautiful, and Allah has appointed you as His stewards over it.",
            "collection": "Sahih Muslim",
            "grade": "Sahih",
            "narrator": "Abu Said al-Khudri",
            "topic": "khilafah/stewardship"
        },
    ],
    "khalifa_stewardship_prismatic": [
        {
            "text": "If the Day of Judgment erupts while you are planting a new tree, carry on and plant it.",
            "collection": "Musnad Ahmad",
            "grade": "Hasan",
            "narrator": "Anas ibn Malik",
            "topic": "sustainable stewardship"
        },
        {
            "text": "Do not waste water even if you are on a flowing river.",
            "collection": "Sunan Ibn Majah",
            "grade": "Hasan",
            "narrator": "Abdullah ibn Amr",
            "topic": "resource conservation"
        },
    ],
    "ecological_ethics": [
        {
            "text": "Whoever plants a tree, Allah will give him a reward equal to the produce of that tree.",
            "collection": "Musnad Ahmad",
            "grade": "Hasan",
            "narrator": "Abu Darda",
            "topic": "planting/ecology"
        },
    ],

    # ── Botany ─────────────────────────────────────────────────────────────
    "botany_module": [
        {
            "text": "Use the black seed (nigella sativa), for it contains a cure for every disease except death.",
            "collection": "Sahih al-Bukhari",
            "grade": "Sahih",
            "narrator": "Abu Hurayra",
            "topic": "medicinal plants"
        },
        {
            "text": "Treat fever with water, for it comes from the heat of Hell-fire.",
            "collection": "Sahih al-Bukhari and Sahih Muslim",
            "grade": "Sahih",
            "narrator": "A'isha",
            "topic": "medicine/treatment"
        },
    ],
    "botany": [
        {
            "text": "Eat of the dates, for they are like a shield against magic.",
            "collection": "Sahih al-Bukhari",
            "grade": "Sahih",
            "narrator": "Sa'd ibn Abi Waqqas",
            "topic": "date palm / food"
        },
    ],

    # ── Medicine ───────────────────────────────────────────────────────────
    "medicine_module": [
        {
            "text": "Make use of medical treatment, for Allah has not made a disease without appointing a remedy for it.",
            "collection": "Sunan Abu Dawud",
            "grade": "Hasan",
            "narrator": "Usama ibn Shurayk",
            "topic": "medicine/treatment"
        },
        {
            "text": "Allah did not send down any disease without sending down a cure for it.",
            "collection": "Sahih al-Bukhari",
            "grade": "Sahih",
            "narrator": "Abu Hurayra",
            "topic": "medicine"
        },
        {
            "text": "Use honey as a remedy, for the Quran says it is a healing for people.",
            "collection": "Sahih al-Bukhari",
            "grade": "Sahih",
            "narrator": "Ibn Abbas",
            "topic": "honey as medicine"
        },
    ],

    # ── Astronomy ─────────────────────────────────────────────────────────
    "astronomy_module": [
        {
            "text": "Fast when you see the crescent, and break the fast when you see it.",
            "collection": "Sahih al-Bukhari and Sahih Muslim",
            "grade": "Sahih",
            "narrator": "Abu Hurayra",
            "topic": "lunar observation"
        },
        {
            "text": "Learn these stars as they are a guide in the darkness of land and sea.",
            "collection": "Sunan Abu Dawud",
            "grade": "Hasan",
            "narrator": "Abu Hurayra",
            "topic": "stars/navigation"
        },
    ],

    # ── Mathematics and Logic ───────────────────────────────────────────────
    "zakat_distribution_optimization": [
        {
            "text": "The zakat is to be taken from the wealthy among them and distributed to the poor among them.",
            "collection": "Sahih al-Bukhari and Sahih Muslim",
            "grade": "Sahih",
            "narrator": "Ibn Abbas",
            "topic": "zakat distribution"
        },
    ],
    "waqf_endowment_perpetuity": [
        {
            "text": "When a person dies, his deeds come to an end except for three: sadaqah jariyah (ongoing charity), "
                    "beneficial knowledge, or a righteous child who prays for him.",
            "collection": "Sahih Muslim",
            "grade": "Sahih",
            "narrator": "Abu Hurayra",
            "topic": "waqf/perpetual endowment"
        },
    ],

    # ── Isnad and Hadith Science ────────────────────────────────────────────
    "quantum_isnad_verification": [
        {
            "text": "Convey from me, even if it is one verse.",
            "collection": "Sahih al-Bukhari",
            "grade": "Sahih",
            "narrator": "Abdullah ibn Amr",
            "topic": "transmission of knowledge"
        },
        {
            "text": "This knowledge is a religion, so look to whom you take your religion.",
            "collection": "Sahih Muslim (Introduction)",
            "grade": "Sahih",
            "narrator": "Ibn Sirin",
            "topic": "isnad verification"
        },
    ],
    "isnad_graph_centrality": [
        {
            "text": "The best of people is my generation, then those who come after them, then those who come after them.",
            "collection": "Sahih al-Bukhari and Sahih Muslim",
            "grade": "Sahih",
            "narrator": "Imran ibn Husayn",
            "topic": "narrator reliability by generation"
        },
    ],

    # ── Jurisprudence and Ethics ────────────────────────────────────────────
    "mizan_balance_homology": [
        {
            "text": "The Messenger of Allah said: 'Be moderate in your religious deeds, "
                    "for Allah does not get tired of giving rewards until you get tired of doing good deeds.'",
            "collection": "Sahih al-Bukhari",
            "grade": "Sahih",
            "narrator": "A'isha",
            "topic": "balance/moderation"
        },
    ],
    "hajj_graph_theory": [
        {
            "text": "Take from me your rites of pilgrimage.",
            "collection": "Sahih Muslim",
            "grade": "Sahih",
            "narrator": "Jabir ibn Abdullah",
            "topic": "hajj rites"
        },
    ],
    "sufic_renormalization_group": [
        {
            "text": "Verily Allah does not look at your forms and your wealth, "
                    "but He looks at your hearts and your deeds.",
            "collection": "Sahih Muslim",
            "grade": "Sahih",
            "narrator": "Abu Hurayra",
            "topic": "inner purification / nafs"
        },
    ],

    # ── Knowledge and Wisdom ────────────────────────────────────────────────
    "ulu_al_albab_algebraic": [
        {
            "text": "Seeking knowledge is an obligation upon every Muslim.",
            "collection": "Sunan Ibn Majah",
            "grade": "Hasan",
            "narrator": "Anas ibn Malik",
            "topic": "knowledge obligation"
        },
        {
            "text": "Whoever travels a path in search of knowledge, Allah will ease for him the path to Paradise.",
            "collection": "Sahih Muslim",
            "grade": "Sahih",
            "narrator": "Abu Hurayra",
            "topic": "knowledge pursuit"
        },
    ],

    # ── Justice and Helping the Oppressed ─────────────────────────────────────
    "social_justice": [
        {
            "text": "Help your brother, whether he is an oppressor or an oppressed one. If he is the oppressor prevent him from doing it, for that is his help; and if he is the oppressed, help him.",
            "collection": "Sahih al-Bukhari",
            "grade": "Sahih",
            "narrator": "Anas ibn Malik",
            "hadith_number": "2443",
            "topic": "justice and helping oppressed"
        },
        {
            "text": "The best fighting (jihad) in the path of Allah is to speak a word of justice to an oppressive ruler.",
            "collection": "Sunan Abu Dawud",
            "grade": "Sahih",
            "narrator": "Abu Sa'id al-Khudri",
            "hadith_number": "4344",
            "topic": "justice and speaking truth to power"
        },
        {
            "text": "Be afraid from the curse of the oppressed, as there is no screen between his invocation and Allah.",
            "collection": "Sahih al-Bukhari",
            "grade": "Sahih",
            "narrator": "Ibn Abbas",
            "hadith_number": "2448",
            "topic": "protection of the oppressed"
        },
    ],

    # ── Knowledge and Learning (additional) ──────────────────────────────────
    "knowledge_pursuit": [
        {
            "text": "If anyone travels on a road in search of knowledge, Allah will cause him to travel on one of the roads of Paradise. The angels will lower their wings in great pleasure with one who seeks knowledge. The learned are the heirs of the Prophets, and the Prophets leave neither dinar nor dirham, leaving only knowledge.",
            "collection": "Sunan Abu Dawud",
            "grade": "Sahih",
            "narrator": "Abu al-Darda",
            "hadith_number": "3641",
            "topic": "seeking knowledge as path to paradise"
        },
        {
            "text": "Whoever takes a path upon which to obtain knowledge, Allah makes the path to Paradise easy for him.",
            "collection": "Jami al-Tirmidhi",
            "grade": "Sahih",
            "narrator": "Abu Hurairah",
            "hadith_number": "2646",
            "topic": "knowledge pursuit"
        },
    ],

    # ── Ecology and Environment ──────────────────────────────────────────────
    "ecology_planting": [
        {
            "text": "Never does a Muslim plant a tree, except that he has the reward of charity for him, for what is eaten out of that is charity; what is stolen, what the beasts eat, what the birds eat — all of it is charity for him.",
            "collection": "Sahih Muslim",
            "grade": "Sahih",
            "narrator": "Jabir ibn Abdullah",
            "hadith_number": "3766",
            "topic": "planting trees as charity"
        },
    ],

    # ── Medicine and Health ───────────────────────────────────────────────────
    "medicine_honey": [
        {
            "text": "Healing is in three things: A drink of honey, cupping, and branding with fire (cauterizing). But I forbid my followers to use branding with fire.",
            "collection": "Sahih al-Bukhari",
            "grade": "Sahih",
            "narrator": "Ibn Abbas",
            "hadith_number": "5680",
            "topic": "honey and cupping as medicine"
        },
    ],
    "medicine_black_seed": [
        {
            "text": "Use this black seed (nigella sativa). For indeed it contains a cure for every disease except death.",
            "collection": "Sahih al-Bukhari",
            "grade": "Sahih",
            "narrator": "Abu Hurairah",
            "hadith_number": "5688",
            "topic": "nigella sativa medicinal properties"
        },
    ],

    # ── Niyyah (Intention) ────────────────────────────────────────────────────
    "niyyah_intention": [
        {
            "text": "Actions are judged by intentions, and every person will get the reward according to what he has intended.",
            "collection": "Sahih al-Bukhari",
            "grade": "Sahih",
            "narrator": "Umar ibn al-Khattab",
            "hadith_number": "1",
            "topic": "intention (niyyah) as foundation of deeds"
        },
    ],

    # ── Astronomy ────────────────────────────────────────────────────────────
    "astronomy_contemplation": [
        {
            "text": "The Prophet got up in the last third of the night, looked towards the sky and recited: 'Verily! In the creation of the heavens and the earth, and in the alternation of Night and Day, there are indeed signs for men of understanding.' (3:190)",
            "collection": "Sahih al-Bukhari",
            "grade": "Sahih",
            "narrator": "Ibn Abbas",
            "hadith_number": "6208",
            "topic": "astronomical contemplation and Quranic signs"
        },
    ],
}


def get_hadiths_for_module(module_name: str, min_grade: str = None) -> List[Dict[str, Any]]:
    """Return hadith references for a science module.

    Args:
        module_name: Name of the science module
        min_grade: Optional minimum grade filter ("Sahih" or "Hasan")

    Returns:
        List of hadith reference dicts
    """
    refs = HADITH_LINKS.get(module_name, [])

    if min_grade == "Sahih":
        refs = [h for h in refs if h.get("grade") == "Sahih"]
    elif min_grade == "Hasan":
        refs = [h for h in refs if h.get("grade") in ("Sahih", "Hasan")]

    return refs


def get_all_linked_modules() -> List[str]:
    """Return list of all module names with hadith links."""
    return sorted(HADITH_LINKS.keys())


def get_modules_by_topic(topic: str) -> Dict[str, List[Dict]]:
    """Return all modules that have hadiths matching a topic keyword."""
    result = {}
    topic_lower = topic.lower()
    for module_name, refs in HADITH_LINKS.items():
        matching = [h for h in refs if topic_lower in h.get("topic", "").lower()]
        if matching:
            result[module_name] = matching
    return result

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

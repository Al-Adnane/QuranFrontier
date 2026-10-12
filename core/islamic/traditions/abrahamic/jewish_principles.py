"""Jewish Principles — Talmudic law, Torah ethics, and Kabbalistic thought.

Source: Torah (Written Law), Talmud (Oral Law), Maimonides (Mishneh Torah),
        Kabbalistic tradition (Sefer ha-Zohar, Tree of Life / Etz Chayyim).

The archive kabbalah_sefirot_network.py encodes the 10 Sefirot (divine attributes)
and their interconnections — conceptual basis for the Kabbalistic framework below.
"""
from typing import Dict, List, Any


class JewishPrinciples:
    """Jewish ethical and philosophical principles drawn from Torah, Talmud, and Kabbalah."""

    tradition = "jewish"
    source_text = "Torah, Talmud, Mishneh Torah (Maimonides), Sefer ha-Zohar"
    primary_scholars = ["Maimonides (Rambam)", "Rabbi Akiva", "Nachmanides (Ramban)", "Isaac Luria (Ari)"]

    PRINCIPLES: Dict[str, List[Dict]] = {
        "ethics": [
            {
                "name": "Tzedakah",
                "description": "Charitable giving understood as righteousness/justice obligation, not voluntary benevolence. One-tenth (ma'aser) is obligatory.",
                "source": "Leviticus 19:9-10; Maimonides, Mishneh Torah, Laws of Gifts to the Poor",
                "domain": "ethics",
            },
            {
                "name": "Tikkun Olam",
                "description": "Repair of the world — humans are partners with God in perfecting creation through ethical action.",
                "source": "Lurianic Kabbalah; Aleinu prayer",
                "domain": "ethics",
            },
            {
                "name": "Kavod ha-Beriyot",
                "description": "Human dignity: respect for every person created in the divine image (tzelem Elohim, Genesis 1:27).",
                "source": "Genesis 1:27; Talmud Berakhot 19b",
                "domain": "ethics",
            },
            {
                "name": "Lo Tikom / Lo Titor",
                "description": "Prohibition of vengeance and bearing grudges.",
                "source": "Leviticus 19:18",
                "domain": "ethics",
            },
            {
                "name": "Eilu v'Eilu",
                "description": "Both these and these are words of the living God — dialectical tolerance for legal plurality.",
                "source": "Talmud Eruvin 13b",
                "domain": "ethics",
            },
        ],
        "medicine": [
            {
                "name": "Pikuach Nefesh",
                "description": "Preservation of life overrides virtually all other commandments. Physicians are obligated to heal.",
                "source": "Talmud Yoma 85b; Sanhedrin 74a",
                "domain": "medicine",
            },
            {
                "name": "Refuat ha-Guf",
                "description": "Physical healing is a divine mandate; Rambam was both physician and halakhic authority.",
                "source": "Maimonides, Medical Aphorisms; Exodus 21:19",
                "domain": "medicine",
            },
            {
                "name": "Do Not Stand Idly By",
                "description": "Prohibition of withholding aid from one whose life is in danger (lo ta'amod al dam re'ekha).",
                "source": "Leviticus 19:16",
                "domain": "medicine",
            },
        ],
        "ecology": [
            {
                "name": "Bal Tashchit",
                "description": "Do not needlessly destroy — prohibition of wanton destruction of fruit trees and, by extension, any resource.",
                "source": "Deuteronomy 20:19-20; Talmud Bava Kamma 91b-92a",
                "domain": "ecology",
            },
            {
                "name": "Shabbat Rest for the Land",
                "description": "Shmita (sabbatical year): land must rest every seventh year — agricultural sustainability mandate.",
                "source": "Leviticus 25:1-7",
                "domain": "ecology",
            },
        ],
        "justice": [
            {
                "name": "Din u'Mishpat",
                "description": "Justice and law: courts (batei din) must judge impartially regardless of wealth or status.",
                "source": "Deuteronomy 16:18-20; Leviticus 19:15",
                "domain": "justice",
            },
            {
                "name": "Gezel",
                "description": "Prohibition of theft in all forms, including withholding wages, false weights, and deception.",
                "source": "Exodus 20:15; Leviticus 19:35-36",
                "domain": "justice",
            },
            {
                "name": "Jubilee Year",
                "description": "Every 50 years: debts cancelled, slaves freed, land returned to original families — structural economic reset.",
                "source": "Leviticus 25:8-55",
                "domain": "justice",
            },
        ],
        "science": [
            {
                "name": "Cheshbon ha-Nefesh",
                "description": "Accounting of the soul — systematic self-examination; empirical approach applied to inner life.",
                "source": "Menachem Mendel Leffin, Cheshbon ha-Nefesh (1812)",
                "domain": "science",
            },
            {
                "name": "Sefirot as Divine Attributes",
                "description": "10 Sefirot (Keter through Malkuth) map the structure of divine emanation — a proto-ontological model of reality. "
                               "Keter (will), Chokhmah (wisdom), Binah (understanding), Chesed (lovingkindness), Gevurah (strength), "
                               "Tiferet (harmony), Netzach (endurance), Hod (splendor), Yesod (foundation), Malkuth (manifestation).",
                "source": "Sefer Yetzirah; Sefer ha-Zohar; Isaac Luria, Etz Chayyim",
                "domain": "science",
            },
        ],
        "finance": [
            {
                "name": "Ribbit (Usury Prohibition)",
                "description": "Prohibition of charging interest to fellow Jews (ribbit); heter iska (legal partnership device) allows investment returns.",
                "source": "Exodus 22:25; Leviticus 25:36-37; Deuteronomy 23:20",
                "domain": "finance",
            },
            {
                "name": "Ona'ah",
                "description": "Prohibition of price fraud — overcharging by more than one-sixth of market price voids a transaction.",
                "source": "Leviticus 25:14; Talmud Bava Metzia 49b-51a",
                "domain": "finance",
            },
        ],
    }

    def get_principles(self, domain: str = "ethics") -> List[Dict]:
        """Get principles for a specific domain."""
        return self.PRINCIPLES.get(domain, self.PRINCIPLES.get("ethics", []))

    def compare_with_islamic(self, principle_name: str) -> Dict[str, Any]:
        """Compare a named principle with its Islamic equivalent.

        Returns:
            Dict with keys: parallel, divergent, unique_islamic, unique_tradition, convergence
        """
        comparisons = {
            "usury_prohibition": {
                "parallel": "Both traditions prohibit lending money at interest to coreligionists.",
                "divergent": "Islam extends riba prohibition universally; Jewish ribbit applies between Jews (heter iska circumvents for commerce).",
                "unique_islamic": "Comprehensive riba framework with multiple hadith categories; sukuk (Islamic bonds) as alternative instrument.",
                "unique_tradition": "Heter iska (permissible partnership contract) allows investment returns within halakha.",
                "convergence": "Shared Abrahamic concern for economic justice; both allow profit through genuine partnership (musharakah / heter iska).",
            },
            "tzedakah": {
                "parallel": "Islamic zakat (obligatory 2.5% wealth tax) parallels tzedakah as obligatory giving, not optional charity.",
                "divergent": "Zakat is precisely quantified (2.5% of nisab); tzedakah amounts vary (1/10 recommended, 1/5 preferred).",
                "unique_islamic": "Zakat integrated into Five Pillars; distribution categories specified in Quran 9:60.",
                "unique_tradition": "Maimonides' Eight Levels of Tzedakah (highest: enabling self-sufficiency); communal charity (kehilla) structure.",
                "convergence": "Both see charitable giving as righteousness/justice (tzedek = justice; zakat = purification).",
            },
            "pikuach_nefesh": {
                "parallel": "Both traditions hold preservation of life (hifz al-nafs) as paramount — one of the maqasid al-shari'ah.",
                "divergent": "Pikuach nefesh overrides nearly all commandments except three; Islamic darura has similar but distinctly articulated scope.",
                "unique_islamic": "Darura doctrine articulated within usul al-fiqh; formal maqasid (5 necessities) framework.",
                "unique_tradition": "Pikuach nefesh as near-absolute override; Talmudic dialectic on edge cases (e.g., mass murderer).",
                "convergence": "Human life is sacred and its preservation is a divine obligation in both traditions.",
            },
        }
        return comparisons.get(
            principle_name,
            {
                "parallel": "Shared Abrahamic monotheism, ethical responsibility, and concern for justice.",
                "divergent": "Different legal methodology (halakha vs. fiqh) and scriptural hermeneutics.",
                "unique_islamic": "Quran as direct divine speech; prophetic sunnah as second source; ijma and qiyas.",
                "unique_tradition": "Talmudic dialectical method; rabbinic oral law; ongoing halakhic development.",
                "convergence": "Both are law-based religions (din) emphasizing practice alongside belief.",
            },
        )

    def get_all_domains(self) -> List[str]:
        """Return list of available domains."""
        return list(self.PRINCIPLES.keys())

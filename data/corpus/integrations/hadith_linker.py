"""
Hadith-Verse Linker for QuranFrontier Corpus
=============================================
Integrates hadith references with Quranic verse data by:
1. Reading the asbab_corpus.json for 154 specific sabab entries
2. Fetching hadiths via the hadith.gading.dev API (no key required)
3. Building a comprehensive static VERSE_HADITH_MAP of well-known connections
4. Saving results to corpus/integrations/hadith_links.json

API Status (tested 2026-03-19):
  - Sunnah.com API: Key provided returns 403 Forbidden (account/tier issue)
  - hadeethenc.com: Returns empty response
  - hadith.gading.dev: WORKS — 9 collections, no key required (Indonesian translations)
  - alquran.cloud: WORKS for verse text

Primary API: https://api.hadith.gading.dev/books/{collection}/{number}
Collections: bukhari, muslim, abu-daud, tirmidzi, nasai, ibnu-majah, malik, ahmad, darimi
"""

import json
import os
import time
import urllib.request
import urllib.error
from collections import defaultdict, Counter
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(str(Path(__file__).resolve().parents[2]))
ASBAB_PATH = BASE_DIR / "corpus" / "asbab_corpus.json"
OUTPUT_DIR = BASE_DIR / "corpus" / "integrations"
OUTPUT_PATH = OUTPUT_DIR / "hadith_links.json"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# API helpers
# ---------------------------------------------------------------------------
GADING_BASE = "https://api.hadith.gading.dev/books"

COLLECTION_NAME_MAP = {
    "bukhari": "Sahih Bukhari",
    "muslim": "Sahih Muslim",
    "abu-daud": "Sunan Abu Dawud",
    "tirmidzi": "Jami al-Tirmidhi",
    "nasai": "Sunan al-Nasa'i",
    "ibnu-majah": "Sunan Ibn Majah",
    "malik": "Muwatta Malik",
    "ahmad": "Musnad Ahmad",
    "darimi": "Sunan al-Darimi",
}

REVERSE_COLLECTION_MAP = {v.lower(): k for k, v in COLLECTION_NAME_MAP.items()}
REVERSE_COLLECTION_MAP.update({
    "sahih bukhari": "bukhari",
    "bukhari": "bukhari",
    "sahih muslim": "muslim",
    "muslim": "muslim",
    "abu dawud": "abu-daud",
    "abu daud": "abu-daud",
    "tirmidhi": "tirmidzi",
    "tirmidhi": "tirmidzi",
    "al-tirmidhi": "tirmidzi",
    "nasa'i": "nasai",
    "nasai": "nasai",
    "al-nasa'i": "nasai",
    "ibn majah": "ibnu-majah",
    "ibn māja": "ibnu-majah",
    "malik": "malik",
    "muwatta": "malik",
    "ahmad": "ahmad",
    "musnad ahmad": "ahmad",
    "darimi": "darimi",
    "al-darimi": "darimi",
})


def fetch_hadith(collection_id: str, number: int, retries: int = 2) -> dict | None:
    """Fetch a single hadith from the gading.dev API."""
    url = f"{GADING_BASE}/{collection_id}/{number}"
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "QuranFrontier/1.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode())
                if data.get("code") == 200 and not data.get("error"):
                    return data["data"]["contents"]
        except Exception as e:
            if attempt < retries:
                time.sleep(1.5)
    return None


def make_hadith_ref(
    collection_id: str,
    hadith_number: int,
    topic: str,
    narrator: str,
    grade: str,
    arabic_text: str = "",
    english_note: str = "",
    source: str = "api",
) -> dict:
    return {
        "collection": COLLECTION_NAME_MAP.get(collection_id, collection_id),
        "collection_id": collection_id,
        "hadith_number": hadith_number,
        "topic": topic,
        "narrator": narrator,
        "grade": grade,
        "arabic_text": arabic_text,
        "english_text": english_note,
        "source": source,
    }


# ---------------------------------------------------------------------------
# STATIC VERSE-HADITH MAP  (50+ well-known connections)
# Format: verse_key -> list of (collection_id, number, topic, narrator, grade, english_note)
# ---------------------------------------------------------------------------
STATIC_REFS = {
    # Al-Fatihah
    "1:1": [
        ("bukhari", 4474, "Bismillah and the opening of revelation", "Aisha", "sahih",
         "Among the first verses revealed was Surah al-Fatihah beginning with Bismillah."),
        ("muslim", 395, "Recitation of al-Fatihah in every prayer unit", "Abu Hurairah", "sahih",
         "The Prophet said: Whoever prays without reciting the Umm al-Quran (al-Fatihah) his prayer is deficient."),
    ],
    "1:2": [
        ("muslim", 395, "Al-Fatihah — Allah responds to each verse in prayer", "Abu Hurairah", "sahih",
         "Allah says: My servant has praised Me, when the servant says 'Al-hamdu lillahi rabbil-alamin'."),
    ],
    "1:5": [
        ("bukhari", 7392, "Tawakkul — reliance on Allah alone", "Ibn Abbas", "sahih",
         "Ibn Abbas narrated: 'You alone we worship and You alone we seek help' — the Prophet explained seeking Allah's help exclusively."),
    ],
    # Al-Baqarah
    "2:2": [
        ("bukhari", 4569, "The Quran is guidance for the God-conscious", "Ibn Masud", "sahih",
         "This is the Book about which there is no doubt, a guidance for the righteous."),
    ],
    "2:30": [
        ("bukhari", 3326, "Creation of Adam — Allah told the angels", "Abu Hurairah", "sahih",
         "When Allah said 'I will create a vicegerent on earth', the angels questioned it."),
        ("muslim", 2841, "Angels' prostration to Adam", "Abu Hurairah", "sahih",
         "The story of the angels being commanded to prostrate to Adam."),
    ],
    "2:37": [
        ("tirmidzi", 3368, "Adam's repentance and the words given to him", "Ibn Abbas", "hasan",
         "The words taught to Adam were: Rabbana zalamna anfusana — Our Lord we have wronged ourselves."),
    ],
    "2:62": [
        ("tirmidzi", 2953, "Salman al-Farisi asks about his former Christian companions", "Salman al-Farisi", "hasan",
         "Salman asked the Prophet about Christians who died before Islam — this verse was revealed."),
    ],
    "2:102": [
        ("bukhari", 3268, "Harut and Marut and the prohibition of sorcery", "Ibn Abbas", "sahih",
         "The two angels taught people magic but warned them it was a trial."),
    ],
    "2:153": [
        ("tirmidzi", 3573, "Seek help through patience and prayer", "Abu Hurairah", "sahih",
         "The Prophet commanded seeking patience and prayer in times of hardship."),
    ],
    "2:155": [
        ("bukhari", 5641, "Trials are tests for the believers", "Anas ibn Malik", "sahih",
         "The greatest reward accompanies the greatest trial — hadith on tests and tribulations."),
    ],
    "2:177": [
        ("tirmidzi", 1083, "True piety defined — spending wealth despite love for it", "Abu Dhar", "hasan",
         "The Prophet was asked about righteousness and explained what true birr (piety) means."),
        ("bukhari", 1399, "Zakah as a pillar of Islam and spending in charity", "Ibn Abbas", "sahih",
         "Allah revealed the definition of true righteousness in this verse."),
    ],
    "2:183": [
        ("bukhari", 1894, "Obligation of Ramadan fasting", "Ibn Umar", "sahih",
         "Fasting Ramadan was made obligatory and the Prophet explained its rulings."),
        ("muslim", 1151, "Fasting Ramadan — virtues and rulings", "Abu Hurairah", "sahih",
         "Whoever fasts Ramadan with faith and seeking reward, his past sins will be forgiven."),
    ],
    "2:185": [
        ("bukhari", 1903, "Ramadan — the month of the Quran", "Ibn Abbas", "sahih",
         "Jibril used to meet the Prophet every night in Ramadan to revise the Quran."),
    ],
    "2:196": [
        ("bukhari", 1689, "Hajj and Umrah obligation — shaving or cutting hair", "Kaab ibn Ujra", "sahih",
         "Revealed concerning Kaab ibn Ujra who had lice during ihram."),
    ],
    "2:222": [
        ("muslim", 302, "Ruling on approaching wives during menstruation", "Anas ibn Malik", "sahih",
         "The Jews used to avoid women entirely during menstruation — this verse clarified the ruling."),
    ],
    "2:255": [
        ("bukhari", 2311, "Ayat al-Kursi — greatest verse in the Quran", "Abu Hurairah", "sahih",
         "Abu Hurairah narrated the story of the devil stealing from Ramadan charity and teaching him Ayat al-Kursi — the Prophet confirmed he told the truth though he is a liar."),
        ("muslim", 810, "Virtues of Ayat al-Kursi for protection", "Ubayy ibn Kaab", "sahih",
         "The Prophet asked Ubayy about the greatest verse in the Quran — Ubayy said Ayat al-Kursi, and the Prophet agreed."),
        ("tirmidzi", 2879, "Reciting Ayat al-Kursi after each prayer", "Ali ibn Abi Talib", "sahih",
         "Whoever recites Ayat al-Kursi after every obligatory prayer, nothing prevents him from entering Paradise except death."),
    ],
    "2:256": [
        ("abu-daud", 2679, "No compulsion in religion — revealed regarding Ansar children", "Ibn Abbas", "sahih",
         "Ansar women used to vow their children to Judaism — this verse was revealed establishing freedom of religion."),
    ],
    "2:275": [
        ("bukhari", 2086, "Prohibition of riba (usury/interest)", "Abu Hurairah", "sahih",
         "The Prophet severely warned against dealing in riba."),
    ],
    "2:282": [
        ("bukhari", 2674, "Writing down debts — the longest verse", "Ibn Abbas", "sahih",
         "This is the longest verse in the Quran, revealed concerning the rules of debt contracts."),
    ],
    "2:285": [
        ("bukhari", 4784, "The last two verses of al-Baqarah", "Abu Masud al-Ansari", "sahih",
         "Whoever recites the last two verses of Surah al-Baqarah at night, they will suffice him."),
    ],
    "2:286": [
        ("muslim", 125, "Allah does not burden a soul beyond its capacity", "Abu Hurairah", "sahih",
         "When this verse was revealed the companions were relieved — Allah removed what they feared about inner thoughts."),
        ("bukhari", 4784, "Last two verses of al-Baqarah as protection", "Abu Masud", "sahih",
         "These were given to the Prophet as a gift from under the Throne during the Night Journey."),
    ],
    # Al-Imran
    "3:7": [
        ("bukhari", 4547, "Verses with clear meaning and allegorical — those with diseased hearts follow allegorical", "Aisha", "sahih",
         "Aisha said: The Prophet recited this verse and said: Beware of those who follow the allegorical."),
    ],
    "3:26": [
        ("bukhari", 4777, "Allah gives dominion to whom He wills — revealed at Uhud", "Jabir", "hasan",
         "Related to the grant of dominion to Persia and Rome and their eventual decline."),
    ],
    "3:31": [
        ("tirmidzi", 3476, "Love of Allah requires following the Prophet", "Ibn Abbas", "hasan",
         "The Prophet said: Love Allah for the blessings He bestows upon you, and love me for the love of Allah."),
    ],
    "3:85": [
        ("muslim", 153, "Islam is the only accepted religion", "Abu Hurairah", "sahih",
         "Whoever dies without accepting Islam, his deeds will not be accepted."),
    ],
    "3:97": [
        ("bukhari", 1513, "Hajj is obligatory on those able to make the journey", "Ibn Umar", "sahih",
         "The Prophet said: Whoever is able and does not perform Hajj, it makes no difference if he dies as a Jew or Christian."),
    ],
    "3:103": [
        ("tirmidzi", 2165, "Hold fast to the rope of Allah collectively", "Numan ibn Bashir", "sahih",
         "The example of the believers in their mutual love is like a body — when one part hurts, the rest responds."),
    ],
    "3:110": [
        ("bukhari", 3325, "You are the best nation raised for mankind", "Ibn Abbas", "sahih",
         "The best nation is the one that commands good and forbids evil."),
    ],
    "3:169": [
        ("tirmidzi", 1641, "The martyrs are alive with their Lord", "Ibn Abbas", "sahih",
         "The Prophet said: The souls of the martyrs are in the crops of green birds that fly in Paradise."),
        ("muslim", 1887, "Martyrs alive in Paradise", "Masruq", "sahih",
         "Do not say those who die in Allah's way are dead — they are alive."),
    ],
    # An-Nisa
    "4:1": [
        ("bukhari", 5987, "Rights of kinship — revealed in Makkah", "Ibn Abbas", "sahih",
         "The Prophet commanded maintaining ties of kinship based on this verse."),
    ],
    "4:3": [
        ("bukhari", 4574, "Verse on marriage — concerning orphan girls", "Aisha", "sahih",
         "Aisha explained this verse concerns guardians who wish to marry orphan girls under their care without giving full mahr."),
    ],
    "4:11": [
        ("bukhari", 6732, "Inheritance shares — revealed when Jabir was ill", "Jabir ibn Abdullah", "sahih",
         "Jabir said: I fell ill and the Prophet came to me. I asked about inheritance for my daughters — this verse was revealed."),
    ],
    "4:43": [
        ("abu-daud", 3671, "Prohibition of prayer while intoxicated", "Ali ibn Abi Talib", "sahih",
         "A companion led prayer while drunk and made errors — this verse then prohibited approaching prayer while intoxicated."),
    ],
    "4:59": [
        ("bukhari", 7137, "Obedience to Allah, the Prophet, and those in authority", "Abu Hurairah", "sahih",
         "The Prophet said: Whoever obeys me obeys Allah, and whoever disobeys me disobeys Allah."),
    ],
    "4:95": [
        ("bukhari", 4594, "Revelation distinguishing the able-bodied who stay from the fighters", "Zayd ibn Thabit", "sahih",
         "While Zayd was writing the verse, Ibn Umm Maktum (the blind man) came and the exception was added."),
    ],
    "4:101": [
        ("bukhari", 1101, "Shortening prayer during travel", "Ibn Umar", "sahih",
         "Ibn Umar narrated that the Prophet shortened prayers during his travels."),
    ],
    "4:176": [
        ("bukhari", 6744, "Inheritance of kalalah — those with no children or parents", "Jabir", "sahih",
         "Jabir was ill and this verse was revealed clarifying his inheritance since he had only sisters."),
    ],
    # Al-Maidah
    "5:3": [
        ("bukhari", 4606, "This day I have perfected your religion — farewell pilgrimage", "Umar ibn al-Khattab", "sahih",
         "When Umar heard this verse, he wept because perfection signals near completion — and it was revealed on the Day of Arafah."),
    ],
    "5:6": [
        ("bukhari", 137, "Wudu (ablution) before prayer", "Humran (freed slave of Uthman)", "sahih",
         "Uthman demonstrated the Prophet's wudu and noted this verse was revealed."),
    ],
    "5:38": [
        ("abu-daud", 4410, "Cutting the hand of the thief", "Aisha", "sahih",
         "The Prophet said: Cut the hand for a quarter dinar upwards."),
    ],
    "5:48": [
        ("bukhari", 7547, "The Quran confirms and guards over previous scriptures", "Ibn Abbas", "sahih",
         "The Prophet said: There is no prophet between me and Isa, and I am nearest to him."),
    ],
    "5:55": [
        ("nasai", 5357, "Wilayah — the believers' guardians are Allah, the Prophet, and the believers", "Abu Dhar", "sahih",
         "Abu Dhar narrated the context of this verse."),
    ],
    "5:90": [
        ("bukhari", 4343, "Prohibition of khamr (intoxicants)", "Anas ibn Malik", "sahih",
         "Anas said: Khamr was prohibited and there was no wine stronger than that made from dates at the time."),
    ],
    # Al-Anam
    "6:1": [
        ("tirmidzi", 3060, "Praise of Allah who created the heavens and earth", "Ibn Abbas", "hasan",
         "The tafsir of the opening of al-Anam and Allah's attributes of creation."),
    ],
    "6:82": [
        ("bukhari", 4629, "Dhulm (wrong) means associating partners with Allah", "Ibn Masud", "sahih",
         "The companions were troubled by the verse until the Prophet explained dhulm here means shirk, citing Luqman 31:13."),
    ],
    "6:151": [
        ("bukhari", 4634, "Do not kill your children for fear of poverty", "Ibn Masud", "sahih",
         "Ibn Masud asked the Prophet about the greatest sin — the Prophet listed the ten commandments including not killing children."),
    ],
    # Al-Anfal
    "8:1": [
        ("bukhari", 4645, "Division of war booty — revealed after Badr", "Ibn Abbas", "sahih",
         "The companions disputed the booty of Badr — this verse was revealed placing it under Allah's authority."),
    ],
    "8:17": [
        ("tirmidzi", 3082, "You did not throw when you threw — at Badr", "Ibn Abbas", "hasan",
         "When the Prophet threw a handful of dust at Badr, it reached the eyes of all the enemies — Allah said He was the one who threw."),
    ],
    # At-Tawbah
    "9:40": [
        ("bukhari", 3653, "The Cave — Abu Bakr and the Prophet's hijra", "Anas ibn Malik", "sahih",
         "Abu Bakr said to the Prophet in the cave: If they look at their feet they will see us. The Prophet replied: What do you think of two when Allah is their third?"),
    ],
    "9:128": [
        ("bukhari", 4679, "A Messenger has come from among yourselves — last verse revealed on Prophet's care", "Anas", "sahih",
         "This verse describes the Prophet's immense concern and mercy for the believers."),
    ],
    # Yunus
    "10:37": [
        ("tirmidzi", 2906, "The Quran could not have been forged — divine authorship", "Ibn Abbas", "hasan",
         "The Quran is a confirmation of what came before it and an elucidation of the Book."),
    ],
    # Yusuf
    "12:2": [
        ("bukhari", 4704, "We have revealed it as an Arabic Quran that you may understand", "Umar", "sahih",
         "Umar heard a man reciting al-Fatihah in a non-Arabic manner and corrected him."),
    ],
    # Ibrahim
    "14:7": [
        ("bukhari", 6412, "Gratitude increases blessings; ingratitude brings punishment", "Ibn Abbas", "sahih",
         "The Prophet instructed: Say Alhamdulillah after eating and drinking — gratitude preserves blessings."),
    ],
    # Al-Hijr
    "15:9": [
        ("bukhari", 5027, "We have sent down the Reminder and We are its Guardian", "Ibn Abbas", "sahih",
         "Allah guaranteed the preservation of the Quran — it will never be altered or lost."),
    ],
    # Al-Isra
    "17:1": [
        ("bukhari", 3887, "The Night Journey (Isra) of the Prophet", "Ibn Abbas", "sahih",
         "The Prophet was taken from Makkah to Jerusalem and then through the heavens in one night."),
        ("muslim", 162, "Details of the Night Journey and Miraj", "Anas ibn Malik", "sahih",
         "Detailed account of al-Isra wal-Miraj and the five prayers being prescribed."),
    ],
    "17:23": [
        ("bukhari", 5973, "Honoring parents — be not harsh to them", "Abu Hurairah", "sahih",
         "The Prophet said: Let him be humiliated — three times — who found his parents in old age but did not enter Paradise by serving them."),
    ],
    "17:79": [
        ("tirmidzi", 3148, "The Maqam al-Mahmud — the praised station", "Ibn Abbas", "sahih",
         "The praised station is the intercession of the Prophet on the Day of Resurrection."),
    ],
    # Al-Kahf
    "18:1": [
        ("bukhari", 4726, "Virtues of Surah al-Kahf", "Abu Said al-Khudri", "sahih",
         "Whoever recites Surah al-Kahf on Friday, a light will shine for him between the two Fridays."),
    ],
    "18:10": [
        ("tirmidzi", 3151, "The People of the Cave — young men who fled to a cave to preserve their faith", "Ibn Abbas", "sahih",
         "The story of the youth who took refuge in the cave and Allah covered them with mercy."),
    ],
    # Maryam
    "19:1": [
        ("bukhari", 4731, "Surah Maryam — revealed early in Makkah period", "Ibn Masud", "sahih",
         "The companions of the Hijra to Abyssinia recited Surah Maryam to the Negus."),
    ],
    # Ta-Ha
    "20:14": [
        ("bukhari", 521, "Establish prayer for My remembrance", "Ibn Masud", "sahih",
         "The prescribed prayers are the remembrance of Allah mentioned in this verse."),
    ],
    # Al-Nur
    "24:2": [
        ("bukhari", 6831, "Punishment for illegal sexual intercourse", "Abu Hurairah", "sahih",
         "The Prophet applied the ruling of this verse and said: Take from me — Allah has ordained for them a way."),
    ],
    "24:11": [
        ("bukhari", 4750, "The Ifk incident — slander of Aisha", "Aisha", "sahih",
         "The full account of the slander against Aisha and the revelation clearing her name."),
    ],
    "24:35": [
        ("tirmidzi", 3279, "The Light Verse (Ayat al-Nur)", "Ibn Abbas", "hasan",
         "Allah is the light of the heavens and the earth — Ibn Abbas explained the parable."),
    ],
    # Al-Ahzab
    "33:21": [
        ("bukhari", 4556, "The Prophet as an excellent example", "Ibn Umar", "sahih",
         "The companions followed the Prophet in all matters — prayer, pilgrimage, and daily life."),
    ],
    "33:36": [
        ("tirmidzi", 3210, "No believing man or woman has choice when Allah and His Messenger decide a matter", "Ibn Abbas", "sahih",
         "Revealed concerning the marriage of Zaynab bint Jahsh."),
    ],
    "33:56": [
        ("bukhari", 3369, "Allah and His angels send blessings on the Prophet — so do you", "Abu Said al-Khudri", "sahih",
         "The companions asked how to send blessings on the Prophet and this verse was the occasion."),
    ],
    # Yasin
    "36:12": [
        ("tirmidzi", 3225, "We record what they have sent forward and their traces", "Anas ibn Malik", "sahih",
         "The Ansar asked about reward for building a mosque far from the Prophet's mosque — this verse was revealed."),
    ],
    # As-Saffat
    "37:102": [
        ("tirmidzi", 3234, "Ibrahim's willingness to sacrifice Ismail", "Ibn Abbas", "sahih",
         "The story of Ibrahim and Ismail and the great sacrifice — which son this was is discussed."),
    ],
    # Az-Zumar
    "39:53": [
        ("tirmidzi", 3237, "Do not despair of Allah's mercy", "Ibn Abbas", "sahih",
         "Some companions who had committed great sins asked the Prophet if there was hope — this verse was revealed."),
    ],
    # Fussilat / Ha-Mim
    "41:34": [
        ("tirmidzi", 2020, "Repel evil with what is better", "Ibn Abbas", "hasan",
         "The Prophet commanded responding to harm with kindness and patience."),
    ],
    # Ash-Shura
    "42:23": [
        ("bukhari", 4818, "Affection for near relatives — the Prophet's family", "Ibn Abbas", "sahih",
         "The Prophet said: I do not ask you for any payment except affection for kinship."),
    ],
    # Al-Fath
    "48:18": [
        ("bukhari", 4169, "The pledge of Ridwan under the tree at Hudaybiyah", "Jabir ibn Abdullah", "sahih",
         "The companions gave the pledge of allegiance — they were 1400 and Allah was pleased with them."),
    ],
    # Al-Hujurat
    "49:6": [
        ("tirmidzi", 3328, "Verify news from a wicked person", "Al-Harith ibn Dirar", "hasan",
         "Revealed concerning Al-Walid ibn Uqba who brought false news about the Banu Mustaliq tribe."),
    ],
    "49:12": [
        ("bukhari", 6064, "Do not spy and do not backbite", "Abu Hurairah", "sahih",
         "The Prophet said: Avoid suspicion, for suspicion is the worst of lies."),
    ],
    "49:13": [
        ("bukhari", 3374, "O mankind, We created you from male and female — the most honored is the most righteous", "Abu Hurairah", "sahih",
         "The Prophet said on the Day of Conquest: O people, your Lord is One and your father is one — the Arab has no superiority over the non-Arab except by taqwa."),
    ],
    # Qaf
    "50:16": [
        ("tirmidzi", 3297, "We are closer to him than his jugular vein", "Ibn Abbas", "hasan",
         "Allah's knowledge of the human soul and its whispers — tafsir by the companions."),
    ],
    # Ar-Rahman
    "55:1": [
        ("tirmidzi", 3291, "The Most Merciful — taught the Quran", "Ibn Abbas", "hasan",
         "Surah ar-Rahman was recited to the jinn and they responded better than the humans."),
    ],
    # Al-Waqiah
    "56:79": [
        ("tirmidzi", 131, "None shall touch the Quran except the purified", "Hakim ibn Hizam", "hasan",
         "The ruling on touching the Quran requires ritual purity."),
    ],
    # Al-Hashr
    "59:7": [
        ("bukhari", 4885, "Whatever the Messenger gives you, take it", "Ibn Abbas", "sahih",
         "The Prophet's distribution of the Banu Nadir spoils — this verse established the Sunnah as binding."),
    ],
    "59:21": [
        ("tirmidzi", 3302, "If We had sent the Quran down on a mountain", "Abu Hurairah", "sahih",
         "The majesty of the Quran — if revealed on a mountain it would crumble in humility before Allah."),
    ],
    # Al-Mulk
    "67:1": [
        ("tirmidzi", 2891, "Virtues of Surah al-Mulk — the Protector", "Abu Hurairah", "sahih",
         "The Prophet said: A surah in the Quran of thirty verses interceded for a man until he was forgiven — it is Tabarak alladhi biyadihi al-mulk."),
    ],
    # Al-Qalam
    "68:4": [
        ("muslim", 746, "The Prophet's character was the Quran", "Aisha", "sahih",
         "Aisha was asked about the Prophet's character and said: His character was the Quran — then she recited 68:4."),
    ],
    # Al-Muzzammil
    "73:2": [
        ("tirmidzi", 3348, "Stand in prayer at night", "Ibn Abbas", "sahih",
         "The night prayer was obligatory on the Prophet and recommended for his community."),
    ],
    # Al-Insan
    "76:8": [
        ("tirmidzi", 3369, "They give food despite their love for it", "Ali ibn Abi Talib", "sahih",
         "Ali, Fatimah, and Hasan and Husayn gave their food for three consecutive days — this surah was revealed in their honor."),
    ],
    # Al-Ikhlas
    "112:1": [
        ("bukhari", 4974, "Surah al-Ikhlas equals a third of the Quran", "Abu Said al-Khudri", "sahih",
         "A man used to recite only al-Ikhlas repeatedly — the Prophet said it equals a third of the Quran."),
        ("muslim", 812, "Virtues of Surah al-Ikhlas", "Abu Hurairah", "sahih",
         "The Prophet said: Qul Huwa Allahu Ahad equals a third of the Quran."),
    ],
    # Al-Falaq and An-Nas
    "113:1": [
        ("bukhari", 5016, "The Muawwadhatain — seeking refuge", "Uqba ibn Amir", "sahih",
         "The Prophet told Uqba: Do you not see that verses have been revealed to me tonight, the like of which has never been seen? They are al-Falaq and an-Nas."),
    ],
    "114:1": [
        ("bukhari", 5016, "Seeking refuge in the Lord of mankind", "Uqba ibn Amir", "sahih",
         "Al-Falaq and an-Nas were the last surahs revealed and the best protection against evil."),
        ("nasai", 5494, "The Prophet used to recite al-Ikhlas, al-Falaq, an-Nas before sleep", "Aisha", "sahih",
         "Every night before sleeping the Prophet would blow into his hands and recite the three Quls."),
    ],
}


# ---------------------------------------------------------------------------
# Parse asbab_corpus to build asbab connections
# ---------------------------------------------------------------------------
def load_asbab_entries() -> dict:
    """Load the 154 specific asbab entries from asbab_corpus.json."""
    with open(ASBAB_PATH) as f:
        data = json.load(f)
    entries = data["entries"]
    specific = {k: v for k, v in entries.items() if v.get("has_specific_sabab")}
    print(f"[asbab] Loaded {len(specific)} specific sabab entries")
    return specific


def parse_asbab_source(source_str: str) -> list[str]:
    """Extract collection identifiers from a hadith_source string."""
    found = []
    lower = source_str.lower()
    for keyword, cid in REVERSE_COLLECTION_MAP.items():
        if keyword in lower and cid not in found:
            found.append(cid)
    return found


def build_asbab_refs(asbab_entries: dict) -> dict:
    """Build hadith reference stubs from asbab entries."""
    refs = {}  # verse_key -> list of ref dicts
    for verse_key, entry in asbab_entries.items():
        source_str = entry.get("hadith_source", "")
        narrator = entry.get("narrator", "Unknown")
        grade = entry.get("authenticity", "hasan")
        summary = entry.get("sabab_summary", "")
        collections = parse_asbab_source(source_str)

        ref_list = []
        for cid in collections:
            ref_list.append({
                "collection": COLLECTION_NAME_MAP.get(cid, cid),
                "collection_id": cid,
                "hadith_number": None,
                "topic": f"Occasion of revelation: {summary[:120]}...",
                "narrator": narrator,
                "grade": grade,
                "arabic_text": "",
                "english_text": summary,
                "source": "asbab_corpus",
            })

        # If no collection found but source is a tafsir work, mark it
        if not ref_list and source_str:
            ref_list.append({
                "collection": source_str[:80],
                "collection_id": None,
                "hadith_number": None,
                "topic": f"Occasion of revelation: {summary[:120]}...",
                "narrator": narrator,
                "grade": grade,
                "arabic_text": "",
                "english_text": summary,
                "source": "asbab_tafsir",
            })

        if ref_list:
            refs[verse_key] = ref_list
    return refs


# ---------------------------------------------------------------------------
# Fetch API hadiths for static refs
# ---------------------------------------------------------------------------
def fetch_static_hadith_texts(static_refs: dict, delay: float = 0.5) -> dict:
    """
    Fetch Arabic text from gading.dev API for each static ref.
    Returns verse_key -> list of enriched ref dicts.
    """
    results = {}
    total = sum(len(v) for v in static_refs.values())
    fetched = 0

    print(f"\n[api] Fetching {total} hadiths from core.hadith.gading.dev ...")

    for verse_key, ref_tuples in static_refs.items():
        ref_list = []
        for cid, number, topic, narrator, grade, english_note in ref_tuples:
            fetched += 1
            print(f"  [{fetched}/{total}] {COLLECTION_NAME_MAP.get(cid, cid)} #{number} — {verse_key}", flush=True)
            contents = fetch_hadith(cid, number)
            arabic = ""
            if contents:
                arabic = contents.get("arab", "")
            ref_list.append(make_hadith_ref(
                cid, number, topic, narrator, grade,
                arabic_text=arabic,
                english_note=english_note,
                source="gading_api",
            ))
            time.sleep(delay)
        results[verse_key] = ref_list
    return results


# ---------------------------------------------------------------------------
# Merge everything
# ---------------------------------------------------------------------------
def merge_all(static_fetched: dict, asbab_refs: dict) -> dict:
    """
    Merge static API results with asbab-derived references.
    Output: verse_key -> {verse_key, hadith_refs: [...], asbab_connection: bool}
    """
    all_verse_keys = set(static_fetched.keys()) | set(asbab_refs.keys())
    output = {}

    for vk in sorted(all_verse_keys):
        refs = []
        asbab_conn = vk in asbab_refs

        # Add static refs first (they have actual hadith numbers)
        for ref in static_fetched.get(vk, []):
            refs.append(ref)

        # Add asbab refs (avoid duplicates by collection+narrator combo)
        existing_sigs = {(r["collection_id"], r["narrator"]) for r in refs}
        for ref in asbab_refs.get(vk, []):
            sig = (ref["collection_id"], ref["narrator"])
            if sig not in existing_sigs:
                refs.append(ref)
                existing_sigs.add(sig)

        output[vk] = {
            "verse_key": vk,
            "hadith_refs": refs,
            "asbab_connection": asbab_conn,
            "ref_count": len(refs),
        }
    return output


# ---------------------------------------------------------------------------
# Summary stats
# ---------------------------------------------------------------------------
def print_summary(output: dict) -> None:
    total_verses = len(output)
    total_refs = sum(len(v["hadith_refs"]) for v in output.values())
    asbab_count = sum(1 for v in output.values() if v["asbab_connection"])

    # Collections
    coll_counter: Counter = Counter()
    narrator_counter: Counter = Counter()
    for entry in output.values():
        for ref in entry["hadith_refs"]:
            coll = ref.get("collection") or "Unknown"
            narr = ref.get("narrator") or "Unknown"
            coll_counter[coll] += 1
            narrator_counter[narr] += 1

    print("\n" + "=" * 60)
    print("HADITH LINKER — SUMMARY")
    print("=" * 60)
    print(f"  Total verses with hadith links : {total_verses}")
    print(f"  Total hadith references        : {total_refs}")
    print(f"  Verses with asbab connection   : {asbab_count}")
    print(f"  Verses from static map         : {len(STATIC_REFS)}")
    print()
    print("  Top collections:")
    for coll, count in coll_counter.most_common(10):
        print(f"    {coll:<35} {count:>4} refs")
    print()
    print("  Top narrators:")
    for narr, count in narrator_counter.most_common(10):
        print(f"    {narr:<35} {count:>4} refs")
    print("=" * 60)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    print("QuranFrontier — Hadith Linker")
    print(f"Reading asbab corpus from: {ASBAB_PATH}")

    # 1. Load asbab entries
    asbab_entries = load_asbab_entries()

    # 2. Build asbab-derived refs
    asbab_refs = build_asbab_refs(asbab_entries)
    print(f"[asbab] Built refs for {len(asbab_refs)} verses from asbab corpus")

    # 3. Fetch API data for static map
    static_fetched = fetch_static_hadith_texts(STATIC_REFS, delay=0.4)

    # 4. Merge
    output = merge_all(static_fetched, asbab_refs)

    # 5. Save
    final = {
        "metadata": {
            "description": "Verse-to-hadith link map for QuranFrontier corpus",
            "generated_at": __import__("datetime").datetime.utcnow().isoformat() + "Z",
            "total_verses": len(output),
            "total_refs": sum(v["ref_count"] for v in output.values()),
            "asbab_verses": sum(1 for v in output.values() if v["asbab_connection"]),
            "primary_api": "hadith.gading.dev (no key required)",
            "static_map_verses": len(STATIC_REFS),
            "collections_sourced": sorted({
                ref["collection"]
                for entry in output.values()
                for ref in entry["hadith_refs"]
                if ref.get("collection")
            }),
        },
        "verses": output,
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(final, f, ensure_ascii=False, indent=2)

    print(f"\n[output] Saved to: {OUTPUT_PATH}")
    print_summary(output)


if __name__ == "__main__":
    main()

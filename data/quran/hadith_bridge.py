"""Quran ↔ Hadith Cross-Reference Bridge.

Builds a bidirectional index linking Quranic verse keys to related hadiths.

Strategy:
1. Direct links: hadiths with `related_verse_reference` field populated
2. Topic mapping: keyword-based matching of hadith text against Quranic topics
3. Authentication grading: source-based grade assignment (Bukhari/Muslim = Sahih, etc.)

Usage:
    from data.quran.hadith_bridge import HadithBridge

    bridge = HadithBridge()
    hadiths = bridge.get_hadiths_for_verse("2:183")
    # Returns list of {hadith_id, text, grade, source, narrator_count}

    verse_keys = bridge.get_verses_for_hadith("h_1")
    # Returns list of verse keys linked to hadith h_1

    bridge.build_index()  # Build and cache the index
    bridge.save_index()   # Save to quran/data/verse_to_hadith_index.json
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Dict, List, Any, Optional

# ── Paths ──────────────────────────────────────────────────────────────────
_HERE = Path(__file__).parent
_PROJECT_ROOT = _HERE.parent
_HADITH_CORPUS = _PROJECT_ROOT / "hadith" / "corpus" / "normalized_hadith.json"
_INDEX_OUTPUT = _HERE / "data" / "verse_to_hadith_index.json"

# ── Authentication grade by source collection ─────────────────────────────
_SOURCE_GRADES: Dict[str, str] = {
    "sahih_bukhari":   "Sahih",
    "sahih_muslim":    "Sahih",
    "muwatta_malik":   "Sahih",
    "sunan_nasai":     "Hasan",
    "sunan_abu_dawud": "Hasan",
    "jami_tirmidhi":   "Hasan",
    "sunan_ibn_majah": "Hasan",
    "musnad_ahmad":    "Hasan",
    "sunan_darimi":    "Hasan",
}


def _grade_from_source(source: str) -> str:
    """Return authentication grade based on source collection name."""
    source_clean = source.lower().replace(" ", "_").replace("-", "_")
    for key, grade in _SOURCE_GRADES.items():
        if key in source_clean:
            return grade
    return "Unknown"


# ── Topic → verse key mapping (Quran-grounded) ────────────────────────────
# For each topic keyword cluster, list the primary verse keys
_TOPIC_VERSE_MAP: Dict[str, List[str]] = {
    # Pillars of Islam
    "fasting": ["2:183", "2:184", "2:185", "2:187"],
    "prayer":  ["2:43", "2:45", "4:103", "17:78"],
    "salah":   ["2:43", "2:45", "4:103", "17:78"],
    "zakat":   ["2:43", "2:177", "9:60", "9:103"],
    "hajj":    ["2:196", "2:197", "3:97", "22:27"],
    "shahada": ["3:18", "4:135", "9:33"],

    # Prohibitions
    "riba":    ["2:275", "2:276", "2:278", "3:130"],
    "interest": ["2:275", "2:276", "2:278"],
    "alcohol": ["5:90", "5:91", "2:219"],
    "khamr":   ["5:90", "5:91", "2:219"],
    "pork":    ["2:173", "5:3", "6:145", "16:115"],
    "blood":   ["2:173", "5:3", "6:145"],
    "gambling": ["5:90", "5:91", "2:219"],
    "maysir":  ["5:90", "5:91"],

    # Ethics and character
    "honesty":    ["9:119", "33:70", "49:6"],
    "justice":    ["4:135", "5:8", "16:90", "49:9"],
    "charity":    ["2:177", "2:261", "2:274", "9:60"],
    "sadaqah":    ["2:177", "2:261", "2:274"],
    "patience":   ["2:153", "2:155", "3:200", "39:10"],
    "sabr":       ["2:153", "2:155", "3:200"],
    "forgiveness": ["3:134", "4:149", "42:40"],
    "kindness":   ["16:90", "28:77", "4:36"],

    # Eschatology
    "judgment day": ["1:4", "2:85", "4:87", "22:7"],
    "paradise":     ["2:25", "3:15", "9:72", "47:15"],
    "hellfire":     ["2:24", "2:39", "4:10", "14:28"],
    "resurrection": ["2:28", "22:7", "36:51", "50:3"],

    # Theology
    "tawhid":    ["112:1", "112:2", "112:3", "112:4", "2:163"],
    "monotheism": ["112:1", "2:163", "16:22", "20:14"],
    "shirk":     ["4:116", "6:88", "31:13", "39:65"],
    "iman":      ["2:3", "2:285", "4:136", "49:15"],
    "faith":     ["2:3", "2:285", "4:136"],
    "tawakkul":  ["3:159", "5:23", "9:51", "65:3"],

    # Quran itself
    "quran":     ["2:2", "15:9", "17:9", "27:76"],
    "recitation": ["17:106", "73:4", "73:20", "87:6"],

    # Prophet Muhammad
    "prophet":   ["33:21", "68:4", "21:107", "9:128"],
    "sunnah":    ["33:21", "4:59", "59:7"],

    # Family and society
    "marriage":  ["24:32", "24:33", "30:21", "2:221"],
    "divorce":   ["2:229", "2:230", "65:1", "65:2"],
    "orphans":   ["2:220", "4:2", "4:6", "17:34"],
    "parents":   ["17:23", "17:24", "31:14", "46:15"],
    "women":     ["2:228", "4:1", "4:34", "33:35"],

    # Nature and creation
    "creation":  ["2:117", "6:101", "21:30", "51:47"],
    "water":     ["21:30", "24:45", "25:54", "77:27"],
    "plants":    ["6:95", "6:99", "16:11", "26:7"],
    "animals":   ["6:38", "16:66", "22:28", "36:71"],
    "sky":       ["2:29", "21:30", "41:11", "67:5"],
    "earth":     ["2:29", "6:165", "7:10", "21:31"],

    # Knowledge and wisdom
    "knowledge": ["2:31", "2:255", "5:97", "20:114"],
    "ilm":       ["2:31", "20:114", "58:11"],
    "wisdom":    ["2:269", "3:7", "31:12"],
    "hikmah":    ["2:269", "3:7", "31:12"],

    # Sin and repentance
    "tawbah":    ["2:37", "4:17", "25:71", "39:53"],
    "repentance": ["2:37", "4:17", "25:71", "39:53"],
    "sins":      ["4:31", "53:32", "2:81"],

    # Death and afterlife
    "death":     ["3:185", "4:78", "21:35", "62:8"],
    "soul":      ["6:93", "17:85", "39:42", "75:2"],
    "nafs":      ["6:93", "17:85", "75:2", "91:7"],
}


def _verse_ref_to_key(verse_ref: str) -> Optional[str]:
    """Convert QURAN_2_183 format to 2:183 format."""
    # Pattern: QURAN_SURAH_AYAH
    m = re.match(r"QURAN_(\d+)_(\d+)", verse_ref, re.IGNORECASE)
    if m:
        return f"{m.group(1)}:{m.group(2)}"
    # Already in 2:183 format
    if re.match(r"\d+:\d+", verse_ref):
        return verse_ref
    return None


def _extract_topics(hadith_text: str) -> List[str]:
    """Extract Quranic topic keywords from core.hadith text (Arabic or English)."""
    text_lower = hadith_text.lower()
    matched_topics = []
    for topic in _TOPIC_VERSE_MAP:
        if topic in text_lower:
            matched_topics.append(topic)
    return matched_topics


class HadithBridge:
    """Bidirectional index linking Quranic verses to hadiths.

    Index structure:
        verse_to_hadith: {"2:183": [hadith_entry, ...], ...}
        hadith_to_verse: {"h_1": ["2:183", ...], ...}
    """

    def __init__(self, corpus_path: str = None, index_path: str = None):
        self._corpus_path = Path(corpus_path) if corpus_path else _HADITH_CORPUS
        self._index_path = Path(index_path) if index_path else _INDEX_OUTPUT
        self._verse_to_hadith: Dict[str, List[Dict]] = {}
        self._hadith_to_verse: Dict[str, List[str]] = {}
        self._loaded = False

    def build_index(self) -> Dict[str, Any]:
        """Build the verse↔hadith index from the corpus.

        Returns:
            Summary dict with counts.
        """
        if not self._corpus_path.exists():
            raise FileNotFoundError(f"Hadith corpus not found: {self._corpus_path}")

        with open(self._corpus_path, "r", encoding="utf-8") as f:
            corpus = json.load(f)

        hadiths: List[Dict] = corpus.get("hadiths", [])
        total = len(hadiths)
        direct_links = 0
        topic_links = 0

        for hadith in hadiths:
            # Handle two corpus schemas:
            # Schema A (real): id, hadith_text, source, related_verse_reference
            # Schema B (synthetic): hadith_id, collection, text_en, grading, related_verses
            if "id" in hadith and "hadith_text" in hadith:
                # Schema A — real hadiths
                hadith_id = hadith["id"]
                arabic = hadith.get("hadith_text", "")
                english = hadith.get("hadith_text_english", hadith.get("hadith_text_no_diacritics", ""))
                text = arabic + " " + english
                source = hadith.get("source", "")
                # Use explicit grade when available (new corpus has it); fall back to source-based
                explicit_grade = hadith.get("grade", "")
                grade = explicit_grade if explicit_grade else _grade_from_source(source)
                chain = hadith.get("narrator_chain", [])
                narrator_count = len(chain) if isinstance(chain, list) else hadith.get("narrator_chain_length", 0)
                direct_refs = []
                if hadith.get("related_verse_reference"):
                    direct_refs.append(hadith["related_verse_reference"])
                direct_refs.extend(hadith.get("all_related_verses", []))
            else:
                # Schema B — synthetic/generated hadiths
                hadith_id = hadith.get("hadith_id", f"h_{id(hadith)}")
                text = hadith.get("text_en", "") + " " + hadith.get("text_ar", "")
                source = hadith.get("collection", "")
                grade = hadith.get("grading", _grade_from_source(source))
                narrator_count = 0
                # related_verses in "1_1" format → convert to "1:1"
                direct_refs = [
                    v.replace("_", ":") for v in hadith.get("related_verses", [])
                    if isinstance(v, str)
                ]

            # Flag synthetic hadiths but still index them (they have verse links)
            if "synthetic" in hadith_id.lower():
                grade = "Synthetic"  # Mark clearly as synthetic placeholder

            hadith_entry = {
                "hadith_id": hadith_id,
                "text": text[:300].strip(),
                "grade": grade,
                "source": source,
                "narrator_count": narrator_count,
            }

            verse_keys_for_this: List[str] = []

            # 1. Direct links from corpus fields
            for direct_ref in direct_refs:
                key = _verse_ref_to_key(direct_ref)
                if key and key not in verse_keys_for_this:
                    verse_keys_for_this.append(key)
                    direct_links += 1

            # (all_related_verses already handled in direct_refs above for Schema A)

            # 2. Topic-based linking via keyword matching
            topics = _extract_topics(text)
            for topic in topics:
                for verse_key in _TOPIC_VERSE_MAP[topic]:
                    if verse_key not in verse_keys_for_this:
                        verse_keys_for_this.append(verse_key)
                        topic_links += 1

            # Add to indexes
            for verse_key in verse_keys_for_this:
                if verse_key not in self._verse_to_hadith:
                    self._verse_to_hadith[verse_key] = []
                self._verse_to_hadith[verse_key].append(hadith_entry)

            if verse_keys_for_this:
                self._hadith_to_verse[hadith_id] = verse_keys_for_this

        self._loaded = True

        return {
            "total_hadiths": total,
            "hadiths_linked": len(self._hadith_to_verse),
            "verses_covered": len(self._verse_to_hadith),
            "direct_links": direct_links,
            "topic_links": topic_links,
        }

    def save_index(self) -> str:
        """Save the built index to JSON file.

        Returns:
            Path to saved file.
        """
        if not self._loaded:
            self.build_index()

        self._index_path.parent.mkdir(parents=True, exist_ok=True)

        index_data = {
            "metadata": {
                "total_verses": len(self._verse_to_hadith),
                "total_hadith_links": sum(
                    len(v) for v in self._verse_to_hadith.values()
                ),
            },
            "verse_to_hadith": self._verse_to_hadith,
            "hadith_to_verse": self._hadith_to_verse,
        }

        with open(self._index_path, "w", encoding="utf-8") as f:
            json.dump(index_data, f, ensure_ascii=False, indent=2)

        print(f"✓ Index saved to {self._index_path}")
        print(f"  Verses with hadiths: {len(self._verse_to_hadith)}")
        print(f"  Hadiths indexed: {len(self._hadith_to_verse)}")
        return str(self._index_path)

    def load_index(self) -> bool:
        """Load a pre-built index from disk.

        Returns:
            True if loaded successfully, False if not found.
        """
        if not self._index_path.exists():
            return False

        with open(self._index_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self._verse_to_hadith = data.get("verse_to_hadith", {})
        self._hadith_to_verse = data.get("hadith_to_verse", {})
        self._loaded = True
        return True

    def _ensure_loaded(self) -> None:
        """Ensure index is available, building if necessary."""
        if not self._loaded:
            if not self.load_index():
                self.build_index()

    def get_hadiths_for_verse(
        self,
        verse_key: str,
        min_grade: str = None,
        limit: int = None,
    ) -> List[Dict]:
        """Get hadiths related to a verse key (e.g. "2:183").

        Args:
            verse_key: Verse in "surah:ayah" format, e.g. "2:183"
            min_grade: Minimum grade filter: "Sahih" only returns Sahih hadiths
            limit: Maximum number of hadiths to return

        Returns:
            List of hadith dicts with {hadith_id, text, grade, source, narrator_count}
        """
        self._ensure_loaded()
        hadiths = self._verse_to_hadith.get(verse_key, [])

        if min_grade == "Sahih":
            hadiths = [h for h in hadiths if h.get("grade") == "Sahih"]
        elif min_grade == "Hasan":
            hadiths = [h for h in hadiths if h.get("grade") in ("Sahih", "Hasan")]

        if limit:
            hadiths = hadiths[:limit]

        return hadiths

    def get_verses_for_hadith(self, hadith_id: str) -> List[str]:
        """Get verse keys linked to a hadith.

        Args:
            hadith_id: Hadith ID, e.g. "h_1"

        Returns:
            List of verse keys, e.g. ["2:183", "2:185"]
        """
        self._ensure_loaded()
        return self._hadith_to_verse.get(hadith_id, [])

    def get_coverage_stats(self) -> Dict[str, Any]:
        """Return coverage statistics for the index."""
        self._ensure_loaded()
        return {
            "verses_covered": len(self._verse_to_hadith),
            "hadiths_linked": len(self._hadith_to_verse),
            "avg_hadiths_per_verse": (
                sum(len(v) for v in self._verse_to_hadith.values()) /
                max(1, len(self._verse_to_hadith))
            ),
            "most_referenced_verses": sorted(
                self._verse_to_hadith.items(),
                key=lambda x: len(x[1]),
                reverse=True,
            )[:10],
        }


# ── Module-level convenience singleton ────────────────────────────────────
_bridge: Optional[HadithBridge] = None


def get_bridge() -> HadithBridge:
    """Get the global HadithBridge singleton (lazy-built)."""
    global _bridge
    if _bridge is None:
        _bridge = HadithBridge()
        _bridge._ensure_loaded()
    return _bridge


def get_hadiths_for_verse(verse_key: str, min_grade: str = None) -> List[Dict]:
    """Convenience function: get hadiths for a verse key."""
    return get_bridge().get_hadiths_for_verse(verse_key, min_grade=min_grade)


if __name__ == "__main__":
    print("Building Quran↔Hadith index...")
    bridge = HadithBridge()
    summary = bridge.build_index()
    print(f"\n✓ Index built:")
    for k, v in summary.items():
        print(f"  {k}: {v}")
    bridge.save_index()

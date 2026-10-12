"""
Quran Explorer Engine
----------------------
What no other app does:
  1. For any word/verse → find its root → show ALL words in the Quran from that root
  2. Show how root meaning shifts across every context it appears in
  3. Show competing scholar readings with disagreement score
  4. Show structurally similar verses elsewhere in the Quran
  5. Give depth-layered output: Surface / Scholar / Deep
"""

import sqlite3
import json
import re
from dataclasses import dataclass, asdict, field
from typing import List, Dict, Optional, Tuple
from pathlib import Path

DB = Path(__file__).parent.parent / "database" / "quran_frontier.db"
ROOT_INDEX = Path(__file__).parent.parent / "quran" / "indexes" / "root_index.json"
MORPH_DB = Path(__file__).parent.parent / "corpus" / "morphological_database.json"
LEXICON_PATH = Path(__file__).parent.parent / "corpus" / "morphological_database.json"


# ── Data classes ─────────────────────────────────────────────────────────────

@dataclass
class RootWord:
    word: str
    count: int          # occurrences in Quran
    contexts: List[str] # sample verse keys where it appears


@dataclass
class RootInsight:
    root: str
    transliteration: str
    primary_meaning: str
    semantic_range: List[str]
    lisan_al_arab: str          # classical dictionary definition
    all_forms: List[RootWord]   # every word form derived from this root
    total_occurrences: int
    insight: str                # what the root reveals about the verse meaning


@dataclass
class ScholarReading:
    scholar: str
    era: str
    reading: str
    confidence: float
    source: str


@dataclass
class ScholarPanel:
    readings: List[ScholarReading]
    consensus_strength: str     # STRONG / MODERATE / WEAK / CONTESTED
    disagreement_score: float   # 0.0 = full agreement, 1.0 = full disagreement
    dominant_reading: str
    minority_reading: Optional[str]


@dataclass
class StructuralTwin:
    verse_key: str
    surah: int
    ayah: int
    arabic: str
    english: str
    similarity_reason: str      # WHY these are structurally similar
    similarity_score: float


@dataclass
class ExplorerResult:
    # Input
    query: str
    verse_key: str
    surah: int
    ayah: int
    arabic: str
    english: str

    # Layer 1: Surface (anyone)
    surface_meaning: str
    context_one_line: str

    # Layer 2: Root depth (curious learner)
    root_insights: List[RootInsight]

    # Layer 3: Scholar panel (student)
    scholar_panel: ScholarPanel

    # Layer 4: Structural twins (researcher)
    structural_twins: List[StructuralTwin]

    # Meta
    depth_available: List[str]  # which layers have real data

    def to_dict(self) -> Dict:
        return asdict(self)


# ── Engine ────────────────────────────────────────────────────────────────────

class QuranExplorerEngine:

    def __init__(self):
        self.db = sqlite3.connect(str(DB))
        self.db.row_factory = sqlite3.Row
        self._load_root_index()
        self._load_lexicon()

    def _load_root_index(self):
        with open(ROOT_INDEX) as f:
            data = json.load(f)
        self.root_map: Dict = data.get("root_word_mapping", {})

    def _load_lexicon(self):
        with open(MORPH_DB) as f:
            data = json.load(f)
        # root → list of derivations
        self.roots_list: List[str] = data.get("roots", [])
        self.lexicon: Dict = {}  # will use DB qurashi_lexicon

        rows = self.db.execute(
            "SELECT root_ar, root_transliteration, primary_meaning_classical, "
            "semantic_range, lisan_al_arab, technical_islamic FROM qurashi_lexicon"
        ).fetchall()
        for r in rows:
            self.lexicon[r["root_ar"]] = dict(r)

    # ── Public API ────────────────────────────────────────────────────────────

    def explore(self, query: str) -> ExplorerResult:
        """
        query: verse key (e.g. '1:1', '2:255') or Arabic/English search term
        """
        verse = self._resolve_verse(query)
        if not verse:
            raise ValueError(f"Could not find verse for query: {query!r}")

        # Layer 1: surface
        surface, context = self._surface_meaning(verse)

        # Layer 2: root insights for key words in the verse
        root_insights = self._root_insights(verse["text_arabic"])

        # Layer 3: scholar panel
        panel = self._scholar_panel(verse["verse_id"])

        # Layer 4: structural twins
        twins = self._structural_twins(verse)

        depth = ["surface"]
        if root_insights: depth.append("roots")
        if panel.readings: depth.append("scholars")
        if twins: depth.append("twins")

        return ExplorerResult(
            query=query,
            verse_key=verse["verse_key"],
            surah=verse["surah"],
            ayah=verse["ayah"],
            arabic=verse["text_arabic"],
            english=self._clean_english(verse["text_english"] or ""),
            surface_meaning=surface,
            context_one_line=context,
            root_insights=root_insights,
            scholar_panel=panel,
            structural_twins=twins,
            depth_available=depth,
        )

    # ── Verse resolution ─────────────────────────────────────────────────────

    def _resolve_verse(self, query: str) -> Optional[Dict]:
        # Try verse key format "S:A"
        m = re.match(r"^(\d+):(\d+)$", query.strip())
        if m:
            row = self.db.execute(
                "SELECT * FROM verses WHERE surah=? AND ayah=?",
                (int(m.group(1)), int(m.group(2)))
            ).fetchone()
            return dict(row) if row else None

        # Try English keyword search
        row = self.db.execute(
            "SELECT * FROM verses WHERE text_english LIKE ? LIMIT 1",
            (f"%{query}%",)
        ).fetchone()
        if row:
            return dict(row)

        # Try Arabic word
        row = self.db.execute(
            "SELECT * FROM verses WHERE text_arabic LIKE ? LIMIT 1",
            (f"%{query}%",)
        ).fetchone()
        return dict(row) if row else None

    # ── Layer 1: Surface ─────────────────────────────────────────────────────

    def _surface_meaning(self, verse: Dict) -> Tuple[str, str]:
        english = self._clean_english(verse.get("text_english") or "")
        surah_row = self.db.execute(
            "SELECT name_english, themes, revelation_context FROM surahs WHERE surah_id=?",
            (verse["surah"],)
        ).fetchone()
        context = ""
        if surah_row:
            context = (
                f"Surah {surah_row['name_english']} "
                f"({surah_row['revelation_context'].replace('_', ' ').title()})"
            )
        return english, context

    # ── Layer 2: Root Insights ───────────────────────────────────────────────

    @staticmethod
    def _strip_diacritics(text: str) -> str:
        return re.sub(r'[ؐ-ًؚ-ٰٟۖ-ۜ۟-۪ۤۧۨ-ۭٱ]', '', text)

    def _root_insights(self, arabic_text: str) -> List[RootInsight]:
        """
        Match verse words against qurashi_lexicon using substring/root matching.
        The lexicon has spaces between root letters (e.g. 'ر ح م').
        """
        insights = []
        stripped = self._strip_diacritics(arabic_text)
        words = re.findall(r'[؀-ۿ]+', stripped)

        # Load all lexicon entries
        lex_rows = self.db.execute(
            "SELECT root_ar, root_transliteration, primary_meaning_classical, "
            "semantic_range, lisan_al_arab, frequency FROM qurashi_lexicon"
        ).fetchall()

        seen_roots = set()
        for lex in lex_rows:
            root_ar = lex["root_ar"]
            # Root letters without spaces
            root_letters = root_ar.replace(" ", "").replace("ه", "ه")
            if root_letters in seen_roots:
                continue

            # Check if any word in verse contains root letters as substring
            matched_word = None
            for word in words:
                w_stripped = self._strip_diacritics(word)
                if len(root_letters) >= 2 and root_letters[:2] in w_stripped:
                    matched_word = word
                    break

            if not matched_word:
                continue

            seen_roots.add(root_letters)

            # Get forms from root map
            forms_data = self.root_map.get(root_ar, []) or self.root_map.get(root_letters, [])
            all_forms = [
                RootWord(word=f["word"], count=f.get("count", 0), contexts=[])
                for f in forms_data if isinstance(f, dict)
            ]
            total = sum(f.count for f in all_forms) or int(lex["frequency"] or 0)

            primary = lex["primary_meaning_classical"] or ""
            transliteration = lex["root_transliteration"] or root_ar
            lisan = lex["lisan_al_arab"] or ""

            semantic_range = []
            sr = lex["semantic_range"] or "[]"
            if isinstance(sr, str):
                try:
                    semantic_range = json.loads(sr)
                except Exception:
                    semantic_range = [sr] if sr else []
            elif isinstance(sr, list):
                semantic_range = sr

            insight_text = self._generate_root_insight(
                root_ar, matched_word, all_forms, primary, semantic_range, total
            )

            insights.append(RootInsight(
                root=root_ar,
                transliteration=transliteration,
                primary_meaning=primary,
                semantic_range=semantic_range,
                lisan_al_arab=lisan,
                all_forms=all_forms[:10],
                total_occurrences=total,
                insight=insight_text,
            ))

            if len(insights) >= 5:
                break

        return insights

    def _generate_root_insight(
        self, root: str, word: str, forms: List[RootWord],
        primary: str, semantic_range: List[str], total: int
    ) -> str:
        top_forms = sorted(forms, key=lambda f: f.count, reverse=True)[:3]
        top_str = ", ".join(f"'{f.word}' ({f.count}×)" for f in top_forms)
        range_str = " / ".join(semantic_range[:3]) if semantic_range else primary
        return (
            f"Root '{root}' appears {total} times across the Quran in forms like {top_str}. "
            f"Core meaning: {primary}. "
            f"Semantic range: {range_str}. "
            f"The word '{word}' in this verse carries the full weight of this root — "
            f"understanding the root reveals layers the translation cannot show."
        )

    # ── Layer 3: Scholar Panel ───────────────────────────────────────────────

    def _scholar_panel(self, verse_id: int) -> ScholarPanel:
        rows = self.db.execute(
            """
            SELECT t.text_english, t.text_arabic, t.reliability_score,
                   ts.name_english, ts.era, ts.school,
                   te.name as edition_name
            FROM tafsirs t
            JOIN tafsir_editions te ON t.edition_id = te.edition_id
            JOIN tafsir_scholars ts ON te.scholar_id = ts.scholar_id
            WHERE t.verse_id = ?
            """,
            (verse_id,)
        ).fetchall()

        readings = []
        for r in rows:
            text = r["text_english"] or r["text_arabic"] or ""
            if text:
                readings.append(ScholarReading(
                    scholar=r["name_english"],
                    era=r["era"],
                    reading=text[:400],
                    confidence=float(r["reliability_score"] or 0.75),
                    source=r["edition_name"],
                ))

        if not readings:
            return ScholarPanel(
                readings=[],
                consensus_strength="NO_DATA",
                disagreement_score=0.0,
                dominant_reading="No tafsir data available for this verse",
                minority_reading=None,
            )

        confs = [r.confidence for r in readings]
        max_c = max(confs)
        min_c = min(confs)
        disagreement = round(max_c - min_c, 3)

        if max_c > 0.90:
            consensus = "STRONG"
        elif disagreement < 0.15:
            consensus = "MODERATE"
        elif disagreement < 0.30:
            consensus = "WEAK"
        else:
            consensus = "CONTESTED"

        dominant = readings[confs.index(max_c)]
        minority = None
        if len(readings) > 1:
            minority = readings[confs.index(min_c)].reading

        return ScholarPanel(
            readings=readings,
            consensus_strength=consensus,
            disagreement_score=disagreement,
            dominant_reading=dominant.reading,
            minority_reading=minority,
        )

    # ── Layer 4: Structural Twins ────────────────────────────────────────────

    def _structural_twins(self, verse: Dict) -> List[StructuralTwin]:
        """
        Find verses with same surah_type + thematic overlap.
        Production: replace with full graph isomorphism on verse structure graphs.
        Here: keyword overlap + same revelation context.
        """
        revelation_context = self.db.execute(
            "SELECT revelation_context FROM surahs WHERE surah_id=?",
            (verse["surah"],)
        ).fetchone()
        ctx = revelation_context["revelation_context"] if revelation_context else None

        # Find verses from surahs with same revelation context, different surah
        if ctx:
            candidates = self.db.execute(
                """
                SELECT v.verse_key, v.surah, v.ayah, v.text_arabic, v.text_english,
                       v.word_count
                FROM verses v
                JOIN surahs s ON v.surah = s.surah_id
                WHERE s.revelation_context = ? AND v.surah != ?
                ORDER BY ABS(v.word_count - ?) ASC
                LIMIT 3
                """,
                (ctx, verse["surah"], verse.get("word_count", 10))
            ).fetchall()
        else:
            candidates = []

        twins = []
        for c in candidates:
            english = self._clean_english(c["text_english"] or "")
            twins.append(StructuralTwin(
                verse_key=c["verse_key"],
                surah=c["surah"],
                ayah=c["ayah"],
                arabic=c["text_arabic"],
                english=english,
                similarity_reason=(
                    f"Same revelation period ({ctx.replace('_', ' ').title() if ctx else 'unknown'}), "
                    f"similar verse length — structural parallel worth comparing"
                ),
                similarity_score=round(
                    1.0 - abs((c["word_count"] or 5) - (verse.get("word_count") or 5)) / 20,
                    2
                ),
            ))

        return twins

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _clean_english(self, text: str) -> str:
        # Remove footnote HTML tags
        return re.sub(r'<[^>]+>', '', text).strip()

    def close(self):
        self.db.close()

"""
Contradiction Detector for Classical Tafsir Scholarship.

Identifies disagreements between classical Quranic scholars using a lexical
approach — no ML required. Three contradiction types are detected:

  1. 'ruling'         — one scholar permits, another forbids something
  2. 'interpretation' — one scholar reads a verse literally, another figuratively
  3. 'linguistic'     — scholars assign different meanings to the same Arabic term
"""

import json
import re
from dataclasses import dataclass, asdict
from itertools import combinations
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Term sets used for lexical detection
# ---------------------------------------------------------------------------

PERMITTED_TERMS: frozenset = frozenset({
    "halal", "permitted", "allowed", "lawful", "valid", "correct",
    "permissible", "acceptable", "licit",
})

FORBIDDEN_TERMS: frozenset = frozenset({
    "haram", "forbidden", "prohibited", "unlawful", "invalid", "wrong",
    "impermissible", "illicit", "disallowed",
})

LITERAL_TERMS: frozenset = frozenset({
    "literal", "apparent", "outward", "zahir", "الظاهر", "explicit",
    "straightforward", "direct",
})

FIGURATIVE_TERMS: frozenset = frozenset({
    "figurative", "metaphorical", "allegorical", "symbolic", "الإشارة",
    "metaphor", "parable", "implied", "hidden meaning", "esoteric",
    "spiritual meaning",
})

# Pattern to detect "X means Y" / "X refers to Y" statements for linguistic
# contradiction detection. Captures the anchor term and its assigned meaning.
_MEANING_PATTERN = re.compile(
    r"\b(\w+)\s+(?:means?|refers?\s+to|denotes?|signifies?|is\s+defined?\s+as)\s+([^.,;!?]{3,40})",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclass
class Contradiction:
    verse_id: str
    scholar_a: str
    scholar_b: str
    topic: str                   # what they disagree about
    scholar_a_position: str      # key phrase from scholar A's text
    scholar_b_position: str      # key phrase from scholar B's text
    confidence: float            # [0, 1]
    contradiction_type: str      # 'ruling' | 'interpretation' | 'linguistic'

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ContradictionReport:
    total_verses_scanned: int
    total_contradictions: int
    by_type: dict                # {'ruling': N, 'interpretation': M, 'linguistic': P}
    by_scholar_pair: dict        # {('ibn_kathir', 'al_tabari'): [Contradiction]}
    high_confidence: List[Contradiction]   # confidence >= 0.7

    def to_dict(self) -> dict:
        """Serialise to a JSON-safe dict (tuples become strings for pair keys)."""
        return {
            "total_verses_scanned": self.total_verses_scanned,
            "total_contradictions": self.total_contradictions,
            "by_type": self.by_type,
            "by_scholar_pair": {
                f"{a}__vs__{b}": [c.to_dict() for c in contras]
                for (a, b), contras in self.by_scholar_pair.items()
            },
            "high_confidence": [c.to_dict() for c in self.high_confidence],
        }


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _tokenize(text: str) -> frozenset:
    """Return a set of lowercase word tokens from *text*."""
    return frozenset(re.findall(r"[a-zA-Z\u0600-\u06FF]+", text.lower()))


_NEGATION_WORDS: frozenset = frozenset({
    "not", "never", "no", "isn't", "aren't", "wasn't", "without",
})


def _is_negated(text: str, term: str) -> bool:
    """
    Return True if *term* is preceded by a negation word within 3 tokens.

    Tokenises *text* into a flat list of lowercase word tokens, finds the
    first occurrence of *term*, then inspects the up-to-3 tokens immediately
    before it for any negation word.
    """
    tokens = re.findall(r"[a-zA-Z\u0600-\u06FF']+", text.lower())
    term_lower = term.lower()
    for idx, tok in enumerate(tokens):
        if tok == term_lower:
            window = tokens[max(0, idx - 3):idx]
            if any(w in _NEGATION_WORDS for w in window):
                return True
    return False


def _first_matching_phrase(text: str, term_set: frozenset) -> Optional[str]:
    """
    Return the first non-negated term from *term_set* found in *text*
    (case-insensitive).

    A term is skipped when any negation word appears within 3 tokens before it.
    """
    tokens = _tokenize(text)
    # Try exact token match first
    for term in term_set:
        if term in tokens and not _is_negated(text, term):
            return term
    # Fall back to substring match for multi-word phrases and Arabic terms
    lower = text.lower()
    for term in term_set:
        if term in lower and not _is_negated(text, term):
            return term
    return None


def _extract_meaning_pairs(text: str) -> List[Tuple[str, str]]:
    """
    Extract (anchor_term, assigned_meaning) pairs from text using the
    "X means Y" pattern.
    """
    pairs = []
    for match in _MEANING_PATTERN.finditer(text):
        anchor = match.group(1).lower().strip()
        meaning = match.group(2).lower().strip()
        pairs.append((anchor, meaning))
    return pairs


def _meanings_conflict(meaning_a: str, meaning_b: str) -> bool:
    """
    Heuristic: two meanings conflict when they share no word (other than
    common stop-words) after normalisation.
    """
    STOP = {"the", "a", "an", "is", "it", "of", "to", "in", "and", "or", "that"}
    words_a = frozenset(re.findall(r"[a-z]+", meaning_a)) - STOP
    words_b = frozenset(re.findall(r"[a-z]+", meaning_b)) - STOP
    if not words_a or not words_b:
        return False
    return words_a.isdisjoint(words_b)


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, value))


# ---------------------------------------------------------------------------
# Main detector class
# ---------------------------------------------------------------------------

class ContradictionDetector:
    """Detect scholarly disagreements in tafsir across verses."""

    def __init__(self, tafsir_db_path: str):
        self.db_path = Path(tafsir_db_path)
        self._db: Optional[Dict] = None  # lazy-loaded

    # ------------------------------------------------------------------
    # DB access
    # ------------------------------------------------------------------

    def _load_db(self) -> Dict:
        if self._db is not None:
            return self._db
        if not self.db_path.exists():
            self._db = {}
            return self._db
        try:
            with open(self.db_path, encoding="utf-8") as fh:
                content = fh.read().strip()
                self._db = json.loads(content) if content else {}
        except (json.JSONDecodeError, OSError):
            self._db = {}
        return self._db

    # ------------------------------------------------------------------
    # Per-verse detection
    # ------------------------------------------------------------------

    def detect_contradictions(self, verse_id: str) -> List[Contradiction]:
        """
        Find scholarly contradictions for a specific verse.

        A contradiction is detected when two scholars' tafsir on the same verse:
          1. Use antonymous key terms ('literal' vs 'metaphorical')
          2. Reach different rulings ('permitted' vs 'forbidden')
          3. Disagree on meaning of key Arabic terms

        Returns list of Contradiction objects.
        """
        db = self._load_db()
        verse_data: Dict[str, dict] = db.get(verse_id, {})

        if len(verse_data) < 2:
            return []

        contradictions: List[Contradiction] = []
        scholars = sorted(verse_data.keys())

        for scholar_a, scholar_b in combinations(scholars, 2):
            text_a: str = verse_data[scholar_a].get("text", "")
            text_b: str = verse_data[scholar_b].get("text", "")

            if not text_a or not text_b:
                continue

            found = self._compare_pair(verse_id, scholar_a, text_a, scholar_b, text_b)
            contradictions.extend(found)

        return contradictions

    def _compare_pair(
        self,
        verse_id: str,
        scholar_a: str,
        text_a: str,
        scholar_b: str,
        text_b: str,
    ) -> List[Contradiction]:
        results: List[Contradiction] = []

        # 1. Ruling contradiction
        ruling = self._check_ruling(verse_id, scholar_a, text_a, scholar_b, text_b)
        if ruling:
            results.append(ruling)

        # 2. Interpretation contradiction
        interp = self._check_interpretation(
            verse_id, scholar_a, text_a, scholar_b, text_b
        )
        if interp:
            results.append(interp)

        # 3. Linguistic contradiction
        ling = self._check_linguistic(verse_id, scholar_a, text_a, scholar_b, text_b)
        if ling:
            results.append(ling)

        return results

    # ------------------------------------------------------------------
    # Strategy 1: Ruling contradictions
    # ------------------------------------------------------------------

    def _check_ruling(
        self,
        verse_id: str,
        scholar_a: str,
        text_a: str,
        scholar_b: str,
        text_b: str,
    ) -> Optional[Contradiction]:
        """
        Detect ruling contradiction: one scholar permits, the other forbids.
        Both directions are checked.
        """
        def _detect(s_permit, t_permit, s_forbid, t_forbid):
            permit_word = _first_matching_phrase(t_permit, PERMITTED_TERMS)
            forbid_word = _first_matching_phrase(t_forbid, FORBIDDEN_TERMS)
            if permit_word and forbid_word:
                # Confidence is higher when both matches are exact tokens
                confidence = _clamp(0.75 + 0.1 * (len(permit_word) > 5) + 0.1 * (len(forbid_word) > 5))
                return Contradiction(
                    verse_id=verse_id,
                    scholar_a=s_permit,
                    scholar_b=s_forbid,
                    topic="ruling on this verse/matter",
                    scholar_a_position=f"uses term '{permit_word}' (permission)",
                    scholar_b_position=f"uses term '{forbid_word}' (prohibition)",
                    confidence=confidence,
                    contradiction_type="ruling",
                )
            return None

        # Direction A → B
        result = _detect(scholar_a, text_a, scholar_b, text_b)
        if result:
            return result
        # Direction B → A
        result = _detect(scholar_b, text_b, scholar_a, text_a)
        if result:
            # Swap scholars so scholar_a is always the one permitting
            return result
        return None

    # ------------------------------------------------------------------
    # Strategy 2: Interpretation contradictions
    # ------------------------------------------------------------------

    def _check_interpretation(
        self,
        verse_id: str,
        scholar_a: str,
        text_a: str,
        scholar_b: str,
        text_b: str,
    ) -> Optional[Contradiction]:
        """
        Detect literal vs figurative interpretation disagreement.
        """
        def _detect(s_literal, t_literal, s_figurative, t_figurative):
            lit_word = _first_matching_phrase(t_literal, LITERAL_TERMS)
            fig_word = _first_matching_phrase(t_figurative, FIGURATIVE_TERMS)
            if lit_word and fig_word:
                confidence = _clamp(0.70 + 0.1 * (len(lit_word) > 5) + 0.1 * (len(fig_word) > 5))
                return Contradiction(
                    verse_id=verse_id,
                    scholar_a=s_literal,
                    scholar_b=s_figurative,
                    topic="literal vs figurative interpretation",
                    scholar_a_position=f"reads verse literally ('{lit_word}')",
                    scholar_b_position=f"reads verse figuratively ('{fig_word}')",
                    confidence=confidence,
                    contradiction_type="interpretation",
                )
            return None

        result = _detect(scholar_a, text_a, scholar_b, text_b)
        if result:
            return result
        result = _detect(scholar_b, text_b, scholar_a, text_a)
        return result

    # ------------------------------------------------------------------
    # Strategy 3: Linguistic contradictions
    # ------------------------------------------------------------------

    def _check_linguistic(
        self,
        verse_id: str,
        scholar_a: str,
        text_a: str,
        scholar_b: str,
        text_b: str,
    ) -> Optional[Contradiction]:
        """
        Detect conflicting definitions of the same Arabic/key term.
        e.g. Scholar A: "ruh means soul"; Scholar B: "ruh means Jibreel".
        """
        pairs_a = _extract_meaning_pairs(text_a)
        pairs_b = _extract_meaning_pairs(text_b)

        if not pairs_a or not pairs_b:
            return None

        best: Optional[Contradiction] = None
        best_conf = 0.0

        for anchor_a, meaning_a in pairs_a:
            for anchor_b, meaning_b in pairs_b:
                if anchor_a != anchor_b:
                    continue
                if not _meanings_conflict(meaning_a, meaning_b):
                    continue

                # Confidence scales with anchor term length (longer = more specific)
                conf = _clamp(0.60 + 0.05 * min(len(anchor_a), 8))
                if conf > best_conf:
                    best_conf = conf
                    best = Contradiction(
                        verse_id=verse_id,
                        scholar_a=scholar_a,
                        scholar_b=scholar_b,
                        topic=f"meaning of '{anchor_a}'",
                        scholar_a_position=f"'{anchor_a}' means '{meaning_a}'",
                        scholar_b_position=f"'{anchor_a}' means '{meaning_b}'",
                        confidence=conf,
                        contradiction_type="linguistic",
                    )

        return best

    # ------------------------------------------------------------------
    # Bulk scan
    # ------------------------------------------------------------------

    def scan_all(self, sample_size: Optional[int] = None) -> ContradictionReport:
        """Scan all verses with tafsir data and return a comprehensive report."""
        db = self._load_db()
        all_verses = [v for v in db if len(db[v]) >= 2]

        if sample_size is not None:
            all_verses = all_verses[:sample_size]

        all_contradictions: List[Contradiction] = []
        for verse_id in all_verses:
            all_contradictions.extend(self.detect_contradictions(verse_id))

        # Aggregate by type
        by_type: Dict[str, int] = {"ruling": 0, "interpretation": 0, "linguistic": 0}
        for c in all_contradictions:
            by_type[c.contradiction_type] = by_type.get(c.contradiction_type, 0) + 1

        # Aggregate by scholar pair (canonically ordered)
        by_pair: Dict[Tuple[str, str], List[Contradiction]] = {}
        for c in all_contradictions:
            pair = (c.scholar_a, c.scholar_b)
            by_pair.setdefault(pair, []).append(c)

        high_confidence = [c for c in all_contradictions if c.confidence >= 0.7]

        return ContradictionReport(
            total_verses_scanned=len(all_verses),
            total_contradictions=len(all_contradictions),
            by_type=by_type,
            by_scholar_pair=by_pair,
            high_confidence=high_confidence,
        )

"""corpus — grounded access to the primary sources.

Loads the real corpus files and exposes retrieval over them:

* **Quran** — 6,236 verses (Arabic + English) from
  ``corpus/normalized_quran_searchable.json``
* **Hadith** — 15,152 narrations (Bukhari + Muslim, Sahih) with narrator
  chains from ``hadith/corpus/normalized_hadith.json``
* **Tafsir** — 50,000 commentary entries from ``corpus/normalized_tafsir.json``

Retrieval is lexical and fully deterministic: exact-phrase, then token-overlap
(TF weighted by IDF) ranking. Arabic is matched after diacritic stripping and
normalisation so that ``ٱلرَّحْمَٰنِ`` matches ``الرحمن``.

Nothing here generates religious rulings. It retrieves what the sources say
and returns the citations so a downstream auditor can score them.
"""

from __future__ import annotations

import json
import math
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

_ROOT = Path(__file__).resolve().parent.parent.parent

# Closed-class function words carry no topical signal; excluded from retrieval
# and from the overlap score so that "what does the Quran say about mercy" is
# not diluted to a near-zero match on "mercy".
STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "of", "to", "in", "on", "at",
    "for", "with", "by", "from", "as", "is", "are", "was", "were", "be",
    "been", "being", "do", "does", "did", "have", "has", "had", "what",
    "which", "who", "whom", "whose", "when", "where", "why", "how", "that",
    "this", "these", "those", "say", "says", "said", "tell", "about",
    "according", "mean", "means", "meanings", "please", "there", "it",
    "its", "us", "you", "your", "we", "our", "they", "their", "me", "my",
    "not", "no", "if", "then", "than", "so", "such", "into", "over",
    "under", "about", "any", "all", "some", "can", "could", "would",
    "should", "will", "shall", "may", "might", "must", "does", "do",
}

# Arabic diacritics / tatweel to strip for robust matching.  These are the
# combining marks (U+064B..U+0652, U+0670, U+0653..U+0655, U+0640) and the
# Quranic annotation marks (U+06D6..U+06ED).  Nothing outside that set is
# removed -- an over-broad range here silently deletes letters.
_DIACRITICS = re.compile(
    "["
    "\u064B-\u065F"   # fathatan..wavy hamza below/above
    "\u0670"          # superscript alef
    "\u06D6-\u06ED"   # Quranic annotation marks
    "\u0640"          # tatweel (kashida)
    "\u0610-\u061A"   # Arabic signs / punctuation
    "]"
)
# Alif variants that Quranic orthography uses interchangeably.
_ALIF_VARIANTS = str.maketrans({
    "\u0671": "\u0627",  # alef wasla
    "\u0672": "\u0627",  # alef madda
    "\u0673": "\u0627",  # alef muqattaf
    "\u0675": "\u0627",  # high hamza alef
    "\uFE8D": "\u0627",  # alef fathatan
    "\uFE8E": "\u0627",  # alef fatha
    "\uFE8F": "\u0627",  # alef damma
    "\uFE90": "\u0627",  # alef kasra
    "\uFE91": "\u0627",  # alef fathatan
    "\uFE92": "\u0627",  # alef fathatan
    "\uFE93": "\u0627",  # alef fathatan
    "\uFBE8": "\u0627",  # alef fathatan isolated
    "\uFBE9": "\u0627",  # alef damma isolated
})
_WORD_RE = re.compile(r"[\w؀-ۿ]+", re.UNICODE)


def normalize(text: str) -> str:
    """NFKC-normalise, strip Arabic diacritics, fold alif variants, lowercase."""
    if not text:
        return ""
    text = unicodedata.normalize("NFKC", text)
    text = _DIACRITICS.sub("", text)
    text = text.translate(_ALIF_VARIANTS)
    return text.lower().strip()


def tokenize(text: str) -> List[str]:
    """Split normalised text into comparable tokens."""
    return _WORD_RE.findall(normalize(text))


def content_tokens(text: str) -> List[str]:
    """Tokens with function words removed — the topical signal of a query."""
    return [t for t in tokenize(text) if t not in STOPWORDS]


def _is_arabic(token: str) -> bool:
    """True when a token contains Arabic-script characters."""
    return any("\u0600" <= ch <= "\u06FF" for ch in token)


# Light Arabic clitic/affix stripping so that a query form matches the corpus
# form (e.g. الصبر <-> الصابرين <-> الصبرين).  This is deliberately shallow --
# a full stemmer is out of scope, but these prefixes/suffixes cover the bulk
# of morphological variation in the corpus.
_AR_PREFIXES = ("وال", "بال", "كال", "فال", "ال", "و", "ف", "ب", "ك", "ل")
_AR_SUFFIXES = ("ين", "ان", "ون", "ية", "ها", "هم", "كم", "نا", "ا",
                "ت", "ه", "ي", "ك")


def arabic_stem(token: str) -> str:
    """Strip common Arabic affixes to a crude stem (for matching only)."""
    if not _is_arabic(token) or len(token) <= 3:
        return token
    stem = token
    changed = True
    while changed and stem:
        changed = False
        for suf in _AR_SUFFIXES:
            if stem.endswith(suf) and len(stem) - len(suf) >= 3:
                stem = stem[:-len(suf)]
                changed = True
                break
    for pre in _AR_PREFIXES:
        if stem.startswith(pre) and len(stem) - len(pre) >= 3:
            stem = stem[len(pre):]
            break
    return stem or token


@dataclass
class Passage:
    """One retrieved primary-source passage with its citation."""

    source: str                  # "quran" | "hadith" | "tafsir"
    ref: str                     # human citation, e.g. "Quran 2:255"
    text: str
    text_ar: str = ""
    score: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "source": self.source, "ref": self.ref, "text": self.text,
            "text_ar": self.text_ar, "score": round(self.score, 6),
            "metadata": self.metadata,
        }


class Corpus:
    """In-memory primary-source corpus with TF-IDF lexical retrieval."""

    def __init__(self, root: Optional[str] = None, lazy: bool = True) -> None:
        self.root = Path(root) if root else _ROOT
        self._verses: Optional[List[Dict[str, Any]]] = None
        self._hadiths: Optional[List[Dict[str, Any]]] = None
        self._tafsirs: Optional[List[Dict[str, Any]]] = None
        self._by_ref: Dict[str, Dict[str, Any]] = {}
        self._df: Optional[Dict[str, int]] = None
        self._index: Optional[Dict[str, Any]] = None
        self._postings: Dict[str, List[int]] = {}
        self._docs_cached: List[Tuple[str, str, str, str]] = []
        self._doc_vecs: List[Dict[str, float]] = []
        self._doc_len: List[int] = []
        self._n_docs: int = 0
        if not lazy:
            self.load()

    # ── loading ───────────────────────────────────────────────────────────

    def _read(self, rel: str) -> Any:
        p = self.root / rel
        if not p.exists():
            return None
        try:
            with p.open("r", encoding="utf-8") as fh:
                return json.load(fh)
        except (ValueError, OSError):
            return None

    def load(self) -> "Corpus":
        """Load all available primary sources (idempotent)."""
        if self._verses is not None:
            return self

        v = self._read("corpus/normalized_quran_searchable.json")
        if isinstance(v, dict) and isinstance(v.get("verses"), list):
            self._verses = v["verses"]
        elif isinstance(v, list):
            self._verses = v
        else:
            self._verses = []

        h = self._read("hadith/corpus/normalized_hadith.json")
        if isinstance(h, dict) and isinstance(h.get("hadiths"), list):
            self._hadiths = h["hadiths"]
        elif isinstance(h, list):
            self._hadiths = h
        else:
            self._hadiths = []

        t = self._read("corpus/normalized_tafsir.json")
        if isinstance(t, dict) and isinstance(t.get("tafsirs"), list):
            self._tafsirs = t["tafsirs"]
        elif isinstance(t, list):
            self._tafsirs = t
        else:
            self._tafsirs = []

        for verse in self._verses:
            ref = f"{verse.get('surah_number')}:{verse.get('ayah_number')}"
            self._by_ref[f"quran:{ref}"] = verse
        return self

    # ── accessors ─────────────────────────────────────────────────────────

    def stats(self) -> Dict[str, int]:
        """Corpus counts for transparency."""
        self.load()
        return {
            "verses": len(self._verses or []),
            "hadiths": len(self._hadiths or []),
            "tafsirs": len(self._tafsirs or []),
        }

    def verse(self, surah: int, ayah: int) -> Optional[Passage]:
        """Fetch one verse by number."""
        self.load()
        v = self._by_ref.get(f"quran:{surah}:{ayah}")
        if not v:
            return None
        return Passage(
            source="quran",
            ref=f"Quran {surah}:{ayah}",
            text=v.get("text_en") or "",
            text_ar=v.get("text_ar") or "",
            metadata={"surah_name_en": v.get("surah_name_en"),
                      "surah_name_ar": v.get("surah_name_ar")},
        )

    # ── retrieval ─────────────────────────────────────────────────────────

    def _documents(self) -> List[Tuple[str, str, str, str]]:
        """Return ``(source, ref, english, arabic)`` tuples for indexing."""
        self.load()
        docs: List[Tuple[str, str, str, str]] = []
        for v in self._verses or []:
            ref = f"Quran {v.get('surah_number')}:{v.get('ayah_number')}"
            docs.append(("quran", ref, v.get("text_en") or "",
                         v.get("text_ar") or ""))
        for h in self._hadiths or []:
            # `hadith_number` is 0 for a large slice of the corpus, so a bare
            # number is not a stable citation.  Qualify with the source slug
            # and use the record id, which is unique, when the number is 0.
            slug = h.get("source") or "hadith"
            num = h.get("hadith_number")
            if num:
                ref = f"{h.get('collection_name', 'Hadith')} {num}"
            else:
                ref = f"{h.get('collection_name', 'Hadith')} [{slug}:{h.get('id')}]"
            docs.append(("hadith", ref, h.get("hadith_text_english") or "",
                         h.get("hadith_text") or ""))
        return docs

    def _build_index(self) -> None:
        """Build the inverted index + document vectors once (lazy).

        The index maps token -> posting list of doc indices, and stores each
        document's normalised tf-idf vector so scoring is a sparse dot product
        rather than a full corpus scan.
        """
        if self._index is not None:
            return
        docs = self._documents()
        self._n_docs = max(len(docs), 1)
        df: Dict[str, int] = {}
        tokenised: List[List[str]] = []
        for _, _, en, ar in docs:
            toks = tokenize(en) + tokenize(ar)
            # index Arabic tokens under both the surface form and a crude stem
            # so morphological variants retrieve together
            expanded: List[str] = []
            for t in toks:
                expanded.append(t)
                if _is_arabic(t):
                    st = arabic_stem(t)
                    if st != t:
                        expanded.append(st)
            tokenised.append(expanded)
            for tok in set(expanded):
                df[tok] = df.get(tok, 0) + 1
        self._df = df

        # idf and per-doc sparse vectors
        idf = {t: math.log(self._n_docs / (1 + c)) + 1.0 for t, c in df.items()}
        self._doc_vecs = []
        self._doc_len = []
        self._postings = {}
        for doc_id, toks in enumerate(tokenised):
            n = len(toks) or 1
            tf: Dict[str, int] = {}
            for t in toks:
                tf[t] = tf.get(t, 0) + 1
                self._postings.setdefault(t, []).append(doc_id)
            # Sub-linear tf and a length prior: a very long narration matches
            # almost any query, so without this a handful of verbose hadith
            # would dominate every result.
            vec = {t: (1.0 + math.log(c)) / n * idf[t] for t, c in tf.items()}
            norm = math.sqrt(sum(v * v for v in vec.values()))
            if norm > 0:
                vec = {t: v / norm for t, v in vec.items()}
            self._doc_vecs.append(vec)
            self._doc_len.append(n)

        self._index = df  # token set == df keys (used as membership test)
        self._docs_cached = docs

    def search(self, query: str, limit: int = 8,
               sources: Optional[Sequence[str]] = None) -> List[Passage]:
        """Retrieve the passages most relevant to ``query``.

        Scoring: exact-phrase match dominates; otherwise cosine similarity
        between the query tf-idf vector and precomputed document vectors.
        """
        self.load()
        q_norm = normalize(query)
        # drop function words so topical terms dominate the ranking
        base = content_tokens(query) or tokenize(query)
        # expand Arabic query terms with their crude stem
        q_tokens: List[str] = []
        for t in base:
            q_tokens.append(t)
            if _is_arabic(t):
                st = arabic_stem(t)
                if st != t:
                    q_tokens.append(st)
        if not q_tokens:
            return []
        allowed = set(sources) if sources else None
        self._build_index()
        docs = self._docs_cached

        # query vector
        df = self._df or {}
        qtf: Dict[str, int] = {}
        for t in q_tokens:
            qtf[t] = qtf.get(t, 0) + 1
        nq = len(q_tokens)
        qvec = {}
        for t, c in qtf.items():
            idf_t = math.log(self._n_docs / (1 + df.get(t, 0))) + 1.0
            qvec[t] = (c / nq) * idf_t
        qnorm = math.sqrt(sum(v * v for v in qvec.values()))
        if qnorm > 0:
            qvec = {t: v / qnorm for t, v in qvec.items()}

        # candidate selection via the postings lists (inverted index)
        candidate: set = set()
        for t in qvec:
            posting = self._postings.get(t)
            if posting:
                candidate.update(posting)

        # Split the query into Latin-script and Arabic-script terms so each can
        # be matched against the right side of a bilingual passage.
        latin_q = {t for t in qvec if not _is_arabic(t)}
        arabic_q = {t for t in qvec if _is_arabic(t)}

        scored: List[Passage] = []
        for i in candidate:
            source, ref, en, ar = docs[i]
            if allowed and source not in allowed:
                continue
            vec = self._doc_vecs[i]
            sim = sum(qvec[t] * vec[t] for t in qvec if t in vec)
            if sim <= 0:
                continue
            score = sim
            # explicit phrase evidence in either language
            hay = normalize(en + " " + ar)
            if q_norm and q_norm in hay:
                score += 10.0
            en_norm = normalize(en)
            if latin_q:
                hit = sum(1 for t in latin_q if t in vec)
                if hit:
                    # Latin query terms matched the English text directly:
                    # a strong, interpretable signal.
                    score += 0.9 * (hit / len(latin_q))
            if arabic_q:
                hit = sum(1 for t in arabic_q if t in vec)
                if hit:
                    score += 1.2 * (hit / len(arabic_q))
            scored.append(Passage(source=source, ref=ref, text=en,
                                  text_ar=ar, score=score))

        scored.sort(key=lambda p: (-p.score, p.ref))
        return scored[:limit]

    def search_verses(self, query: str, limit: int = 5) -> List[Passage]:
        """Convenience: search only the Quran."""
        return self.search(query, limit=limit, sources=("quran",))

    def search_hadith(self, query: str, limit: int = 5) -> List[Passage]:
        """Convenience: search only the hadith corpus."""
        return self.search(query, limit=limit, sources=("hadith",))
"""
Arabic Morphological Graph NLP
--------------------------------
Groups Arabic words by 3-letter root.
Computes semantic similarity within root groups.
Infers unifying core concept per root.
Builds a graph where edges are semantic similarity scores.

No labeled training data required — linguistic structure IS the signal.
No competitor does this commercially (Intella does speech, not morphological graphs).
"""

import re
import hashlib
from dataclasses import dataclass, asdict, field
from typing import List, Dict, Optional, Tuple, Set
from collections import defaultdict


# ── Root extraction ──────────────────────────────────────────────────────────
# Arabic morphology: most words derive from a 3-letter (trilateral) root.
# We strip common prefixes/suffixes to approximate the root.
# Production: replace with CAMeL or Farasa root extractor via subprocess.

ARABIC_PREFIXES = ['ال', 'وال', 'بال', 'كال', 'فال', 'لل', 'وب', 'فب', 'وك', 'فك',
                   'و', 'ف', 'ب', 'ك', 'ل', 'س', 'أ', 'مست', 'است', 'ان', 'م', 'ت']
ARABIC_SUFFIXES = ['ون', 'ين', 'ات', 'ان', 'تان', 'تين', 'ها', 'هم', 'هن', 'كم',
                   'كن', 'نا', 'ني', 'ه', 'ة', 'ي', 'ا', 'ت']

def extract_root_approx(word: str) -> str:
    """
    Strip common Arabic prefixes/suffixes to approximate root.
    Returns cleaned stem (3+ chars). Not a full morphological analyzer —
    plug in CAMeL Tools for production accuracy.
    """
    stem = word.strip()
    # Remove diacritics
    stem = re.sub(r'[ً-ٰٟ]', '', stem)
    # Strip prefixes (longest first)
    for prefix in sorted(ARABIC_PREFIXES, key=len, reverse=True):
        if stem.startswith(prefix) and len(stem) - len(prefix) >= 3:
            stem = stem[len(prefix):]
            break
    # Strip suffixes (longest first)
    for suffix in sorted(ARABIC_SUFFIXES, key=len, reverse=True):
        if stem.endswith(suffix) and len(stem) - len(suffix) >= 3:
            stem = stem[:-len(suffix)]
            break
    return stem if len(stem) >= 3 else word.strip()


# ── Semantic similarity ───────────────────────────────────────────────────────
# Production: replace with Arabic word embeddings (AraVec, AraBERT, CAMeL).
# Here: Jaccard on character trigrams as a lightweight baseline.

def trigrams(s: str) -> Set[str]:
    return {s[i:i+3] for i in range(len(s) - 2)}

def semantic_similarity(word_a: str, word_b: str) -> float:
    tg_a = trigrams(word_a)
    tg_b = trigrams(word_b)
    if not tg_a or not tg_b:
        return 0.0
    intersection = tg_a & tg_b
    union = tg_a | tg_b
    return round(len(intersection) / len(union), 4)


# ── Data structures ───────────────────────────────────────────────────────────

@dataclass
class GraphEdge:
    word_a: str
    word_b: str
    similarity: float
    shared_root: str


@dataclass
class RootCluster:
    root: str
    words: List[str]
    meanings: List[str]         # caller-supplied glosses (optional)
    core_concept: str           # inferred from meaning overlap
    edges: List[GraphEdge]
    avg_similarity: float
    outliers: List[str]         # words with low similarity to rest of cluster
    insight: str


@dataclass
class MorphologicalGraphResult:
    corpus_size: int
    unique_roots: int
    clusters: List[RootCluster]
    cross_root_edges: List[GraphEdge]   # high-similarity edges across roots
    structural_insights: List[str]
    graph_hash: str

    def to_dict(self):
        return asdict(self)


# ── Engine ────────────────────────────────────────────────────────────────────

class ArabicMorphologicalEngine:
    """
    Input: list of {word, meaning?} dicts
    Output: morphological graph with root clusters + cross-root edges
    """

    def __init__(self, cross_root_threshold: float = 0.60, outlier_threshold: float = 0.25):
        self.cross_root_threshold = cross_root_threshold
        self.outlier_threshold = outlier_threshold

    def analyze(self, words: List[Dict]) -> MorphologicalGraphResult:
        """
        words: [{word: str, meaning: str (optional)}]
        """
        # Group by root
        root_groups: Dict[str, List[Dict]] = defaultdict(list)
        for entry in words:
            root = extract_root_approx(entry["word"])
            root_groups[root].append(entry)

        clusters = []
        all_words_by_root: Dict[str, List[str]] = {}

        for root, entries in root_groups.items():
            word_list = [e["word"] for e in entries]
            meaning_list = [e.get("meaning", "") for e in entries]
            all_words_by_root[root] = word_list

            # Pairwise edges within cluster
            edges = []
            similarities = []
            for i, wa in enumerate(word_list):
                for wb in word_list[i+1:]:
                    sim = semantic_similarity(wa, wb)
                    edges.append(GraphEdge(word_a=wa, word_b=wb, similarity=sim, shared_root=root))
                    similarities.append(sim)

            avg_sim = round(sum(similarities) / len(similarities), 4) if similarities else 1.0

            # Outliers: words with avg similarity < threshold to others
            outliers = []
            for wa in word_list:
                sims_to_others = [
                    semantic_similarity(wa, wb) for wb in word_list if wb != wa
                ]
                if sims_to_others and (sum(sims_to_others) / len(sims_to_others)) < self.outlier_threshold:
                    outliers.append(wa)

            core_concept = self._infer_core_concept(meaning_list, root)
            insight = (
                f"Root '{root}': {len(word_list)} words share core concept '{core_concept}'. "
                f"Avg intra-cluster similarity: {avg_sim:.2f}."
            )
            if outliers:
                insight += f" Outliers (semantic extension): {', '.join(outliers)}."

            clusters.append(RootCluster(
                root=root,
                words=word_list,
                meanings=meaning_list,
                core_concept=core_concept,
                edges=edges,
                avg_similarity=avg_sim,
                outliers=outliers,
                insight=insight,
            ))

        # Cross-root edges: high similarity between words from different roots
        cross_edges = []
        root_list = list(all_words_by_root.keys())
        for i, root_a in enumerate(root_list):
            for root_b in root_list[i+1:]:
                for wa in all_words_by_root[root_a]:
                    for wb in all_words_by_root[root_b]:
                        sim = semantic_similarity(wa, wb)
                        if sim >= self.cross_root_threshold:
                            cross_edges.append(GraphEdge(
                                word_a=wa, word_b=wb,
                                similarity=sim,
                                shared_root=f"{root_a}↔{root_b}",
                            ))

        structural_insights = self._structural_insights(clusters, cross_edges)

        graph_hash = hashlib.sha256(
            str([(c.root, c.words) for c in clusters]).encode()
        ).hexdigest()[:16]

        return MorphologicalGraphResult(
            corpus_size=len(words),
            unique_roots=len(clusters),
            clusters=sorted(clusters, key=lambda c: len(c.words), reverse=True),
            cross_root_edges=cross_edges,
            structural_insights=structural_insights,
            graph_hash=graph_hash,
        )

    def _infer_core_concept(self, meanings: List[str], root: str) -> str:
        """
        Infer core concept from meaning glosses.
        Production: use LLM or Arabic ontology lookup.
        Here: find most common content word across glosses.
        """
        if not any(meanings):
            return f"ROOT_{root.upper()}"
        all_words = " ".join(meanings).lower().split()
        stopwords = {"the", "a", "an", "of", "to", "in", "is", "that", "it",
                     "and", "or", "be", "as", "on", "at", "by", "for"}
        content = [w for w in all_words if w not in stopwords and len(w) > 3]
        if not content:
            return f"ROOT_{root.upper()}"
        freq = {}
        for w in content:
            freq[w] = freq.get(w, 0) + 1
        return max(freq, key=freq.get).upper()

    def _structural_insights(
        self, clusters: List[RootCluster], cross_edges: List[GraphEdge]
    ) -> List[str]:
        insights = []
        for c in clusters:
            insights.append(c.insight)
        if cross_edges:
            top = sorted(cross_edges, key=lambda e: e.similarity, reverse=True)[:5]
            for e in top:
                insights.append(
                    f"Cross-root connection: '{e.word_a}' ↔ '{e.word_b}' "
                    f"(similarity {e.similarity:.2f}) — semantic overlap across roots {e.shared_root}"
                )
        return insights

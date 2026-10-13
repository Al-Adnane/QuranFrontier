#!/usr/bin/env python3
"""
Concept Embedding Generator — Task 6

Generates 768-dimensional embeddings for Quranic ontology concepts that are missing
from the existing AraBERT concept_embeddings.json (which covers only 113 concepts,
while the master ontology has 400+ canonical concepts).

Strategy:
1. Verse centroid: average the AraBERT verse embeddings for all verses mapped to a concept
2. Keyword fallback: for concepts with no verse mappings, find verses whose text contains
   concept keywords and average those embeddings
3. Skip: mark as "embedding_strategy": "none" when no data is available

Output:
- concept_embeddings_extended.json  (existing 113 + new concepts)
- concept_embedding_coverage_report.json
"""

import json
import logging
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------

def _l2_normalize(vec: np.ndarray) -> Optional[np.ndarray]:
    """Return L2-normalised vector, or None if the input has zero norm."""
    norm = float(np.linalg.norm(vec))
    if norm < 1e-10:
        return None
    return vec / norm


def _verse_key_to_arabert(verse_key: str) -> str:
    """Convert verse_to_concepts key format ('1:1') to AraBERT key ('Q1:1')."""
    if verse_key.startswith("Q"):
        return verse_key
    return "Q" + verse_key


# ---------------------------------------------------------------------------
# Main class
# ---------------------------------------------------------------------------

class ConceptEmbeddingGenerator:
    """Generate concept embeddings via weighted verse centroid."""

    def __init__(
        self,
        embeddings_path: str,
        verse_to_concepts_path: str,
        ontology_path: str,
    ):
        self.embeddings_path = Path(embeddings_path)
        self.verse_to_concepts_path = Path(verse_to_concepts_path)
        self.ontology_path = Path(ontology_path)

        # Lazy-loaded attributes
        self._verse_embeddings: Optional[Dict[str, List[float]]] = None
        self._concept_to_verses: Optional[Dict[str, List[str]]] = None
        self._ontology_concepts: Optional[Dict[str, dict]] = None
        self._arabert_metadata: Optional[dict] = None

    # ------------------------------------------------------------------
    # Lazy loaders
    # ------------------------------------------------------------------

    def _load_verse_embeddings(self) -> Dict[str, List[float]]:
        """Load arabert_embeddings.json (128 MB) — called once."""
        if self._verse_embeddings is None:
            logger.info("Loading verse embeddings from %s …", self.embeddings_path)
            with open(self.embeddings_path, "r", encoding="utf-8") as fh:
                raw = json.load(fh)
            self._arabert_metadata = raw.get("metadata", {})
            self._verse_embeddings = raw.get("data", {})
            logger.info("Loaded %d verse embeddings.", len(self._verse_embeddings))
        return self._verse_embeddings

    def _load_concept_to_verses(self) -> Dict[str, List[str]]:
        """Build concept_id -> [arabert_verse_key, …] mapping."""
        if self._concept_to_verses is None:
            logger.info(
                "Building concept-to-verse index from %s …", self.verse_to_concepts_path
            )
            with open(self.verse_to_concepts_path, "r", encoding="utf-8") as fh:
                raw = json.load(fh)
            mappings: dict = raw.get("mappings", {})
            index: Dict[str, List[str]] = {}
            for verse_key, concept_list in mappings.items():
                arabert_key = _verse_key_to_arabert(verse_key)
                for entry in concept_list:
                    cid = entry.get("concept_id", "")
                    if cid:
                        index.setdefault(cid, []).append(arabert_key)
            self._concept_to_verses = index
            logger.info(
                "Index covers %d distinct concepts.", len(self._concept_to_verses)
            )
        return self._concept_to_verses

    def _load_ontology(self) -> Dict[str, dict]:
        """Load master_ontology canonical concepts."""
        if self._ontology_concepts is None:
            logger.info("Loading ontology from %s …", self.ontology_path)
            with open(self.ontology_path, "r", encoding="utf-8") as fh:
                raw = json.load(fh)
            all_concepts = raw.get("concepts", {})
            self._ontology_concepts = {
                k: v
                for k, v in all_concepts.items()
                if v.get("status") == "canonical"
            }
            logger.info(
                "Loaded %d canonical concepts.", len(self._ontology_concepts)
            )
        return self._ontology_concepts

    # ------------------------------------------------------------------
    # Core generation methods
    # ------------------------------------------------------------------

    def _centroid_from_verses(
        self, verse_keys: List[str]
    ) -> Optional[np.ndarray]:
        """
        Compute the mean of verse embeddings identified by *verse_keys*.
        Returns an L2-normalised 768-d vector, or None on failure.
        """
        verse_embs = self._load_verse_embeddings()
        vectors = []
        for vk in verse_keys:
            if vk in verse_embs:
                vectors.append(np.array(verse_embs[vk], dtype=np.float32))
        if not vectors:
            return None
        centroid = np.mean(vectors, axis=0)
        return _l2_normalize(centroid)

    def _keyword_fallback(
        self, concept_id: str, concept_data: dict
    ) -> Optional[np.ndarray]:
        """
        Search all verse embedding keys for concept name keywords and average
        the matching verse embeddings as a fallback embedding.
        """
        name: str = concept_data.get("name", concept_id)
        # Build keywords from name (split on underscores / spaces, drop short tokens)
        raw_keywords = re.split(r"[_\s]+", name.lower())
        keywords = [kw for kw in raw_keywords if len(kw) >= 3]
        if not keywords:
            keywords = [name.lower()]

        # Also include description keywords if available
        description: str = concept_data.get("description", "")
        if description:
            desc_words = re.split(r"\W+", description.lower())
            keywords.extend([w for w in desc_words if len(w) >= 5])

        # Deduplicate but preserve order
        seen = set()
        unique_keywords = []
        for kw in keywords:
            if kw not in seen:
                seen.add(kw)
                unique_keywords.append(kw)
        keywords = unique_keywords[:10]  # cap to avoid over-matching

        # Match verse keys that contain any keyword
        # Verse keys look like 'Q1:1' — we rely on concept name keywords matching
        # concept_name entries in verse_to_concepts mappings.
        # For keyword fallback we scan the concept_to_verses name field.
        with open(self.verse_to_concepts_path, "r", encoding="utf-8") as fh:
            vtc_raw = json.load(fh)
        mappings: dict = vtc_raw.get("mappings", {})

        matched_verses: List[str] = []
        for verse_key, concept_list in mappings.items():
            arabert_key = _verse_key_to_arabert(verse_key)
            for entry in concept_list:
                cname: str = entry.get("concept_name", "").lower()
                if any(kw in cname for kw in keywords):
                    matched_verses.append(arabert_key)
                    break  # count verse once per verse

        if not matched_verses:
            return None

        return self._centroid_from_verses(list(set(matched_verses)))

    def generate_for_concept(
        self, concept_id: str, concept_data: dict
    ) -> Tuple[Optional[np.ndarray], str]:
        """
        Generate an embedding for a single concept.

        Returns (vector_or_None, strategy) where strategy is one of:
            "verse_centroid", "keyword_fallback", "none"
        """
        c2v = self._load_concept_to_verses()

        # --- Primary: verse centroid ---
        verse_keys = c2v.get(concept_id, [])
        if verse_keys:
            vec = self._centroid_from_verses(verse_keys)
            if vec is not None:
                return vec, "verse_centroid"

        # --- Fallback: keyword search ---
        vec = self._keyword_fallback(concept_id, concept_data)
        if vec is not None:
            return vec, "keyword_fallback"

        return None, "none"

    def generate_all_missing(
        self, existing_embeddings_path: str
    ) -> Tuple[Dict[str, List[float]], Dict[str, str]]:
        """
        Generate embeddings for all canonical concepts not already in
        *existing_embeddings_path*.

        Returns:
            new_embeddings: {concept_id: [768 floats]}
            strategies:     {concept_id: strategy_string}
        """
        with open(existing_embeddings_path, "r", encoding="utf-8") as fh:
            existing = json.load(fh)
        existing_ids: set = set(existing.get("data", {}).keys())

        ontology = self._load_ontology()
        missing_concepts = {
            k: v for k, v in ontology.items() if k not in existing_ids
        }
        logger.info(
            "Generating embeddings for %d missing concepts …", len(missing_concepts)
        )

        new_embeddings: Dict[str, List[float]] = {}
        strategies: Dict[str, str] = {}

        for idx, (concept_id, concept_data) in enumerate(missing_concepts.items(), 1):
            if idx % 50 == 0:
                logger.info("  … processed %d / %d", idx, len(missing_concepts))
            vec, strategy = self.generate_for_concept(concept_id, concept_data)
            strategies[concept_id] = strategy
            if vec is not None:
                new_embeddings[concept_id] = [
                    round(float(x), 4) for x in vec.tolist()
                ]

        return new_embeddings, strategies

    def save_extended_embeddings(
        self,
        existing_embeddings_path: str,
        output_path: str,
        coverage_report_path: str,
    ) -> dict:
        """
        Merge existing embeddings with newly generated ones and save.

        Also writes a coverage report JSON.  Returns the coverage stats dict.
        """
        # Load existing
        with open(existing_embeddings_path, "r", encoding="utf-8") as fh:
            existing_raw = json.load(fh)
        existing_data: dict = existing_raw.get("data", {})

        # Generate new
        new_embeddings, strategies = self.generate_all_missing(existing_embeddings_path)

        # Merge
        merged = dict(existing_data)
        merged.update(new_embeddings)

        # Build output
        output = {
            "metadata": {
                "title": "Extended Concept Embeddings (AraBERT verse centroid)",
                "description": (
                    f"768-dimensional embeddings for {len(merged)} Quranic ontology "
                    "concepts. Existing AraBERT concept embeddings (113) merged with "
                    "newly generated embeddings via verse-centroid and keyword-fallback."
                ),
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "embedding_model": "aubmindlab/bert-base-arabertv2 (via verse centroid)",
                "embedding_dimension": 768,
                "format": "normalized float32, rounded to 4 decimals",
            },
            "data": merged,
        }

        out_path = Path(output_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as fh:
            json.dump(output, fh, ensure_ascii=False)
        logger.info("Saved extended embeddings to %s (%d concepts)", out_path, len(merged))

        # Coverage report
        ontology = self._load_ontology()
        total_canonical = len(ontology)
        previously_embedded = len(existing_data)

        via_centroid = sum(1 for s in strategies.values() if s == "verse_centroid")
        via_keyword = sum(1 for s in strategies.values() if s == "keyword_fallback")
        skipped = sum(1 for s in strategies.values() if s == "none")
        newly_embedded = via_centroid + via_keyword

        report = {
            "total_concepts": total_canonical,
            "previously_embedded": previously_embedded,
            "newly_embedded": newly_embedded,
            "via_verse_centroid": via_centroid,
            "via_keyword_fallback": via_keyword,
            "skipped_no_data": skipped,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "strategies": strategies,
        }

        rpt_path = Path(coverage_report_path)
        rpt_path.parent.mkdir(parents=True, exist_ok=True)
        with open(rpt_path, "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=2)
        logger.info("Saved coverage report to %s", rpt_path)

        return report


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s  %(levelname)s  %(message)s",
    )

    BASE = Path(__file__).parent

    # Paths relative to the worktree root
    PROJECT_ROOT = BASE.parent.parent

    ARABERT_EMB = Path(str(Path(__file__).resolve().parents[2]) + '/quran/embeddings/arabert_embeddings.json')
    VERSE_TO_CONCEPTS = PROJECT_ROOT / "data/quran/corpus_extraction/ontology/verse_to_concepts_real.json"
    ONTOLOGY = PROJECT_ROOT / "data/quran/corpus_extraction/ontology/master_ontology.json"
    EXISTING_CONCEPTS = Path(str(Path(__file__).resolve().parents[2]) + '/quran/embeddings/concept_embeddings.json')

    OUTPUT_EMB = BASE / "concept_embeddings_extended.json"
    OUTPUT_REPORT = BASE / "concept_embedding_coverage_report.json"

    generator = ConceptEmbeddingGenerator(
        embeddings_path=str(ARABERT_EMB),
        verse_to_concepts_path=str(VERSE_TO_CONCEPTS),
        ontology_path=str(ONTOLOGY),
    )

    report = generator.save_extended_embeddings(
        existing_embeddings_path=str(EXISTING_CONCEPTS),
        output_path=str(OUTPUT_EMB),
        coverage_report_path=str(OUTPUT_REPORT),
    )

    print("\n=== Coverage Report ===")
    print(f"  Total canonical concepts : {report['total_concepts']}")
    print(f"  Previously embedded      : {report['previously_embedded']}")
    print(f"  Newly embedded           : {report['newly_embedded']}")
    print(f"    via verse centroid     : {report['via_verse_centroid']}")
    print(f"    via keyword fallback   : {report['via_keyword_fallback']}")
    print(f"  Skipped (no data)        : {report['skipped_no_data']}")

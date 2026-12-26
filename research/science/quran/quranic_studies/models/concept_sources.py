"""
Concept Sources module for tracking and managing source attribution in Quranic concepts.

This module provides:
- Source attribution tracking for extracted Quranic concepts
- Source quality assessment and validation
- Batch source management and discovery
- Source citation and reference management
"""

from typing import Dict, List, Optional, Set, Tuple
from dataclasses import dataclass
from datetime import datetime
import json


@dataclass
class ConceptSource:
    """Represents a single source for a Quranic concept."""

    source_id: str
    title: str
    authors: List[str]
    year: int
    journal: Optional[str] = None
    doi: Optional[str] = None
    url: Optional[str] = None
    citations: int = 0
    peer_reviewed: bool = False
    quality_score: float = 0.0


class ConceptSourceManager:
    """Manages source attribution for Quranic concepts."""

    def __init__(self):
        """Initialize the concept source manager."""
        self.sources: Dict[str, ConceptSource] = {}
        self.concept_sources: Dict[str, Set[str]] = {}
        self.source_cache: Dict[str, Dict] = {}

    def register_source(self, source: ConceptSource) -> None:
        """
        Register a new source in the system.

        Args:
            source: ConceptSource instance to register
        """
        self.sources[source.source_id] = source

    def link_concept_to_source(self, concept_id: str, source_id: str) -> None:
        """
        Link a concept to a source.

        Args:
            concept_id: ID of the concept
            source_id: ID of the source
        """
        if concept_id not in self.concept_sources:
            self.concept_sources[concept_id] = set()

        if source_id in self.sources:
            self.concept_sources[concept_id].add(source_id)

    def get_sources_for_concept(self, concept_id: str) -> List[ConceptSource]:
        """
        Get all sources linked to a concept.

        Args:
            concept_id: ID of the concept

        Returns:
            list: List of ConceptSource objects
        """
        if concept_id not in self.concept_sources:
            return []

        source_ids = self.concept_sources[concept_id]
        return [self.sources[sid] for sid in source_ids if sid in self.sources]

    def get_top_sources_for_concept(
        self,
        concept_id: str,
        limit: int = 5
    ) -> List[ConceptSource]:
        """
        Get top-quality sources for a concept, ranked by quality score.

        Args:
            concept_id: ID of the concept
            limit: Maximum number of sources to return

        Returns:
            list: Top sources ranked by quality
        """
        sources = self.get_sources_for_concept(concept_id)
        sorted_sources = sorted(
            sources,
            key=lambda s: (s.quality_score, s.citations),
            reverse=True
        )
        return sorted_sources[:limit]

    def batch_register_sources(self, sources: List[ConceptSource]) -> None:
        """
        Register multiple sources at once.

        Args:
            sources: List of ConceptSource objects
        """
        for source in sources:
            self.register_source(source)

    def source_exists(self, source_id: str) -> bool:
        """
        Check if a source is registered.

        Args:
            source_id: ID of the source

        Returns:
            bool: True if source exists
        """
        return source_id in self.sources

    def get_source(self, source_id: str) -> Optional[ConceptSource]:
        """
        Get a specific source by ID.

        Args:
            source_id: ID of the source

        Returns:
            ConceptSource or None if not found
        """
        return self.sources.get(source_id)

    def validate_source(self, source: ConceptSource) -> Tuple[bool, List[str]]:
        """
        Validate a source for completeness and quality.

        Args:
            source: ConceptSource to validate

        Returns:
            tuple: (is_valid, list of validation errors)
        """
        errors = []

        if not source.source_id:
            errors.append("Missing source_id")
        if not source.title:
            errors.append("Missing title")
        if not source.authors:
            errors.append("Missing authors")
        if source.year < 1900 or source.year > datetime.now().year:
            errors.append(f"Invalid year: {source.year}")

        return len(errors) == 0, errors

    def export_sources_json(self) -> str:
        """
        Export all sources as JSON string.

        Returns:
            str: JSON representation of all sources
        """
        sources_dict = {}
        for sid, source in self.sources.items():
            sources_dict[sid] = {
                "title": source.title,
                "authors": source.authors,
                "year": source.year,
                "journal": source.journal,
                "doi": source.doi,
                "url": source.url,
                "citations": source.citations,
                "peer_reviewed": source.peer_reviewed,
                "quality_score": source.quality_score
            }
        return json.dumps(sources_dict, indent=2)

    def get_statistics(self) -> Dict:
        """
        Get statistics about registered sources.

        Returns:
            dict: Statistics including total count, quality metrics, etc.
        """
        if not self.sources:
            return {
                "total_sources": 0,
                "peer_reviewed": 0,
                "average_quality": 0.0,
                "average_citations": 0
            }

        sources_list = list(self.sources.values())
        peer_reviewed_count = sum(1 for s in sources_list if s.peer_reviewed)
        avg_quality = sum(s.quality_score for s in sources_list) / len(sources_list)
        avg_citations = sum(s.citations for s in sources_list) / len(sources_list)

        return {
            "total_sources": len(sources_list),
            "peer_reviewed": peer_reviewed_count,
            "average_quality": round(avg_quality, 3),
            "average_citations": round(avg_citations, 1),
            "total_concepts": len(self.concept_sources)
        }

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}

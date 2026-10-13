"""Neo4j Knowledge Graph Integration for Quranic Corpus.

Provides Neo4j client, data loading, and query interfaces for the Quran knowledge graph.
"""

from data.quran.graph.neo4j_client import Neo4jClient

__all__ = ["Neo4jClient"]
__version__ = "1.0"

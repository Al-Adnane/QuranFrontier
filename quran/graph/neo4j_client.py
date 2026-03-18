"""Neo4j Client for Quranic Knowledge Graph Operations.

Provides a unified interface for Neo4j operations including connection management,
schema setup, verse/concept node creation, and query execution.
"""

import logging
from typing import Dict, List, Any, Optional, Tuple

try:
    from neo4j import GraphDatabase
    NEO4J_AVAILABLE = True
except ImportError:
    NEO4J_AVAILABLE = False

logger = logging.getLogger(__name__)


class MockDriver:
    """Mock Neo4j driver for testing without a real database."""

    def __init__(self):
        """Initialize mock driver with in-memory storage."""
        self.nodes = []
        self.relationships = []

    def session(self):
        """Return a mock session."""
        return MockSession(self)

    def close(self):
        """Close mock driver."""
        pass


class MockSession:
    """Mock Neo4j session for testing."""

    def __init__(self, driver: "MockDriver"):
        """Initialize mock session.

        Args:
            driver: MockDriver instance
        """
        self.driver = driver

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        pass

    def run(self, query: str, **kwargs) -> "MockResult":
        """Execute a mock query.

        Args:
            query: Cypher query string
            **kwargs: Query parameters

        Returns:
            MockResult containing mock records
        """
        # Simple mock implementation
        if ("MERGE" in query and "Verse" in query) or ("CREATE" in query and ":Verse" in query):
            # Handle MERGE or CREATE for Verse
            self.driver.nodes.append({
                "type": "Verse",
                "data": kwargs
            })
            return MockResult([{"v": kwargs}])
        elif ("MERGE" in query and "ExtractorResult" in query) or ("CREATE" in query and ":ExtractorResult" in query):
            # Handle MERGE or CREATE for ExtractorResult
            self.driver.nodes.append({
                "type": "ExtractorResult",
                "data": kwargs
            })
            return MockResult([{"e": kwargs}])
        elif "DELETE" in query:
            self.driver.nodes.clear()
            self.driver.relationships.clear()
            return MockResult([])
        elif "MATCH (v:Verse {verse_key:" in query and "verse_key" in kwargs:
            # Mock verse query - return verse and related extractors
            verse_key = kwargs.get("verse_key")
            verses = [n for n in self.driver.nodes if n["type"] == "Verse" and n["data"].get("verse_key") == verse_key]
            extractors = [n for n in self.driver.nodes if n["type"] == "ExtractorResult" and n["data"].get("verse_key") == verse_key]
            if verses:
                return MockResult([{"v": verses[0]["data"], "extractors": [e["data"] for e in extractors]}])
            return MockResult([])
        elif "MATCH (n)" in query and "count(n)" in query:
            return MockResult([{"count": len(self.driver.nodes)}])

        return MockResult([])


class MockRecord:
    """Mock Neo4j record."""

    def __init__(self, data: Dict):
        """Initialize mock record.

        Args:
            data: Record data dictionary
        """
        self.data = data

    def __getitem__(self, key):
        """Get item by key."""
        return self.data.get(key)

    def get(self, key, default=None):
        """Get with default."""
        return self.data.get(key, default)


class MockResult:
    """Mock Neo4j query result."""

    def __init__(self, records: Optional[List] = None):
        """Initialize mock result.

        Args:
            records: List of mock records
        """
        if records is None:
            self.records = []
        else:
            # Wrap dicts in MockRecord
            self.records = [MockRecord(r) if isinstance(r, dict) else r for r in records]

    def single(self) -> Optional[MockRecord]:
        """Return single record.

        Returns:
            First record or None
        """
        return self.records[0] if self.records else None

    def __iter__(self):
        """Iterate over records."""
        return iter(self.records)


class Neo4jClient:
    """Client for Neo4j knowledge graph operations.

    Manages connections, schema setup, node creation, and queries.
    Supports both real Neo4j connections and mock mode for testing.
    """

    def __init__(
        self,
        uri: str = "bolt://localhost:7687",
        user: str = "neo4j",
        password: str = "password",
        use_mock: bool = False,
    ):
        """Initialize Neo4j client.

        Args:
            uri: Neo4j connection URI
            user: Authentication username
            password: Authentication password
            use_mock: Use mock driver for testing (no real DB required)

        Raises:
            ImportError: If neo4j not installed and use_mock=False
        """
        self.uri = uri
        self.user = user
        self.password = password
        self.use_mock = use_mock
        self.driver = None
        self._connected = False

        if use_mock:
            self.driver = MockDriver()
            self._connected = True
            logger.info("Using mock Neo4j driver for testing")
        else:
            if not NEO4J_AVAILABLE:
                raise ImportError("neo4j package not installed. Install with: pip install neo4j")
            self._connect()

    def _connect(self) -> None:
        """Establish connection to Neo4j database.

        Logs error if connection fails but doesn't raise.
        """
        try:
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            # Try to verify connectivity
            try:
                with self.driver.session() as session:
                    session.run("RETURN 1")
                self._connected = True
                logger.info(f"Successfully connected to Neo4j at {self.uri}")
            except Exception as e:
                logger.warning(f"Connected to {self.uri} but verification failed: {e}")
                self._connected = False
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j at {self.uri}: {e}")
            self._connected = False

    def is_connected(self) -> bool:
        """Check if client is connected to database.

        Returns:
            True if connected, False otherwise
        """
        return self._connected

    def setup_schema(self) -> bool:
        """Create indexes and constraints for the knowledge graph.

        Returns:
            True if setup successful, False otherwise
        """
        if not self.driver:
            logger.error("Driver not initialized")
            return False

        schema_queries = [
            # Verse node constraints and indexes
            "CREATE CONSTRAINT unique_verse_key IF NOT EXISTS FOR (v:Verse) REQUIRE v.verse_key IS UNIQUE",
            "CREATE INDEX idx_verse_surah_ayah IF NOT EXISTS FOR (v:Verse) ON (v.surah, v.ayah)",
            "CREATE INDEX idx_verse_text IF NOT EXISTS FOR (v:Verse) ON (v.text)",

            # ExtractorResult node constraints and indexes
            "CREATE INDEX idx_result_verse_key IF NOT EXISTS FOR (e:ExtractorResult) ON (e.verse_key)",
            "CREATE INDEX idx_result_extractor_id IF NOT EXISTS FOR (e:ExtractorResult) ON (e.extractor_id)",
            "CREATE INDEX idx_result_tradition IF NOT EXISTS FOR (e:ExtractorResult) ON (e._tradition)",

            # Concept node constraints and indexes
            "CREATE CONSTRAINT unique_concept_name IF NOT EXISTS FOR (c:Concept) REQUIRE c.name IS UNIQUE",
            "CREATE INDEX idx_concept_category IF NOT EXISTS FOR (c:Concept) ON (c.category)",
            "CREATE INDEX idx_concept_tradition IF NOT EXISTS FOR (c:Concept) ON (c._tradition)",
        ]

        try:
            with self.driver.session() as session:
                for query in schema_queries:
                    try:
                        session.run(query)
                    except Exception as e:
                        # Index/constraint may already exist
                        logger.debug(f"Schema query '{query[:50]}...' result: {e}")

            logger.info("Schema setup completed")
            return True
        except Exception as e:
            logger.error(f"Failed to setup schema: {e}")
            return False

    def create_verse_node(
        self,
        verse_key: str,
        text: str,
        surah: int,
        ayah: int,
    ) -> bool:
        """Create a Verse node in the graph.

        Args:
            verse_key: Verse key (e.g., "1:1")
            text: Verse text
            surah: Surah number
            ayah: Ayah number

        Returns:
            True if successful, False otherwise
        """
        if not self.driver:
            logger.error("Driver not initialized")
            return False

        try:
            with self.driver.session() as session:
                query = """
                    MERGE (v:Verse {verse_key: $verse_key})
                    SET v.text = $text, v.surah = $surah, v.ayah = $ayah
                    RETURN v
                """
                session.run(
                    query,
                    verse_key=verse_key,
                    text=text,
                    surah=surah,
                    ayah=ayah,
                )
            return True
        except Exception as e:
            logger.error(f"Failed to create verse node {verse_key}: {e}")
            return False

    def create_extractor_result_node(
        self,
        verse_key: str,
        extractor_id: str,
        results: Dict[str, Any],
        scholarly_tier: int = 1,
        source: str = "corpus_extraction",
        tradition: str = "Islamic",
        version: str = "1.0",
    ) -> bool:
        """Create an ExtractorResult node with relationships.

        Args:
            verse_key: Verse key (e.g., "1:1")
            extractor_id: Identifier of the extractor
            results: Extraction results dictionary
            scholarly_tier: Scholarly tier level (1-5)
            source: Source of the extraction
            tradition: Tradition label (default "Islamic")
            version: Version of the extraction

        Returns:
            True if successful, False otherwise
        """
        if not self.driver:
            logger.error("Driver not initialized")
            return False

        try:
            with self.driver.session() as session:
                # Create ExtractorResult node and relationship
                query = """
                    MATCH (v:Verse {verse_key: $verse_key})
                    CREATE (e:ExtractorResult {
                        verse_key: $verse_key,
                        extractor_id: $extractor_id,
                        results: $results,
                        scholarly_tier: $scholarly_tier,
                        source: $source,
                        _tradition: $tradition,
                        _version: $version
                    })
                    CREATE (v)-[:EXTRACTED_BY]->(e)
                    RETURN e
                """
                session.run(
                    query,
                    verse_key=verse_key,
                    extractor_id=extractor_id,
                    results=results,
                    scholarly_tier=scholarly_tier,
                    source=source,
                    tradition=tradition,
                    version=version,
                )
            return True
        except Exception as e:
            logger.error(f"Failed to create extractor result node for {verse_key}: {e}")
            return False

    def query_verse(self, verse_key: str) -> Optional[Dict[str, Any]]:
        """Query a verse and its associated data.

        Args:
            verse_key: Verse key (e.g., "1:1")

        Returns:
            Dictionary with verse data and related extractor results, or None
        """
        if not self.driver:
            logger.error("Driver not initialized")
            return None

        try:
            with self.driver.session() as session:
                query = """
                    MATCH (v:Verse {verse_key: $verse_key})
                    OPTIONAL MATCH (v)-[:EXTRACTED_BY]->(e:ExtractorResult)
                    RETURN v, collect(e) as extractors
                """
                result = session.run(query, verse_key=verse_key)
                record = result.single()

                if record:
                    verse_data = record.get("v") or record["v"]
                    extractors = record.get("extractors") or record["extractors"]
                    return {
                        "verse": verse_data if hasattr(verse_data, "items") or isinstance(verse_data, dict) else verse_data,
                        "extractors": extractors or [],
                    }
            return None
        except Exception as e:
            logger.error(f"Failed to query verse {verse_key}: {e}")
            return None

    def delete_all_nodes(self) -> bool:
        """Delete all nodes and relationships from the graph.

        WARNING: This will clear the entire database. Use only in testing.

        Returns:
            True if successful, False otherwise
        """
        if not self.driver:
            logger.error("Driver not initialized")
            return False

        try:
            with self.driver.session() as session:
                session.run("MATCH (n) DETACH DELETE n")
            logger.info("All nodes and relationships deleted")
            return True
        except Exception as e:
            logger.error(f"Failed to delete all nodes: {e}")
            return False

    def close(self) -> None:
        """Close the Neo4j connection."""
        if self.driver:
            try:
                self.driver.close()
                self._connected = False
                logger.info("Neo4j connection closed")
            except Exception as e:
                logger.error(f"Error closing Neo4j connection: {e}")

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()

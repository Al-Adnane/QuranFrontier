# Neo4j Knowledge Graphs for Quranic Analysis

This directory contains comprehensive Neo4j Cypher scripts for building knowledge graphs of Quranic verses and scientific concepts extracted from the Quran.

## Overview

The knowledge graph project consists of two primary graphs:

1. **Verse Relationships Graph** (`verse_relationships.cypher`)
   - 6,236 Quranic verses as nodes
   - Relationships: THEMATIC_SIMILARITY, TEXTUAL_REFERENCE, LINGUISTIC, NARRATIVE, CORROBORATIVE
   - Enables semantic verse analysis and thematic clustering

2. **Concept Graph** (`concept_graph.cypher`)
   - 1,000+ scientific and mathematical concepts
   - Relationships: PART_OF, CONTRASTS_WITH, IMPLIES, EXEMPLIFIED_BY, RELATED_TO
   - Links physics, mathematics, and theological principles
   - Bridges to verse graph for direct Quranic citations

## Quick Start

### 1. Install Neo4j

#### macOS
```bash
brew install neo4j
```

#### Docker (Recommended for all platforms)
```bash
docker run -d \
  --name neo4j \
  -p 7474:7474 \
  -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password \
  neo4j:latest
```

#### Windows
Download from https://neo4j.com/download-center/

#### Linux (Ubuntu/Debian)
```bash
wget -O - https://debian.neo4j.com/neotechnology.gpg.key | sudo apt-key add -
echo 'deb https://debian.neo4j.com stable latest' | sudo tee /etc/apt/sources.list.d/neo4j.list
sudo apt update
sudo apt install neo4j
```

### 2. Start Neo4j Service

#### Using Brew:
```bash
brew services start neo4j
```

#### Using Docker:
```bash
docker start neo4j
```

#### Using Neo4j Desktop:
- Download from https://neo4j.com/download/
- Create a new project and database
- Set initial password

### 3. Prepare Data Files

Convert JSON data to CSV format (Neo4j's preferred import format):

```bash
# Using Python
python3 << 'EOF'
import json
import csv

# Convert normalized_quran.json to CSV
with open('normalized_quran.json') as f:
    data = json.load(f)

with open('normalized_quran.csv', 'w', newline='') as f:
    if data['verses']:
        writer = csv.DictWriter(f, fieldnames=data['verses'][0].keys())
        writer.writeheader()
        writer.writerows(data['verses'])

# Convert physics_principles.json to CSV
with open('physics_principles.json') as f:
    data = json.load(f)

with open('physics_principles.csv', 'w', newline='') as f:
    if data['principles']:
        writer = csv.DictWriter(f, fieldnames=data['principles'][0].keys())
        writer.writeheader()
        writer.writerows(data['principles'])

# Convert mathematics_principles.json to CSV
with open('mathematics_principles.json') as f:
    data = json.load(f)

with open('mathematics_principles.csv', 'w', newline='') as f:
    if data['principles']:
        writer = csv.DictWriter(f, fieldnames=data['principles'][0].keys())
        writer.writeheader()
        writer.writerows(data['principles'])
EOF
```

### 4. Copy CSV Files to Neo4j Import Directory

```bash
# Docker
docker cp normalized_quran.csv neo4j:/var/lib/neo4j/import/
docker cp physics_principles.csv neo4j:/var/lib/neo4j/import/
docker cp mathematics_principles.csv neo4j:/var/lib/neo4j/import/

# Local installation (path varies by OS)
# macOS: ~/Library/Application\ Support/Neo4j\ Desktop/relate-data/dbmss/[db-name]/import/
# Linux: /var/lib/neo4j/import/
# Windows: C:\Users\[username]\AppData\Roaming\Neo4j Desktop\relate-data\dbmss\[db-name]\import\
```

### 5. Connect to Neo4j

#### Using Neo4j Browser
- Open http://localhost:7474 (or your Docker host)
- Default credentials: neo4j / password
- Change password on first login

#### Using Command Line
```bash
# Using cypher-shell
cypher-shell -u neo4j -p password

# Docker
docker exec -it neo4j cypher-shell -u neo4j -p password
```

### 6. Load the Knowledge Graphs

#### Option A: Execute Cypher Files Directly

Copy and paste the contents of the Cypher files into Neo4j Browser console, or execute in batches:

```cypher
// Step 1: Create indexes and constraints (from verse_relationships.cypher)
// Copy PHASE 1 section

// Step 2: Load verse data (PHASE 2)
// Copy PHASE 2 section

// Step 3-10: Build relationships and tags
// Continue with remaining phases
```

#### Option B: Command Line Execution

```bash
# Using cypher-shell
cat verse_relationships.cypher | cypher-shell -u neo4j -p password

# Or run specific section
cypher-shell -u neo4j -p password < verse_relationships.cypher
```

#### Option C: Using Python Driver

```python
from neo4j import GraphDatabase

driver = GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j", "password"))

with open('verse_relationships.cypher') as f:
    cypher_script = f.read()
    # Split by semicolons and execute individual statements
    statements = [s.strip() for s in cypher_script.split(';') if s.strip()]

    with driver.session() as session:
        for statement in statements:
            try:
                session.run(statement)
                print(f"✓ Executed: {statement[:50]}...")
            except Exception as e:
                print(f"✗ Error: {e}")

driver.close()
```

## Data Structure

### Verse Node Properties

```
Verse {
  id: String (unique) - Format: "surah_ayah" e.g., "1_1"
  surah: Integer - Surah number (1-114)
  surah_name_ar: String - Arabic surah name
  surah_name_en: String - English surah name
  ayah: Integer - Verse number within surah
  text_ar: Arabic text reference
  text_en: English text reference
  hash: String - Content hash for integrity verification
  source: String - Data source
  created_at: DateTime - Creation timestamp
}
```

### Concept Node Properties

```
Concept {
  id: String (unique) - Principle ID + "_concept"
  name: String - Concept name
  domain: String - Scientific domain (physics, mathematics, etc.)
  type: String - Type (physics or mathematics)
  definition: String - Concept definition
  quranic_references: List - Array of Quranic references
  mathematical_formulation: String - Math formula if applicable
  frequency: Integer - Occurrence frequency in Quran
  confidence: Float - Confidence score (0-1)
  created_at: DateTime - Creation timestamp
}
```

### Principle Node Properties

```
Principle {
  id: String (unique) - Principle ID e.g., "PHYS_001"
  name: String - Principle name
  type: String - Type (physics or mathematics)
  quranic_reference: String - Main Quranic reference
  quranic_text: String - Quranic verse text
  scientific_principle: String - Scientific interpretation
  mathematical_formulation: String - Mathematical expression
  domains: List - Related domains
  applications: List - Real-world applications
  frequency: Integer - Mention count in corpus
  confidence: Float - Confidence score (0-1)
  created_at: DateTime - Creation timestamp
}
```

### Relationship Types

#### Verse Relationships

| Type | Weight | Purpose |
|------|--------|---------|
| THEMATIC_SIMILARITY | 0.6-1.0 | Semantic similarity between verses |
| TEXTUAL_REFERENCE | 0.5-1.0 | Direct verse references |
| LINGUISTIC | 0.25-1.0 | Word overlap and vocabulary similarity |
| NARRATIVE | 0.7-1.0 | Story arcs and narrative sequences |
| CORROBORATIVE | 0.8-1.0 | Verse repetition and reinforcement |
| TAGGED_WITH | 0.85 | Thematic categorization |

#### Concept Relationships

| Type | Weight | Purpose |
|------|--------|---------|
| PART_OF | 0.75-0.9 | Hierarchical composition |
| CONTRASTS_WITH | 0.6-0.7 | Conceptual opposition |
| IMPLIES | 0.75-0.85 | Logical consequence |
| EXEMPLIFIED_BY | 0.85-0.9 | Concrete examples |
| RELATED_TO | 0.5-0.9 | General connections |
| IN_DOMAIN | 1.0 | Domain membership |
| HAS_APPLICATION | 0.85-0.9 | Practical applications |

## Common Query Examples

### 1. Find All Verses in a Surah

```cypher
MATCH (v:Verse {surah: 1})
RETURN v.surah, v.ayah, v.text_en, v.surah_name_en
ORDER BY v.ayah
```

### 2. Find Most Connected Verses

```cypher
MATCH (v:Verse)
RETURN v.id, v.text_en,
       SIZE((v)-[:THEMATIC_SIMILARITY]->()) +
       SIZE((v)<-[:THEMATIC_SIMILARITY]-()) AS total_relationships
ORDER BY total_relationships DESC
LIMIT 20
```

### 3. Find Verses Related to a Specific Theme

```cypher
MATCH (v:Verse)-[r:THEMATIC_SIMILARITY]-(v2:Verse)
WHERE v.id = "1_1"
  AND r.weight > 0.8
RETURN v2.surah, v2.ayah, v2.text_en, r.weight
ORDER BY r.weight DESC
LIMIT 10
```

### 4. Find Narrative Arc in a Surah

```cypher
MATCH path = (v1:Verse)-[:NARRATIVE*1..10]->(v2:Verse)
WHERE v1.surah = 7
  AND v1.ayah < v2.ayah
RETURN path
LIMIT 5
```

### 5. Find Concepts in Physics Domain

```cypher
MATCH (c:Concept)-[:IN_DOMAIN]->(d:Domain {name: 'physics'})
RETURN c.name, c.definition, c.frequency
ORDER BY c.frequency DESC
```

### 6. Find Concept Relationships Chain

```cypher
MATCH path = (c1:Concept)-[*1..3]-(c2:Concept)
WHERE c1.name = 'Gravitational Principles'
  AND c2.name CONTAINS 'Orbital'
RETURN path, length(path) AS hops
```

### 7. Find Principles Referenced in Specific Verses

```cypher
MATCH (p:Principle)-[r:REFERENCED_IN]->(v:Verse)
WHERE v.surah = 51 AND v.ayah = 47
RETURN p.id, p.name, p.scientific_principle, p.quranic_text
```

### 8. Find Cross-Domain Concept Bridges

```cypher
MATCH (c1:Concept)-[r:RELATED_TO]-(c2:Concept)
WHERE c1.domain <> c2.domain
  AND r.weight > 0.7
RETURN c1.name, c1.domain, c2.name, c2.domain, r.weight
ORDER BY r.weight DESC
LIMIT 15
```

### 9. Find Verses with Most Thematic Tags

```cypher
MATCH (v:Verse)-[:TAGGED_WITH]->(t:Theme)
RETURN v.id, v.text_en,
       COLLECT(t.name) AS themes,
       COUNT(t) AS theme_count
ORDER BY theme_count DESC
LIMIT 10
```

### 10. Analyze Concept Degree Distribution

```cypher
MATCH (c:Concept)
RETURN c.domain,
       COUNT(*) AS concept_count,
       AVG(SIZE((c)-[:RELATED_TO]->()) +
           SIZE((c)<-[:RELATED_TO]-()) +
           SIZE((c)-[:PART_OF]->()) +
           SIZE((c)<-[:PART_OF]-()))  AS avg_degree,
       MAX(SIZE((c)-[:RELATED_TO]->()) +
           SIZE((c)<-[:RELATED_TO]-()) +
           SIZE((c)-[:PART_OF]->()) +
           SIZE((c)<-[:PART_OF]-()))  AS max_degree
GROUP BY c.domain
ORDER BY avg_degree DESC
```

## Advanced Queries

### Full-Text Search Across Verses

```cypher
MATCH (v:Verse)
WHERE v.text_en CONTAINS 'mercy' OR v.text_en CONTAINS 'justice'
RETURN v.surah, v.ayah, v.text_en
ORDER BY v.surah, v.ayah
LIMIT 20
```

### Find Verse Clusters Using Community Detection

```cypher
CALL apoc.algo.louvain.stream('Verse', 'THEMATIC_SIMILARITY', {iterations: 10})
YIELD nodeId, community
WITH nodeId, community
MATCH (v:Verse) WHERE id(v) = nodeId
RETURN community, COUNT(*) AS cluster_size, COLLECT(v.id) AS verses
ORDER BY cluster_size DESC
LIMIT 10
```

### Calculate Centrality Measures

```cypher
CALL apoc.centrality.betweenness.stream('Verse', 'THEMATIC_SIMILARITY', {directed: false})
YIELD nodeId, centrality
MATCH (v:Verse) WHERE id(v) = nodeId
RETURN v.id, v.text_en, centrality
ORDER BY centrality DESC
LIMIT 20
```

### Find Concept Influence Networks

```cypher
MATCH (p1:Principle)-[r1:PART_OF|IMPLIES]->(c1:Concept)
MATCH (c1)-[r2:RELATED_TO*1..2]-(c2:Concept)
MATCH (c2)<-[r3:PART_OF|DERIVED_FROM]-(p2:Principle)
WHERE p1 <> p2
RETURN p1.name, COLLECT(DISTINCT c2.name) AS influenced_concepts, COUNT(DISTINCT p2) AS influenced_principles
```

## Performance Tuning

### Index Status Check

```cypher
SHOW INDEXES
```

### Query Performance Analysis

```cypher
PROFILE MATCH (v:Verse)-[:THEMATIC_SIMILARITY]-(v2:Verse)
WHERE v.surah = 1
RETURN COUNT(v2)
```

### Cache Warming (Execute on startup)

```cypher
// Warm up indexes
MATCH (v:Verse) WHERE v.surah = 1 RETURN COUNT(v);
MATCH (c:Concept) WHERE c.domain = 'physics' RETURN COUNT(c);
MATCH ()-[r:RELATED_TO]->() WHERE r.weight > 0.8 RETURN COUNT(r);
```

### Memory Optimization

```cypher
// Clear unused relationships periodically
MATCH ()-[r:DEPRECATED]->() DELETE r;

// Archive old data
MATCH (v:Verse) WHERE v.created_at < date('2025-01-01')
WITH v LIMIT 1000
CALL apoc.trigger.install('archive-trigger')
```

### Configuration Recommendations

Add to `neo4j.conf`:

```properties
# Memory settings
dbms.memory.heap.initial_size=2g
dbms.memory.heap.max_size=4g
dbms.memory.pagecache.size=2g

# Connection pool
dbms.connector.bolt.thread_pool_size=400
dbms.connector.bolt.thread_pool_queue_size=5000

# Query settings
dbms.transaction.timeout=600s
dbms.query_max_execution_time=0

# Performance
dbms.cypher.planning=cost
dbms.cypher.statistics_divergence_threshold=0.5
```

## Backup and Recovery

### Backup

```bash
# Using Neo4j dump utility
neo4j-admin database dump neo4j --to-path=./backups/neo4j-backup.dump

# Using Docker
docker exec neo4j neo4j-admin database dump neo4j --to-path=/backups/neo4j.dump
docker cp neo4j:/backups/neo4j.dump ./
```

### Restore

```bash
# Stop Neo4j first
docker stop neo4j

# Restore from backup
docker exec neo4j neo4j-admin database load neo4j --from-path=/backups/neo4j.dump --overwrite

# Start Neo4j
docker start neo4j
```

## Troubleshooting

### Out of Memory

```cypher
// Reduce batch sizes in load queries
LOAD CSV WITH HEADERS FROM 'file:///verses.csv' AS row
WITH collect(row) AS rows, collect(row)[..1000] AS batch
UNWIND batch AS row
CREATE (v:Verse {...})
```

### Slow Queries

```cypher
// Check execution plan
EXPLAIN MATCH (v:Verse)-[r:THEMATIC_SIMILARITY]-(v2:Verse)
WHERE v.surah = 1 AND r.weight > 0.8
RETURN v, v2

// Add missing indexes if needed
CREATE INDEX ON :Verse(surah, ayah)
```

### Connection Issues

```bash
# Check Neo4j status
docker ps | grep neo4j

# Check logs
docker logs neo4j | tail -50

# Restart service
docker restart neo4j
```

## API Examples

### Using Python (neo4j library)

```python
from neo4j import GraphDatabase

class QuranKnowledgeGraph:
    def __init__(self, uri, user, password):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def close(self):
        self.driver.close()

    def get_verse(self, surah, ayah):
        with self.driver.session() as session:
            result = session.run(
                "MATCH (v:Verse {surah: $surah, ayah: $ayah}) "
                "RETURN v.text_en, v.text_ar",
                surah=surah, ayah=ayah
            )
            return result.single()

    def find_related_verses(self, verse_id, limit=10):
        with self.driver.session() as session:
            result = session.run(
                "MATCH (v1:Verse {id: $id})-[r:THEMATIC_SIMILARITY]-(v2:Verse) "
                "WHERE r.weight > 0.7 "
                "RETURN v2.id, v2.text_en, r.weight "
                "ORDER BY r.weight DESC LIMIT $limit",
                id=verse_id, limit=limit
            )
            return list(result)

# Usage
graph = QuranKnowledgeGraph("bolt://localhost:7687", "neo4j", "password")
verse = graph.get_verse(1, 1)
related = graph.find_related_verses("1_1")
graph.close()
```

### Using JavaScript (neo4j library)

```javascript
const neo4j = require('neo4j-driver');

const driver = neo4j.driver('bolt://localhost:7687',
  neo4j.auth.basic('neo4j', 'password')
);

async function findVersesByTheme(surah) {
  const session = driver.session();
  try {
    const result = await session.run(
      'MATCH (v:Verse {surah: $surah}) ' +
      'RETURN v.ayah, v.text_en ORDER BY v.ayah',
      { surah: surah }
    );
    return result.records;
  } finally {
    await session.close();
  }
}

// Usage
findVersesByTheme(1).then(records => {
  records.forEach(record => {
    console.log(record.get('v.text_en'));
  });
});
```

## Integration with Quran Frontier

These knowledge graphs can be integrated with other Quran Frontier components:

1. **Embeddings**: Use verse embeddings to enhance similarity calculations
2. **Algorithms**: Apply graph algorithms for pattern discovery
3. **APIs**: Build REST APIs using these Cypher queries
4. **Visualization**: Use Neo4j visualization tools or export to Gephi/D3.js

## Further Reading

- [Neo4j Documentation](https://neo4j.com/docs/)
- [Cypher Query Language](https://neo4j.com/docs/cypher-manual/)
- [APOC Library](https://neo4j.com/docs/apoc/current/)
- [Graph Algorithms](https://neo4j.com/docs/graph-data-science/current/)

## Contributing

To extend these knowledge graphs:

1. Add new relationship types in PHASE sections
2. Update indexes when adding new properties
3. Test performance with larger datasets
4. Document new query patterns
5. Submit improvements via pull request

## License

These knowledge graph scripts are part of the Quran Frontier project and follow the same license as the parent project.

---

**Last Updated**: 2026-03-16
**Status**: Production-Ready
**Maintainers**: Quran Frontier Team

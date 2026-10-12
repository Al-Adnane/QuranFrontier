# Neo4j Knowledge Graph - Quick Start Guide

Get up and running with Neo4j Knowledge Graphs for Quranic analysis in minutes.

## Prerequisites

- Docker (recommended) or Neo4j Desktop
- Python 3.7+
- Git

## 1. Start Neo4j (Choose One)

### Option A: Docker (Recommended)

```bash
# Navigate to knowledge-graph directory
cd quran/knowledge-graph

# Start Neo4j container
docker-compose up -d

# Verify it's running
docker logs quran-knowledge-graph

# Access Neo4j Browser
# Open http://localhost:7474 in browser
# Default: neo4j / quran-frontier-2026
```

### Option B: Docker (Quick)

```bash
docker run -d \
  --name neo4j \
  -p 7474:7474 \
  -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password \
  -e NEO4J_PLUGINS='["apoc"]' \
  neo4j:latest
```

### Option C: Local Installation

```bash
# macOS
brew services start neo4j

# Linux (Ubuntu)
sudo systemctl start neo4j

# Windows: Start from Neo4j Desktop
```

## 2. Prepare Data Files

Convert JSON to CSV format:

```bash
# Navigate to data directory
cd /Users/mac/Desktop/QuranFrontier/quran

# Run setup script
python3 knowledge-graph/setup.py \
  --quran normalized_quran.json \
  --physics sciences/principles/physics_principles.json \
  --math sciences/principles/mathematics_principles.json \
  --save-config
```

This creates:
- `knowledge-graph/import/normalized_quran.csv`
- `knowledge-graph/import/physics_principles.csv`
- `knowledge-graph/import/mathematics_principles.csv`
- `knowledge-graph/config.json`

## 3. Copy CSV to Neo4j Import

```bash
# Docker
docker cp knowledge-graph/import/. quran-knowledge-graph:/var/lib/neo4j/import/

# Local (macOS)
cp knowledge-graph/import/*.csv ~/Library/Application\ Support/Neo4j\ Desktop/relate-data/dbmss/[db-name]/import/

# Linux
cp knowledge-graph/import/*.csv /var/lib/neo4j/import/
```

## 4. Load Knowledge Graphs

### Via Neo4j Browser

1. Open http://localhost:7474
2. Login with credentials (neo4j / quran-frontier-2026)
3. Copy-paste content from `verse_relationships.cypher` into console
4. Execute section by section (PHASE 1 → 10)
5. Repeat with `concept_graph.cypher`

### Via Command Line

```bash
# Using cypher-shell (Docker)
cat knowledge-graph/verse_relationships.cypher | \
  docker exec -i quran-knowledge-graph cypher-shell -u neo4j -p quran-frontier-2026

cat knowledge-graph/concept_graph.cypher | \
  docker exec -i quran-knowledge-graph cypher-shell -u neo4j -p quran-frontier-2026
```

### Via Python Script

```python
from neo4j import GraphDatabase

driver = GraphDatabase.driver(
    "bolt://localhost:7687",
    auth=("neo4j", "quran-frontier-2026")
)

def load_cypher_script(script_file):
    with open(script_file) as f:
        statements = [s.strip() for s in f.read().split(';') if s.strip()]

    with driver.session() as session:
        for stmt in statements:
            try:
                session.run(stmt)
                print(f"✓ {stmt[:40]}...")
            except Exception as e:
                print(f"✗ {e}")

# Load scripts
load_cypher_script('knowledge-graph/verse_relationships.cypher')
load_cypher_script('knowledge-graph/concept_graph.cypher')

driver.close()
```

## 5. Verify Installation

Run validation queries:

```cypher
// Count nodes
MATCH (v:Verse) RETURN COUNT(v) AS verses;
MATCH (c:Concept) RETURN COUNT(c) AS concepts;
MATCH (p:Principle) RETURN COUNT(p) AS principles;

// Check relationships
MATCH ()-[r]->() RETURN type(r), COUNT(r) ORDER BY COUNT(r) DESC;

// Sample verse
MATCH (v:Verse {surah: 1, ayah: 1}) RETURN v.text_en;
```

## 6. Run Sample Queries

From `query_examples.cypher`:

```cypher
# Find verses in a surah
MATCH (v:Verse {surah: 1})
RETURN v.surah, v.ayah, v.text_en
ORDER BY v.ayah;

# Find related verses
MATCH (v1:Verse {id: "1_1"})-[r:THEMATIC_SIMILARITY]-(v2:Verse)
WHERE r.weight > 0.8
RETURN v2.id, v2.text_en, r.weight
ORDER BY r.weight DESC
LIMIT 10;

# Find physics concepts
MATCH (c:Concept {type: 'physics'})-[:IN_DOMAIN]->(d:Domain)
RETURN c.name, c.definition, d.name
LIMIT 20;

# Find principle-verse connections
MATCH (p:Principle)-[:REFERENCED_IN]->(v:Verse)
WHERE p.type = 'physics'
RETURN p.name, v.surah, v.ayah
LIMIT 15;
```

## 7. Access Web Interface

### Neo4j Browser
- **URL**: http://localhost:7474
- **User**: neo4j
- **Password**: quran-frontier-2026

### Features
- Query editor with syntax highlighting
- Visualization of results (nodes/relationships)
- Query history and favoriting
- Database information

## File Structure

```
quran/knowledge-graph/
├── verse_relationships.cypher    # Verse graph creation
├── concept_graph.cypher          # Concept graph creation
├── query_examples.cypher         # 100+ example queries
├── setup.py                      # Data conversion script
├── README.md                     # Complete documentation
├── QUICKSTART.md                 # This file
├── docker-compose.yml            # Docker configuration
├── import/                       # CSV files (after setup)
│   ├── normalized_quran.csv
│   ├── physics_principles.csv
│   └── mathematics_principles.csv
└── export/                       # Query results (after export)
```

## Common Tasks

### Stop Neo4j
```bash
docker-compose down
# or
docker stop quran-knowledge-graph
```

### Restart Neo4j
```bash
docker-compose restart
# or
docker restart quran-knowledge-graph
```

### View Logs
```bash
docker logs -f quran-knowledge-graph
```

### Clear Database
```cypher
MATCH (n) DETACH DELETE n;
```

### Backup Database
```bash
docker exec quran-knowledge-graph neo4j-admin database dump neo4j \
  --to-path=/var/lib/neo4j/export/backup.dump
docker cp quran-knowledge-graph:/var/lib/neo4j/export/backup.dump ./
```

### Restore from Backup
```bash
docker cp backup.dump quran-knowledge-graph:/var/lib/neo4j/import/
docker exec quran-knowledge-graph neo4j-admin database load neo4j \
  --from-path=/var/lib/neo4j/import/backup.dump --overwrite
```

## Troubleshooting

### "Connection refused"
```bash
# Check if container is running
docker ps | grep neo4j

# If not, start it
docker-compose up -d

# Check logs
docker logs quran-knowledge-graph
```

### "Out of memory"
Edit `docker-compose.yml`:
```yaml
NEO4J_dbms_memory_heap_max__size: 8g  # Increase from 4g
```

### "CSV not found"
```bash
# Verify CSV files exist
ls -la knowledge-graph/import/

# Copy to Docker
docker cp knowledge-graph/import/ quran-knowledge-graph:/var/lib/neo4j/
```

### "Permission denied" (Linux)
```bash
sudo chown 7474:7474 knowledge-graph/import/
sudo chmod 755 knowledge-graph/import/
```

## Performance Tips

1. **Indexes**: Already created in PHASE 1 of scripts
2. **Batch Size**: Load data in batches of 1000-5000
3. **Query Planning**: Use `EXPLAIN` or `PROFILE` before large queries
4. **Caching**: Results are automatically cached for 10s

## Next Steps

1. **Explore Data**: Use `query_examples.cypher`
2. **Custom Queries**: Write Cypher queries for your needs
3. **Integrate APIs**: Build REST APIs using these queries
4. **Visualize**: Export for D3.js, Gephi, or Cytoscape
5. **Analyze**: Use graph algorithms for clustering and ranking

## Resources

- [Neo4j Manual](https://neo4j.com/docs/cypher-manual/)
- [Query Examples](query_examples.cypher)
- [Full Documentation](README.md)
- [APOC Library](https://neo4j.com/docs/apoc/)
- [Graph Algorithms](https://neo4j.com/docs/graph-data-science/)

## Support

For issues:
1. Check logs: `docker logs quran-knowledge-graph`
2. Review README.md troubleshooting section
3. Check Neo4j documentation
4. Verify data files are correct format

---

**Ready to explore?** Open http://localhost:7474 and start querying!

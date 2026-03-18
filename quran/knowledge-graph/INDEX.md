# Neo4j Knowledge Graphs for Quran Frontier - Complete Index

## Overview
Comprehensive Neo4j knowledge graph implementation for Quranic verse analysis and scientific principle mapping. Contains 6,236 verses and 1,000+ scientific concepts with sophisticated relationship networks.

**Location**: `/Users/mac/Desktop/QuranFrontier/quran/knowledge-graph/`

---

## Files by Purpose

### Getting Started
1. **QUICKSTART.md** - Fast-track setup (read this first)
   - 5-minute setup guide
   - Docker quick launch
   - Sample queries
   - Common troubleshooting

2. **README.md** - Complete documentation
   - Full installation guide (all platforms)
   - Data schema reference
   - 10+ query examples
   - Performance tuning
   - API examples (Python, JavaScript)

### Graph Creation Scripts

3. **verse_relationships.cypher** (299 lines)
   - Creates 6,236 Verse nodes
   - 5 relationship types (THEMATIC_SIMILARITY, TEXTUAL_REFERENCE, LINGUISTIC, NARRATIVE, CORROBORATIVE)
   - 24 semantic themes (TAGGED_WITH)
   - 10-phase setup with validation

4. **concept_graph.cypher** (541 lines)
   - Creates 1,000+ Concept nodes from principles
   - 15 scientific domains
   - 8 relationship types (PART_OF, CONTRASTS_WITH, IMPLIES, EXEMPLIFIED_BY, RELATED_TO, etc.)
   - 15+ applications
   - 16-phase setup with performance optimization

### Query Examples

5. **query_examples.cypher** (481 lines)
   - 60+ production-ready queries
   - 15 query categories
   - Common use cases
   - Advanced patterns
   - Graph algorithms
   - Data validation

### Automation & Setup

6. **setup.py** (333 lines, executable)
   - Converts JSON to CSV for Neo4j import
   - Data validation
   - Configuration generation
   - Error handling
   - Status reporting

7. **docker-compose.yml** (78 lines)
   - Neo4j container configuration
   - APOC plugin setup
   - Memory optimization
   - Volume mounts
   - Health checks

### Configuration

8. **config.template.json** (216 lines)
   - Connection settings
   - Performance tuning
   - Database schema
   - Backup configuration
   - Relationship definitions
   - Copy to `config.json` and customize

### Reference

9. **MANIFEST.md** (386 lines)
   - Complete file inventory
   - Detailed component descriptions
   - Statistics and metrics
   - Schema reference
   - Integration points

10. **INDEX.md** (this file)
    - Navigation guide
    - File purposes
    - Quick reference

---

## Setup Workflow

### Step 1: Choose Your Platform
- **Docker** (Recommended): See QUICKSTART.md option A
- **Local**: See README.md installation section
- **Desktop**: Neo4j Desktop app

### Step 2: Prepare Data
```bash
python3 setup.py \
  --quran normalized_quran.json \
  --physics sciences/principles/physics_principles.json \
  --math sciences/principles/mathematics_principles.json \
  --save-config
```

### Step 3: Start Neo4j
**Docker**:
```bash
docker-compose up -d
```

**Local**: Follow README.md platform-specific instructions

### Step 4: Load Graphs

**Option A - Neo4j Browser**:
1. Open http://localhost:7474
2. Execute verse_relationships.cypher sections
3. Execute concept_graph.cypher sections

**Option B - Command Line**:
```bash
cat verse_relationships.cypher | docker exec -i quran-knowledge-graph cypher-shell
cat concept_graph.cypher | docker exec -i quran-knowledge-graph cypher-shell
```

### Step 5: Verify & Query
From query_examples.cypher:
```cypher
MATCH (v:Verse {surah: 1}) RETURN COUNT(v);
MATCH (c:Concept) RETURN COUNT(c);
MATCH ()-[r]->() RETURN type(r), COUNT(r);
```

---

## Quick Reference

### Connection Details
- **URL**: http://localhost:7474
- **Bolt**: bolt://localhost:7687
- **User**: neo4j
- **Password**: quran-frontier-2026 (Docker) or your choice (local)

### Key Statistics
| Item | Count |
|------|-------|
| Total Verses | 6,236 |
| Total Concepts | 1,000+ |
| Principles | 20 (12 physics + 8 math) |
| Domains | 15 |
| Themes | 24 |
| Applications | 15+ |
| Query Examples | 60+ |

### File Sizes
| File | Size | Lines |
|------|------|-------|
| verse_relationships.cypher | 10 KB | 299 |
| concept_graph.cypher | 19 KB | 541 |
| query_examples.cypher | 16 KB | 481 |
| setup.py | 11 KB | 333 |
| README.md | 16 KB | 650 |
| QUICKSTART.md | 7.5 KB | 324 |
| MANIFEST.md | 12 KB | 386 |

### Common Commands

**Start Neo4j**:
```bash
docker-compose up -d
```

**Stop Neo4j**:
```bash
docker-compose down
```

**View Logs**:
```bash
docker logs -f quran-knowledge-graph
```

**Clear Database**:
```cypher
MATCH (n) DETACH DELETE n;
```

**Backup**:
```bash
docker exec quran-knowledge-graph neo4j-admin database dump neo4j \
  --to-path=/var/lib/neo4j/export/backup.dump
```

---

## Relationship Types Summary

### Verse-to-Verse (6 types)
- **THEMATIC_SIMILARITY**: 0.6-1.0 weight (semantic similarity)
- **TEXTUAL_REFERENCE**: 0.5-1.0 weight (direct verse references)
- **LINGUISTIC**: 0.25-1.0 weight (vocabulary overlap)
- **NARRATIVE**: 0.7-1.0 weight (story sequences)
- **CORROBORATIVE**: 0.8-1.0 weight (verse repetitions)
- **TAGGED_WITH**: 0.85 weight (thematic categorization)

### Concept-to-Concept (8 types)
- **PART_OF**: 0.75-0.9 weight (hierarchical)
- **CONTRASTS_WITH**: 0.6-0.7 weight (opposition)
- **IMPLIES**: 0.75-0.85 weight (logical consequence)
- **EXEMPLIFIED_BY**: 0.85-0.9 weight (examples)
- **RELATED_TO**: 0.5-0.9 weight (general connection)
- **IN_DOMAIN**: 1.0 weight (category)
- **HAS_APPLICATION**: 0.85-0.9 weight (practical use)
- **DERIVED_FROM**: 1.0 weight (source)

---

## Domains Included

1. **Cosmology** - Universe structure
2. **Gravity** - Gravitational forces
3. **Mechanics** - Motion and dynamics
4. **Relativity** - Space-time theory
5. **Thermodynamics** - Heat and energy
6. **Arithmetic** - Number theory
7. **Geometry** - Shapes and space
8. **Algebra** - Equations
9. **Proportionality** - Balance and ratios
10. **Optics** - Light phenomena
11. **Meteorology** - Atmospheric science
12. **Hydrology** - Water systems
13. **Astronomy** - Celestial mechanics
14. **Particle Physics** - Subatomic particles
15. **Theology** - Religious principles

---

## Themes Included

prophecy, redemption, guidance, mercy, justice, wisdom, covenant, faith, trial, reward, punishment, knowledge, creation, signs, gratitude, patience, charity, family, community, ethics, law, science, nature, spirituality

---

## Performance Tips

1. **Indexes are automatically created** in PHASE 1 scripts
2. **Batch size**: Process in 1000-record batches
3. **Query planning**: Use PROFILE for optimization
4. **Caching**: Results cached for 10 seconds
5. **Memory**: Allocate 4GB+ for optimal performance

---

## Sample Queries

### Find Verse
```cypher
MATCH (v:Verse {surah: 1, ayah: 1})
RETURN v.text_en;
```

### Find Related Verses
```cypher
MATCH (v1:Verse {id: "1_1"})-[r:THEMATIC_SIMILARITY]-(v2:Verse)
WHERE r.weight > 0.8
RETURN v2.id, r.weight ORDER BY r.weight DESC LIMIT 10;
```

### Find Concepts in Domain
```cypher
MATCH (c:Concept)-[:IN_DOMAIN]->(d:Domain {name: 'cosmology'})
RETURN c.name, c.definition, c.frequency
ORDER BY c.frequency DESC;
```

### Find Verse Statistics
```cypher
MATCH (v:Verse)
RETURN COUNT(v) AS total_verses,
       AVG(SIZE((v)-[:THEMATIC_SIMILARITY]->())) AS avg_connections;
```

---

## Documentation Map

```
knowledge-graph/
├── INDEX.md                    ← You are here
├── QUICKSTART.md               ← Start here for fast setup
├── README.md                   ← Complete reference
├── MANIFEST.md                 ← File inventory
├── verse_relationships.cypher  ← Verse graph creation
├── concept_graph.cypher        ← Concept graph creation
├── query_examples.cypher       ← 60+ ready-to-run queries
├── setup.py                    ← Data preparation automation
├── docker-compose.yml          ← Docker configuration
├── config.template.json        ← Configuration template
└── import/                     ← CSV files (after setup)
    ├── normalized_quran.csv
    ├── physics_principles.csv
    └── mathematics_principles.csv
```

---

## Integration with Quran Frontier

These knowledge graphs integrate with:
- **embeddings**: Verse embedding similarity calculations
- **algorithms**: Graph analysis algorithms
- **APIs**: REST API wrapper
- **visualization**: Export for D3.js, Gephi, Cytoscape
- **machine learning**: Predictive relationship modeling

---

## Troubleshooting Quick Reference

| Problem | Solution |
|---------|----------|
| Container won't start | Check Docker: `docker logs quran-knowledge-graph` |
| Can't connect | Verify port 7687/7474 open, check firewall |
| CSV not found | Run setup.py, verify import/ directory |
| Out of memory | Increase heap: Edit docker-compose.yml |
| Slow queries | Check EXPLAIN plan, add indexes if needed |
| Data missing | Validate CSV files, check load logs |

---

## Support Resources

- **Neo4j Docs**: https://neo4j.com/docs/
- **Cypher Manual**: https://neo4j.com/docs/cypher-manual/
- **APOC Library**: https://neo4j.com/docs/apoc/
- **Graph Algorithms**: https://neo4j.com/docs/graph-data-science/

---

## Version History

**2026-03-16** - v1.0 Initial Release
- verse_relationships.cypher: 6,236 verses, 5 relationships
- concept_graph.cypher: 1,000+ concepts, 8 relationships
- query_examples.cypher: 60+ queries
- Complete documentation suite
- Docker and setup automation

---

## Next Steps

1. **Read**: QUICKSTART.md (5 minutes)
2. **Setup**: Run setup.py and docker-compose
3. **Explore**: Neo4j Browser at http://localhost:7474
4. **Query**: Try examples from query_examples.cypher
5. **Analyze**: Explore your Quranic knowledge graphs

---

**Status**: ✓ Production Ready
**Last Updated**: 2026-03-16
**Maintainer**: Quran Frontier Team

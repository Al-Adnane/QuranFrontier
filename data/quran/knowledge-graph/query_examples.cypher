// Quranic Knowledge Graph - Query Examples
// Common and advanced queries for verse and concept analysis
// Created: 2026-03-16

// =============================================================================
// SECTION 1: VERSE EXPLORATION QUERIES
// =============================================================================

// 1.1 - Find all verses in a specific Surah with full details
MATCH (v:Verse {surah: 1})
RETURN v.surah, v.surah_name_en, v.ayah, v.text_en
ORDER BY v.ayah;

// 1.2 - Search verses by content (case-insensitive)
MATCH (v:Verse)
WHERE toLower(v.text_en) CONTAINS 'mercy'
RETURN v.surah, v.ayah, v.text_en, v.surah_name_en
ORDER BY v.surah, v.ayah
LIMIT 20;

// 1.3 - Get verse statistics
MATCH (v:Verse)
RETURN COUNT(v) AS total_verses,
       COUNT(DISTINCT v.surah) AS total_surahs,
       AVG(SIZE((v)-[:THEMATIC_SIMILARITY]->())) AS avg_relationships;

// 1.4 - Find longest and shortest verses (by text length)
MATCH (v:Verse)
RETURN v.surah, v.ayah, v.text_en, size(v.text_en) AS text_length
ORDER BY text_length DESC
LIMIT 10;

// 1.5 - Find verses with most relationships
MATCH (v:Verse)
WITH v,
     SIZE((v)-[:THEMATIC_SIMILARITY]->()) +
     SIZE((v)<-[:THEMATIC_SIMILARITY]-()) +
     SIZE((v)-[:TEXTUAL_REFERENCE]->()) +
     SIZE((v)<-[:TEXTUAL_REFERENCE]-()) +
     SIZE((v)-[:LINGUISTIC]->()) +
     SIZE((v)<-[:LINGUISTIC]-()) AS total_relationships
WHERE total_relationships > 0
RETURN v.id, v.text_en, total_relationships
ORDER BY total_relationships DESC
LIMIT 20;

// =============================================================================
// SECTION 2: RELATIONSHIP ANALYSIS QUERIES
// =============================================================================

// 2.1 - Find strongly related verse pairs (thematic similarity)
MATCH (v1:Verse)-[r:THEMATIC_SIMILARITY]-(v2:Verse)
WHERE r.weight > 0.8
RETURN v1.id, v2.id, r.weight, r.type
ORDER BY r.weight DESC
LIMIT 20;

// 2.2 - Find verses with weak relationships (similarity < 0.5)
MATCH (v1:Verse)-[r:THEMATIC_SIMILARITY]-(v2:Verse)
WHERE r.weight < 0.5
RETURN v1.id, v2.id, r.weight
LIMIT 10;

// 2.3 - Analyze relationship distribution by type
MATCH ()-[r]->()
WHERE type(r) IN ['THEMATIC_SIMILARITY', 'TEXTUAL_REFERENCE', 'LINGUISTIC', 'NARRATIVE']
RETURN type(r) AS relationship_type,
       COUNT(r) AS count,
       MIN(r.weight) AS min_weight,
       MAX(r.weight) AS max_weight,
       ROUND(AVG(r.weight) * 100) / 100 AS avg_weight;

// 2.4 - Find narrative sequences (consecutive verses)
MATCH (v1:Verse)-[r:NARRATIVE {sequence: 'consecutive'}]->(v2:Verse)
WHERE v1.surah = 7
RETURN v1.ayah, v2.ayah, v1.text_en, v2.text_en
LIMIT 10;

// 2.5 - Find cross-surah narrative connections
MATCH (v1:Verse)-[r:NARRATIVE {sequence: 'story_reference'}]->(v2:Verse)
WHERE v1.surah <> v2.surah
RETURN v1.id, v2.id, r.narrative_weight
LIMIT 20;

// =============================================================================
// SECTION 3: THEMATIC ANALYSIS QUERIES
// =============================================================================

// 3.1 - Find verses tagged with specific themes
MATCH (v:Verse)-[:TAGGED_WITH]->(t:Theme {name: 'mercy'})
RETURN v.surah, v.ayah, v.text_en, t.name
ORDER BY v.surah, v.ayah;

// 3.2 - Count verses per theme
MATCH (v:Verse)-[:TAGGED_WITH]->(t:Theme)
RETURN t.name, COUNT(v) AS verse_count
ORDER BY verse_count DESC;

// 3.3 - Find verses with multiple themes
MATCH (v:Verse)-[:TAGGED_WITH]->(t:Theme)
WITH v, COLLECT(t.name) AS themes, COUNT(t) AS theme_count
WHERE theme_count >= 2
RETURN v.id, themes, theme_count
ORDER BY theme_count DESC
LIMIT 20;

// 3.4 - Find theme co-occurrence patterns
MATCH (v:Verse)-[:TAGGED_WITH]->(t1:Theme)
MATCH (v)-[:TAGGED_WITH]->(t2:Theme)
WHERE t1.name < t2.name
RETURN t1.name, t2.name, COUNT(v) AS co_occurrence
ORDER BY co_occurrence DESC
LIMIT 15;

// =============================================================================
// SECTION 4: ADVANCED PATH FINDING
// =============================================================================

// 4.1 - Find shortest path between two verses
MATCH path = shortestPath(
  (v1:Verse {surah: 1, ayah: 1})-[*1..10]-(v2:Verse {surah: 2, ayah: 1})
)
WHERE v1 <> v2
RETURN path, length(path) AS hops;

// 4.2 - Find all paths up to length 3 between verses
MATCH (v1:Verse {id: "1_1"}), (v2:Verse {id: "2_1"})
MATCH path = (v1)-[*1..3]-(v2)
RETURN path, length(path) AS path_length;

// 4.3 - Find verse "hubs" (highly connected nodes)
MATCH (v:Verse)
WITH v,
     SIZE((v)-[:THEMATIC_SIMILARITY]->()) +
     SIZE((v)<-[:THEMATIC_SIMILARITY]-()) +
     SIZE((v)-[:LINGUISTIC]->()) +
     SIZE((v)<-[:LINGUISTIC]-()) AS degree
WHERE degree > 50
RETURN v.id, v.text_en, degree
ORDER BY degree DESC
LIMIT 10;

// 4.4 - Find disconnected components
CALL apoc.algo.wcc.stream('Verse', 'THEMATIC_SIMILARITY')
YIELD nodeId, component
WITH component, COUNT(*) AS component_size
WHERE component_size > 1
RETURN component, component_size
ORDER BY component_size DESC
LIMIT 20;

// =============================================================================
// SECTION 5: CONCEPT EXPLORATION QUERIES
// =============================================================================

// 5.1 - Find all concepts in a specific domain
MATCH (c:Concept)-[:IN_DOMAIN]->(d:Domain {name: 'cosmology'})
RETURN c.name, c.definition, c.frequency
ORDER BY c.frequency DESC;

// 5.2 - List all scientific domains
MATCH (d:Domain)
WITH d
OPTIONAL MATCH (c:Concept)-[:IN_DOMAIN]->(d)
RETURN d.name, d.description, COUNT(c) AS concept_count
ORDER BY concept_count DESC;

// 5.3 - Find concepts with highest frequency
MATCH (c:Concept)
WHERE c.frequency IS NOT NULL
RETURN c.name, c.domain, c.frequency, c.confidence
ORDER BY c.frequency DESC
LIMIT 20;

// 5.4 - Find principles and their associated concepts
MATCH (p:Principle)
OPTIONAL MATCH (c:Concept)-[:DERIVED_FROM]->(p)
RETURN p.id, p.name, p.type, COUNT(c) AS concept_count
ORDER BY concept_count DESC
LIMIT 20;

// =============================================================================
// SECTION 6: CONCEPT RELATIONSHIP ANALYSIS
// =============================================================================

// 6.1 - Find concept hierarchies (PART_OF relationships)
MATCH (c1:Concept)-[:PART_OF]->(c2:Concept)
RETURN c1.name, c2.name, c1.domain, c2.domain
LIMIT 20;

// 6.2 - Find concept implications
MATCH (c1:Concept)-[r:IMPLIES]->(c2:Concept)
RETURN c1.name, c2.name, r.logic_type, r.reasoning
LIMIT 15;

// 6.3 - Find contrasting concepts
MATCH (c1:Concept)-[r:CONTRASTS_WITH]->(c2:Concept)
RETURN c1.name, c2.name, r.context
LIMIT 10;

// 6.4 - Find concept exemplifications
MATCH (c1:Concept)-[r:EXEMPLIFIED_BY]->(c2:Concept)
RETURN c1.name, c2.name, r.evidence
LIMIT 15;

// 6.5 - Find cross-domain concept bridges
MATCH (c1:Concept)-[r:RELATED_TO]-(c2:Concept)
WHERE c1.domain <> c2.domain
  AND r.weight > 0.7
RETURN c1.name, c1.domain, c2.name, c2.domain, r.weight, r.connection_type
ORDER BY r.weight DESC
LIMIT 20;

// =============================================================================
// SECTION 7: PRINCIPLE-TO-VERSE CONNECTIONS
// =============================================================================

// 7.1 - Find verses that reference specific principles
MATCH (p:Principle)-[:REFERENCED_IN]->(v:Verse)
WHERE p.type = 'physics'
RETURN p.id, p.name, v.surah, v.ayah, v.text_en
LIMIT 20;

// 7.2 - Count verses per principle
MATCH (p:Principle)
OPTIONAL MATCH (p)-[:REFERENCED_IN]->(v:Verse)
RETURN p.id, p.name, COUNT(v) AS verse_count
ORDER BY verse_count DESC
LIMIT 20;

// 7.3 - Find principles with most Quranic citations
MATCH (p:Principle)
WHERE p.frequency IS NOT NULL
RETURN p.name, p.type, p.frequency, p.quranic_reference
ORDER BY p.frequency DESC
LIMIT 15;

// 7.4 - Link mathematics and physics principles through verses
MATCH (m:Principle {type: 'mathematics'})-[:REFERENCED_IN]->(v:Verse)
MATCH (p:Principle {type: 'physics'})-[:REFERENCED_IN]->(v)
RETURN DISTINCT m.name, p.name, v.surah, v.ayah
LIMIT 20;

// =============================================================================
// SECTION 8: STATISTICAL ANALYSIS
// =============================================================================

// 8.1 - Graph statistics summary
MATCH (v:Verse)
WITH COUNT(v) AS verses
MATCH (c:Concept)
WITH vertices, COUNT(c) AS concepts
MATCH (p:Principle)
WITH verses, concepts, COUNT(p) AS principles
MATCH ()-[r]-()
RETURN verses, concepts, principles, COUNT(r) AS total_relationships;

// 8.2 - Concept degree distribution
MATCH (c:Concept)
WITH c,
     SIZE((c)-[:RELATED_TO]->()) +
     SIZE((c)<-[:RELATED_TO]-()) +
     SIZE((c)-[:PART_OF]->()) +
     SIZE((c)<-[:PART_OF]-()) +
     SIZE((c)-[:IMPLIES]->()) +
     SIZE((c)<-[:IMPLIES]-()) AS degree
RETURN c.domain,
       COUNT(*) AS concept_count,
       MIN(degree) AS min_degree,
       MAX(degree) AS max_degree,
       ROUND(AVG(degree) * 100) / 100 AS avg_degree,
       ROUND(PERCENTILE(degree, 0.5) * 100) / 100 AS median_degree
GROUP BY c.domain
ORDER BY avg_degree DESC;

// 8.3 - Relationship weight distribution
MATCH ()-[r:RELATED_TO]->()
WITH r.weight AS weight
RETURN MIN(weight) AS min_weight,
       MAX(weight) AS max_weight,
       ROUND(AVG(weight) * 100) / 100 AS avg_weight,
       ROUND(PERCENTILE(weight, 0.25) * 100) / 100 AS q1,
       ROUND(PERCENTILE(weight, 0.5) * 100) / 100 AS median,
       ROUND(PERCENTILE(weight, 0.75) * 100) / 100 AS q3,
       COUNT(*) AS sample_size;

// 8.4 - Concept frequency analysis
MATCH (c:Concept)
WHERE c.frequency IS NOT NULL
RETURN c.domain,
       COUNT(*) AS concept_count,
       MIN(c.frequency) AS min_freq,
       MAX(c.frequency) AS max_freq,
       ROUND(AVG(c.frequency) * 100) / 100 AS avg_freq
GROUP BY c.domain
ORDER BY avg_freq DESC;

// =============================================================================
// SECTION 9: CENTRALITY MEASURES (requires APOC)
// =============================================================================

// 9.1 - Calculate betweenness centrality for verses
CALL apoc.centrality.betweenness.stream('Verse', 'THEMATIC_SIMILARITY', {directed: false})
YIELD nodeId, centrality
MATCH (v:Verse) WHERE id(v) = nodeId
RETURN v.id, v.text_en, ROUND(centrality * 100) / 100 AS centrality
ORDER BY centrality DESC
LIMIT 20;

// 9.2 - Calculate closeness centrality for concepts
CALL apoc.centrality.closeness.stream('Concept', 'RELATED_TO', {directed: false})
YIELD nodeId, centrality
MATCH (c:Concept) WHERE id(c) = nodeId
RETURN c.name, ROUND(centrality * 100) / 100 AS closeness
ORDER BY closeness DESC
LIMIT 20;

// 9.3 - Calculate PageRank for verses (influence)
CALL apoc.algo.pageRank.stream('Verse', 'THEMATIC_SIMILARITY', {})
YIELD nodeId, score
MATCH (v:Verse) WHERE id(v) = nodeId
RETURN v.id, v.text_en, ROUND(score * 100) / 100 AS pagerank
ORDER BY score DESC
LIMIT 20;

// =============================================================================
// SECTION 10: COMMUNITY DETECTION (requires APOC)
// =============================================================================

// 10.1 - Find verse communities using Louvain algorithm
CALL apoc.algo.louvain.stream('Verse', 'THEMATIC_SIMILARITY', {iterations: 10})
YIELD nodeId, community
MATCH (v:Verse) WHERE id(v) = nodeId
WITH community, COLLECT(v) AS verses, COUNT(v) AS community_size
RETURN community, community_size,
       [v IN verses[0..3] | v.id] AS sample_verses
ORDER BY community_size DESC
LIMIT 20;

// 10.2 - Find concept communities
CALL apoc.algo.louvain.stream('Concept', 'RELATED_TO', {iterations: 10})
YIELD nodeId, community
MATCH (c:Concept) WHERE id(c) = nodeId
WITH community, COLLECT(c.name) AS concepts, COUNT(c) AS size
RETURN community, size, concepts
ORDER BY size DESC
LIMIT 10;

// =============================================================================
// SECTION 11: PATTERN DISCOVERY
// =============================================================================

// 11.1 - Find verses that form "triangles" (3-node cycles)
MATCH (v1:Verse)-[:THEMATIC_SIMILARITY]->(v2:Verse)
       -[:THEMATIC_SIMILARITY]->(v3:Verse)
       -[:THEMATIC_SIMILARITY]->(v1)
RETURN v1.id, v2.id, v3.id
LIMIT 10;

// 11.2 - Find "diamond patterns" in concept relationships
MATCH (c1:Concept)-[:RELATED_TO]->(c2:Concept)
       -[:RELATED_TO]->(c3:Concept)
       -[:RELATED_TO]->(c1),
       (c1)-[:PART_OF]->(c4:Concept)
       <-[:PART_OF]-(c3)
RETURN c1.name, c2.name, c3.name, c4.name
LIMIT 10;

// 11.3 - Find verses with similar relationship patterns
MATCH (v1:Verse)-[:THEMATIC_SIMILARITY]->()
WITH v1, COUNT(*) AS out_degree
MATCH (v2:Verse)-[:THEMATIC_SIMILARITY]->()
WITH v1, v2, out_degree, COUNT(*) AS out_degree2
WHERE out_degree = out_degree2 AND v1.id < v2.id
RETURN v1.id, v2.id, out_degree
LIMIT 20;

// =============================================================================
// SECTION 12: EXPORT AND VISUALIZATION QUERIES
// =============================================================================

// 12.1 - Export verse relationships for visualization
MATCH (v1:Verse)-[r:THEMATIC_SIMILARITY]-(v2:Verse)
WHERE r.weight > 0.8
RETURN v1.id AS source, v2.id AS target, r.weight AS weight, r.type AS type;

// 12.2 - Export concept relationships for visualization
MATCH (c1:Concept)-[r:RELATED_TO]-(c2:Concept)
WHERE r.weight > 0.7
RETURN c1.name AS source, c2.name AS target, r.weight AS weight;

// 12.3 - Create subgraph of specific surah with all relationships
MATCH (v:Verse {surah: 7})
MATCH (v)-[r]-(v2:Verse {surah: 7})
RETURN v.id, v2.id, type(r) AS relationship_type, r.weight
LIMIT 50;

// 12.4 - Export principle-verse-concept connections
MATCH (p:Principle)-[:REFERENCED_IN]->(v:Verse)
MATCH (c:Concept)-[:DERIVED_FROM]->(p)
RETURN p.id, p.name, v.surah, v.ayah, c.name, c.domain;

// =============================================================================
// SECTION 13: PERFORMANCE MONITORING
// =============================================================================

// 13.1 - Get query execution time
PROFILE MATCH (v:Verse {surah: 1})
RETURN COUNT(v);

// 13.2 - Check index usage
SHOW INDEXES;

// 13.3 - Analyze hot nodes (most accessed)
MATCH (v:Verse)
RETURN v.id,
       SIZE((v)-[:THEMATIC_SIMILARITY]->()) + SIZE((v)<-[:THEMATIC_SIMILARITY]-()) AS degree
ORDER BY degree DESC
LIMIT 20;

// 13.4 - Check constraint compliance
SHOW CONSTRAINTS;

// =============================================================================
// SECTION 14: DATA QUALITY CHECKS
// =============================================================================

// 14.1 - Find verses with missing properties
MATCH (v:Verse)
WHERE v.text_en IS NULL OR v.surah IS NULL
RETURN COUNT(v) AS missing_count;

// 14.2 - Find orphaned concepts (no domain)
MATCH (c:Concept)
WHERE NOT (c)-[:IN_DOMAIN]->()
RETURN c.id, c.name, COUNT(*) AS orphaned_count;

// 14.3 - Validate relationship symmetry
MATCH (v1:Verse)-[r:THEMATIC_SIMILARITY]->(v2:Verse)
WHERE NOT (v2)-[:THEMATIC_SIMILARITY]->(v1)
RETURN COUNT(r) AS asymmetric_relationships;

// 14.4 - Find isolated nodes
MATCH (n)
WHERE size((n)-[]-()) = 0
RETURN labels(n) AS node_type, COUNT(n) AS isolated_count
GROUP BY node_type;

// =============================================================================
// SECTION 15: COMPARISON AND DIFF QUERIES
// =============================================================================

// 15.1 - Compare verse connectivity between surahs
MATCH (v:Verse)
WITH v.surah AS surah,
     COUNT(*) AS verse_count,
     AVG(SIZE((v)-[:THEMATIC_SIMILARITY]->()) +
         SIZE((v)<-[:THEMATIC_SIMILARITY]-()))  AS avg_connections
RETURN surah, verse_count, ROUND(avg_connections * 100) / 100 AS avg_connections
ORDER BY avg_connections DESC
LIMIT 20;

// 15.2 - Compare concept domains
MATCH (c:Concept)
RETURN c.domain,
       COUNT(*) AS concept_count,
       COUNT(DISTINCT c.type) AS type_count,
       MIN(c.confidence) AS min_confidence,
       MAX(c.confidence) AS max_confidence
GROUP BY c.domain
ORDER BY concept_count DESC;

// =============================================================================
// NOTES FOR EXECUTION
// =============================================================================
// - Execute these queries in Neo4j Browser or via cypher-shell
// - Queries in SECTION 9-10 require APOC plugin (apoc-core-version-all.jar)
// - Install APOC: copy jar to plugins/ directory and restart Neo4j
// - Adjust LIMIT values for performance tuning
// - Use PROFILE for query plan analysis
// - Cache results for repeated use to improve performance

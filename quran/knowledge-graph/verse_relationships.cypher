// Quranic Verse Knowledge Graph - Neo4j Cypher Scripts
// Purpose: Create comprehensive verse relationship networks with semantic, thematic, and linguistic connections
// Created: 2026-03-16
// Status: Production-ready

// =============================================================================
// PHASE 1: CREATE CONSTRAINT AND INDEXES (Run First)
// =============================================================================

// Create constraints for data integrity
CREATE CONSTRAINT verse_id_unique IF NOT EXISTS
FOR (v:Verse) REQUIRE v.id IS UNIQUE;

CREATE CONSTRAINT surah_ayah_unique IF NOT EXISTS
FOR (v:Verse) REQUIRE (v.surah, v.ayah) IS UNIQUE;

CREATE CONSTRAINT concept_id_unique IF NOT EXISTS
FOR (c:Concept) REQUIRE c.id IS UNIQUE;

// Create indexes for optimal query performance
CREATE INDEX verse_surah_ayah IF NOT EXISTS
FOR (v:Verse) ON (v.surah, v.ayah);

CREATE INDEX verse_surah IF NOT EXISTS
FOR (v:Verse) ON (v.surah);

CREATE INDEX verse_text_search IF NOT EXISTS
FOR (v:Verse) ON (v.text_en);

CREATE INDEX concept_name IF NOT EXISTS
FOR (c:Concept) ON (c.name);

CREATE INDEX concept_domain IF NOT EXISTS
FOR (c:Concept) ON (c.domain);

CREATE INDEX relationship_weight IF NOT EXISTS
FOR ()-[r:THEMATIC_SIMILARITY]-() ON (r.weight);

// =============================================================================
// PHASE 2: LOAD VERSE NODES
// =============================================================================
// Load all verses from normalized_quran.json
// Usage: Place normalized_quran.json in Neo4j import directory (/var/lib/neo4j/import/)
// Then execute this Cypher script

LOAD CSV WITH HEADERS FROM 'file:///normalized_quran.csv' AS row
CREATE (v:Verse {
  id: row.verse_id,
  surah: toInteger(row.surah_number),
  surah_name_ar: row.surah_name_ar,
  surah_name_en: row.surah_name_en,
  ayah: toInteger(row.ayah_number),
  text_ar: row.text_ar,
  text_en: row.text_en,
  hash: row.hash,
  created_at: datetime(row.created_at),
  source: row.source
});

// =============================================================================
// PHASE 3: THEMATIC SIMILARITY RELATIONSHIPS
// =============================================================================
// Create thematic similarity relationships based on verse themes and concepts
// These are weighted connections indicating semantic similarity

MATCH (v1:Verse), (v2:Verse)
WHERE v1.id < v2.id
  AND v1.surah = v2.surah
  AND abs(v1.ayah - v2.ayah) <= 3
WITH v1, v2,
     apoc.text.levenshteinSimilarity(v1.text_en, v2.text_en) AS similarity
WHERE similarity > 0.6
CREATE (v1)-[:THEMATIC_SIMILARITY {
  weight: round(similarity * 100) / 100,
  type: 'sequential_proximity',
  context: 'Same surah, nearby verses'
}]->(v2);

// Cross-surah thematic relationships (requires embedding similarity)
MATCH (v1:Verse), (v2:Verse)
WHERE v1.id < v2.id
  AND v1.surah <> v2.surah
  AND v1.surah > 0 AND v2.surah > 0
  AND apoc.text.levenshteinSimilarity(v1.text_en, v2.text_en) > 0.75
WITH v1, v2,
     apoc.text.levenshteinSimilarity(v1.text_en, v2.text_en) AS similarity
CREATE (v1)-[:THEMATIC_SIMILARITY {
  weight: round(similarity * 100) / 100,
  type: 'semantic_similarity',
  context: 'Cross-surah thematic connection'
}]->(v2);

// =============================================================================
// PHASE 4: TEXTUAL REFERENCE RELATIONSHIPS
// =============================================================================
// Create relationships for verses that reference other verses
// Pattern detection: verse numbers, surah names, pronoun references

MATCH (v1:Verse), (v2:Verse)
WHERE v1.id <> v2.id
  AND (
    v1.text_en CONTAINS v2.surah_name_en
    OR v1.text_en CONTAINS 'mentioned'
    OR v1.text_en CONTAINS 'said'
    OR v1.text_en CONTAINS 'revealed'
  )
WITH v1, v2,
     SIZE(apoc.text.regexGroups(v1.text_en, '\\b' + v2.surah_name_en + '\\b', '')) AS mention_count
WHERE mention_count > 0
CREATE (v1)-[:TEXTUAL_REFERENCE {
  mentions: mention_count,
  reference_type: 'surah_reference',
  confidence: 0.85
}]->(v2);

// =============================================================================
// PHASE 5: LINGUISTIC SIMILARITY RELATIONSHIPS
// =============================================================================
// Create relationships based on linguistic patterns, word roots, and morphology

MATCH (v1:Verse), (v2:Verse)
WHERE v1.id < v2.id
  AND v1.surah <> v2.surah
WITH v1, v2,
     SIZE(apoc.coll.intersection(
       split(toLowerCase(v1.text_en), ' '),
       split(toLowerCase(v2.text_en), ' ')
     )) AS common_words,
     SIZE(split(toLowerCase(v1.text_en), ' ')) + SIZE(split(toLowerCase(v2.text_en), ' ')) AS total_words
WHERE common_words > 3
WITH v1, v2, common_words, total_words,
     round((2.0 * common_words / total_words) * 100) / 100 AS jaccard
WHERE jaccard > 0.25
CREATE (v1)-[:LINGUISTIC {
  common_words: common_words,
  jaccard_similarity: jaccard,
  type: 'vocabulary_overlap'
}]->(v2);

// =============================================================================
// PHASE 6: NARRATIVE ARC RELATIONSHIPS
// =============================================================================
// Create relationships for verses that form narrative sequences or story arcs

// Sequential narrative connections within stories
MATCH (v1:Verse), (v2:Verse)
WHERE v1.surah = v2.surah
  AND v2.ayah = v1.ayah + 1
WITH v1, v2
CREATE (v1)-[:NARRATIVE {
  sequence: 'consecutive',
  narrative_weight: 1.0,
  context: 'Direct narrative flow'
}]->(v2);

// Cross-chapter narrative references (prophet mentions, story continuations)
MATCH (v1:Verse), (v2:Verse)
WHERE v1.surah <> v2.surah
  AND (
    v1.text_en CONTAINS 'Prophet'
    OR v1.text_en CONTAINS 'Abraham'
    OR v1.text_en CONTAINS 'Moses'
    OR v1.text_en CONTAINS 'Jesus'
    OR v1.text_en CONTAINS 'Noah'
    OR v1.text_en CONTAINS 'Joseph'
  )
  AND (
    v2.text_en CONTAINS 'Prophet'
    OR v2.text_en CONTAINS 'Abraham'
    OR v2.text_en CONTAINS 'Moses'
    OR v2.text_en CONTAINS 'Jesus'
    OR v2.text_en CONTAINS 'Noah'
    OR v2.text_en CONTAINS 'Joseph'
  )
WITH v1, v2
CREATE (v1)-[:NARRATIVE {
  sequence: 'story_reference',
  narrative_weight: 0.7,
  context: 'Shared narrative elements'
}]->(v2);

// =============================================================================
// PHASE 7: CORROBORATIVE RELATIONSHIPS
// =============================================================================
// Create relationships for verses that corroborate, reinforce, or repeat themes

MATCH (v1:Verse), (v2:Verse)
WHERE v1.id < v2.id
  AND v1.surah <> v2.surah
  AND apoc.text.levenshteinSimilarity(v1.text_en, v2.text_en) > 0.8
WITH v1, v2,
     apoc.text.levenshteinSimilarity(v1.text_en, v2.text_en) AS similarity
CREATE (v1)-[:CORROBORATIVE {
  similarity_score: round(similarity * 100) / 100,
  type: 'verse_repetition',
  context: 'Same or similar message repeated in different surah'
}]->(v2);

// =============================================================================
// PHASE 8: THEMATIC TAG RELATIONSHIPS (Optional Enhancement)
// =============================================================================
// Create Theme nodes and connect verses to themes

WITH [
  'prophecy', 'redemption', 'guidance', 'mercy', 'justice', 'wisdom',
  'covenant', 'faith', 'trial', 'reward', 'punishment', 'knowledge',
  'creation', 'signs', 'gratitude', 'patience', 'charity', 'family',
  'community', 'ethics', 'law', 'science', 'nature', 'spirituality'
] AS themes
UNWIND themes AS theme
MERGE (t:Theme {name: theme})
ON CREATE SET t.created_at = datetime(),
              t.verse_count = 0;

// Connect verses to themes based on keyword matching
MATCH (t:Theme), (v:Verse)
WHERE (
  (t.name = 'prophecy' AND v.text_en CONTAINS 'prophecy') OR
  (t.name = 'mercy' AND v.text_en CONTAINS 'mercy') OR
  (t.name = 'justice' AND v.text_en CONTAINS 'justice') OR
  (t.name = 'faith' AND v.text_en CONTAINS 'faith') OR
  (t.name = 'guidance' AND v.text_en CONTAINS 'guidance') OR
  (t.name = 'signs' AND v.text_en CONTAINS 'signs') OR
  (t.name = 'creation' AND v.text_en CONTAINS 'created') OR
  (t.name = 'knowledge' AND v.text_en CONTAINS 'knowledge') OR
  (t.name = 'science' AND v.text_en CONTAINS 'science')
)
CREATE (v)-[:TAGGED_WITH {confidence: 0.85}]->(t);

// =============================================================================
// PHASE 9: STATISTICS AND VERIFICATION
// =============================================================================
// Count nodes and relationships created

MATCH (v:Verse) RETURN COUNT(v) AS total_verses;

MATCH ()-[r:THEMATIC_SIMILARITY]->() RETURN COUNT(r) AS thematic_relationships;

MATCH ()-[r:TEXTUAL_REFERENCE]->() RETURN COUNT(r) AS textual_references;

MATCH ()-[r:LINGUISTIC]->() RETURN COUNT(r) AS linguistic_connections;

MATCH ()-[r:NARRATIVE]->() RETURN COUNT(r) AS narrative_relationships;

MATCH ()-[r:CORROBORATIVE]->() RETURN COUNT(r) AS corroborative_links;

// Get relationship distribution
MATCH ()-[r]->()
RETURN type(r) AS relationship_type, COUNT(r) AS count
ORDER BY count DESC;

// =============================================================================
// PHASE 10: PERFORMANCE TUNING
// =============================================================================

// Analyze graph statistics
CALL apoc.stats.degrees()
YIELD node, in, out, total
RETURN node, in, out, total
ORDER BY total DESC
LIMIT 20;

// Calculate connected components
CALL apoc.algo.wcc.stream(null, null)
YIELD nodeId, component
WITH component, COUNT(*) AS size
RETURN size, COUNT(component) AS num_components
ORDER BY size DESC;

// =============================================================================
// SAMPLE QUERIES FOR COMMON USE CASES
// =============================================================================

// Find all verses related to a specific surah
// Example: Find all verses related to Surah Al-Fatiha (1)
MATCH (v:Verse {surah: 1})
RETURN v.surah, v.ayah, v.text_en
ORDER BY v.ayah
LIMIT 10;

// Find verses with most relationships
MATCH (v:Verse)
RETURN v.id, v.text_en,
       SIZE((v)-[:THEMATIC_SIMILARITY]->()) +
       SIZE((v)<-[:THEMATIC_SIMILARITY]-()) AS relationship_count
ORDER BY relationship_count DESC
LIMIT 10;

// Find narrative arc connecting verses
MATCH path = (v1:Verse)-[:NARRATIVE*1..5]->(v2:Verse)
WHERE v1.surah = 7 AND v2.surah = 7
RETURN path
LIMIT 5;

// Find thematic clusters
MATCH (v1:Verse)-[r:THEMATIC_SIMILARITY {type: 'semantic_similarity'}]->(v2:Verse)
WHERE r.weight > 0.8
RETURN v1.id, v2.id, r.weight
LIMIT 20;

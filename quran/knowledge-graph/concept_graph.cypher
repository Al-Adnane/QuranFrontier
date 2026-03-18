// Quranic Concept Knowledge Graph - Neo4j Cypher Scripts
// Purpose: Create comprehensive concept relationship networks linking physics, mathematics,
//          and theological principles extracted from Quranic verses
// Created: 2026-03-16
// Status: Production-ready

// =============================================================================
// PHASE 1: CREATE CONSTRAINTS AND INDEXES
// =============================================================================

// Constraints for data integrity
CREATE CONSTRAINT concept_id_unique IF NOT EXISTS
FOR (c:Concept) REQUIRE c.id IS UNIQUE;

CREATE CONSTRAINT principle_id_unique IF NOT EXISTS
FOR (p:Principle) REQUIRE p.id IS UNIQUE;

CREATE CONSTRAINT domain_name_unique IF NOT EXISTS
FOR (d:Domain) REQUIRE d.name IS UNIQUE;

// Indexes for query performance
CREATE INDEX concept_name IF NOT EXISTS
FOR (c:Concept) ON (c.name);

CREATE INDEX concept_domain IF NOT EXISTS
FOR (c:Concept) ON (c.domain);

CREATE INDEX principle_type IF NOT EXISTS
FOR (p:Principle) ON (p.type);

CREATE INDEX domain_name_idx IF NOT EXISTS
FOR (d:Domain) ON (d.name);

CREATE INDEX relationship_weight_idx IF NOT EXISTS
FOR ()-[r:RELATED_TO]-() ON (r.weight);

// =============================================================================
// PHASE 2: CREATE DOMAIN NODES
// =============================================================================

MERGE (d_cosmology:Domain {name: 'cosmology'})
ON CREATE SET d_cosmology.description = 'Study of the universe, celestial mechanics, and cosmic structure',
              d_cosmology.created_at = datetime();

MERGE (d_gravity:Domain {name: 'gravity'})
ON CREATE SET d_gravity.description = 'Gravitational forces and their effects on matter',
              d_gravity.created_at = datetime();

MERGE (d_mechanics:Domain {name: 'mechanics'})
ON CREATE SET d_mechanics.description = 'Motion, forces, and dynamics of objects',
              d_mechanics.created_at = datetime();

MERGE (d_relativity:Domain {name: 'relativity'})
ON CREATE SET d_relativity.description = 'Special and general relativity theory',
              d_relativity.created_at = datetime();

MERGE (d_thermodynamics:Domain {name: 'thermodynamics'})
ON CREATE SET d_thermodynamics.description = 'Heat, energy, and entropy in systems',
              d_thermodynamics.created_at = datetime();

MERGE (d_arithmetic:Domain {name: 'arithmetic'})
ON CREATE SET d_arithmetic.description = 'Basic mathematical operations and number theory',
              d_arithmetic.created_at = datetime();

MERGE (d_geometry:Domain {name: 'geometry'})
ON CREATE SET d_geometry.description = 'Spatial relationships, shapes, and proportions',
              d_geometry.created_at = datetime();

MERGE (d_algebra:Domain {name: 'algebra'})
ON CREATE SET d_algebra.description = 'Mathematical equations and abstract structures',
              d_algebra.created_at = datetime();

MERGE (d_proportionality:Domain {name: 'proportionality'})
ON CREATE SET d_proportionality.description = 'Balance, equality, and proportional relationships',
              d_proportionality.created_at = datetime();

MERGE (d_optics:Domain {name: 'optics'})
ON CREATE SET d_optics.description = 'Light, vision, and electromagnetic radiation',
              d_optics.created_at = datetime();

MERGE (d_meteorology:Domain {name: 'meteorology'})
ON CREATE SET d_meteorology.description = 'Atmospheric phenomena and weather systems',
              d_meteorology.created_at = datetime();

MERGE (d_hydrology:Domain {name: 'hydrology'})
ON CREATE SET d_hydrology.description = 'Water systems and hydrological cycles',
              d_hydrology.created_at = datetime();

MERGE (d_astronomy:Domain {name: 'astronomy'})
ON CREATE SET d_astronomy.description = 'Celestial bodies and astronomical phenomena',
              d_astronomy.created_at = datetime();

MERGE (d_particle:Domain {name: 'particle physics'})
ON CREATE SET d_particle.description = 'Elementary particles and subatomic physics',
              d_particle.created_at = datetime();

MERGE (d_theology:Domain {name: 'theology'})
ON CREATE SET d_theology.description = 'Religious and spiritual principles',
              d_theology.created_at = datetime();

// =============================================================================
// PHASE 3: LOAD PHYSICS PRINCIPLES
// =============================================================================

// Load physics principles from physics_principles.json
LOAD CSV WITH HEADERS FROM 'file:///physics_principles.csv' AS row
CREATE (p:Principle:Physics {
  id: row.id,
  name: row.name,
  type: 'physics',
  quranic_reference: row.quranic_reference,
  quranic_text: row.quranic_text,
  scientific_principle: row.scientific_principle,
  mathematical_formulation: row.mathematical_formulation,
  modern_science_alignment: row.modern_science_alignment,
  scientific_verification: row.scientific_verification,
  domains: split(row.domains, ','),
  applications: split(row.applications, ','),
  created_at: datetime(),
  frequency: toInteger(row.frequency) OR 1,
  confidence: toFloat(row.confidence) OR 0.85
});

// =============================================================================
// PHASE 4: LOAD MATHEMATICS PRINCIPLES
// =============================================================================

// Load mathematics principles from mathematics_principles.json
LOAD CSV WITH HEADERS FROM 'file:///mathematics_principles.csv' AS row
CREATE (p:Principle:Mathematics {
  id: row.id,
  name: row.name,
  type: 'mathematics',
  quranic_reference: row.quranic_reference,
  quranic_text: row.quranic_text,
  mathematical_principle: row.mathematical_principle,
  mathematical_formulation: row.mathematical_formulation,
  domains: split(row.domains, ','),
  applications: split(row.applications, ','),
  interpretation: row.interpretation,
  created_at: datetime(),
  frequency: toInteger(row.frequency) OR 1,
  confidence: toFloat(row.confidence) OR 0.85
});

// =============================================================================
// PHASE 5: CREATE CONCEPTUAL NODES FROM PRINCIPLES
// =============================================================================

// Extract and create Concept nodes from Physics principles
MATCH (p:Principle:Physics)
WITH p, split(p.domains, ',') AS domains_list
UNWIND domains_list AS domain_str
WITH p, trim(domain_str) AS domain
MERGE (c:Concept {
  id: p.id + '_concept',
  name: p.name,
  domain: domain,
  type: 'physics'
})
ON CREATE SET c.definition = p.scientific_principle,
              c.quranic_references = [p.quranic_reference],
              c.mathematical_formulation = p.mathematical_formulation,
              c.frequency = p.frequency,
              c.confidence = p.confidence,
              c.created_at = datetime();

// Extract and create Concept nodes from Mathematics principles
MATCH (p:Principle:Mathematics)
WITH p, split(p.domains, ',') AS domains_list
UNWIND domains_list AS domain_str
WITH p, trim(domain_str) AS domain
MERGE (c:Concept {
  id: p.id + '_concept',
  name: p.name,
  domain: domain,
  type: 'mathematics'
})
ON CREATE SET c.definition = p.mathematical_principle,
              c.quranic_references = [p.quranic_reference],
              c.mathematical_formulation = p.mathematical_formulation,
              c.frequency = p.frequency,
              c.confidence = p.confidence,
              c.created_at = datetime();

// =============================================================================
// PHASE 6: LINK CONCEPTS TO DOMAIN NODES
// =============================================================================

MATCH (c:Concept), (d:Domain)
WHERE c.domain = d.name
CREATE (c)-[:IN_DOMAIN {
  weight: 1.0,
  created_at: datetime()
}]->(d);

// =============================================================================
// PHASE 7: LINK CONCEPTS TO PRINCIPLES
// =============================================================================

MATCH (c:Concept), (p:Principle)
WHERE p.id = substring(c.id, 0, length(c.id) - 8)
CREATE (c)-[:DERIVED_FROM {
  weight: 1.0,
  created_at: datetime()
}]->(p);

// =============================================================================
// PHASE 8: CREATE PART_OF RELATIONSHIPS (Hierarchical)
// =============================================================================

// Principles are part of domains
MATCH (p:Principle), (d:Domain)
WHERE any(domain IN p.domains WHERE trim(domain) = d.name)
CREATE (p)-[:PART_OF {
  weight: 0.9,
  hierarchy_level: 'principle_to_domain'
}]->(d);

// Sub-principles: gravity is part of mechanics
MATCH (c1:Concept {domain: 'gravity'}), (c2:Concept {domain: 'mechanics'})
WHERE c1 <> c2
CREATE (c1)-[:PART_OF {
  weight: 0.8,
  hierarchy_level: 'specific_to_general'
}]->(c2);

// Optics is part of electromagnetism
MATCH (c1:Concept {domain: 'optics'}), (c2:Concept {domain: 'mechanics'})
WHERE c1 <> c2
CREATE (c1)-[:PART_OF {
  weight: 0.75,
  hierarchy_level: 'specific_to_general'
}]->(c2);

// Thermodynamics is part of mechanics
MATCH (c1:Concept {domain: 'thermodynamics'}), (c2:Concept {domain: 'mechanics'})
WHERE c1 <> c2
CREATE (c1)-[:PART_OF {
  weight: 0.8,
  hierarchy_level: 'specific_to_general'
}]->(c2);

// =============================================================================
// PHASE 9: CREATE CONTRASTS_WITH RELATIONSHIPS
// =============================================================================

// Balance (algebra) contrasts with imbalance
MATCH (c1:Concept {name: 'Perfect Balance'})
OPTIONAL MATCH (c2:Concept {name: 'Thermodynamic Equilibrium'})
WHERE c1 <> c2
CREATE (c1)-[:CONTRASTS_WITH {
  weight: 0.7,
  context: 'Equilibrium vs. disequilibrium',
  relationship_type: 'conceptual_opposition'
}]->(c2);

// Creation contrasts with destruction
MATCH (c1:Concept {type: 'physics'})
WHERE c1.name CONTAINS 'Creation'
OPTIONAL MATCH (c2:Concept {type: 'physics'})
WHERE c2.name CONTAINS 'Entropy'
CREATE (c1)-[:CONTRASTS_WITH {
  weight: 0.6,
  context: 'Order vs. disorder',
  relationship_type: 'thermodynamic_opposition'
}]->(c2);

// =============================================================================
// PHASE 10: CREATE IMPLIES RELATIONSHIPS (Logical)
// =============================================================================

// Expansion of universe implies cosmological change
MATCH (c1:Concept {name: 'Expansion of Universe'})
MATCH (c2:Concept {name: 'Cosmological Order'})
CREATE (c1)-[:IMPLIES {
  weight: 0.85,
  logic_type: 'physical_consequence',
  reasoning: 'Universal expansion requires hierarchical structure'
}]->(c2);

// Conservation laws imply system equilibrium
MATCH (c1:Concept {name: 'Momentum Conservation in Collisions'})
MATCH (c2:Concept {name: 'Thermodynamic Equilibrium'})
CREATE (c1)-[:IMPLIES {
  weight: 0.8,
  logic_type: 'conservation_principle',
  reasoning: 'Momentum conservation implies forces balance'
}]->(c2);

// Perfect balance implies proportional distribution
MATCH (c1:Concept {name: 'Perfect Balance'})
MATCH (c2:Concept {name: 'Cycles and Periodicity'})
CREATE (c1)-[:IMPLIES {
  weight: 0.75,
  logic_type: 'mathematical_consequence',
  reasoning: 'Equilibrium requires periodic stability'
}]->(c2);

// =============================================================================
// PHASE 11: CREATE EXEMPLIFIED_BY RELATIONSHIPS
// =============================================================================

// Gravitational principles are exemplified by orbital mechanics
MATCH (c1:Concept {name: 'Gravitational Principles'})
MATCH (c2:Concept {name: 'Celestial Mechanics'})
CREATE (c1)-[:EXEMPLIFIED_BY {
  weight: 0.9,
  example_type: 'physical_manifestation',
  evidence: 'Orbital motion demonstrates gravitational attraction'
}]->(c2);

// Conservation laws are exemplified by momentum conservation
MATCH (c1:Concept {name: 'Momentum Conservation in Collisions'})
MATCH (c2:Concept {domain: 'mechanics'})
WHERE c2.name CONTAINS 'Force'
CREATE (c1)-[:EXEMPLIFIED_BY {
  weight: 0.85,
  example_type: 'specific_instance',
  evidence: 'Collision dynamics demonstrate momentum conservation'
}]->(c2);

// Periodic principles exemplified by natural cycles
MATCH (c1:Concept {name: 'Cycles and Periodicity'})
MATCH (c2:Concept {name: 'Natural Cycles and Periodicity'})
CREATE (c1)-[:EXEMPLIFIED_BY {
  weight: 0.88,
  example_type: 'observable_phenomenon',
  evidence: 'Day-night, lunar, and seasonal cycles demonstrate periodicity'
}]->(c2);

// =============================================================================
// PHASE 12: CREATE RELATED_TO RELATIONSHIPS (General Connections)
// =============================================================================

// Cross-domain relationships: Physics and Mathematics
MATCH (p:Concept:Physics), (m:Concept:Mathematics)
WITH p, m,
     SIZE(apoc.coll.intersection(p.domains, m.domains)) AS common_domains
WHERE common_domains > 0
CREATE (p)-[:RELATED_TO {
  weight: 0.6 + (0.1 * common_domains),
  connection_type: 'interdisciplinary',
  common_domains: common_domains,
  context: 'Physics and mathematics intersection'
}]->(m);

// Concepts within same domain
MATCH (c1:Concept), (c2:Concept)
WHERE c1.domain = c2.domain
  AND c1.id < c2.id
  AND c1 <> c2
WITH c1, c2,
     apoc.text.levenshteinSimilarity(c1.name, c2.name) AS name_similarity
WHERE name_similarity > 0.3
CREATE (c1)-[:RELATED_TO {
  weight: round((0.5 + name_similarity * 0.5) * 100) / 100,
  connection_type: 'domain_peer',
  context: 'Concepts in same domain'
}]->(c2);

// Light (optics) related to stellar formation (uses light and energy)
MATCH (c1:Concept {name: 'Electromagnetic Properties of Light'})
MATCH (c2:Concept {name: 'Stellar Formation and Mass-Energy Equivalence'})
CREATE (c1)-[:RELATED_TO {
  weight: 0.8,
  connection_type: 'energy_transfer',
  context: 'Stars emit light through nuclear fusion processes'
}]->(c2);

// Water cycle related to thermodynamics
MATCH (c1:Concept {name: 'Atmospheric and Hydrological Cycles'})
MATCH (c2:Concept {domain: 'thermodynamics'})
CREATE (c1)-[:RELATED_TO {
  weight: 0.85,
  connection_type: 'energy_driven_cycle',
  context: 'Hydrological cycles driven by thermal energy'
}]->(c2);

// =============================================================================
// PHASE 13: CREATE PRINCIPLE-TO-VERSE LINKS (Bridge to Verse Graph)
// =============================================================================

// Link each principle to its Quranic verse reference
MATCH (p:Principle)
OPTIONAL MATCH (v:Verse)
WHERE v.text_en CONTAINS 'Q' + substring(p.quranic_reference, 1, 10)
CREATE (p)-[:REFERENCED_IN {
  weight: 0.95,
  direct_citation: true,
  created_at: datetime()
}]->(v);

// =============================================================================
// PHASE 14: CREATE APPLICATION NODES (Optional Enhancement)
// =============================================================================

// Create Application nodes for principle applications
WITH [
  'Cosmological modeling', 'Planetary motion', 'Satellite dynamics',
  'Weather prediction', 'Climate modeling', 'Stellar energy generation',
  'Navigation systems', 'Calendar systems', 'Optics and vision',
  'Laser technology', 'Mechanical equilibrium', 'Algebraic balance',
  'Proportional fairness', 'Energy conservation', 'Collision mechanics'
] AS applications
UNWIND applications AS app
MERGE (a:Application {name: app})
ON CREATE SET a.created_at = datetime();

// Link concepts to their applications
MATCH (c:Concept), (a:Application)
WHERE c.name IN ['Gravitational Principles', 'Celestial Mechanics', 'Planetary Motion']
  AND a.name IN ['Planetary motion', 'Satellite dynamics', 'Navigation systems']
CREATE (c)-[:HAS_APPLICATION {
  weight: 0.9,
  domain: 'astronomy'
}]->(a);

MATCH (c:Concept), (a:Application)
WHERE c.name IN ['Atmospheric and Hydrological Cycles']
  AND a.name IN ['Weather prediction', 'Climate modeling']
CREATE (c)-[:HAS_APPLICATION {
  weight: 0.9,
  domain: 'meteorology'
}]->(a);

MATCH (c:Concept), (a:Application)
WHERE c.name IN ['Perfect Balance']
  AND a.name IN ['Mechanical equilibrium', 'Algebraic balance', 'Proportional fairness']
CREATE (c)-[:HAS_APPLICATION {
  weight: 0.85,
  domain: 'mathematics'
}]->(a);

// =============================================================================
// PHASE 15: STATISTICS AND VERIFICATION
// =============================================================================

MATCH (c:Concept) RETURN COUNT(c) AS total_concepts;

MATCH (p:Principle) RETURN COUNT(p) AS total_principles;

MATCH (d:Domain) RETURN COUNT(d) AS total_domains;

MATCH ()-[r:PART_OF]->() RETURN COUNT(r) AS part_of_relationships;

MATCH ()-[r:CONTRASTS_WITH]->() RETURN COUNT(r) AS contrasts_relationships;

MATCH ()-[r:IMPLIES]->() RETURN COUNT(r) AS implies_relationships;

MATCH ()-[r:EXEMPLIFIED_BY]->() RETURN COUNT(r) AS exemplified_by_relationships;

MATCH ()-[r:RELATED_TO]->() RETURN COUNT(r) AS related_to_relationships;

// Get relationship distribution
MATCH ()-[r]->()
RETURN type(r) AS relationship_type, COUNT(r) AS count
ORDER BY count DESC;

// Get concept distribution by domain
MATCH (c:Concept)
RETURN c.domain AS domain, COUNT(c) AS concept_count
ORDER BY concept_count DESC;

// Get principle distribution by type
MATCH (p:Principle)
RETURN p.type AS principle_type, COUNT(p) AS principle_count
ORDER BY principle_count DESC;

// =============================================================================
// PHASE 16: PERFORMANCE OPTIMIZATION
// =============================================================================

// Analyze high-degree concepts (hubs)
MATCH (c:Concept)
RETURN c.id, c.name,
       SIZE((c)-[:RELATED_TO]->()) +
       SIZE((c)<-[:RELATED_TO]-()) +
       SIZE((c)-[:PART_OF]->()) +
       SIZE((c)<-[:PART_OF]-()) AS degree
ORDER BY degree DESC
LIMIT 20;

// Find connected concept clusters
CALL apoc.algo.wcc.stream(null, null)
YIELD nodeId, component
WITH component, COUNT(*) AS size
RETURN size, COUNT(component) AS num_clusters
ORDER BY size DESC;

// Analyze relationship weights distribution
MATCH ()-[r]->()
RETURN type(r) AS rel_type,
       min(r.weight) AS min_weight,
       max(r.weight) AS max_weight,
       round(avg(r.weight) * 100) / 100 AS avg_weight,
       COUNT(r) AS count
ORDER BY avg_weight DESC;

// =============================================================================
// SAMPLE QUERIES FOR CONCEPT ANALYSIS
// =============================================================================

// Find all concepts in a specific domain
MATCH (c:Concept)-[:IN_DOMAIN]->(d:Domain)
WHERE d.name = 'cosmology'
RETURN c.name, c.definition, c.frequency
ORDER BY c.frequency DESC;

// Find concept relationships (full path)
MATCH path = (c1:Concept)-[*1..3]-(c2:Concept)
WHERE c1.name = 'Gravitational Principles'
  AND length(path) > 1
RETURN path, length(path) AS path_length
LIMIT 10;

// Find concept hubs (most connected concepts)
MATCH (c:Concept)
RETURN c.name,
       SIZE((c)-[:RELATED_TO]->()) +
       SIZE((c)<-[:RELATED_TO]-()) +
       SIZE((c)-[:PART_OF]->()) +
       SIZE((c)<-[:PART_OF]-()) +
       SIZE((c)-[:IMPLIES]->()) +
       SIZE((c)<-[:IMPLIES]-()) AS total_connections
ORDER BY total_connections DESC
LIMIT 15;

// Find cross-domain concept bridges
MATCH (c1:Concept)-[r:RELATED_TO]-(c2:Concept)
WHERE c1.domain <> c2.domain
RETURN c1.name, c1.domain, c2.name, c2.domain, r.weight
ORDER BY r.weight DESC
LIMIT 20;

// Find principle application paths
MATCH (p:Principle)-[r1:REFERENCED_IN]->(v:Verse)
MATCH (c:Concept)-[r2:DERIVED_FROM]->(p)
RETURN p.name, p.type, count(v) AS verse_count
ORDER BY verse_count DESC
LIMIT 10;

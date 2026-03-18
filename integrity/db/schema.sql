-- Theological Integrity Database Schema
-- Stores citations, consensus records, module registry, and audit trails

CREATE TABLE IF NOT EXISTS citations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scholar_name TEXT NOT NULL,
    work_title TEXT NOT NULL,
    volume INTEGER,
    page INTEGER,
    hadith_number TEXT,
    quranic_reference TEXT,
    quoted_text TEXT,
    context TEXT,
    verified BOOLEAN DEFAULT 0,
    ansari_reviewed BOOLEAN DEFAULT 0,
    ansari_approved BOOLEAN DEFAULT 0,
    review_date TIMESTAMP,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    modified_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS consensus_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    claim_id TEXT UNIQUE NOT NULL,
    concept TEXT NOT NULL,
    quranic_reference TEXT,
    consensus_level TEXT NOT NULL,
    classical_sources TEXT,  -- JSON array
    competing_positions TEXT,  -- JSON array
    description TEXT,
    ansari_review_required BOOLEAN DEFAULT 1,
    ansari_approved BOOLEAN DEFAULT 0,
    ansari_review_date TIMESTAMP,
    confidence_score REAL DEFAULT 0.0,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    modified_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT valid_consensus_level CHECK (
        consensus_level IN (
            'ijma_unanimous',
            'scholarly_consensus',
            'majority_position',
            'valid_minority',
            'modern_interpretation',
            'scholarly_disagreement'
        )
    )
);

CREATE TABLE IF NOT EXISTS module_registry (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    module_name TEXT UNIQUE NOT NULL,
    tier TEXT NOT NULL,
    status TEXT NOT NULL,
    description TEXT,
    islamic_concepts TEXT,  -- JSON array
    mathematical_foundation TEXT,
    peer_reviewed BOOLEAN DEFAULT 0,
    theological_review_date TIMESTAMP,
    ansari_approved BOOLEAN DEFAULT 0,
    ansari_review_date TIMESTAMP,
    wave INTEGER DEFAULT 1,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT valid_tier CHECK (tier IN ('Tier 1', 'Tier 2', 'Tier 3')),
    CONSTRAINT valid_status CHECK (status IN (
        'validated',
        'research_only',
        'speculative',
        'unproven'
    ))
);

CREATE TABLE IF NOT EXISTS routing_audit (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    module_name TEXT NOT NULL,
    validation_status TEXT,
    environment TEXT NOT NULL,
    decision TEXT NOT NULL,
    reason TEXT,
    user_id TEXT,
    CONSTRAINT valid_decision CHECK (decision IN (
        'allow',
        'block',
        'require_override',
        'warn'
    ))
);

CREATE TABLE IF NOT EXISTS ansari_review_queue (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    claim_id TEXT,
    module_name TEXT,
    claim_type TEXT,
    description TEXT,
    submission_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'pending',
    review_date TIMESTAMP,
    reviewer_notes TEXT,
    approved BOOLEAN DEFAULT 0,
    CONSTRAINT valid_status CHECK (status IN (
        'pending',
        'in_review',
        'approved',
        'rejected',
        'approved_with_corrections'
    ))
);

CREATE TABLE IF NOT EXISTS validation_failures (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    module_name TEXT,
    violation_type TEXT,
    description TEXT,
    severity TEXT,
    resolved BOOLEAN DEFAULT 0,
    resolution_date TIMESTAMP,
    CONSTRAINT valid_severity CHECK (severity IN (
        'critical',
        'warning',
        'info'
    ))
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_citations_scholar ON citations(scholar_name);
CREATE INDEX IF NOT EXISTS idx_citations_verified ON citations(verified);
CREATE INDEX IF NOT EXISTS idx_consensus_level ON consensus_records(consensus_level);
CREATE INDEX IF NOT EXISTS idx_consensus_ansari ON consensus_records(ansari_approved);
CREATE INDEX IF NOT EXISTS idx_module_status ON module_registry(status);
CREATE INDEX IF NOT EXISTS idx_routing_module ON routing_audit(module_name);
CREATE INDEX IF NOT EXISTS idx_routing_decision ON routing_audit(decision);
CREATE INDEX IF NOT EXISTS idx_ansari_status ON ansari_review_queue(status);
CREATE INDEX IF NOT EXISTS idx_validation_resolved ON validation_failures(resolved);

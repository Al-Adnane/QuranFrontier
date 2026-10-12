#!/usr/bin/env python3
"""
create_db.py - Create and populate the QuranFrontier SQLite database.

Converts the PostgreSQL schema to SQLite, loads verse data from
corpus/verses_raw.json, derives surah metadata, and creates indexes.
"""

import json
import hashlib
import os
import sqlite3
import sys
import uuid
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent.parent
DB_PATH = BASE_DIR / "infra" / "database" / "quran_frontier.db"
VERSES_JSON = BASE_DIR / "corpus" / "verses_raw.json"

# ---------------------------------------------------------------------------
# Surah type heuristic based on verse count
# ---------------------------------------------------------------------------

def _surah_type(verse_count: int, revelation_type: str) -> str:
    if verse_count <= 10:
        return "Short"
    elif verse_count <= 50:
        return "Medium"
    else:
        return "Long"

# ---------------------------------------------------------------------------
# Map revelation_type from corpus to schema enum
# ---------------------------------------------------------------------------

def _map_revelation_context(rev_type: str) -> str:
    mapping = {
        "Meccan": "MECCAN_EARLY",
        "Medinan": "MEDINAN",
        "meccan": "MECCAN_EARLY",
        "medinan": "MEDINAN",
    }
    return mapping.get(rev_type, "MECCAN_EARLY")

# ---------------------------------------------------------------------------
# SQLite schema (translated from PostgreSQL)
# ---------------------------------------------------------------------------

SQLITE_SCHEMA = """
-- Core Quran Tables

CREATE TABLE IF NOT EXISTS surahs (
    surah_id INTEGER PRIMARY KEY CHECK (surah_id >= 1 AND surah_id <= 114),
    name_arabic TEXT NOT NULL,
    name_english TEXT NOT NULL,
    revelation_order INTEGER NOT NULL UNIQUE,
    revelation_context TEXT NOT NULL CHECK (revelation_context IN ('MECCAN_EARLY', 'MECCAN_LATE', 'MEDINAN')),
    verse_count INTEGER NOT NULL CHECK (verse_count > 0),
    surah_type TEXT NOT NULL,
    themes TEXT NOT NULL DEFAULT '[]',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS verses (
    verse_id INTEGER PRIMARY KEY AUTOINCREMENT,
    quran_id TEXT NOT NULL UNIQUE,
    surah INTEGER NOT NULL,
    ayah INTEGER NOT NULL,
    text_arabic TEXT NOT NULL,
    text_english TEXT,
    text_transliteration TEXT,
    verse_key TEXT,
    juz_number INTEGER,
    page_number INTEGER,
    hizb_number INTEGER,
    rub_el_hizb_number INTEGER,
    ruku_number INTEGER,
    manzil_number INTEGER,
    sajdah_number INTEGER,
    revelation_context TEXT,
    hash_sha256 TEXT NOT NULL,
    word_count INTEGER,
    character_count INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (surah) REFERENCES surahs(surah_id),
    UNIQUE (surah, ayah)
);

-- Tafsir tables

CREATE TABLE IF NOT EXISTS tafsir_scholars (
    scholar_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name_arabic TEXT NOT NULL,
    name_english TEXT NOT NULL,
    madhhab TEXT,
    era TEXT,
    school TEXT,
    biography TEXT,
    source_reference TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS tafsir_editions (
    edition_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    scholar_id INTEGER NOT NULL,
    edition_year INTEGER,
    language TEXT,
    publisher TEXT,
    digital_copy_date TEXT,
    source_url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (scholar_id) REFERENCES tafsir_scholars(scholar_id)
);

CREATE TABLE IF NOT EXISTS tafsirs (
    tafsir_id INTEGER PRIMARY KEY AUTOINCREMENT,
    verse_id INTEGER NOT NULL,
    edition_id INTEGER NOT NULL,
    text_arabic TEXT NOT NULL,
    text_english TEXT,
    text_french TEXT,
    text_urdu TEXT,
    semantic_category TEXT,
    hash_sha256 TEXT NOT NULL UNIQUE,
    reliability_score REAL,
    source_reference TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (verse_id) REFERENCES verses(verse_id),
    FOREIGN KEY (edition_id) REFERENCES tafsir_editions(edition_id)
);

-- Hadith tables

CREATE TABLE IF NOT EXISTS hadith_collections (
    collection_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    collector_name TEXT NOT NULL,
    collection_century INTEGER,
    reliability_grade TEXT,
    total_hadith_count INTEGER,
    source_reference TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS hadiths (
    hadith_id INTEGER PRIMARY KEY AUTOINCREMENT,
    collection_id INTEGER NOT NULL,
    collection_number INTEGER NOT NULL,
    book_number INTEGER,
    chapter_number INTEGER,
    chapter_title TEXT,
    narrator_chain_id INTEGER,
    hadith_text_arabic TEXT NOT NULL,
    hadith_text_english TEXT,
    grade TEXT,
    grade_scholar TEXT,
    authenticity_score REAL,
    relates_to_verse INTEGER,
    hash_sha256 TEXT NOT NULL UNIQUE,
    source_url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (collection_id) REFERENCES hadith_collections(collection_id),
    FOREIGN KEY (relates_to_verse) REFERENCES verses(verse_id),
    UNIQUE (collection_id, collection_number)
);

-- Narrator tables

CREATE TABLE IF NOT EXISTS narrators (
    narrator_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name_arabic TEXT NOT NULL,
    name_english TEXT,
    full_lineage TEXT,
    generation INTEGER,
    reliability_grade TEXT,
    biography TEXT,
    era_start_hijri INTEGER,
    era_end_hijri INTEGER,
    source_reference TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS narrator_chains (
    chain_id INTEGER PRIMARY KEY AUTOINCREMENT,
    hadith_id INTEGER NOT NULL,
    chain_position INTEGER NOT NULL,
    narrator_id INTEGER NOT NULL,
    narrative_method TEXT,
    reliability_at_stage TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (hadith_id) REFERENCES hadiths(hadith_id),
    FOREIGN KEY (narrator_id) REFERENCES narrators(narrator_id),
    UNIQUE (hadith_id, chain_position)
);

-- Madhab tables

CREATE TABLE IF NOT EXISTS madhabs (
    madhab_id INTEGER PRIMARY KEY,
    name_arabic TEXT NOT NULL,
    name_english TEXT NOT NULL UNIQUE,
    founder_name TEXT NOT NULL,
    founder_era TEXT,
    primary_sources TEXT,
    geographic_spread TEXT,
    key_characteristics TEXT,
    madhab_specific_rulings TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS verse_madhab_links (
    link_id INTEGER PRIMARY KEY AUTOINCREMENT,
    verse_id INTEGER NOT NULL,
    madhab_id INTEGER NOT NULL,
    ruling_text_arabic TEXT,
    ruling_text_english TEXT,
    ruling_reference TEXT,
    confidence_score REAL DEFAULT 0.95,
    scholarly_consensus INTEGER DEFAULT 0,
    disagreement_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (verse_id) REFERENCES verses(verse_id),
    FOREIGN KEY (madhab_id) REFERENCES madhabs(madhab_id),
    UNIQUE (verse_id, madhab_id)
);

-- Sources table

CREATE TABLE IF NOT EXISTS sources (
    source_id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_type TEXT NOT NULL CHECK (source_type IN ('QURAN', 'TAFSIR', 'HADITH', 'HADITH_GRADER', 'REFERENCE')),
    name TEXT NOT NULL,
    edition_year INTEGER,
    publisher TEXT,
    digital_copy_date TEXT,
    rights_status TEXT,
    language TEXT,
    source_url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Audit tables

CREATE TABLE IF NOT EXISTS data_audit_log (
    audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
    operation TEXT NOT NULL,
    table_name TEXT NOT NULL,
    record_id INTEGER,
    validation_status TEXT,
    error_message TEXT,
    batch_id TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS bulk_load_metadata (
    load_id TEXT PRIMARY KEY,
    load_type TEXT NOT NULL,
    source_file TEXT,
    record_count INTEGER,
    load_start TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    load_end TIMESTAMP,
    status TEXT DEFAULT 'IN_PROGRESS' CHECK (status IN ('IN_PROGRESS', 'COMPLETED', 'FAILED', 'PARTIAL')),
    error_summary TEXT,
    loaded_by TEXT
);

-- Integrity tables (from integrity/db/schema.sql)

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
    verified INTEGER DEFAULT 0,
    ansari_reviewed INTEGER DEFAULT 0,
    ansari_approved INTEGER DEFAULT 0,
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
    classical_sources TEXT,
    competing_positions TEXT,
    description TEXT,
    ansari_review_required INTEGER DEFAULT 1,
    ansari_approved INTEGER DEFAULT 0,
    ansari_review_date TIMESTAMP,
    confidence_score REAL DEFAULT 0.0,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    modified_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CHECK (consensus_level IN (
        'ijma_unanimous', 'scholarly_consensus', 'majority_position',
        'valid_minority', 'modern_interpretation', 'scholarly_disagreement'
    ))
);

CREATE TABLE IF NOT EXISTS module_registry (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    module_name TEXT UNIQUE NOT NULL,
    tier TEXT NOT NULL,
    status TEXT NOT NULL,
    description TEXT,
    islamic_concepts TEXT,
    mathematical_foundation TEXT,
    peer_reviewed INTEGER DEFAULT 0,
    theological_review_date TIMESTAMP,
    ansari_approved INTEGER DEFAULT 0,
    ansari_review_date TIMESTAMP,
    wave INTEGER DEFAULT 1,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CHECK (tier IN ('Tier 1', 'Tier 2', 'Tier 3')),
    CHECK (status IN ('validated', 'research_only', 'speculative', 'unproven'))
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
    CHECK (decision IN ('allow', 'block', 'require_override', 'warn'))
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
    approved INTEGER DEFAULT 0,
    CHECK (status IN ('pending', 'in_review', 'approved', 'rejected', 'approved_with_corrections'))
);

CREATE TABLE IF NOT EXISTS validation_failures (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    module_name TEXT,
    violation_type TEXT,
    description TEXT,
    severity TEXT,
    resolved INTEGER DEFAULT 0,
    resolution_date TIMESTAMP,
    CHECK (severity IN ('critical', 'warning', 'info'))
);
"""

# ---------------------------------------------------------------------------
# Indexes
# ---------------------------------------------------------------------------

INDEXES = """
CREATE INDEX IF NOT EXISTS idx_verses_surah ON verses(surah);
CREATE INDEX IF NOT EXISTS idx_verses_surah_ayah ON verses(surah, ayah);
CREATE INDEX IF NOT EXISTS idx_verses_quran_id ON verses(quran_id);
CREATE INDEX IF NOT EXISTS idx_verses_hash ON verses(hash_sha256);
CREATE INDEX IF NOT EXISTS idx_verses_key ON verses(verse_key);
CREATE INDEX IF NOT EXISTS idx_verses_juz ON verses(juz_number);
CREATE INDEX IF NOT EXISTS idx_verses_page ON verses(page_number);
CREATE INDEX IF NOT EXISTS idx_verses_text ON verses(text_arabic);

CREATE INDEX IF NOT EXISTS idx_scholars_name ON tafsir_scholars(name_english);
CREATE INDEX IF NOT EXISTS idx_editions_scholar ON tafsir_editions(scholar_id);
CREATE INDEX IF NOT EXISTS idx_tafsirs_verse ON tafsirs(verse_id);
CREATE INDEX IF NOT EXISTS idx_tafsirs_edition ON tafsirs(edition_id);
CREATE INDEX IF NOT EXISTS idx_tafsirs_hash ON tafsirs(hash_sha256);
CREATE INDEX IF NOT EXISTS idx_tafsirs_category ON tafsirs(semantic_category);

CREATE INDEX IF NOT EXISTS idx_collections_name ON hadith_collections(name);
CREATE INDEX IF NOT EXISTS idx_hadiths_collection ON hadiths(collection_id);
CREATE INDEX IF NOT EXISTS idx_hadiths_number ON hadiths(collection_number);
CREATE INDEX IF NOT EXISTS idx_hadiths_grade ON hadiths(grade);
CREATE INDEX IF NOT EXISTS idx_hadiths_hash ON hadiths(hash_sha256);
CREATE INDEX IF NOT EXISTS idx_hadiths_verse ON hadiths(relates_to_verse);

CREATE INDEX IF NOT EXISTS idx_narrators_name ON narrators(name_english);
CREATE INDEX IF NOT EXISTS idx_narrators_grade ON narrators(reliability_grade);
CREATE INDEX IF NOT EXISTS idx_chains_hadith ON narrator_chains(hadith_id);
CREATE INDEX IF NOT EXISTS idx_chains_narrator ON narrator_chains(narrator_id);

CREATE INDEX IF NOT EXISTS idx_verse_madhab_verse ON verse_madhab_links(verse_id);
CREATE INDEX IF NOT EXISTS idx_verse_madhab_madhab ON verse_madhab_links(madhab_id);

CREATE INDEX IF NOT EXISTS idx_sources_type ON sources(source_type);
CREATE INDEX IF NOT EXISTS idx_audit_table ON data_audit_log(table_name);
CREATE INDEX IF NOT EXISTS idx_audit_batch ON data_audit_log(batch_id);
CREATE INDEX IF NOT EXISTS idx_audit_status ON data_audit_log(validation_status);

-- Integrity indexes
CREATE INDEX IF NOT EXISTS idx_citations_scholar ON citations(scholar_name);
CREATE INDEX IF NOT EXISTS idx_citations_verified ON citations(verified);
CREATE INDEX IF NOT EXISTS idx_consensus_level ON consensus_records(consensus_level);
CREATE INDEX IF NOT EXISTS idx_consensus_ansari ON consensus_records(ansari_approved);
CREATE INDEX IF NOT EXISTS idx_module_status ON module_registry(status);
CREATE INDEX IF NOT EXISTS idx_routing_module ON routing_audit(module_name);
CREATE INDEX IF NOT EXISTS idx_routing_decision ON routing_audit(decision);
CREATE INDEX IF NOT EXISTS idx_ansari_status ON ansari_review_queue(status);
CREATE INDEX IF NOT EXISTS idx_validation_resolved ON validation_failures(resolved);
"""

# ---------------------------------------------------------------------------
# Views (SQLite-compatible)
# ---------------------------------------------------------------------------

VIEWS = """
CREATE VIEW IF NOT EXISTS surah_statistics AS
SELECT
    s.surah_id,
    s.name_english,
    s.name_arabic,
    s.verse_count,
    COUNT(v.verse_id) AS actual_verse_count,
    s.revelation_context,
    s.surah_type
FROM surahs s
LEFT JOIN verses v ON s.surah_id = v.surah
GROUP BY s.surah_id, s.name_english, s.name_arabic, s.verse_count, s.revelation_context, s.surah_type;

CREATE VIEW IF NOT EXISTS verse_tafsir_summary AS
SELECT
    v.verse_id,
    v.surah,
    v.ayah,
    v.text_arabic,
    COUNT(t.tafsir_id) AS tafsir_count,
    COUNT(DISTINCT t.edition_id) AS edition_count
FROM verses v
LEFT JOIN tafsirs t ON v.verse_id = t.verse_id
GROUP BY v.verse_id, v.surah, v.ayah, v.text_arabic;
"""

# ---------------------------------------------------------------------------
# Database creation
# ---------------------------------------------------------------------------

def create_database():
    """Create the SQLite database with all tables, indexes, and views."""
    if DB_PATH.exists():
        print(f"Removing existing database at {DB_PATH}")
        DB_PATH.unlink()

    print(f"Creating database at {DB_PATH}")
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")

    # Create tables
    conn.executescript(SQLITE_SCHEMA)
    print("  Tables created.")

    # Create indexes
    conn.executescript(INDEXES)
    print("  Indexes created.")

    # Create views
    conn.executescript(VIEWS)
    print("  Views created.")

    conn.commit()
    return conn


def load_data(conn: sqlite3.Connection):
    """Load verse and surah data from verses_raw.json."""
    print(f"\nLoading verse data from {VERSES_JSON}")
    with open(VERSES_JSON, "r", encoding="utf-8") as f:
        raw_verses = json.load(f)
    print(f"  Found {len(raw_verses)} verses")

    # ---- Pass 1: derive surah metadata ----
    surah_map: dict[int, dict] = {}
    for v in raw_verses:
        sn = v["surah_number"]
        if sn not in surah_map:
            rev_ctx = v.get("revelation_context") or {}
            surah_map[sn] = {
                "surah_id": sn,
                "name_arabic": v["surah_name_ar"],
                "name_english": v["surah_name_en"],
                "revelation_order": rev_ctx.get("revelation_order") or sn,
                "revelation_type": rev_ctx.get("revelation_type", "Meccan"),
                "verse_count": 0,
            }
        surah_map[sn]["verse_count"] += 1

    # Handle duplicate revelation_order values by assigning unique values
    used_orders = set()
    surahs_by_id = sorted(surah_map.values(), key=lambda s: s["surah_id"])
    for s in surahs_by_id:
        order = s["revelation_order"]
        if order in used_orders:
            # Find next available order
            candidate = 1
            while candidate in used_orders:
                candidate += 1
            s["revelation_order"] = candidate
        used_orders.add(s["revelation_order"])

    # Insert surahs
    surah_rows = []
    for s in surahs_by_id:
        ctx = _map_revelation_context(s["revelation_type"])
        stype = _surah_type(s["verse_count"], s["revelation_type"])
        surah_rows.append((
            s["surah_id"],
            s["name_arabic"],
            s["name_english"],
            s["revelation_order"],
            ctx,
            s["verse_count"],
            stype,
            "[]",
        ))

    conn.executemany(
        "INSERT INTO surahs (surah_id, name_arabic, name_english, revelation_order, "
        "revelation_context, verse_count, surah_type, themes) VALUES (?,?,?,?,?,?,?,?)",
        surah_rows,
    )
    print(f"  Inserted {len(surah_rows)} surahs.")

    # ---- Pass 2: insert verses ----
    # Record load metadata
    load_id = str(uuid.uuid4())
    conn.execute(
        "INSERT INTO bulk_load_metadata (load_id, load_type, source_file, record_count, status, loaded_by) "
        "VALUES (?, ?, ?, ?, 'IN_PROGRESS', ?)",
        (load_id, "VERSES", str(VERSES_JSON), len(raw_verses), "create_db.py"),
    )

    verse_rows = []
    for v in raw_verses:
        text_ar = v["text_ar"]
        rev_ctx = v.get("revelation_context") or {}
        verse_rows.append((
            str(uuid.uuid4()),           # quran_id
            v["surah_number"],           # surah
            v["ayah_number"],            # ayah
            text_ar,                     # text_arabic
            v.get("text_en"),            # text_english
            None,                        # text_transliteration
            v.get("verse_key"),          # verse_key
            v.get("juz_number"),         # juz_number
            v.get("page_number"),        # page_number
            v.get("hizb_number"),        # hizb_number
            v.get("rub_el_hizb_number"), # rub_el_hizb_number
            v.get("ruku_number"),        # ruku_number
            v.get("manzil_number"),      # manzil_number
            v.get("sajdah_number"),      # sajdah_number
            rev_ctx.get("revelation_type"),  # revelation_context
            v.get("text_hash") or hashlib.sha256(text_ar.encode("utf-8")).hexdigest(),
            len(text_ar.split()),        # word_count
            len(text_ar),                # character_count
        ))

    conn.executemany(
        "INSERT INTO verses (quran_id, surah, ayah, text_arabic, text_english, "
        "text_transliteration, verse_key, juz_number, page_number, hizb_number, "
        "rub_el_hizb_number, ruku_number, manzil_number, sajdah_number, "
        "revelation_context, hash_sha256, word_count, character_count) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        verse_rows,
    )
    print(f"  Inserted {len(verse_rows)} verses.")

    # Mark load as completed
    conn.execute(
        "UPDATE bulk_load_metadata SET status='COMPLETED', load_end=CURRENT_TIMESTAMP WHERE load_id=?",
        (load_id,),
    )

    # Insert source record
    conn.execute(
        "INSERT INTO sources (source_type, name, language, source_url) VALUES (?, ?, ?, ?)",
        ("QURAN", "King Fahd Complex Uthmani Script", "ar", "https://quran.com"),
    )

    conn.commit()
    print("  Data load complete.")


def verify(conn: sqlite3.Connection | None = None) -> bool:
    """Verify database integrity. Returns True if all checks pass."""
    close_after = False
    if conn is None:
        conn = sqlite3.connect(str(DB_PATH))
        close_after = True

    conn.row_factory = sqlite3.Row
    ok = True
    issues = []

    # 1. Check surah count
    surah_count = conn.execute("SELECT COUNT(*) FROM surahs").fetchone()[0]
    if surah_count != 114:
        issues.append(f"Expected 114 surahs, got {surah_count}")
        ok = False
    else:
        print(f"  [PASS] Surahs: {surah_count}")

    # 2. Check verse count
    verse_count = conn.execute("SELECT COUNT(*) FROM verses").fetchone()[0]
    if verse_count != 6236:
        issues.append(f"Expected 6236 verses, got {verse_count}")
        ok = False
    else:
        print(f"  [PASS] Verses: {verse_count}")

    # 3. Check Al-Fatiha has 7 verses
    fatiha = conn.execute("SELECT COUNT(*) FROM verses WHERE surah=1").fetchone()[0]
    if fatiha != 7:
        issues.append(f"Al-Fatiha should have 7 verses, got {fatiha}")
        ok = False
    else:
        print(f"  [PASS] Al-Fatiha verses: {fatiha}")

    # 4. Check Al-Baqarah has 286 verses
    baqarah = conn.execute("SELECT COUNT(*) FROM verses WHERE surah=2").fetchone()[0]
    if baqarah != 286:
        issues.append(f"Al-Baqarah should have 286 verses, got {baqarah}")
        ok = False
    else:
        print(f"  [PASS] Al-Baqarah verses: {baqarah}")

    # 5. Verify surah verse_count matches actual count
    mismatched = conn.execute("""
        SELECT s.surah_id, s.verse_count, COUNT(v.verse_id) as actual
        FROM surahs s LEFT JOIN verses v ON s.surah_id = v.surah
        GROUP BY s.surah_id
        HAVING s.verse_count != COUNT(v.verse_id)
    """).fetchall()
    if mismatched:
        issues.append(f"Surah verse count mismatches: {len(mismatched)}")
        ok = False
    else:
        print("  [PASS] All surah verse counts match")

    # 6. Check no duplicate hashes
    dup_hash = conn.execute(
        "SELECT hash_sha256, COUNT(*) c FROM verses GROUP BY hash_sha256 HAVING c > 1"
    ).fetchall()
    if dup_hash:
        issues.append(f"Duplicate verse hashes: {len(dup_hash)}")
        ok = False
    else:
        print("  [PASS] No duplicate verse hashes")

    # 7. Foreign key integrity
    orphan_verses = conn.execute(
        "SELECT COUNT(*) FROM verses v WHERE v.surah NOT IN (SELECT surah_id FROM surahs)"
    ).fetchone()[0]
    if orphan_verses:
        issues.append(f"Orphan verses (no matching surah): {orphan_verses}")
        ok = False
    else:
        print("  [PASS] No orphan verses")

    # 8. SQLite integrity check
    integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
    if integrity != "ok":
        issues.append(f"SQLite integrity check failed: {integrity}")
        ok = False
    else:
        print("  [PASS] SQLite integrity check OK")

    # 9. Table count
    tables = conn.execute(
        "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
    ).fetchone()[0]
    print(f"  [INFO] Total tables: {tables}")

    if issues:
        print("\n  ISSUES FOUND:")
        for issue in issues:
            print(f"    [FAIL] {issue}")
    else:
        print("\n  All integrity checks passed.")

    if close_after:
        conn.close()
    return ok


def main():
    conn = create_database()
    load_data(conn)
    print("\nRunning verification...")
    verify(conn)
    conn.close()

    # Print database size
    size_mb = DB_PATH.stat().st_size / (1024 * 1024)
    print(f"\nDatabase size: {size_mb:.2f} MB")
    print(f"Database path: {DB_PATH}")


if __name__ == "__main__":
    main()

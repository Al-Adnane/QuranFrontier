-- CQRF v1.1 PostgreSQL schema (Level 1-4 separation).
--
-- SAFETY: every application query MUST use bind parameters (psycopg '%s' /
-- asyncpg '$1'), never string interpolation or f-strings. Example (psycopg):
--
--     cur.execute("SELECT text_uthmani FROM cqrf.verse WHERE verse_key = %s", (key,))
--
-- This schema stores the canonical Uthmani text (Level 1) and auxiliary metrics
-- (Level 4). Level 4 rows are indexing data only; they carry no religious authority.

CREATE SCHEMA IF NOT EXISTS cqrf;

-- Level 1 — revealed text
CREATE TABLE IF NOT EXISTS cqrf.verse (
    verse_key        TEXT PRIMARY KEY CHECK (verse_key ~ '^[0-9]{1,3}:[0-9]{1,3}$'),
    surah            INT  NOT NULL CHECK (surah BETWEEN 1 AND 114),
    ayah             INT  NOT NULL CHECK (ayah >= 1),
    text_uthmani     TEXT NOT NULL,
    revelation_type  TEXT NOT NULL CHECK (revelation_type IN ('Makkan', 'Medinan')),
    primary_qiraah   TEXT NOT NULL DEFAULT 'Hafs ''an ''Asim (baseline)'
);

-- Level 1 — canonical readings (ten per verse; differs = differs from Hafs here)
CREATE TABLE IF NOT EXISTS cqrf.canonical_reading (
    verse_key  TEXT NOT NULL REFERENCES cqrf.verse(verse_key) ON DELETE CASCADE,
    reader     TEXT NOT NULL,
    differs    BOOLEAN NOT NULL DEFAULT FALSE,
    kind       TEXT,
    note       TEXT,
    PRIMARY KEY (verse_key, reader)
);

-- Level 2 — classical scholarship (citation container)
CREATE TABLE IF NOT EXISTS cqrf.classical_tafsir_ref (
    id            BIGSERIAL PRIMARY KEY,
    verse_key     TEXT NOT NULL REFERENCES cqrf.verse(verse_key) ON DELETE CASCADE,
    scholar_name  TEXT NOT NULL,
    work_title    TEXT NOT NULL,
    tafsir_type   TEXT NOT NULL,
    summary       TEXT NOT NULL,
    naskh_status  TEXT NOT NULL CHECK (naskh_status IN ('Muḥkam', 'Mutashābih', 'Nāsikh', 'Mansūkh')),
    consensus     TEXT
);
CREATE INDEX IF NOT EXISTS idx_tafsir_verse ON cqrf.classical_tafsir_ref(verse_key);

-- Level 3 — methodology (balāgha, readings, categorical residual)
CREATE TABLE IF NOT EXISTS cqrf.methodology (
    verse_key     TEXT PRIMARY KEY REFERENCES cqrf.verse(verse_key) ON DELETE CASCADE,
    ontological   TEXT,
    speech_act    JSONB,
    balagha       JSONB,
    logic_smt2    TEXT,
    -- residual Omega is CATEGORICAL only (never a numeric column)
    omega_tafwid  TEXT CHECK (omega_tafwid  IN ('maximal','high','present','low','none','unmeasured')),
    omega_ijaz    TEXT CHECK (omega_ijaz    IN ('maximal','high','present','low','none','unmeasured')),
    omega_tathir  TEXT CHECK (omega_tathir  IN ('maximal','high','present','low','none','unmeasured')),
    omega_barakah TEXT CHECK (omega_barakah IN ('maximal','high','present','low','none','unmeasured'))
);

-- Level 4 — auxiliary metrics (assistive indexing only; disclaimed in every response)
CREATE TABLE IF NOT EXISTS cqrf.aux_metric (
    verse_key           TEXT PRIMARY KEY REFERENCES cqrf.verse(verse_key) ON DELETE CASCADE,
    word_count          INT  NOT NULL CHECK (word_count >= 0),
    letter_count_sigma28 INT NOT NULL CHECK (letter_count_sigma28 >= 0),
    char_count_uthmani  INT  NOT NULL CHECK (char_count_uthmani >= 0),
    abjad_total         INT  NOT NULL CHECK (abjad_total >= 0),
    abjad_breakdown     TEXT,
    roots               TEXT[] NOT NULL DEFAULT '{}'
);

-- Guard the invariant that Abjad is never smuggled into Level 1/2 as meaning:
COMMENT ON TABLE cqrf.aux_metric IS
  'Level 4 auxiliary metrics. Abjad is a historical scribal notation for indexing; '
  'it carries NO theological authority and must not be stored as an interpretation.';

-- Convenience view joining the four levels (still a tool; run guardrails in the app).
CREATE OR REPLACE VIEW cqrf.verse_full AS
SELECT v.verse_key, v.text_uthmani, v.revelation_type,
       a.word_count, a.letter_count_sigma28, a.char_count_uthmani, a.abjad_total,
       m.ontological, m.omega_tafwid
FROM cqrf.verse v
LEFT JOIN cqrf.aux_metric a USING (verse_key)
LEFT JOIN cqrf.methodology m USING (verse_key);

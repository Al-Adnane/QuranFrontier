#!/usr/bin/env python3
"""load_qurashi_lexicon.py — Apply migration 003 and seed qurashi_lexicon table.

Usage:
    python load_qurashi_lexicon.py                   # uses default DB path
    python load_qurashi_lexicon.py --db /path/to.db  # explicit DB path
    python load_qurashi_lexicon.py --dry-run          # parse only, no writes

What this script does:
  1. Applies 003_qurashi_lexicon.sql (CREATE TABLE IF NOT EXISTS …)
  2. Reads qurashi_lexicon.json
  3. Upserts every root entry into the qurashi_lexicon table
  4. Reports counts and any skipped entries
"""

from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
from typing import Any, Dict, List, Optional

# ---------------------------------------------------------------------------
# Path resolution
# ---------------------------------------------------------------------------
_THIS_DIR   = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT  = os.path.dirname(os.path.dirname(_THIS_DIR))

_DEFAULT_DB = os.path.join(
    _REPO_ROOT, "quran", "corpus_extraction", "quran_frontier.db"
)
_MIGRATION_SQL = os.path.join(_THIS_DIR, "003_qurashi_lexicon.sql")
_LEXICON_JSON  = os.path.join(
    _REPO_ROOT,
    "quran", "corpus_extraction", "data", "comprehensive", "qurashi_lexicon.json"
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _load_json(path: str) -> Any:
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def _read_sql(path: str) -> str:
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def _apply_migration(conn: sqlite3.Connection, sql_path: str) -> None:
    """Execute every non-comment, non-empty statement in the migration file."""
    raw = _read_sql(sql_path)
    # Split on semicolons — sqlite3 executescript handles compound statements
    conn.executescript(raw)
    print(f"[loader] Migration applied: {os.path.basename(sql_path)}")


def _build_upsert_params(root_key: str, entry: Dict) -> Dict:
    """Convert a lexicon JSON entry to a parameter dict for SQLite."""

    def _json_or_none(val: Any) -> Optional[str]:
        if val is None:
            return None
        if isinstance(val, (list, dict)):
            return json.dumps(val, ensure_ascii=False)
        return val

    return {
        "root_ar":                  root_key,
        "root_transliteration":     entry.get("root_transliteration"),
        "primary_meaning_classical": entry.get("primary_meaning_classical", ""),
        "semantic_range":           _json_or_none(entry.get("semantic_range")),
        "lisan_al_arab":            entry.get("lisan_al_arab"),
        "technical_islamic":        entry.get("technical_islamic"),
        "scholarly_tier":           entry.get("scholarly_tier", "TIER_2_MATHEMATICAL"),
        "ijaz_risk":                entry.get("ijaz_risk", "NONE"),
        "frequency":                entry.get("frequency", 0),
        "classical_validated":      1 if entry.get("classical_validated") else 0,
        "ijaz_notes":               entry.get("ijaz_notes"),
        "quranic_examples":         _json_or_none(entry.get("quranic_examples")),
        "notes":                    entry.get("notes"),
    }


_UPSERT_SQL = """
INSERT INTO qurashi_lexicon (
    root_ar,
    root_transliteration,
    primary_meaning_classical,
    semantic_range,
    lisan_al_arab,
    technical_islamic,
    scholarly_tier,
    ijaz_risk,
    frequency,
    classical_validated,
    ijaz_notes,
    quranic_examples,
    notes
) VALUES (
    :root_ar,
    :root_transliteration,
    :primary_meaning_classical,
    :semantic_range,
    :lisan_al_arab,
    :technical_islamic,
    :scholarly_tier,
    :ijaz_risk,
    :frequency,
    :classical_validated,
    :ijaz_notes,
    :quranic_examples,
    :notes
)
ON CONFLICT(root_ar) DO UPDATE SET
    root_transliteration     = excluded.root_transliteration,
    primary_meaning_classical = excluded.primary_meaning_classical,
    semantic_range           = excluded.semantic_range,
    lisan_al_arab            = excluded.lisan_al_arab,
    technical_islamic        = excluded.technical_islamic,
    scholarly_tier           = excluded.scholarly_tier,
    ijaz_risk                = excluded.ijaz_risk,
    frequency                = excluded.frequency,
    classical_validated      = excluded.classical_validated,
    ijaz_notes               = excluded.ijaz_notes,
    quranic_examples         = excluded.quranic_examples,
    notes                    = excluded.notes,
    updated_at               = CURRENT_TIMESTAMP;
"""


# ---------------------------------------------------------------------------
# Main loader
# ---------------------------------------------------------------------------

def load(db_path: str, dry_run: bool = False) -> None:
    print(f"[loader] Database : {db_path}")
    print(f"[loader] Lexicon  : {_LEXICON_JSON}")
    print(f"[loader] Dry-run  : {dry_run}")

    # 1. Load JSON
    if not os.path.exists(_LEXICON_JSON):
        print(f"[loader] ERROR: lexicon not found at {_LEXICON_JSON}", file=sys.stderr)
        sys.exit(1)

    lexicon_data = _load_json(_LEXICON_JSON)
    roots: Dict[str, Dict] = lexicon_data.get("roots", {})
    metadata: Dict = lexicon_data.get("metadata", {})

    print(f"[loader] Roots in JSON : {len(roots)}")
    print(f"[loader] Sources       : {', '.join(metadata.get('sources', []))}")

    if dry_run:
        print("[loader] DRY-RUN: parsing complete. No database writes performed.")
        _validate_entries(roots)
        return

    # 2. Connect and apply migration
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")

    _apply_migration(conn, _MIGRATION_SQL)

    # 3. Upsert all entries
    inserted = 0
    updated = 0
    skipped: List[str] = []

    with conn:
        for root_key, entry in roots.items():
            if not entry.get("primary_meaning_classical"):
                skipped.append(root_key)
                continue
            params = _build_upsert_params(root_key, entry)
            try:
                conn.execute(_UPSERT_SQL, params)
                # Distinguish insert vs update by checking changes
                inserted += 1
            except sqlite3.Error as exc:
                print(f"[loader] WARNING: skipping {root_key!r}: {exc}", file=sys.stderr)
                skipped.append(root_key)

    # 4. Report
    cursor = conn.execute("SELECT COUNT(*) FROM qurashi_lexicon;")
    total_in_db = cursor.fetchone()[0]

    print(f"\n[loader] ✓ Upserted : {inserted} roots")
    print(f"[loader] ✓ Total in DB : {total_in_db}")
    if skipped:
        print(f"[loader] ⚠ Skipped : {len(skipped)} — {skipped}")

    # 5. Risk summary
    cursor = conn.execute(
        "SELECT ijaz_risk, COUNT(*) FROM qurashi_lexicon GROUP BY ijaz_risk ORDER BY ijaz_risk;"
    )
    rows = cursor.fetchall()
    print("\n[loader] Ijaz risk distribution in DB:")
    for risk, count in rows:
        print(f"  {risk:<12} : {count}")

    conn.close()
    print("\n[loader] Done.")


def _validate_entries(roots: Dict[str, Dict]) -> None:
    """Dry-run validation: check required fields and enum values."""
    valid_tiers = {"TIER_1_CLASSICAL", "TIER_2_MATHEMATICAL"}
    valid_risks = {"NONE", "LOW", "MODERATE", "HIGH"}
    errors: List[str] = []

    for root_key, entry in roots.items():
        if not entry.get("primary_meaning_classical"):
            errors.append(f"{root_key}: missing primary_meaning_classical")
        tier = entry.get("scholarly_tier", "")
        if tier and tier not in valid_tiers:
            errors.append(f"{root_key}: invalid scholarly_tier={tier!r}")
        risk = entry.get("ijaz_risk", "")
        if risk and risk not in valid_risks:
            errors.append(f"{root_key}: invalid ijaz_risk={risk!r}")

    if errors:
        print(f"\n[loader] VALIDATION ERRORS ({len(errors)}):")
        for err in errors:
            print(f"  {err}")
    else:
        print(f"\n[loader] All {len(roots)} entries passed validation.")


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Apply migration 003 and load qurashi_lexicon.json into SQLite."
    )
    parser.add_argument(
        "--db",
        default=_DEFAULT_DB,
        help=f"Path to SQLite database (default: {_DEFAULT_DB})",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Parse and validate only; do not write to the database.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    load(db_path=args.db, dry_run=args.dry_run)

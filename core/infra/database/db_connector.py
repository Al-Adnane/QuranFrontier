#!/usr/bin/env python3
"""
db_connector.py - Thread-safe SQLite connector for the QuranFrontier database.

Provides a DatabaseConnector class with connection pooling and convenience
methods for querying Quran verses, surahs, and performing text searches.
"""

import sqlite3
import threading
from pathlib import Path
from typing import Optional

DB_PATH = Path(__file__).resolve().parent / "quran_frontier.db"


class DatabaseConnector:
    """Thread-safe SQLite database connector with connection pooling.

    Each thread gets its own sqlite3.Connection via threading.local(),
    so the connector is safe for concurrent use from multiple threads.
    """

    def __init__(self, db_path: Optional[str] = None):
        self._db_path = str(db_path or DB_PATH)
        self._local = threading.local()

    # -- connection pool (one per thread) ----------------------------------

    def _get_conn(self) -> sqlite3.Connection:
        conn = getattr(self._local, "conn", None)
        if conn is None:
            conn = sqlite3.connect(self._db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA foreign_keys=ON")
            self._local.conn = conn
        return conn

    def close(self):
        """Close the connection for the current thread."""
        conn = getattr(self._local, "conn", None)
        if conn is not None:
            conn.close()
            self._local.conn = None

    # -- helpers -----------------------------------------------------------

    @staticmethod
    def _row_to_dict(row: sqlite3.Row) -> dict:
        return dict(row) if row else {}

    @staticmethod
    def _rows_to_list(rows) -> list[dict]:
        return [dict(r) for r in rows]

    # -- public API --------------------------------------------------------

    def get_verse(self, surah: int, ayah: int) -> dict:
        """Return a single verse as a dict, or empty dict if not found.

        >>> db = DatabaseConnector()
        >>> v = db.get_verse(1, 1)
        >>> v['verse_key']
        '1:1'
        """
        conn = self._get_conn()
        row = conn.execute(
            "SELECT * FROM verses WHERE surah = ? AND ayah = ?",
            (surah, ayah),
        ).fetchone()
        return self._row_to_dict(row)

    def get_surah(self, surah_num: int) -> dict:
        """Return surah metadata including its verses.

        The returned dict contains the surah row fields plus a 'verses' key
        holding a list of verse dicts ordered by ayah number.
        """
        conn = self._get_conn()
        surah_row = conn.execute(
            "SELECT * FROM surahs WHERE surah_id = ?",
            (surah_num,),
        ).fetchone()
        if surah_row is None:
            return {}

        result = dict(surah_row)
        verses = conn.execute(
            "SELECT * FROM verses WHERE surah = ? ORDER BY ayah",
            (surah_num,),
        ).fetchall()
        result["verses"] = self._rows_to_list(verses)
        return result

    def search_verses(self, query: str, limit: int = 50) -> list[dict]:
        """Search verses by Arabic text or English translation (LIKE match).

        Returns up to *limit* matching verses sorted by surah/ayah.
        """
        conn = self._get_conn()
        pattern = f"%{query}%"
        rows = conn.execute(
            "SELECT * FROM verses "
            "WHERE text_arabic LIKE ? OR text_english LIKE ? "
            "ORDER BY surah, ayah LIMIT ?",
            (pattern, pattern, limit),
        ).fetchall()
        return self._rows_to_list(rows)

    def get_verses_by_root(self, root: str, limit: int = 100) -> list[dict]:
        """Search verses whose Arabic text contains the given root letters.

        This performs a simple LIKE search on text_arabic. For proper
        morphological root lookup, integrate with the root database.
        """
        conn = self._get_conn()
        pattern = f"%{root}%"
        rows = conn.execute(
            "SELECT * FROM verses WHERE text_arabic LIKE ? ORDER BY surah, ayah LIMIT ?",
            (pattern, limit),
        ).fetchall()
        return self._rows_to_list(rows)

    def get_stats(self) -> dict:
        """Return summary statistics about the database contents."""
        conn = self._get_conn()
        stats = {}

        stats["total_surahs"] = conn.execute("SELECT COUNT(*) FROM surahs").fetchone()[0]
        stats["total_verses"] = conn.execute("SELECT COUNT(*) FROM verses").fetchone()[0]
        stats["total_tafsirs"] = conn.execute("SELECT COUNT(*) FROM tafsirs").fetchone()[0]
        stats["total_hadiths"] = conn.execute("SELECT COUNT(*) FROM hadiths").fetchone()[0]
        stats["total_narrators"] = conn.execute("SELECT COUNT(*) FROM narrators").fetchone()[0]
        stats["total_sources"] = conn.execute("SELECT COUNT(*) FROM sources").fetchone()[0]

        # Table list
        tables = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
        stats["tables"] = [r[0] for r in tables]

        # Meccan vs Medinan
        stats["meccan_verses"] = conn.execute(
            "SELECT COUNT(*) FROM verses WHERE revelation_context = 'Meccan'"
        ).fetchone()[0]
        stats["medinan_verses"] = conn.execute(
            "SELECT COUNT(*) FROM verses WHERE revelation_context = 'Medinan'"
        ).fetchone()[0]

        # Database file size
        import os
        db_size = os.path.getsize(self._db_path)
        stats["db_size_mb"] = round(db_size / (1024 * 1024), 2)

        return stats

    def execute(self, sql: str, params: tuple = ()) -> list[dict]:
        """Execute arbitrary SQL and return results as list of dicts."""
        conn = self._get_conn()
        rows = conn.execute(sql, params).fetchall()
        return self._rows_to_list(rows)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def __repr__(self):
        return f"DatabaseConnector(db_path={self._db_path!r})"

"""
Verse Explorer — standalone Streamlit page module.
Can be used as a page within the multi-page app OR run directly:
  streamlit run pages/verse_explorer.py

Queries the REAL SQLite database at:
  /Users/mac/Desktop/QuranFrontier/database/quran_frontier.db
"""

import re
import sys
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# DB path resolution — works whether called from repo root or products/dashboard
# ---------------------------------------------------------------------------
_HERE = Path(__file__).resolve()
# Try several relative locations for the DB
_CANDIDATES = [
    _HERE.parents[3] / "database" / "quran_frontier.db",   # .../QuranFrontier/database/
    _HERE.parents[4] / "database" / "quran_frontier.db",
    Path(str(Path(__file__).resolve().parents[3]) + '/infra/database/quran_frontier.db'),
]
DB_PATH = next((p for p in _CANDIDATES if p.exists()), _CANDIDATES[-1])

# ---------------------------------------------------------------------------
# DB helpers
# ---------------------------------------------------------------------------

@st.cache_resource(show_spinner=False)
def get_connection():
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def query(sql: str, params: tuple = ()) -> list[dict]:
    conn = get_connection()
    rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def scalar(sql: str, params: tuple = ()):
    conn = get_connection()
    row = conn.execute(sql, params).fetchone()
    return row[0] if row else None


# ---------------------------------------------------------------------------
# Page config (only applied when run as standalone)
# ---------------------------------------------------------------------------
try:
    st.set_page_config(
        page_title="Verse Explorer — QuranFrontier",
        page_icon="📖",
        layout="wide",
    )
except Exception:
    pass  # Already set by the parent app

# ---------------------------------------------------------------------------
# CSS
# ---------------------------------------------------------------------------
st.markdown("""
<style>
  .arabic-text {
    font-size: 1.7rem;
    font-family: 'Amiri', 'Scheherazade New', 'Traditional Arabic', serif;
    direction: rtl;
    text-align: right;
    color: #1a1a1a;
    line-height: 2.2;
    margin-bottom: 0.3rem;
  }
  .english-text {
    font-size: 0.97rem;
    color: #2c2c2c;
    line-height: 1.6;
  }
  .transliteration {
    font-size: 0.85rem;
    color: #888;
    font-style: italic;
    margin-top: 0.2rem;
  }
  .verse-card {
    background: #fffde7;
    border: 1px solid #e8d44d;
    border-left: 5px solid #1a472a;
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
  }
  .verse-meta {
    font-size: 0.75rem;
    color: #777;
    margin-top: 0.4rem;
    display: flex;
    gap: 1rem;
  }
  .verse-meta span {
    background: #f0f0f0;
    padding: 1px 6px;
    border-radius: 4px;
  }
  .tag-meccan { background: #e8f5e9 !important; color: #2e7d32 !important; }
  .tag-medinan { background: #e3f2fd !important; color: #1565c0 !important; }
  .sidebar-stat { font-size: 0.8rem; color: #666; }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Sidebar filters
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🔍 Verse Explorer")
    st.markdown(f"*Connected to: `{DB_PATH.name}`*")
    st.divider()

    # Total counts
    total_verses = scalar("SELECT COUNT(*) FROM verses") or 0
    total_surahs = scalar("SELECT COUNT(*) FROM surahs") or 0
    st.metric("Total verses", f"{total_verses:,}")
    st.metric("Total surahs", total_surahs)
    st.divider()

    # ---- Search mode ----
    search_mode = st.radio(
        "Search mode",
        ["🔤 Keyword", "📖 Browse Surah", "🗂️ Revelation Context", "📊 Word Count Range"],
        index=0,
    )

    st.divider()

    # ---- Mode-specific options ----
    if search_mode == "🔤 Keyword":
        kw_query  = st.text_input("Keyword", placeholder="e.g. mercy, رحمة, paradise")
        kw_field  = st.selectbox("Search in", ["Both (Arabic + English)", "Arabic only", "English only"])
        max_res   = st.slider("Max results", 10, 500, 100, 10)
        show_cards = st.checkbox("Show verse cards", value=True)

    elif search_mode == "📖 Browse Surah":
        surah_rows  = query("SELECT surah_id, name_arabic, name_english, verse_count FROM surahs ORDER BY surah_id")
        surah_opts  = {f"{r['surah_id']}. {r['name_english']} ({r['name_arabic']})": r['surah_id']
                       for r in surah_rows}
        sel_surah   = st.selectbox("Select Surah", list(surah_opts.keys()))
        surah_id    = surah_opts[sel_surah]
        show_cards  = st.checkbox("Show verse cards", value=True)

    elif search_mode == "🗂️ Revelation Context":
        rev_ctx    = st.selectbox("Context", ["Meccan", "Medinan"])
        ctx_page   = st.number_input("Page (50 per page)", 1, 200, 1, step=1)
        show_cards = st.checkbox("Show verse cards", value=True)

    else:  # Word Count Range
        min_wc = st.number_input("Min words", 1, 50, 3, step=1)
        max_wc = st.number_input("Max words", 1, 300, 10, step=1)
        max_res = st.slider("Max results", 10, 500, 100, 10)
        show_cards = st.checkbox("Show verse cards", value=True)


# ---------------------------------------------------------------------------
# Main content
# ---------------------------------------------------------------------------
st.markdown("## 📖 Verse Explorer")
st.markdown("Browse and search all **6,236 verses** of the Quran from the live SQLite database.")

tab_results, tab_analytics = st.tabs(["📋 Results", "📊 Analytics"])

with tab_results:
    verses: list[dict] = []

    try:
        if search_mode == "🔤 Keyword":
            if kw_query.strip():
                pat = f"%{kw_query.strip()}%"
                if kw_field == "Arabic only":
                    sql_cond = "v.text_arabic LIKE ?"
                    params   = (pat, max_res)
                elif kw_field == "English only":
                    sql_cond = "v.text_english LIKE ?"
                    params   = (pat, max_res)
                else:
                    sql_cond = "(v.text_arabic LIKE ? OR v.text_english LIKE ?)"
                    params   = (pat, pat, max_res)

                verses = query(
                    f"SELECT v.*, s.name_english AS surah_name, s.name_arabic AS surah_arabic "
                    f"FROM verses v JOIN surahs s ON v.surah = s.surah_id "
                    f"WHERE {sql_cond} ORDER BY v.surah, v.ayah LIMIT ?",
                    params,
                )
            else:
                st.info("Enter a keyword to search.")

        elif search_mode == "📖 Browse Surah":
            verses = query(
                "SELECT v.*, s.name_english AS surah_name, s.name_arabic AS surah_arabic "
                "FROM verses v JOIN surahs s ON v.surah = s.surah_id "
                "WHERE v.surah = ? ORDER BY v.ayah",
                (surah_id,),
            )

        elif search_mode == "🗂️ Revelation Context":
            offset = (int(ctx_page) - 1) * 50
            verses = query(
                "SELECT v.*, s.name_english AS surah_name, s.name_arabic AS surah_arabic "
                "FROM verses v JOIN surahs s ON v.surah = s.surah_id "
                "WHERE v.revelation_context = ? ORDER BY v.surah, v.ayah LIMIT 50 OFFSET ?",
                (rev_ctx, offset),
            )

        else:  # Word Count Range
            verses = query(
                "SELECT v.*, s.name_english AS surah_name, s.name_arabic AS surah_arabic "
                "FROM verses v JOIN surahs s ON v.surah = s.surah_id "
                "WHERE v.word_count BETWEEN ? AND ? ORDER BY v.word_count, v.surah, v.ayah LIMIT ?",
                (int(min_wc), int(max_wc), int(max_res)),
            )

    except Exception as e:
        st.error(f"Database error: {e}")

    if verses:
        st.success(f"Found **{len(verses):,}** verse(s)")

        # Quick summary table (always shown)
        df = pd.DataFrame(verses)
        display_cols = ["verse_key", "surah_name", "revelation_context", "word_count",
                        "juz_number", "page_number"]
        display_cols = [c for c in display_cols if c in df.columns]
        df_show = df[display_cols].copy()
        df_show.columns = [c.replace("_", " ").title() for c in display_cols]
        st.dataframe(df_show, use_container_width=True, height=180)

        # Export button
        csv = df_show.to_csv(index=False)
        st.download_button(
            "⬇️ Download as CSV",
            data=csv,
            file_name="quranfrontier_verses.csv",
            mime="text/csv",
        )

        if show_cards:
            st.divider()
            st.subheader("Verse Cards")
            st.caption("Showing up to 50 detailed cards. Download CSV for full results.")

            for v in verses[:50]:
                arabic = v.get("text_arabic", "")
                english = re.sub(r'<[^>]+>', '', v.get("text_english", "") or "")
                translit = v.get("text_transliteration", "")
                vkey = v.get("verse_key", "")
                surah_name = v.get("surah_name", "")
                surah_ar = v.get("surah_arabic", "")
                ctx = v.get("revelation_context", "")
                wc = v.get("word_count", "")
                juz = v.get("juz_number", "")

                ctx_class = "tag-meccan" if ctx == "Meccan" else "tag-medinan"

                translit_html = (
                    f'<div class="transliteration">{translit}</div>'
                    if translit else ""
                )

                st.markdown(f"""
<div class="verse-card">
  <div class="arabic-text">{arabic}</div>
  {translit_html}
  <div class="english-text">{english}</div>
  <div class="verse-meta">
    <span>🔖 {vkey}</span>
    <span>{surah_name} | {surah_ar}</span>
    <span class="{ctx_class}">{ctx}</span>
    <span>📝 {wc} words</span>
    {'<span>Juz ' + str(juz) + '</span>' if juz else ''}
  </div>
</div>
""", unsafe_allow_html=True)

    elif search_mode not in ["🔤 Keyword"]:
        st.info("No verses match the current filter.")


with tab_analytics:
    st.subheader("Corpus Analytics")

    if not DB_PATH.exists():
        st.error(f"Database not found at: {DB_PATH}")
    else:
        try:
            # Surah-level stats
            surah_stats = query("""
                SELECT s.surah_id, s.name_english, s.verse_count,
                       s.revelation_context,
                       AVG(v.word_count) as avg_words,
                       SUM(v.word_count) as total_words
                FROM surahs s
                JOIN verses v ON s.surah_id = v.surah
                GROUP BY s.surah_id
                ORDER BY s.surah_id
            """)
            df_s = pd.DataFrame(surah_stats)

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("**Verse count per Surah**")
                fig = px.bar(df_s, x="surah_id", y="verse_count",
                             color="revelation_context",
                             color_discrete_map={
                                 "MECCAN_EARLY": "#1a472a",
                                 "MECCAN_LATE": "#4CAF50",
                                 "MEDINAN": "#2196F3",
                             },
                             labels={"surah_id": "Surah", "verse_count": "Verses"},
                             hover_data=["name_english"])
                fig.update_layout(height=300, margin=dict(t=10, b=10))
                st.plotly_chart(fig, use_container_width=True)

            with col2:
                st.markdown("**Average word count per Surah**")
                fig2 = px.scatter(df_s, x="surah_id", y="avg_words",
                                  size="verse_count",
                                  color="revelation_context",
                                  color_discrete_map={
                                      "MECCAN_EARLY": "#1a472a",
                                      "MECCAN_LATE": "#4CAF50",
                                      "MEDINAN": "#2196F3",
                                  },
                                  hover_data=["name_english"],
                                  labels={"surah_id": "Surah", "avg_words": "Avg words/verse"})
                fig2.update_layout(height=300, margin=dict(t=10, b=10))
                st.plotly_chart(fig2, use_container_width=True)

            # Juz distribution
            juz_data = query("""
                SELECT juz_number, COUNT(*) as verse_count
                FROM verses WHERE juz_number IS NOT NULL AND juz_number > 0
                GROUP BY juz_number ORDER BY juz_number
            """)
            if juz_data:
                df_juz = pd.DataFrame(juz_data)
                st.markdown("**Verse distribution across Juz (30 parts)**")
                fig_juz = px.bar(df_juz, x="juz_number", y="verse_count",
                                 labels={"juz_number": "Juz", "verse_count": "Verses"},
                                 color_discrete_sequence=["#1a472a"])
                fig_juz.update_layout(height=280, margin=dict(t=10, b=10))
                st.plotly_chart(fig_juz, use_container_width=True)

            # Word-count histogram across all verses
            wc_raw = query("SELECT word_count FROM verses WHERE word_count IS NOT NULL AND word_count > 0")
            if wc_raw:
                wc_vals = [r["word_count"] for r in wc_raw]
                st.markdown("**Word count distribution (all 6,236 verses)**")
                fig_wch = px.histogram(x=wc_vals, nbins=40,
                                       labels={"x": "Words per verse", "y": "Verse count"},
                                       color_discrete_sequence=["#2196F3"])
                fig_wch.update_layout(height=280, margin=dict(t=10, b=10))
                st.plotly_chart(fig_wch, use_container_width=True)

        except Exception as e:
            st.error(f"Analytics error: {e}")

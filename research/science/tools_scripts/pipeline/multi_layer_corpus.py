"""
multi_layer_corpus.py
=====================
Unified multi-layer access to the Quran corpus.

Corpus layers integrated:
  - Text layer          : normalized_quran_searchable.json  (Arabic + English, 6 236 verses)
  - Morphological layer : word_corpus.json                  (word-by-word root/class/form)
  - Qiraat layer        : qiraat_variants_selected.json     (248 variant verses, 10 traditions)
  - Asbab layer         : asbab_corpus.json                 (6 236 entries, 155 specific)
  - Tafsir layer        : normalized_tafsir.json            (50 000 commentary records)
  - Metadata layer      : chapters.json                     (114 surah records)

Design principles:
  - Lazy loading: each file is loaded on first access and cached.
  - merged_corpus.json (~59 MB) is NOT loaded by default; use load_merged() explicitly
    if needed for raw merged access.
  - All public methods are safe against missing / partial data.
"""

from __future__ import annotations

import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Corpus root – resolved relative to this file
# ---------------------------------------------------------------------------
CORPUS_DIR = Path(__file__).resolve().parents[2] / "corpus"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _load_json(path: Path) -> Any:
    """Load JSON from *path* and return parsed object."""
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def _period_canonical(raw: str) -> str:
    """Normalise revelation period to 'meccan' | 'medinan' | 'unknown'."""
    if not raw:
        return "unknown"
    r = raw.lower().strip()
    if r in ("makkah", "makkan", "meccan", "mecca"):
        return "meccan"
    if r in ("madinah", "madinan", "medinan", "medina"):
        return "medinan"
    return "unknown"


# ---------------------------------------------------------------------------
# MultiLayerCorpus
# ---------------------------------------------------------------------------

class MultiLayerCorpus:
    """
    Unified access to all Quran corpus layers:
      - Text layer          (Arabic, transliteration)
      - Morphological layer (word-by-word root, form, class)
      - Qiraat layer        (transmission variants across 10 traditions)
      - Asbab layer         (revelation context)
      - Tafsir layer        (scholarly commentary)
      - Metadata layer      (period, revelation order, surah info)

    All file loading is *lazy*: a layer is only read from disk when it is first
    accessed.  Subsequent calls hit the in-memory cache.

    Usage
    -----
    >>> corpus = MultiLayerCorpus()
    >>> v = corpus.verse("2:255")
    >>> print(v["text_ar"])
    >>> print(v["words"])
    """

    # ------------------------------------------------------------------
    # Initialisation
    # ------------------------------------------------------------------

    def __init__(self, corpus_dir: str | Path | None = None) -> None:
        self._dir = Path(corpus_dir) if corpus_dir else CORPUS_DIR

        # Raw layer caches (None = not yet loaded)
        self._chapters_raw: list[dict] | None = None
        self._text_raw: list[dict] | None = None
        self._words_raw: list[dict] | None = None
        self._qiraat_raw: dict | None = None
        self._asbab_raw: dict | None = None
        self._tafsir_raw: list[dict] | None = None

        # Derived indexes (None = not yet built)
        self._chapters_by_number: dict[int, dict] | None = None
        self._text_by_key: dict[str, dict] | None = None
        self._words_by_verse: dict[str, list[dict]] | None = None
        self._tafsir_by_verse: dict[str, list[dict]] | None = None

        # Convenience data derived lazily
        self._all_verse_keys: list[str] | None = None

    # ------------------------------------------------------------------
    # Private: layer loaders (each loads once then caches)
    # ------------------------------------------------------------------

    def _chapters(self) -> list[dict]:
        if self._chapters_raw is None:
            path = self._dir / "chapters.json"
            data = _load_json(path)
            # chapters.json is either a plain list or {"chapters": [...]}
            if isinstance(data, list):
                self._chapters_raw = data
            else:
                self._chapters_raw = data.get("chapters", [])
        return self._chapters_raw

    def _chapters_index(self) -> dict[int, dict]:
        if self._chapters_by_number is None:
            self._chapters_by_number = {c["number"]: c for c in self._chapters()}
        return self._chapters_by_number

    def _text_verses(self) -> list[dict]:
        if self._text_raw is None:
            path = self._dir / "normalized_quran_searchable.json"
            data = _load_json(path)
            if isinstance(data, list):
                self._text_raw = data
            else:
                self._text_raw = data.get("verses", [])
        return self._text_raw

    def _text_index(self) -> dict[str, dict]:
        if self._text_by_key is None:
            idx: dict[str, dict] = {}
            for v in self._text_verses():
                s = v.get("surah_number") or v.get("surah")
                a = v.get("ayah_number") or v.get("verse") or v.get("ayah")
                if s is not None and a is not None:
                    idx[f"{s}:{a}"] = v
            self._text_by_key = idx
        return self._text_by_key

    def _word_list(self) -> list[dict]:
        if self._words_raw is None:
            path = self._dir / "word_corpus.json"
            data = _load_json(path)
            if isinstance(data, list):
                self._words_raw = data
            else:
                self._words_raw = data.get("words", [])
        return self._words_raw

    def _words_index(self) -> dict[str, list[dict]]:
        """Map verse_key -> sorted list of word dicts."""
        if self._words_by_verse is None:
            idx: dict[str, list[dict]] = defaultdict(list)
            for w in self._word_list():
                key = w.get("verse_key")
                if key:
                    idx[key].append(w)
            # Sort each verse's words by position
            for key in idx:
                idx[key].sort(key=lambda w: w.get("position_in_verse", 0))
            self._words_by_verse = dict(idx)
        return self._words_by_verse

    def _qiraat(self) -> dict:
        if self._qiraat_raw is None:
            path = self._dir / "qiraat_variants_selected.json"
            data = _load_json(path)
            if isinstance(data, dict):
                # {"metadata": ..., "variants": {"1:4": {...}, ...}}
                self._qiraat_raw = data.get("variants", data)
            else:
                self._qiraat_raw = {}
        return self._qiraat_raw

    def _asbab(self) -> dict:
        if self._asbab_raw is None:
            path = self._dir / "asbab_corpus.json"
            data = _load_json(path)
            if isinstance(data, dict):
                self._asbab_raw = data.get("entries", data)
            else:
                self._asbab_raw = {}
        return self._asbab_raw

    def _tafsir_list(self) -> list[dict]:
        if self._tafsir_raw is None:
            path = self._dir / "normalized_tafsir.json"
            data = _load_json(path)
            if isinstance(data, list):
                self._tafsir_raw = data
            else:
                self._tafsir_raw = data.get("tafsirs", [])
        return self._tafsir_raw

    def _tafsir_index(self) -> dict[str, list[dict]]:
        if self._tafsir_by_verse is None:
            idx: dict[str, list[dict]] = defaultdict(list)
            for t in self._tafsir_list():
                s = t.get("surah_number") or t.get("surah")
                a = t.get("verse_number") or t.get("verse")
                if s is not None and a is not None:
                    idx[f"{s}:{a}"].append(t)
            self._tafsir_by_verse = dict(idx)
        return self._tafsir_by_verse

    def _all_keys(self) -> list[str]:
        if self._all_verse_keys is None:
            self._all_verse_keys = sorted(
                self._text_index().keys(),
                key=lambda k: tuple(int(x) for x in k.split(":")),
            )
        return self._all_verse_keys

    # ------------------------------------------------------------------
    # Private: build a single verse record from all layers
    # ------------------------------------------------------------------

    def _build_verse(self, key: str) -> dict:
        s_str, a_str = key.split(":")
        surah_num = int(s_str)
        ayah_num = int(a_str)

        # ---- Metadata layer -----------------------------------------------
        chap = self._chapters_index().get(surah_num, {})
        period_raw = chap.get("revelation_place", "")
        period = _period_canonical(period_raw)
        revelation_order = chap.get("revelation_order")
        surah_name_ar = chap.get("name_ar", "")
        surah_name_en = chap.get("name_en", "")

        # ---- Text layer ---------------------------------------------------
        tv = self._text_index().get(key, {})
        text_ar = tv.get("text_ar", "")
        text_en = tv.get("text_en", "")
        # Strip HTML footnote tags from English translation
        text_en_clean = re.sub(r"<[^>]+>", "", text_en).strip()

        # ---- Morphological layer ------------------------------------------
        raw_words = self._words_index().get(key, [])
        words: list[dict] = []
        roots_in_verse: list[str] = []
        word_class_counter: Counter = Counter()
        for w in raw_words:
            root = w.get("root") or ""
            wclass = w.get("word_class") or "unknown"
            word_class_counter[wclass] += 1
            if root and root not in roots_in_verse:
                roots_in_verse.append(root)
            words.append(
                {
                    "position": w.get("position_in_verse", 0),
                    "text_ar": w.get("text_ar_full") or w.get("text_ar_stripped") or "",
                    "root": root,
                    "word_class": wclass,
                    "form_number": w.get("form_number"),
                    "has_definite_article": w.get("has_definite_article", False),
                    "semantic_fields": w.get("semantic_fields", []),
                }
            )

        # ---- Qiraat layer ------------------------------------------------
        qiraat_entry = self._qiraat().get(key, {})
        if qiraat_entry:
            qiraat_variants = qiraat_entry.get("variants", {})
        else:
            qiraat_variants = {}

        # ---- Asbab layer -------------------------------------------------
        asbab_entry = self._asbab().get(key, {})
        has_specific = asbab_entry.get("has_specific_sabab", False)
        asbab = {
            "has_specific": has_specific,
            "context": asbab_entry.get("sabab_summary") if has_specific else None,
            "narrator": asbab_entry.get("narrator") if has_specific else None,
            "source": asbab_entry.get("hadith_source") if has_specific else None,
            "authenticity": asbab_entry.get("authenticity") if has_specific else None,
            "historical_context": asbab_entry.get("historical_context") if has_specific else None,
            "theme": asbab_entry.get("theme"),
            "period_asbab": asbab_entry.get("period"),
        }

        # ---- Tafsir layer ------------------------------------------------
        tafsir = self._tafsir_index().get(key, [])

        return {
            "key": key,
            "surah": surah_num,
            "ayah": ayah_num,
            "surah_name_ar": surah_name_ar,
            "surah_name_en": surah_name_en,
            "period": period,
            "revelation_order": revelation_order,
            "text_ar": text_ar,
            "text_en": text_en_clean,
            "words": words,
            "roots_in_verse": roots_in_verse,
            "qiraat_variants": qiraat_variants,
            "asbab": asbab,
            "tafsir": tafsir,
            "word_class_counts": dict(word_class_counter),
        }

    # ==================================================================
    # Public API
    # ==================================================================

    # ------------------------------------------------------------------
    # 1. verse(key) -> dict
    # ------------------------------------------------------------------

    def verse(self, key: str) -> dict:
        """Return ALL layers for a single verse identified by *key* (e.g. '2:255').

        Raises KeyError if the verse key is not found in the text corpus.
        """
        key = key.strip()
        if key not in self._text_index():
            raise KeyError(f"Verse '{key}' not found in corpus.")
        return self._build_verse(key)

    # ------------------------------------------------------------------
    # 2. surah(number) -> list[dict]
    # ------------------------------------------------------------------

    def surah(self, number: int) -> list[dict]:
        """Return all verses of surah *number* with all layers, in order."""
        chap = self._chapters_index().get(number)
        if chap is None:
            raise KeyError(f"Surah {number} not found.")
        verse_count = chap.get("verses_count", 0)
        result = []
        for ayah in range(1, verse_count + 1):
            key = f"{number}:{ayah}"
            if key in self._text_index():
                result.append(self._build_verse(key))
        return result

    # ------------------------------------------------------------------
    # 3. cross_query(**filters) -> list[dict]
    # ------------------------------------------------------------------

    def cross_query(
        self,
        *,
        period: str | None = None,
        has_qiraat: bool | None = None,
        has_asbab: bool | None = None,
        root: str | None = None,
        word_class: str | None = None,
    ) -> list[dict]:
        """Cross-layer query returning verse dicts matching ALL supplied filters.

        Parameters
        ----------
        period : 'meccan' | 'medinan'
            Filter by revelation period.
        has_qiraat : bool
            True  → only verses with at least one qiraat variant.
            False → only verses with no qiraat variants.
        has_asbab : bool
            True  → only verses with a specific asbab al-nuzul.
            False → only verses without a specific asbab.
        root : str
            Only verses whose word list contains this root.
        word_class : 'verb' | 'noun' | 'particle' | …
            Only verses that contain at least one word of this class.
        """
        # Pre-build period-filtered key sets to avoid redundant chapter lookups
        period_map: dict[str, set[str]] = defaultdict(set)
        for key in self._all_keys():
            s = int(key.split(":")[0])
            chap = self._chapters_index().get(s, {})
            p = _period_canonical(chap.get("revelation_place", ""))
            period_map[p].add(key)

        candidate_keys = set(self._all_keys())

        # --- period filter ------------------------------------------------
        if period is not None:
            p_norm = _period_canonical(period)
            candidate_keys &= period_map.get(p_norm, set())

        # --- has_qiraat filter --------------------------------------------
        if has_qiraat is not None:
            qiraat_keys = set(self._qiraat().keys())
            if has_qiraat:
                candidate_keys &= qiraat_keys
            else:
                candidate_keys -= qiraat_keys

        # --- has_asbab filter ---------------------------------------------
        if has_asbab is not None:
            asbab_specific_keys = {
                k
                for k, v in self._asbab().items()
                if v.get("has_specific_sabab", False)
            }
            if has_asbab:
                candidate_keys &= asbab_specific_keys
            else:
                candidate_keys -= asbab_specific_keys

        # --- root filter --------------------------------------------------
        if root is not None:
            words_idx = self._words_index()
            root_keys = {
                key
                for key, words in words_idx.items()
                if any(w.get("root") == root for w in words)
            }
            candidate_keys &= root_keys

        # --- word_class filter -------------------------------------------
        if word_class is not None:
            wc_lower = word_class.lower()
            words_idx = self._words_index()
            wc_keys = {
                key
                for key, words in words_idx.items()
                if any(w.get("word_class", "").lower() == wc_lower for w in words)
            }
            candidate_keys &= wc_keys

        # Build and return results sorted by surah:ayah
        sorted_keys = sorted(
            candidate_keys,
            key=lambda k: tuple(int(x) for x in k.split(":")),
        )
        return [self._build_verse(k) for k in sorted_keys]

    # ------------------------------------------------------------------
    # 4. root_universe(root) -> dict
    # ------------------------------------------------------------------

    def root_universe(self, root: str) -> dict:
        """Return all verses containing *root* with complete layer data.

        Returns a dict:
          {
            "root": "ك-ت-ب",
            "verse_count": 40,
            "verses": [ <verse dict>, … ]
          }
        """
        words_idx = self._words_index()
        matching_keys = sorted(
            (
                key
                for key, words in words_idx.items()
                if any(w.get("root") == root for w in words)
            ),
            key=lambda k: tuple(int(x) for x in k.split(":")),
        )
        verses = [self._build_verse(k) for k in matching_keys]
        return {
            "root": root,
            "verse_count": len(verses),
            "verses": verses,
        }

    # ------------------------------------------------------------------
    # 5. qiraat_morphology_intersections() -> list[dict]
    # ------------------------------------------------------------------

    def qiraat_morphology_intersections(self) -> list[dict]:
        """Return verses where a qiraat variant potentially changes morphological form.

        A variant is flagged as morphologically significant when its *type* is
        one of: 'word_variant', 'singular_plural', 'gender_agreement',
        or 'word_variety', as these are the variant types most likely to
        affect morphological analysis of words.
        """
        MORPHO_TYPES = {"word_variant", "singular_plural", "gender_agreement", "word_variety"}
        results = []
        for key, entry in self._qiraat().items():
            variants = entry.get("variants", {})
            morpho_variants = {
                trad: v
                for trad, v in variants.items()
                if v.get("type") in MORPHO_TYPES
            }
            if morpho_variants:
                verse_data = None
                if key in self._text_index():
                    verse_data = self._build_verse(key)
                results.append(
                    {
                        "key": key,
                        "hafs_text": entry.get("hafs_text", ""),
                        "morphologically_significant_variants": morpho_variants,
                        "all_variants": variants,
                        "verse": verse_data,
                    }
                )
        results.sort(key=lambda r: tuple(int(x) for x in r["key"].split(":")))
        return results

    # ------------------------------------------------------------------
    # 6. period_morphological_profile(period) -> dict
    # ------------------------------------------------------------------

    def period_morphological_profile(self, period: str) -> dict:
        """Statistical profile of word classes and form numbers for a period.

        Parameters
        ----------
        period : 'meccan' | 'medinan'

        Returns
        -------
        dict with keys:
          period, total_verses, total_words,
          word_class_counts, word_class_pct,
          top_roots (top-20 by frequency),
          has_definite_article_pct,
          form_number_distribution
        """
        period_norm = _period_canonical(period)
        period_map: dict[str, set[str]] = defaultdict(set)
        for key in self._all_keys():
            s = int(key.split(":")[0])
            chap = self._chapters_index().get(s, {})
            p = _period_canonical(chap.get("revelation_place", ""))
            period_map[p].add(key)

        target_keys = period_map.get(period_norm, set())
        words_idx = self._words_index()

        wc_counter: Counter = Counter()
        root_counter: Counter = Counter()
        form_counter: Counter = Counter()
        def_article_count = 0
        total_words = 0

        for key in target_keys:
            for w in words_idx.get(key, []):
                total_words += 1
                wc = w.get("word_class") or "unknown"
                wc_counter[wc] += 1
                rt = w.get("root")
                if rt:
                    root_counter[rt] += 1
                fn = w.get("form_number")
                if fn is not None:
                    form_counter[str(fn)] += 1
                if w.get("has_definite_article"):
                    def_article_count += 1

        wc_pct = {
            cls: round(cnt / total_words * 100, 2) if total_words else 0
            for cls, cnt in wc_counter.items()
        }

        return {
            "period": period_norm,
            "total_verses": len(target_keys),
            "total_words": total_words,
            "word_class_counts": dict(wc_counter),
            "word_class_pct": wc_pct,
            "top_roots": [
                {"root": r, "count": c} for r, c in root_counter.most_common(20)
            ],
            "has_definite_article_pct": round(
                def_article_count / total_words * 100, 2
            ) if total_words else 0,
            "form_number_distribution": dict(form_counter),
        }

    # ------------------------------------------------------------------
    # 7. asbab_linguistic_signature() -> dict
    # ------------------------------------------------------------------

    def asbab_linguistic_signature(self) -> dict:
        """Compare linguistic features of verses WITH specific asbab vs without.

        Returns a dict comparing:
          - average word count per verse
          - word class distribution
          - root diversity (unique roots / total words)
          - qiraat variant rate (% with any variant)
        """
        asbab_db = self._asbab()
        words_idx = self._words_index()
        qiraat_db = self._qiraat()

        def _profile(keys: set[str]) -> dict:
            wc_counter: Counter = Counter()
            root_set_sizes = []
            word_counts = []
            has_qiraat_count = 0
            for key in keys:
                ws = words_idx.get(key, [])
                word_counts.append(len(ws))
                roots = {w.get("root") for w in ws if w.get("root")}
                root_set_sizes.append(len(roots))
                for w in ws:
                    wc = w.get("word_class") or "unknown"
                    wc_counter[wc] += 1
                if key in qiraat_db:
                    has_qiraat_count += 1
            n = len(keys)
            total_words = sum(word_counts)
            return {
                "verse_count": n,
                "total_words": total_words,
                "avg_words_per_verse": round(sum(word_counts) / n, 2) if n else 0,
                "avg_unique_roots_per_verse": round(
                    sum(root_set_sizes) / n, 2
                ) if n else 0,
                "word_class_pct": {
                    cls: round(cnt / total_words * 100, 2) if total_words else 0
                    for cls, cnt in wc_counter.items()
                },
                "qiraat_variant_rate_pct": round(
                    has_qiraat_count / n * 100, 2
                ) if n else 0,
            }

        specific_keys: set[str] = set()
        non_specific_keys: set[str] = set()
        for key in self._all_keys():
            entry = asbab_db.get(key, {})
            if entry.get("has_specific_sabab", False):
                specific_keys.add(key)
            else:
                non_specific_keys.add(key)

        return {
            "with_specific_asbab": _profile(specific_keys),
            "without_specific_asbab": _profile(non_specific_keys),
            "specific_asbab_verse_count": len(specific_keys),
            "total_verses": len(specific_keys) + len(non_specific_keys),
        }

    # ------------------------------------------------------------------
    # 8. root_cooccurrence(min_count) -> dict
    # ------------------------------------------------------------------

    def root_cooccurrence(self, min_count: int = 5) -> dict:
        """Find pairs of roots that appear together in the same verse.

        Returns a dict mapping "root1|root2" -> count, filtered to pairs
        that appear together at least *min_count* times.  Only non-empty
        roots are considered.
        """
        words_idx = self._words_index()
        pair_counter: Counter = Counter()

        for key, words in words_idx.items():
            roots = sorted(
                {w.get("root") for w in words if w.get("root")},
            )
            for i in range(len(roots)):
                for j in range(i + 1, len(roots)):
                    pair_counter[f"{roots[i]}|{roots[j]}"] += 1

        return {
            pair: count
            for pair, count in pair_counter.most_common()
            if count >= min_count
        }

    # ------------------------------------------------------------------
    # 9. corpus_stats() -> dict
    # ------------------------------------------------------------------

    def corpus_stats(self) -> dict:
        """Comprehensive statistics across all layers."""
        all_keys = self._all_keys()
        words_idx = self._words_index()
        qiraat_db = self._qiraat()
        asbab_db = self._asbab()

        # Chapter stats
        chapters = self._chapters()
        meccan_surahs = sum(
            1
            for c in chapters
            if _period_canonical(c.get("revelation_place", "")) == "meccan"
        )
        medinan_surahs = len(chapters) - meccan_surahs

        # Verse stats
        period_counts: Counter = Counter()
        for key in all_keys:
            s = int(key.split(":")[0])
            chap = self._chapters_index().get(s, {})
            p = _period_canonical(chap.get("revelation_place", ""))
            period_counts[p] += 1

        # Word stats
        all_words = self._word_list()
        total_words = len(all_words)
        wc_counter: Counter = Counter(
            w.get("word_class", "unknown") for w in all_words
        )
        root_counter: Counter = Counter(
            w.get("root") for w in all_words if w.get("root")
        )

        # Qiraat stats
        qiraat_variant_types: Counter = Counter()
        for entry in qiraat_db.values():
            for v in entry.get("variants", {}).values():
                t = v.get("type", "unknown")
                qiraat_variant_types[t] += 1

        # Asbab stats
        specific_asbab = sum(
            1 for e in asbab_db.values() if e.get("has_specific_sabab", False)
        )
        narrator_counter: Counter = Counter()
        for e in asbab_db.values():
            if e.get("has_specific_sabab") and e.get("narrator"):
                narrator_counter[e["narrator"]] += 1

        # Tafsir stats
        tafsir_by_verse = self._tafsir_index()
        verses_with_tafsir = len(tafsir_by_verse)
        total_tafsir_records = sum(len(v) for v in tafsir_by_verse.values())

        return {
            "corpus_overview": {
                "total_verses": len(all_keys),
                "total_surahs": len(chapters),
                "meccan_surahs": meccan_surahs,
                "medinan_surahs": medinan_surahs,
                "meccan_verses": period_counts.get("meccan", 0),
                "medinan_verses": period_counts.get("medinan", 0),
            },
            "morphological_layer": {
                "total_word_tokens": total_words,
                "unique_roots": len(root_counter),
                "word_class_distribution": dict(wc_counter),
                "top_10_roots": [
                    {"root": r, "count": c} for r, c in root_counter.most_common(10)
                ],
            },
            "qiraat_layer": {
                "variant_verses": len(qiraat_db),
                "total_individual_variants": sum(qiraat_variant_types.values()),
                "variant_type_distribution": dict(qiraat_variant_types),
            },
            "asbab_layer": {
                "total_entries": len(asbab_db),
                "verses_with_specific_asbab": specific_asbab,
                "coverage_pct": round(specific_asbab / len(all_keys) * 100, 2),
                "top_narrators": [
                    {"narrator": n, "count": c}
                    for n, c in narrator_counter.most_common(10)
                ],
            },
            "tafsir_layer": {
                "verses_with_tafsir": verses_with_tafsir,
                "total_tafsir_records": total_tafsir_records,
            },
        }

    # ------------------------------------------------------------------
    # Utility: load merged_corpus.json explicitly (heavy, ~59 MB)
    # ------------------------------------------------------------------

    def load_merged(self) -> dict:
        """Load and return the merged_corpus.json (large file, ~59 MB).

        This is NOT called automatically by any other method.  Use it only
        when you need the raw merged corpus for custom analysis.
        """
        path = self._dir / "merged_corpus.json"
        return _load_json(path)

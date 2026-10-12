"""
cross_layer_analysis.py
=======================
High-level analyses that operate across all corpus layers via MultiLayerCorpus.

Each public function is self-contained and returns a structured dict/list
suitable for serialisation to JSON.

Functions
---------
meccan_vs_medinan_profile()
    Compare word-class distributions, root diversity, and qiraat/asbab rates
    between Meccan and Medinan revelation periods.

qiraat_variant_types()
    Categorise every recorded qiraat variant and compute counts, percentages,
    and per-tradition breakdowns.

roots_by_frequency()
    Top-N roots ranked by number of distinct verses in which they appear,
    with example verse keys.

asbab_narrator_distribution()
    Which narrators report the most asbab al-nuzul occasions, with
    authenticity breakdown.

surah_morphological_density()
    Words-per-verse ratio and word-class breakdown for every surah.

root_semantic_clustering()
    Group roots by co-occurrence patterns using a simple count-based
    similarity measure.
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from typing import Any

from multi_layer_corpus import MultiLayerCorpus, _load_json, CORPUS_DIR, _period_canonical


# ---------------------------------------------------------------------------
# Module-level shared corpus instance (lazy; created on first import use)
# ---------------------------------------------------------------------------
_corpus: MultiLayerCorpus | None = None


def _get_corpus() -> MultiLayerCorpus:
    global _corpus
    if _corpus is None:
        _corpus = MultiLayerCorpus()
    return _corpus


# ===========================================================================
# 1.  meccan_vs_medinan_profile
# ===========================================================================

def meccan_vs_medinan_profile() -> dict:
    """Compare linguistic/morphological profiles of Meccan vs Medinan verses.

    Returns
    -------
    dict with keys 'meccan', 'medinan', and 'comparison' (derived ratios).
    """
    corpus = _get_corpus()
    meccan = corpus.period_morphological_profile("meccan")
    medinan = corpus.period_morphological_profile("medinan")

    # Build a comparison block: ratio of % in meccan vs medinan for each class
    all_classes = set(meccan["word_class_pct"]) | set(medinan["word_class_pct"])
    comparison: dict[str, Any] = {}
    for cls in sorted(all_classes):
        mc_pct = meccan["word_class_pct"].get(cls, 0.0)
        md_pct = medinan["word_class_pct"].get(cls, 0.0)
        comparison[cls] = {
            "meccan_pct": mc_pct,
            "medinan_pct": md_pct,
            "ratio_meccan_to_medinan": round(mc_pct / md_pct, 3) if md_pct else None,
        }

    # Qiraat and asbab rates per period
    words_idx = corpus._words_index()
    all_keys = corpus._all_keys()
    qiraat_db = corpus._qiraat()
    asbab_db = corpus._asbab()

    period_keys: dict[str, list[str]] = defaultdict(list)
    for key in all_keys:
        s = int(key.split(":")[0])
        chap = corpus._chapters_index().get(s, {})
        p = _period_canonical(chap.get("revelation_place", ""))
        period_keys[p].append(key)

    def _rates(keys: list[str]) -> dict:
        n = len(keys)
        if n == 0:
            return {}
        qiraat_count = sum(1 for k in keys if k in qiraat_db)
        asbab_count = sum(
            1 for k in keys if asbab_db.get(k, {}).get("has_specific_sabab", False)
        )
        word_counts = [len(words_idx.get(k, [])) for k in keys]
        avg_words = sum(word_counts) / n
        root_diversity = []
        for k in keys:
            roots = {w.get("root") for w in words_idx.get(k, []) if w.get("root")}
            word_total = len(words_idx.get(k, []))
            if word_total:
                root_diversity.append(len(roots) / word_total)
        avg_root_div = sum(root_diversity) / n if root_diversity else 0
        return {
            "verse_count": n,
            "qiraat_variant_rate_pct": round(qiraat_count / n * 100, 2),
            "specific_asbab_rate_pct": round(asbab_count / n * 100, 2),
            "avg_words_per_verse": round(avg_words, 2),
            "avg_root_diversity": round(avg_root_div, 4),
        }

    return {
        "meccan": {**meccan, "rates": _rates(period_keys.get("meccan", []))},
        "medinan": {**medinan, "rates": _rates(period_keys.get("medinan", []))},
        "word_class_comparison": comparison,
    }


# ===========================================================================
# 2.  qiraat_variant_types
# ===========================================================================

def qiraat_variant_types() -> dict:
    """Categorise all qiraat variants by type, with tradition breakdown.

    Returns
    -------
    dict with:
      total_variant_verses, total_individual_variants,
      by_type (type → count + pct + traditions dict),
      by_tradition (tradition → count + types dict),
      most_variable_verses (top 10 by variant count)
    """
    corpus = _get_corpus()
    qiraat_db = corpus._qiraat()

    type_counter: Counter = Counter()
    tradition_counter: Counter = Counter()
    type_tradition: dict[str, Counter] = defaultdict(Counter)
    tradition_type: dict[str, Counter] = defaultdict(Counter)
    verse_variant_counts: list[tuple[str, int]] = []

    for key, entry in qiraat_db.items():
        variants = entry.get("variants", {})
        verse_variant_counts.append((key, len(variants)))
        for trad, v in variants.items():
            vtype = v.get("type", "unknown")
            type_counter[vtype] += 1
            tradition_counter[trad] += 1
            type_tradition[vtype][trad] += 1
            tradition_type[trad][vtype] += 1

    total = sum(type_counter.values())

    by_type = {
        vtype: {
            "count": cnt,
            "pct": round(cnt / total * 100, 2) if total else 0,
            "traditions": dict(type_tradition[vtype].most_common()),
        }
        for vtype, cnt in type_counter.most_common()
    }

    by_tradition = {
        trad: {
            "count": cnt,
            "type_breakdown": dict(tradition_type[trad].most_common()),
        }
        for trad, cnt in tradition_counter.most_common()
    }

    verse_variant_counts.sort(key=lambda x: x[1], reverse=True)
    most_variable = [
        {"key": k, "variant_count": c} for k, c in verse_variant_counts[:10]
    ]

    return {
        "total_variant_verses": len(qiraat_db),
        "total_individual_variants": total,
        "by_type": by_type,
        "by_tradition": by_tradition,
        "most_variable_verses": most_variable,
    }


# ===========================================================================
# 3.  roots_by_frequency
# ===========================================================================

def roots_by_frequency(top_n: int = 50) -> list[dict]:
    """Top *top_n* roots ranked by number of distinct verses they appear in.

    Returns a list of dicts:
      [{"rank": 1, "root": "...", "verse_count": N,
        "total_occurrences": M, "example_keys": ["2:1", ...]}, …]
    """
    corpus = _get_corpus()
    words_idx = corpus._words_index()

    root_verse_sets: dict[str, set[str]] = defaultdict(set)
    root_occurrence: Counter = Counter()

    for key, words in words_idx.items():
        for w in words:
            rt = w.get("root")
            if rt:
                root_verse_sets[rt].add(key)
                root_occurrence[rt] += 1

    ranked = sorted(
        root_verse_sets.items(),
        key=lambda x: len(x[1]),
        reverse=True,
    )[:top_n]

    result = []
    for rank, (root, verse_keys) in enumerate(ranked, start=1):
        sorted_keys = sorted(
            verse_keys, key=lambda k: tuple(int(x) for x in k.split(":"))
        )
        result.append(
            {
                "rank": rank,
                "root": root,
                "verse_count": len(verse_keys),
                "total_occurrences": root_occurrence[root],
                "example_keys": sorted_keys[:5],
            }
        )
    return result


# ===========================================================================
# 4.  asbab_narrator_distribution
# ===========================================================================

def asbab_narrator_distribution() -> dict:
    """Distribution of narrators in the asbab corpus, with authenticity breakdown.

    Returns
    -------
    dict with:
      total_specific_entries,
      narrator_table (list sorted by count),
      authenticity_distribution (overall),
      surahs_with_most_asbab (top 10)
    """
    corpus = _get_corpus()
    asbab_db = corpus._asbab()

    narrator_counter: Counter = Counter()
    narrator_auth: dict[str, Counter] = defaultdict(Counter)
    auth_counter: Counter = Counter()
    surah_asbab: Counter = Counter()
    specific_count = 0

    for key, entry in asbab_db.items():
        if not entry.get("has_specific_sabab", False):
            continue
        specific_count += 1
        narrator = entry.get("narrator") or "Unknown"
        auth = entry.get("authenticity") or "ungraded"
        narrator_counter[narrator] += 1
        narrator_auth[narrator][auth] += 1
        auth_counter[auth] += 1
        surah_num = int(key.split(":")[0])
        surah_asbab[surah_num] += 1

    narrator_table = [
        {
            "narrator": narrator,
            "count": cnt,
            "authenticity_breakdown": dict(narrator_auth[narrator]),
        }
        for narrator, cnt in narrator_counter.most_common()
    ]

    surah_asbab_list = [
        {"surah": s, "asbab_count": c} for s, c in surah_asbab.most_common(10)
    ]

    return {
        "total_specific_entries": specific_count,
        "narrator_table": narrator_table,
        "authenticity_distribution": dict(auth_counter.most_common()),
        "surahs_with_most_asbab": surah_asbab_list,
    }


# ===========================================================================
# 5.  surah_morphological_density
# ===========================================================================

def surah_morphological_density() -> list[dict]:
    """Words-per-verse ratio and word-class breakdown for every surah.

    Returns a list of dicts sorted by surah number:
      [{"surah": 1, "surah_name_en": "Al-Fatihah",
        "verse_count": 7, "total_words": 29,
        "words_per_verse": 4.14,
        "word_class_pct": {...}, "unique_roots": 22}, …]
    """
    corpus = _get_corpus()
    chapters = corpus._chapters()
    words_idx = corpus._words_index()
    chapters_idx = corpus._chapters_index()

    result = []
    for chap in sorted(chapters, key=lambda c: c["number"]):
        num = chap["number"]
        verse_count = chap.get("verses_count", 0)
        surah_keys = [f"{num}:{a}" for a in range(1, verse_count + 1)]

        wc_counter: Counter = Counter()
        root_set: set[str] = set()
        total_words = 0

        for key in surah_keys:
            for w in words_idx.get(key, []):
                total_words += 1
                wc = w.get("word_class") or "unknown"
                wc_counter[wc] += 1
                rt = w.get("root")
                if rt:
                    root_set.add(rt)

        wc_pct = {
            cls: round(cnt / total_words * 100, 2) if total_words else 0
            for cls, cnt in wc_counter.items()
        }

        result.append(
            {
                "surah": num,
                "surah_name_en": chap.get("name_en", ""),
                "surah_name_ar": chap.get("name_ar", ""),
                "period": _period_canonical(chap.get("revelation_place", "")),
                "verse_count": verse_count,
                "total_words": total_words,
                "words_per_verse": round(total_words / verse_count, 2) if verse_count else 0,
                "word_class_pct": wc_pct,
                "unique_roots": len(root_set),
                "root_to_word_ratio": round(len(root_set) / total_words, 4) if total_words else 0,
            }
        )
    return result


# ===========================================================================
# 6.  root_semantic_clustering
# ===========================================================================

def root_semantic_clustering(
    top_n_roots: int = 100,
    min_cooccurrence: int = 3,
    min_cluster_size: int = 2,
) -> list[dict]:
    """Group roots into clusters based on verse co-occurrence patterns.

    Algorithm
    ---------
    1. Take the *top_n_roots* most frequent roots (by verse count).
    2. Build a co-occurrence matrix (roots that appear in the same verse).
    3. Apply single-linkage agglomerative clustering: two roots are in the
       same cluster if their co-occurrence count >= *min_cooccurrence*.
    4. Return clusters with >= *min_cluster_size* members, sorted by size.

    Parameters
    ----------
    top_n_roots     : How many of the most frequent roots to consider.
    min_cooccurrence: Minimum shared-verse count to form a link.
    min_cluster_size: Minimum cluster size to include in output.

    Returns
    -------
    list of cluster dicts:
      [{"cluster_id": 1, "size": 12, "members": [...],
        "strongest_pair": ("r1", "r2", count),
        "top_verse_keys": [...]}, …]
    """
    corpus = _get_corpus()
    words_idx = corpus._words_index()

    # Step 1: rank roots by verse count
    root_verse_sets: dict[str, set[str]] = defaultdict(set)
    for key, words in words_idx.items():
        for w in words:
            rt = w.get("root")
            if rt:
                root_verse_sets[rt].add(key)

    top_roots = [
        r
        for r, _ in sorted(
            root_verse_sets.items(), key=lambda x: len(x[1]), reverse=True
        )[:top_n_roots]
    ]
    top_roots_set = set(top_roots)

    # Step 2: co-occurrence counts among top roots
    cooc: dict[tuple[str, str], int] = Counter()
    for key, words in words_idx.items():
        verse_top_roots = sorted(
            {w.get("root") for w in words if w.get("root") and w.get("root") in top_roots_set}
        )
        for i in range(len(verse_top_roots)):
            for j in range(i + 1, len(verse_top_roots)):
                pair = (verse_top_roots[i], verse_top_roots[j])
                cooc[pair] += 1

    # Step 3: union-find for single-linkage clustering
    parent = {r: r for r in top_roots}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x: str, y: str) -> None:
        px, py = find(x), find(y)
        if px != py:
            parent[px] = py

    for (r1, r2), cnt in cooc.items():
        if cnt >= min_cooccurrence:
            union(r1, r2)

    # Step 4: collect clusters
    cluster_map: dict[str, list[str]] = defaultdict(list)
    for r in top_roots:
        cluster_map[find(r)].append(r)

    # Build output
    clusters = []
    for cluster_id, (rep, members) in enumerate(
        sorted(cluster_map.items(), key=lambda x: len(x[1]), reverse=True),
        start=1,
    ):
        if len(members) < min_cluster_size:
            continue

        # Strongest pair within this cluster
        best_pair = None
        best_count = 0
        for i in range(len(members)):
            for j in range(i + 1, len(members)):
                pair = tuple(sorted([members[i], members[j]]))
                cnt = cooc.get(pair, 0)  # type: ignore[arg-type]
                if cnt > best_count:
                    best_count = cnt
                    best_pair = (members[i], members[j], cnt)

        # Representative verse keys (verses where 3+ cluster roots appear)
        member_set = set(members)
        verse_scores: Counter = Counter()
        for key, words in words_idx.items():
            present = {w.get("root") for w in words if w.get("root")} & member_set
            if len(present) >= 3:
                verse_scores[key] += len(present)
        top_verse_keys = [k for k, _ in verse_scores.most_common(5)]

        clusters.append(
            {
                "cluster_id": cluster_id,
                "size": len(members),
                "members": sorted(members),
                "strongest_pair": best_pair,
                "top_verse_keys": top_verse_keys,
            }
        )

    return clusters


# ===========================================================================
# Convenience: run all analyses and return combined results
# ===========================================================================

def run_all(verbose: bool = True) -> dict:
    """Run every analysis function and return a combined results dict.

    Parameters
    ----------
    verbose : If True, print progress to stdout.
    """
    results: dict[str, Any] = {}
    steps = [
        ("meccan_vs_medinan_profile", meccan_vs_medinan_profile),
        ("qiraat_variant_types", qiraat_variant_types),
        ("roots_by_frequency", roots_by_frequency),
        ("asbab_narrator_distribution", asbab_narrator_distribution),
        ("surah_morphological_density", surah_morphological_density),
        ("root_semantic_clustering", root_semantic_clustering),
    ]
    for name, fn in steps:
        if verbose:
            print(f"  Running {name} …", flush=True)
        try:
            results[name] = fn()
            if verbose:
                print(f"    Done.", flush=True)
        except Exception as exc:
            results[name] = {"error": str(exc)}
            if verbose:
                print(f"    ERROR: {exc}", flush=True)
    return results


# ===========================================================================
# CLI entry-point
# ===========================================================================

if __name__ == "__main__":
    import json as _json
    import sys

    VALID = {
        "meccan_vs_medinan_profile",
        "qiraat_variant_types",
        "roots_by_frequency",
        "asbab_narrator_distribution",
        "surah_morphological_density",
        "root_semantic_clustering",
        "all",
    }

    target = sys.argv[1] if len(sys.argv) > 1 else "all"
    if target not in VALID:
        print(f"Unknown analysis '{target}'. Choose from: {', '.join(sorted(VALID))}")
        sys.exit(1)

    fn_map = {
        "meccan_vs_medinan_profile": meccan_vs_medinan_profile,
        "qiraat_variant_types": qiraat_variant_types,
        "roots_by_frequency": roots_by_frequency,
        "asbab_narrator_distribution": asbab_narrator_distribution,
        "surah_morphological_density": surah_morphological_density,
        "root_semantic_clustering": root_semantic_clustering,
    }

    if target == "all":
        output = run_all(verbose=True)
    else:
        print(f"Running {target} …")
        output = fn_map[target]()

    print(_json.dumps(output, ensure_ascii=False, indent=2))

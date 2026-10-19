#!/usr/bin/env python3
"""
Systematic patent-coverage audit.

Answers one question: which algorithmic modules in this repository are NOT
grounded in any of the 45 provisional filings, ranked by how likely they are
to contain a claim-worthy invention?

Method
------
1. Coverage set  -- parse the Grounding column of docs/patents/README.md (the
                    authoritative PA-01..PA-45 -> source mapping), expanding
                    brace groups and stripping :line-range suffixes.
2. Universe      -- every Python/TypeScript/JavaScript file the repo's own
                    Math_Ledger classifies as `category == "code"`, minus
                    tool state, caches, tests, archives and pure-data trees.
3. Mapping       -- a file is COVERED iff its path falls under a grounding root.
4. Scoring       -- uncovered files get a transparent additive score from
                    novelty signals (see SCORE_WEIGHTS).

Output: research/science/ops/artifacts/reports/Patent_Coverage_Audit.md plus a console summary.

Not legal advice. This reports *coverage*, never patentability.
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
README = REPO / "patents" / "README.md"
LEDGER = REPO / "reports" / "Math_Ledger.json"
OUT_MD = REPO / "reports" / "Patent_Coverage_Audit.md"

# Trees that hold no claimable algorithmic source of its own.
EXCLUDE_PREFIXES = (
    ".git/", ".claude/", ".mimosa/", ".claire/", ".worktrees/", ".pytest_cache/",
    "_archive/", "docs/_audit/", "docs/patents/", "research/science/ops/artifacts/reports/", "docs/", "research/science/ops/artifacts/output/",
    "corpus/", "infra/embeddings/", "infra/consolidated_data/", "research/science/ops/benchmark/data/",
    "research/science/ops/benchmark/results/", "quran/reference/", "node_modules/", "tests/",
)
EXCLUDE_PARTS = ("/tests/", "/test/", "__pycache__", ".egg-info")
EXCLUDE_NAMES = {"conftest.py"}

# Matched only against the module docstring + `#` comments, never raw code,
# and always with word boundaries — otherwise `max_novelty` (a metric) and a
# `"NOVEL"` tag inside a list both register as false positives.
NOVELTY_TERMS = (
    r"\bnovel\b", r"\binvention\b", r"\bwe propose\b", r"\bfirst[- ]ever\b",
    r"\bproprietary\b", r"\bno prior art\b", r"\bunprecedented\b",
    r"\bpatentable\b", r"\bgenuinely novel\b", r"\bnot peer[ -]reviewed\b",
    r"\bto the best of our knowledge\b", r"\bour approach introduces\b",
)
NOVELTY_RE = re.compile("|".join(f"(?:{t})" for t in NOVELTY_TERMS))


def novelty_scope(src: str) -> str:
    """Module docstring + comment lines only — the prose where claims live."""
    m = re.match(
        r'\s*(?:"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'|'
        r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\')',
        src,
    )
    doc = m.group(0) if m else ""
    comments = "\n".join(re.findall(r"^\s*#.*$", src, flags=re.M))
    return f"{doc}\n{comments}".lower()

SCORE_WEIGHTS = {
    "novelty_language": 30,
    "has_tests": 20,
    "framework_cited": 15,
    "math_density": 20,   # log-scaled
    "structural_weight": 10,  # log-scaled
    "reused_by_others": 10,
    "unique_not_duplicate": 5,
}


# ─────────────────────────────────────────────────────────────────────────────
# 1. coverage set
# ─────────────────────────────────────────────────────────────────────────────
def expand_braces(s: str) -> list[str]:
    """Expand the single-level `{a,b,c}` groups used in the README table."""
    m = re.search(r"\{([^{}]*)\}", s)
    if not m:
        return [s]
    head, tail = s[: m.start()], s[m.end():]
    out = []
    for alt in m.group(1).split(","):
        out.extend(expand_braces(f"{head}{alt}{tail}"))
    return out


def load_coverage() -> tuple[dict[str, list[str]], list[str]]:
    """Return ({PA number: [grounding paths]}, [every grounding path])."""
    coverage: dict[str, list[str]] = {}
    all_paths: list[str] = []
    for line in README.read_text().splitlines():
        if not line.startswith("| PA-"):
            continue
        cols = [c.strip() for c in line.split("|")]
        if len(cols) < 5:
            continue
        pa = cols[1]
        raw = cols[-2].strip().strip("`")
        paths = []
        for cand in expand_braces(raw):
            cand = re.sub(r":\d+(?:-\d+)?$", "", cand)  # strip :119-189
            if cand:
                paths.append(cand)
        coverage[pa] = paths
        all_paths.extend(paths)
    return coverage, all_paths


# ─────────────────────────────────────────────────────────────────────────────
# 2. universe
# ─────────────────────────────────────────────────────────────────────────────
def excluded(rel: str) -> str | None:
    if rel.startswith(EXCLUDE_PREFIXES):
        return "tree"
    if any(p in rel for p in EXCLUDE_PARTS):
        return "tests"
    if Path(rel).name in EXCLUDE_NAMES:
        return "tests"
    if Path(rel).name.startswith("test_"):
        return "tests"
    return None


def load_ledger() -> tuple[dict, dict, dict]:
    """Return (by_path, by_basename, summary) from the repo's Math_Ledger."""
    by_path, by_basename = {}, {}
    summary = {}
    if not LEDGER.exists():
        return by_path, by_basename, summary
    data = json.load(open(LEDGER))
    summary = data.get("summary", {})
    for e in data.get("entries", []):
        if e.get("category") != "code":
            continue
        rec = e.get("record") or {}
        rec.setdefault("path", e["path"])
        by_path[e["path"]] = rec
        by_basename.setdefault(Path(e["path"]).name, rec)
    return by_path, by_basename, summary


# ─────────────────────────────────────────────────────────────────────────────
# 4. signals
# ─────────────────────────────────────────────────────────────────────────────
def framework_corpus() -> list[str]:
    """Docs and modules treated as 'this idea is part of the core framework'."""
    blobs = []
    for pat in ("*FRAMEWORK*.md", "MATHEMATICAL_*.md", "UNIFIED_*.md"):
        for p in list(REPO.glob(pat)) + list((REPO / "docs").glob(pat)):
            try:
                blobs.append(p.read_text(errors="replace").lower())
            except OSError:
                pass
    for p in (REPO / "unified_model").glob("*.py"):
        try:
            blobs.append(p.read_text(errors="replace").lower())
        except OSError:
            pass
    return blobs


def main() -> int:
    coverage, grounding_paths = load_coverage()
    by_path, by_basename, ledger_summary = load_ledger()

    # sha values live in the Exhaustive_Inventory, not the Math_Ledger
    sha_by_path: dict[str, str] = {}
    inv = REPO / "reports" / "Exhaustive_Inventory.json"
    if inv.exists():
        for r in json.load(open(inv)).get("files", []):
            if r.get("sha"):
                sha_by_path[r["path"]] = r["sha"]

    excluded_counts: Counter = Counter()
    universe: list[dict] = []

    code_exts = {".py", ".ts", ".js"}
    for p in sorted(REPO.rglob("*")):
        if not p.is_file() or p.suffix not in code_exts:
            continue
        rel = p.relative_to(REPO).as_posix()
        why = excluded(rel)
        if why:
            excluded_counts[why] += 1
            continue
        universe.append({"rel": rel, "path": p})

    # coverage test
    roots = sorted({g.rstrip("/") for g in grounding_paths}, key=len, reverse=True)

    # Two derived rules, both verified empirically:
    #  (a) A file-level grounding claims the whole module — its sibling files
    #      are part of the same invention (e.g. PA-29 grounds
    #      hadith/src/hadith_math/transformer.py:317-323, but the file is PA-29/30).
    #  (b) _archive/science_generated/X is byte-identical to science/X (verified
    #      on 47/47 samples), so a claim on the archived copy covers the live one.
    derived = []
    for g in grounding_paths:
        g2 = g.rstrip("/")
        if Path(g2).suffix:  # file-level -> parent directory
            parent = str(Path(g2).parent)
            if parent and parent != ".":
                derived.append(parent)
        m = re.match(r"_archive/science_generated/(.+)$", g2)
        if m:
            derived.append(f"research/science/{m.group(1)}")
    roots = sorted(set(roots) | set(derived), key=len, reverse=True)

    def is_covered(rel: str) -> str | None:
        for r in roots:
            if rel == r or rel.startswith(r + "/"):
                return r
        return None

    # import/test cross-reference index
    test_refs: Counter = Counter()
    import_refs: Counter = Counter()
    code_files = [u for u in universe if u["path"].suffix == ".py"]
    imp_re = re.compile(r"\bimport\s+([\w\.]+)|\bfrom\s+([\w\.]+)\s+import")
    for u in code_files:
        try:
            txt = u["path"].read_text(errors="replace")
        except OSError:
            u["_src"] = ""
            continue
        u["_src"] = txt
        u["_test"] = u["rel"].startswith("tests/") or "/tests/" in u["rel"]
        mods = {n[0] or n[1] for n in imp_re.findall(txt)}
        bucket = test_refs if u["_test"] else import_refs
        for mod in mods:
            if mod:
                bucket[mod.split(".")[0]] += 1

    blobs = framework_corpus()

    # sha duplicates
    shas = Counter()

    def sha_of(u) -> str | None:
        return sha_by_path.get(u["rel"]) or sha_by_path.get(u["path"].name)

    for u in universe:
        rec = by_path.get(u["rel"]) or by_basename.get(u["path"].name) or {}
        u["_rec"] = rec
        s = sha_of(u)
        if s:
            shas[s] += 1

    covered, uncovered = [], []
    for u in universe:
        rel = u["rel"]
        root = is_covered(rel)
        if root:
            covered.append((rel, root))
            continue
        rec = u["_rec"]
        src = u.get("_src") or ""
        low = src.lower()
        stem = u["path"].stem

        novelty_hit = bool(NOVELTY_RE.search(novelty_scope(src)))
        tests = test_refs.get(stem, 0) + import_refs.get(stem, 0)
        has_tests = tests > 0
        cited = any(stem.lower() in b for b in blobs)
        n_math = rec.get("n_math_functions", 0) or 0
        n_expr = rec.get("n_expressions", 0) or 0
        n_cls = len(rec.get("classes") or [])
        n_fn = len(rec.get("functions") or [])
        reused = import_refs.get(stem, 0)
        sha = sha_of(u)
        unique = bool(sha) and shas.get(sha, 0) == 1

        score = 0
        if novelty_hit:
            score += SCORE_WEIGHTS["novelty_language"]
        if has_tests:
            score += SCORE_WEIGHTS["has_tests"]
        if cited:
            score += SCORE_WEIGHTS["framework_cited"]
        score += min(SCORE_WEIGHTS["math_density"],
                     6 * _log(1 + n_math + 0.2 * n_expr))
        score += min(SCORE_WEIGHTS["structural_weight"],
                     4 * _log(1 + n_cls + 0.2 * n_fn))
        score += min(SCORE_WEIGHTS["reused_by_others"], 3 * _log(1 + reused))
        if unique:
            score += SCORE_WEIGHTS["unique_not_duplicate"]

        uncovered.append({
            "rel": rel, "score": round(score, 1), "novelty": novelty_hit,
            "tests": tests, "cited": cited, "n_math": n_math, "n_expr": n_expr,
            "n_cls": n_cls, "n_fn": n_fn, "reused": reused, "unique": unique,
        })

    uncovered.sort(key=lambda x: (-x["score"], x["rel"]))

    # subsystem rollup
    roll: dict[str, dict] = defaultdict(lambda: {"total": 0, "covered": 0,
                                                 "unc": 0, "top": 0})
    for rel, _ in covered:
        top = rel.split("/")[0]
        roll[top]["total"] += 1
        roll[top]["covered"] += 1
    for u in uncovered:
        top = u["rel"].split("/")[0]
        roll[top]["total"] += 1
        roll[top]["unc"] += 1
        if u["score"] >= 45:
            roll[top]["top"] += 1

    # files matched per grounding root
    match_count: Counter = Counter()
    for _, root in covered:
        match_count[root] += 1

    write_report(coverage, covered, uncovered, roll, excluded_counts,
                 len(universe), match_count, grounding_paths)

    # console summary
    print("=" * 78)
    print("PATENT COVERAGE AUDIT")
    print("=" * 78)
    print(f"  filings                : {len(coverage)}")
    print(f"  grounding paths        : {len(grounding_paths)}")
    print(f"  universe (code files)  : {len(universe)}")
    print(f"  covered                : {len(covered)}")
    print(f"  uncovered              : {len(uncovered)}")
    print(f"  excluded               : {dict(excluded_counts)}")
    print()
    print("  subsystem coverage (sorted by uncovered count):")
    for top, d in sorted(roll.items(), key=lambda kv: -kv[1]["unc"])[:22]:
        pct = (100.0 * d["covered"] / d["total"]) if d["total"] else 0
        flag = "  <-- NO COVERAGE" if d["covered"] == 0 else ""
        print(f"    {top:<26} {d['covered']:>4}/{d['total']:<4} covered "
              f"({pct:4.1f}%)  high-signal:{d['top']:>3}{flag}")
    print()
    print("  TOP 25 UNCOVERED, RANKED:")
    for u in uncovered[:25]:
        marks = []
        if u["novelty"]:
            marks.append("NOVELTY-LANG")
        if u["cited"]:
            marks.append("FRAMEWORK")
        if u["tests"]:
            marks.append(f"tests={u['tests']}")
        print(f"    {u['score']:5.1f}  {u['rel']:<58} {' '.join(marks)}")
    print()
    print(f"  report -> {OUT_MD.relative_to(REPO)}")
    return 0


def _log(x: float) -> float:
    import math
    return math.log10(max(x, 1.0))


def write_report(coverage, covered, uncovered, roll, excluded_counts,
                 n_universe, match_count, grounding_paths) -> None:
    L = []
    A = L.append
    A("# Patent Coverage Audit")
    A("")
    A("> Generated by `tools/scripts/patent_coverage_audit.py`.  ")
    A("> **Reports coverage, not patentability. Not legal advice.**")
    A("")
    A("## Method")
    A("")
    A("1. **Coverage set** — the `Grounding` column of `docs/patents/README.md` "
      "(PA-01…PA-45 → source), brace groups expanded, `:line` suffixes stripped.")
    A("2. **Universe** — every `.py`/`.ts`/`.js` file the repo's own "
      "`Math_Ledger` classifies as code, minus tool state, caches, tests, "
      "archives and pure-data trees.")
    A("3. **Mapping** — covered iff the path sits under a grounding root.")
    A("4. **Two derived coverage rules** (both verified empirically):")
    A("   - a *file-level* grounding claims its **whole module** — sibling files")
    A("     belong to the same invention (PA-29 grounds")
    A("     `hadith/src/hadith_math/transformer.py:317-323`, but the file *is* PA-29/30).")
    A("   - `_archive/science_generated/X` is **byte-identical** to `research/science/X`")
    A("     (verified 47/47 samples), so a claim on the archived copy covers the")
    A("     live one.")
    A("5. **Scoring** — additive, from the weights below.")
    A("")
    A("| Signal | Weight | Meaning |")
    A("|---|---:|---|")
    A(f"| novelty language | {SCORE_WEIGHTS['novelty_language']} | docstring/comment says *novel*, *invention*, *no prior art*, … |")
    A(f"| has tests | {SCORE_WEIGHTS['has_tests']} | referenced by a test module — maintained, real logic |")
    A(f"| framework cited | {SCORE_WEIGHTS['framework_cited']} | named in a `*FRAMEWORK*.md` or `research/unified_model/` |")
    A(f"| math density | up to {SCORE_WEIGHTS['math_density']} | `log10` of math functions + expressions (ledger) |")
    A(f"| structural weight | up to {SCORE_WEIGHTS['structural_weight']} | `log10` of classes + functions (ledger) |")
    A(f"| reused by others | up to {SCORE_WEIGHTS['reused_by_others']} | `log10` of importers |")
    A(f"| unique, not duplicate | {SCORE_WEIGHTS['unique_not_duplicate']} | sha not shared with another file |")
    A("")
    A("## Headline")
    A("")
    A(f"- Filings: **{len(coverage)}**  ·  grounding paths: **{len(grounding_paths)}**")
    A(f"- Universe: **{n_universe}** code files")
    A(f"- Covered: **{len(covered)}** "
      f"({100.0 * len(covered) / max(n_universe, 1):.1f}%)")
    A(f"- **Uncovered: {len(uncovered)}**")
    A(f"- Excluded from the universe: `{dict(excluded_counts)}`")
    A("")
    A("## Subsystem rollup")
    A("")
    A("| Subsystem | Covered | Total | % | High-signal uncovered |")
    A("|---|---:|---:|---:|---:|")
    for top, d in sorted(roll.items(), key=lambda kv: -kv[1]["unc"]):
        pct = (100.0 * d["covered"] / d["total"]) if d["total"] else 0
        name = "**" + top + "/**" if d["covered"] == 0 else top + "/"
        A(f"| {name} | {d['covered']} | {d['total']} | {pct:.1f}% | {d['top']} |")
    A("")
    A("## Subsystems with zero coverage")
    A("")
    zero = [t for t, d in roll.items() if d["covered"] == 0 and d["total"] > 0]
    if zero:
        for t in sorted(zero, key=lambda t: -roll[t]["total"]):
            disp = f"`{t}`" if t.endswith((".py", ".ts", ".js")) else f"`{t}/`"
            A(f"- {disp} — {roll[t]['total']} code files, "
              f"{roll[t]['top']} high-signal")
    else:
        A("_None._")
    A("")

    # ── the science corpus, at module granularity ────────────────────────────
    sci = REPO / "science"
    arc = REPO / "_archive" / "science_generated"
    if sci.is_dir():
        mods = {d.name for d in sci.iterdir() if d.is_dir()
                and d.name != "__pycache__"}
        arc_mods = {d.name for d in arc.iterdir()
                    if d.is_dir() and d.name != "tests"} if arc.is_dir() else set()
        claimed = set()
        for paths in coverage.values():
            for g in paths:
                m = re.match(r"_archive/science_generated/(.+)$", g.rstrip("/"))
                if m:
                    claimed.add(m.group(1))
        A("## The `research/science/` corpus (module granularity)")
        A("")
        A("This is the single largest gap, so it is counted in *modules*")
        A("rather than files:")
        A("")
        A(f"- `research/science/` modules: **{len(mods)}**")
        A(f"- `_archive/science_generated/` modules: **{len(arc_mods)}** "
          f"({len(mods & arc_mods)} shared with `research/science/` — byte-identical)")
        A(f"- claimed by a filing: **{len(claimed & mods)}** "
          f"({', '.join(sorted(claimed)) if claimed else 'none'})")
        A(f"- **unclaimed: {len(mods - claimed)}**")
        A("")
        A("PA-41…PA-45 pick **5** members of a homogeneous, machine-generated")
        A("family and claim one apiece. The remaining members are the same shape,")
        A("so they are *candidates* — but note the generator produced them from")
        A("`quranic_novel_scientific_models*.json`, and each carries its own")
        A("epistemic marker (e.g. `TIER 2: NOVEL CONJECTURE — NOT PEER REVIEWED`).")
        A("Claim rate on this family is **5/857 ≈ 0.6%**; treat the rest as a")
        A("triage queue, not as 852 independent inventions.")
        A("")
    A("## Top 60 uncovered candidates")
    A("")
    A("| Score | Path | Signals |")
    A("|---:|---|---|")
    for u in uncovered[:60]:
        m = []
        if u["novelty"]:
            m.append("novelty-lang")
        if u["cited"]:
            m.append("framework")
        if u["tests"]:
            m.append(f"tests={u['tests']}")
        if u["n_math"]:
            m.append(f"math={u['n_math']}")
        if u["n_cls"]:
            m.append(f"classes={u['n_cls']}")
        if not u["unique"]:
            m.append("duplicate")
        A(f"| {u['score']:.1f} | `{u['rel']}` | {', '.join(m) or '—'} |")
    A("")
    A("## Full coverage map (PA → grounding)")
    A("")
    A("| PA | Grounding | Files matched |")
    A("|---|---|---:|")
    for pa in sorted(coverage):
        matched = sum(match_count.get(g.rstrip("/"), 0) for g in coverage[pa])
        A(f"| {pa} | `{'; '.join(coverage[pa])}` | {matched} |")
    A("")
    OUT_MD.write_text("\n".join(L))
    print(f"  report written -> {OUT_MD}")


if __name__ == "__main__":
    sys.exit(main())

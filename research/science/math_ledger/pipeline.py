"""The exhaustive pipeline: walk every file, extract, and merge.

Usage:
    python3 -m math_ledger.pipeline              # full repository walk
    python3 -m math_ledger.pipeline --limit 50   # smoke test
    python3 -m math_ledger.pipeline --workers 4  # parallel

Outputs (written to the repository root):
    Math_Ledger.json  — one record per file (machine-readable)
    Math_Ledger.md    — the merged document (human-readable)

Design:
    * The walk is driven by ``Exhaustive_Inventory.json`` when present (so the
      file set is exactly the audited one), else by ``os.walk``.
    * Each file is dispatched by extension to python / data / text extractor.
    * Extraction is defensive: any exception becomes a record with ``error``.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from research.science.math_ledger.extract_python import extract_python_file  # noqa: E402
from research.science.math_ledger.extract_data import extract_data_file  # noqa: E402
from research.science.math_ledger.extract_corpus import extract_text_file  # noqa: E402

PY_EXT = {".py", ".pyi"}
DATA_EXT = {".json", ".jsonl", ".ndjson", ".csv", ".tsv", ".db",
            ".sqlite", ".sqlite3", ".xml"}
TS_EXT = {".ts", ".tsx", ".js", ".jsx"}
SKIP_EXT = {".pyc", ".pyo", ".so", ".dylib", ".dll", ".o", ".class"}
# generated / cache dirs we still record but keep cheap
TEXT_MAX = 3_000_000


@dataclass
class LedgerEntry:
    """One row of the master ledger."""

    path: str
    bytes: int
    category: str            # code | data | text | other | skipped
    subkind: str
    record: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None


def _file_list(root: Path, limit: Optional[int]) -> List[str]:
    inventory = root / "reports" / "Exhaustive_Inventory.json"
    paths: List[str] = []
    if inventory.exists():
        try:
            data = json.loads(inventory.read_text(encoding="utf-8"))
            paths = [e["path"] for e in data.get("files", []) if "path" in e]
        except (ValueError, OSError):
            paths = []
    if not paths:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d != "__pycache__"]
            for fn in filenames:
                rel = os.path.relpath(os.path.join(dirpath, fn), root)
                paths.append(rel)
    paths.sort()
    if limit:
        paths = paths[:limit]
    return paths


def _extract_one(args: tuple) -> LedgerEntry:
    """Worker: read and extract a single file. Never raises."""
    root_str, rel = args
    root = Path(root_str)
    full = root / rel
    ext = os.path.splitext(rel)[1].lower()
    try:
        size = full.stat().st_size
    except OSError as exc:
        # The inventory can list files that have since been removed or moved.
        # Record that fact explicitly rather than as a pipeline error.
        return LedgerEntry(path=rel, bytes=0, category="gone",
                           subkind="missing", error=None,
                           record={"status": "listed in inventory but absent "
                                             "on disk",
                                   "os_error": str(exc)})

    if ext in SKIP_EXT:
        return LedgerEntry(path=rel, bytes=size, category="skipped",
                           subkind=ext.lstrip("."))

    try:
        if ext in PY_EXT:
            if size > 5_000_000:
                return LedgerEntry(path=rel, bytes=size, category="code",
                                   subkind="python",
                                   error="python file too large to parse")
            src = full.read_text(encoding="utf-8", errors="ignore")
            rec = extract_python_file(rel, src, size)
            return LedgerEntry(path=rel, bytes=size, category="code",
                               subkind="python", record=rec.to_dict(),
                               error=rec.parse_error)

        if ext in DATA_EXT:
            raw = full.read_bytes()
            rec = extract_data_file(rel, raw)
            return LedgerEntry(path=rel, bytes=size, category="data",
                               subkind=rec.kind, record=rec.to_dict(),
                               error=rec.parse_error)

        if ext in TS_EXT:
            # Light text-level extraction for TS/JS (no TS parser available).
            raw = full.read_bytes()[:TEXT_MAX]
            rec = extract_text_file(rel, raw)
            text = raw.decode("utf-8", errors="ignore")
            rec.kind = "ts" if ext in (".ts", ".tsx") else "js"
            rec.notes = (rec.notes + " | " if rec.notes else "") + \
                f"functions~{text.count('function ')+text.count('=>')} " \
                f"math_ops~{sum(text.count(o) for o in '+-*/%')}"
            return LedgerEntry(path=rel, bytes=size, category="code",
                               subkind=rec.kind, record=rec.to_dict())

        # Everything else: text/binary/pdf/corpus.
        with full.open("rb") as fh:
            raw = fh.read(TEXT_MAX + 1)
        rec = extract_text_file(rel, raw)
        return LedgerEntry(path=rel, bytes=size, category="text",
                           subkind=rec.kind, record=rec.to_dict())
    except Exception as exc:  # pragma: no cover - defensive
        return LedgerEntry(path=rel, bytes=size, category="other",
                           subkind="error",
                           error=f"{type(exc).__name__}: {exc}")


def build_ledger(root: Path, limit: Optional[int] = None,
                 workers: int = 1, progress: bool = True) -> List[LedgerEntry]:
    """Walk and extract every file; return the ordered ledger."""
    paths = _file_list(root, limit)
    jobs = [(str(root), p) for p in paths]
    entries: List[LedgerEntry] = []
    t0 = time.time()

    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futs = {pool.submit(_extract_one, j): j[1] for j in jobs}
            done = 0
            for fut in as_completed(futs):
                entries.append(fut.result())
                done += 1
                if progress and done % 250 == 0:
                    print(f"  {done}/{len(jobs)} files "
                          f"({time.time()-t0:.1f}s)", file=sys.stderr)
    else:
        for i, j in enumerate(jobs, 1):
            entries.append(_extract_one(j))
            if progress and i % 250 == 0:
                print(f"  {i}/{len(jobs)} files "
                      f"({time.time()-t0:.1f}s)", file=sys.stderr)

    entries.sort(key=lambda e: e.path)
    return entries


# ── aggregation ───────────────────────────────────────────────────────────

def summarize(entries: List[LedgerEntry]) -> Dict[str, Any]:
    """Repository-wide aggregate of the ledger."""
    by_cat: Dict[str, int] = {}
    by_cat_bytes: Dict[str, int] = {}
    by_sub: Dict[str, int] = {}
    total_bytes = 0
    n_math_functions = 0
    n_expressions = 0
    op_hist: Dict[str, int] = {}
    call_hist: Dict[str, int] = {}
    n_errors = 0
    n_gone = 0
    math_files = 0

    for e in entries:
        by_cat[e.category] = by_cat.get(e.category, 0) + 1
        by_cat_bytes[e.category] = by_cat_bytes.get(e.category, 0) + e.bytes
        by_sub[e.subkind] = by_sub.get(e.subkind, 0) + 1
        total_bytes += e.bytes
        if e.error:
            n_errors += 1
        if e.category == "gone":
            n_gone += 1
        r = e.record
        if e.category == "code" and e.subkind == "python":
            nf = r.get("n_math_functions", 0)
            n_math_functions += nf
            n_expressions += r.get("n_expressions", 0)
            if nf or r.get("docstring_formulas"):
                math_files += 1
            for k, v in r.get("operator_histogram", {}).items():
                op_hist[k] = op_hist.get(k, 0) + v
            for k, v in r.get("math_call_histogram", {}).items():
                call_hist[k] = call_hist.get(k, 0) + v

    return {
        "n_files": len(entries),
        "total_bytes": total_bytes,
        "by_category": by_cat,
        "bytes_by_category": by_cat_bytes,
        "by_subkind": by_sub,
        "n_files_with_math": math_files,
        "n_math_functions": n_math_functions,
        "n_math_expressions": n_expressions,
        "operator_histogram": dict(sorted(op_hist.items(),
                                          key=lambda kv: -kv[1])),
        "math_call_histogram": dict(sorted(call_hist.items(),
                                           key=lambda kv: -kv[1])[:40]),
        "n_errors": n_errors,
        "n_gone": n_gone,
    }


def write_json(entries: List[LedgerEntry], summary: Dict[str, Any],
               out: Path) -> None:
    payload = {
        "version": "1.0.0",
        "summary": summary,
        "entries": [asdict(e) for e in entries],
    }
    out.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def _fmt_formula_rows(functions: List[Dict[str, Any]]) -> List[str]:
    rows = []
    for fn in functions:
        if not fn.get("is_math"):
            continue
        calls = ", ".join(fn.get("math_calls", [])[:6])
        rows.append(
            f"  - `{fn['name']}({', '.join(fn.get('args', []))})` "
            f"L{fn.get('lineno')} ops={{{', '.join(fn.get('operators', []))}}} "
            f"{('calls=' + calls) if calls else ''}")
    return rows


def _md_header(summary: Dict[str, Any]) -> List[str]:
    s = summary
    lines = [
        "# Math Ledger — QuranFrontier (every file converted)",
        "",
        "Generated by `math_ledger.pipeline`. One entry per file in the "
        "repository. Code files carry AST-extracted formulas; data and text "
        "files carry their structural mathematical descriptors. Nothing is "
        "executed.",
        "",
        "## Repository summary",
        "",
        f"- Files: **{s['n_files']}**  |  Bytes: **{s['total_bytes']:,}** "
        f"|  Math files: **{s['n_files_with_math']}**",
        f"- Math functions: **{s['n_math_functions']}**  |  Math "
        f"expressions: **{s['n_math_expressions']}**  |  errors: "
        f"**{s['n_errors']}**  |  listed-but-gone: **{s.get('n_gone', 0)}**",
        "",
        "### By category (count / bytes)",
        "",
        "| category | files | bytes |",
        "|---|---|---|",
    ]
    for cat, n in sorted(s["by_category"].items(), key=lambda kv: -kv[1]):
        lines.append(f"| {cat} | {n} | {s['bytes_by_category'].get(cat, 0):,} |")
    lines += ["", "### Operator histogram (code)", "",
              "| operator | count |", "|---|---|"]
    for op, n in list(s["operator_histogram"].items())[:20]:
        lines.append(f"| {op} | {n:,} |")
    lines += ["", "### Math-call histogram (code)", "",
              "| call | count |", "|---|---|"]
    for call, n in list(s["math_call_histogram"].items())[:20]:
        lines.append(f"| {call} | {n:,} |")
    lines.append("")
    return lines


def _md_entry(e: LedgerEntry) -> List[str]:
    r = e.record
    tag = f"[{e.category}/{e.subkind}]"
    lines = [f"### `{e.path}`  {tag}  ({e.bytes:,} B)"]
    if e.error:
        lines.append(f"- _note: {e.error}_")
    if e.category == "gone":
        lines.append(f"- _listed in inventory but absent on disk: "
                     f"{r.get('os_error', '')}_")
    elif e.category == "code" and e.subkind == "python":
        lines.append(f"- classes: {len(r.get('classes', []))} | functions: "
                     f"{len(r.get('functions', []))} | math functions: "
                     f"{r.get('n_math_functions', 0)} | expressions: "
                     f"{r.get('n_expressions', 0)}")
        if r.get("imports_math"):
            lines.append(f"- imports: {', '.join(r['imports_math'])}")
        dfs = r.get("docstring_formulas", [])
        if dfs:
            lines.append("- **formulas (from source):**")
            for f in dfs[:12]:
                lines.append(f"    - `{f}`")
        rows = _fmt_formula_rows(r.get("functions", []))
        if rows:
            lines.append("- **math functions:**")
            lines.extend(rows[:30])
        consts = r.get("numeric_constants", [])
        if consts:
            cs = ", ".join(f"{c['name']}={c['value']}" for c in consts[:12])
            lines.append(f"- constants: {cs}")
    elif e.category == "data":
        lines.append(
            f"- kind={r.get('kind')} nodes={r.get('n_nodes')} "
            f"leaves={r.get('n_leaves')} depth={r.get('max_depth')} "
            f"keyH={r.get('key_entropy_bits')} bit")
        if r.get("numeric_count"):
            lines.append(
                f"- numbers: n={r.get('numeric_count')} "
                f"mean={r.get('numeric_mean')} var={r.get('numeric_var')} "
                f"min={r.get('numeric_min')} max={r.get('numeric_max')}")
        if r.get("top_keys"):
            lines.append("- top keys: " + ", ".join(
                f"{k}({c})" for k, c in r["top_keys"][:8]))
    elif e.category == "text":
        lines.append(
            f"- kind={r.get('kind')} tokens={r.get('n_tokens'):,} "
            f"vocab={r.get('vocab_size'):,} TTR={r.get('type_token_ratio')}")
        lines.append(
            f"- H_char={r.get('char_entropy_bits')} bit/tok "
            f"H_tok={r.get('token_entropy_bits')} bit "
            f"Zipf={r.get('zipf_slope')}")
        lines.append(
            f"- graph nodes={r.get('graph_nodes')} edges={r.get('graph_edges')} "
            f"mean_deg={r.get('mean_degree')} density={r.get('graph_density')}")
        if r.get("top_tokens"):
            lines.append("- top tokens: " + ", ".join(
                f"{w}({c})" for w, c in r["top_tokens"][:8]))
    return lines


def write_markdown(entries: List[LedgerEntry], summary: Dict[str, Any],
                   out: Path, per_file: bool = True) -> None:
    lines = _md_header(summary)
    if per_file:
        lines.append(f"## Per-file records ({len(entries)})")
        lines.append("")
        for e in entries:
            lines.extend(_md_entry(e))
            lines.append("")
    out.write_text("\n".join(lines), encoding="utf-8")


# ── CLI ───────────────────────────────────────────────────────────────────

def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Exhaustive math extraction pipeline")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--root", default=str(_ROOT))
    ap.add_argument("--json-out", default="research/science/artifacts/reports/Math_Ledger.json")
    ap.add_argument("--md-out", default="research/science/artifacts/reports/Math_Ledger.md")
    ap.add_argument("--no-per-file", action="store_true")
    args = ap.parse_args(argv)

    root = Path(args.root)
    print(f"Walking {root} ...", file=sys.stderr)
    entries = build_ledger(root, limit=args.limit, workers=args.workers)
    summary = summarize(entries)
    write_json(entries, summary, root / args.json_out)
    write_markdown(entries, summary, root / args.md_out,
                   per_file=not args.no_per_file)

    print(json.dumps(summary, indent=2))
    print(f"\nWrote {root/args.json_out} and {root/args.md_out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
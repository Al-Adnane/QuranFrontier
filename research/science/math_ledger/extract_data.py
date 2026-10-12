"""Structural mathematical descriptors for data files.

JSON/data files have no formulas, but they have well-defined mathematical
structure that we can measure without loading arbitrary code:

* cardinality (nodes/leaves) and maximum tree depth of the JSON value;
* key-frequency distribution and its Shannon entropy;
* numeric-leaf summary: count, min, max, mean, variance, sum;
* type histogram (object/array/string/number/bool/null);
* byte-level symbol entropy.

For binary ``.db``/``.sqlite`` files we fall back to byte-level measures plus
the standard SQLite header check. CSV is handled by a light delimiter count.
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional


@dataclass
class DataFormulaRecord:
    """Mathematical record for a data file."""

    path: str
    bytes: int
    kind: str = "unknown"          # json | jsonl | csv | sqlite | xml | unknown
    n_nodes: int = 0
    n_leaves: int = 0
    max_depth: int = 0
    type_histogram: Dict[str, int] = field(default_factory=dict)
    key_entropy_bits: float = 0.0
    top_keys: List[List[Any]] = field(default_factory=list)
    numeric_count: int = 0
    numeric_sum: float = 0.0
    numeric_mean: float = 0.0
    numeric_var: float = 0.0
    numeric_min: Optional[float] = None
    numeric_max: Optional[float] = None
    byte_entropy_bits: float = 0.0
    parse_error: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def byte_entropy(data: bytes) -> float:
    """Shannon entropy (bits) of the byte stream, in ``[0, 8]``."""
    if not data:
        return 0.0
    counts = Counter(data)
    n = len(data)
    return -sum((c / n) * math.log2(c / n) for c in counts.values())


def _walk_json(value: Any, depth: int, hist: Counter,
               keys: Counter, nums: List[float]) -> tuple:
    """Return ``(nodes, leaves, max_depth)`` for a JSON value."""
    hist[type(value).__name__] += 1
    if isinstance(value, dict):
        if not value:
            return (1, 0, depth)
        total_n, total_l, md = 1, 0, depth
        for k, v in value.items():
            keys[k] += 1
            n, l, d = _walk_json(v, depth + 1, hist, keys, nums)
            total_n += n
            total_l += l
            md = max(md, d)
        return (total_n, total_l, md)
    if isinstance(value, (list, tuple)):
        if not value:
            return (1, 0, depth)
        total_n, total_l, md = 1, 0, depth
        for v in value:
            n, l, d = _walk_json(v, depth + 1, hist, keys, nums)
            total_n += n
            total_l += l
            md = max(md, d)
        return (total_n, total_l, md)
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        nums.append(float(value))
        return (1, 1, depth)
    return (1, 1, depth)


def extract_data_file(path: str, raw: bytes,
                      kind_hint: Optional[str] = None) -> DataFormulaRecord:
    """Extract a :class:`DataFormulaRecord` from raw bytes."""
    rec = DataFormulaRecord(path=path, bytes=len(raw))
    rec.byte_entropy_bits = round(byte_entropy(raw), 6)

    ext = path.rsplit(".", 1)[-1].lower() if "." in path else ""
    kind = kind_hint or {
        "json": "json", "jsonl": "jsonl", "ndjson": "jsonl",
        "csv": "csv", "tsv": "csv", "db": "sqlite",
        "sqlite": "sqlite", "sqlite3": "sqlite", "xml": "xml",
    }.get(ext, "unknown")
    rec.kind = kind

    if kind == "sqlite":
        rec.parse_error = None if raw[:16].startswith(b"SQLite format 3") \
            else "not a SQLite header"
        return rec

    if kind == "csv":
        text = raw.decode("utf-8", errors="ignore")
        lines = text.splitlines()
        rec.n_nodes = len(lines)
        if lines:
            delim = "," if "," in lines[0] else ("\t" if "\t" in lines[0] else ";")
            cols = [len(l.split(delim)) for l in lines[:5000]]
            rec.n_leaves = int(sum(cols))
            rec.max_depth = 2
            rec.type_histogram = {"row": len(lines), "col_est": max(cols or [0])}
        return rec

    if kind == "xml":
        text = raw.decode("utf-8", errors="ignore")
        tags = re.findall(r"<[^>]+>", text)
        rec.n_nodes = sum(1 for t in tags if not t.startswith("</"))
        rec.n_leaves = sum(1 for t in tags if t.startswith("</"))
        depth = 0
        best = 0
        for t in tags:
            if t.startswith("</"):
                depth = max(0, depth - 1)
            elif t.endswith("/>"):
                pass
            else:
                depth += 1
                best = max(best, depth)
        rec.max_depth = best
        return rec

    try:
        text = raw.decode("utf-8", errors="ignore")
        if kind == "jsonl":
            value: Any = [json.loads(l) for l in text.splitlines()
                          if l.strip()][:100_000]
        else:
            if len(raw) > 80_000_000:
                rec.parse_error = "json too large to parse inline"
                return rec
            value = json.loads(text)
    except (ValueError, UnicodeDecodeError, RecursionError) as exc:
        rec.parse_error = f"{type(exc).__name__}: {exc}"
        return rec

    hist: Counter = Counter()
    keys: Counter = Counter()
    nums: List[float] = []
    n, leaves, md = _walk_json(value, 0, hist, keys, nums)
    rec.n_nodes = n
    rec.n_leaves = leaves
    rec.max_depth = md
    rec.type_histogram = dict(hist.most_common(12))
    rec.top_keys = [[k, c] for k, c in keys.most_common(15)]
    total_keys = sum(keys.values())
    if total_keys > 0:
        rec.key_entropy_bits = round(-sum(
            (c / total_keys) * math.log2(c / total_keys)
            for c in keys.values()), 6)
    if nums:
        m = sum(nums) / len(nums)
        rec.numeric_count = len(nums)
        rec.numeric_sum = round(sum(nums), 6)
        rec.numeric_mean = round(m, 6)
        rec.numeric_var = round(sum((x - m) ** 2 for x in nums) / len(nums), 6)
        rec.numeric_min = min(nums)
        rec.numeric_max = max(nums)
    return rec
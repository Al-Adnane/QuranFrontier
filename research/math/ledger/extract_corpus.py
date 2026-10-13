"""Information-theoretic, statistical and graph measures for text files.

Corpus files (the bulk of the 4.1 GB) are primary-source text and PDFs.  They
carry no formulas, but every one has well-defined mathematical structure we
can measure from the symbol stream:

* Shannon entropy of the character distribution (bits);
* unigram frequency distribution, vocabulary size, and Zipf slope
  (``log(freq) vs log(rank)`` least-squares fit -- the classic Zipf exponent);
* token count, unique-token ratio (type/token ratio, a lexical-richness proxy);
* word-length distribution mean/variance;
* a co-occurrence graph: nodes = top tokens, edges = adjacent-pair counts,
  with node/edge counts, mean degree, and clustering-free density.

These are genuine mathematical descriptors of each file, not formulas in the
symbolic sense -- the merged document labels them as such.
"""

from __future__ import annotations

import math
import re
import shutil
import subprocess
import tempfile
from collections import Counter
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

_WORD_RE = re.compile(r"[A-Za-z\u0600-\u06FF\u0900-\u097F]+")


def pdf_text(path: Path, max_bytes: int = 3_000_000) -> Optional[str]:
    """Extract text from a PDF via ``pdftotext`` if it is installed.

    Returns ``None`` when the tool is unavailable or extraction fails, in
    which case the caller falls back to byte-level measures.  Output is
    capped at roughly ``max_bytes`` characters.
    """
    exe = shutil.which("pdftotext")
    if not exe:
        return None
    try:
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as tmp:
            tmp_path = tmp.name
        try:
            subprocess.run(
                [exe, "-q", "-l", "400", str(path), tmp_path],
                check=False, capture_output=True, timeout=120)
            text = Path(tmp_path).read_text(encoding="utf-8", errors="ignore")
        finally:
            Path(tmp_path).unlink(missing_ok=True)
    except (OSError, subprocess.SubprocessError):
        return None
    return text[:max_bytes] if text else None


@dataclass
class TextFormulaRecord:
    """Mathematical record for a text / corpus file."""

    path: str
    bytes: int
    kind: str = "text"              # text | pdf | binary | ts | js | other
    n_tokens: int = 0
    vocab_size: int = 0
    type_token_ratio: float = 0.0
    char_entropy_bits: float = 0.0
    token_entropy_bits: float = 0.0
    zipf_slope: Optional[float] = None
    mean_word_length: float = 0.0
    var_word_length: float = 0.0
    graph_nodes: int = 0
    graph_edges: int = 0
    mean_degree: float = 0.0
    graph_density: float = 0.0
    top_tokens: List[List[object]] = field(default_factory=list)
    notes: str = ""

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


def _entropy_bits(counts: Counter, total: int) -> float:
    if total <= 0:
        return 0.0
    return -sum((c / total) * math.log2(c / total) for c in counts.values())


def _zipf_slope(counter: Counter) -> Optional[float]:
    """Least-squares slope of log(freq) ~ log(rank).  Zipf law gives ~ -1."""
    freqs = sorted(counter.values(), reverse=True)
    if len(freqs) < 5:
        return None
    xs = [math.log(i + 1) for i in range(len(freqs))]
    ys = [math.log(f) for f in freqs]
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    if den == 0:
        return None
    return round(num / den, 6)


def _is_pdf(raw: bytes) -> bool:
    return raw[:5] == b"%PDF-"


def extract_text_file(path: str, raw: bytes, max_bytes: int = 3_000_000) -> TextFormulaRecord:
    """Extract a :class:`TextFormulaRecord` from raw bytes.

    Only the first ``max_bytes`` are analysed for very large files so the pass
    stays responsive; the record notes when truncation happened.
    """
    rec = TextFormulaRecord(path=path, bytes=len(raw))
    sample = raw[:max_bytes]
    if len(raw) > max_bytes:
        rec.notes = f"analysed first {max_bytes} of {len(raw)} bytes"

    pdf_extracted = False
    if _is_pdf(sample):
        text = pdf_text(Path(path), max_bytes=max_bytes)
        if text:
            rec.kind = "pdf_text"
            pdf_extracted = True
            rec.notes = (rec.notes + " | " if rec.notes else "") + \
                "text extracted via pdftotext"
        else:
            # compressed content: byte entropy only
            byte_counts = Counter(sample)
            rec.char_entropy_bits = round(_entropy_bits(byte_counts, len(sample)), 6)
            return rec

    if not pdf_extracted:
        if b"\x00" in sample[:1024]:
            rec.kind = "binary"
            byte_counts = Counter(sample)
            rec.char_entropy_bits = round(_entropy_bits(byte_counts, len(sample)), 6)
            return rec
        rec.kind = "text"
        text = sample.decode("utf-8", errors="ignore")

    char_counts = Counter(text)
    rec.char_entropy_bits = round(_entropy_bits(char_counts, len(text)), 6)

    words = _WORD_RE.findall(text.lower())
    rec.n_tokens = len(words)
    token_counts = Counter(words)
    rec.vocab_size = len(token_counts)
    rec.type_token_ratio = round(rec.vocab_size / len(words), 6) if words else 0.0
    rec.token_entropy_bits = round(_entropy_bits(token_counts, len(words)), 6)
    rec.zipf_slope = _zipf_slope(token_counts)
    rec.top_tokens = [[w, c] for w, c in token_counts.most_common(15)]

    if words:
        lengths = [len(w) for w in words]
        m = sum(lengths) / len(lengths)
        rec.mean_word_length = round(m, 6)
        rec.var_word_length = round(sum((l - m) ** 2 for l in lengths) / len(lengths), 6)

    # co-occurrence graph over the top-K tokens (adjacent pairs)
    top = {w for w, _ in token_counts.most_common(60)}
    edges: Counter = Counter()
    prev: Optional[str] = None
    for w in words:
        if prev is not None and prev in top and w in top and prev != w:
            edges[(prev, w)] += 1
        prev = w if w in top else None
    nodes = set()
    for a, b in edges:
        nodes.add(a)
        nodes.add(b)
    rec.graph_nodes = len(nodes)
    rec.graph_edges = len(edges)
    if nodes:
        rec.mean_degree = round(2 * rec.graph_edges / len(nodes), 6)
        n = len(nodes)
        rec.graph_density = round(2 * rec.graph_edges / (n * (n - 1)), 8) if n > 1 else 0.0
    return rec
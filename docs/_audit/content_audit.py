"""Content-level audit: open and parse EVERY file under the repo root
(excluding .git) and record what is actually inside it.

Distinct from build_inventory.py, which only hashed. This reads each file's
bytes, detects its type from magic/decodability, and for text extracts real
structure (Python via AST, JSON via parser, PDF via pdftotext, SQLite via
sqlite3). Outputs docs/_audit/content.json (one record per file).
"""
from pathlib import Path
import json
import re
import sqlite3
import subprocess
import tempfile
import ast

ROOT = Path(str(Path(__file__).resolve().parents[1])).resolve()
AUD = ROOT / "_audit"
AUD.mkdir(exist_ok=True)

TEXT_SNIFF = 4096
PDF_TEXT_CAP_PAGES = 3
BIG = 64 * 1024 * 1024  # files above this: parse head only for text

PLACEHOLDER = re.compile(
    r"(TODO|FIXME|XXX|NotImplementedError|placeholder|PLACEHOLDER|"
    r"auto[- ]?generated|machine[- ]?generated|QSM[- ]?\d+|"
    r"raise NotImplemented|pass\s+#\s*stub)"
)


def magic_kind(head: bytes) -> str:
    if head[:4] == b"%PDF":
        return "pdf"
    if head[:8] == b"SQLite f" or head[:15] == b"SQLite format 3":
        return "sqlite"
    if head[:2] == b"\x1f\x8b":
        return "gzip"
    if head[:4] == b"\x00asm":
        return "wasm"
    if head[:4] == b"\x7fELF":
        return "elf"
    if head[:2] == b"MZ":
        return "exe"
    if head[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if head[:3] == b"\xff\xd8\xff":
        return "jpeg"
    if head[:4] in (b"\x00\x01\x00\x00", b"true", b"OTTO") or head[:4] == b"\x00\x01\x00\x00":
        return "ttf"
    if head[:4] == b"wOFF":
        return "woff"
    if head[:4] == b"\x93NUMPY":
        return "npy"
    if head[:3] == b"\xef\xbb\xbf":
        return "text-bom"
    return "unknown"


def read_head(p: Path, n: int = TEXT_SNIFF) -> bytes:
    with p.open("rb") as f:
        return f.read(n)


def analyze_python(src: str):
    rec = {}
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        rec["syntax_ok"] = False
        rec["syntax_error"] = f"{e.msg} (line {e.lineno})"
        return rec
    rec["syntax_ok"] = True
    rec["module_doc"] = ast.get_docstring(tree) is not None
    funcs = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    classes = [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
    imports = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                imports.add(a.name.split(".")[0])
        elif isinstance(n, ast.ImportFrom):
            if n.module:
                imports.add(n.module.split(".")[0])
    rec["functions"] = len(funcs)
    rec["classes"] = len(classes)
    rec["imports"] = sorted(imports)[:40]
    # top-level statements = rough size of real logic
    rec["top_level_stmts"] = len(tree.body)
    # stub heuristic: tiny module with no functions/classes
    rec["stub"] = len(funcs) == 0 and len(classes) == 0 and len(tree.body) <= 6
    return rec


def analyze_pdf(p: Path):
    rec = {}
    try:
        info = subprocess.run(["pdfinfo", str(p)], capture_output=True,
                              text=True, timeout=30)
        for line in info.stdout.splitlines():
            if line.startswith("Pages:"):
                rec["pages"] = int(line.split(":")[1].strip())
            if line.startswith("Encrypted:"):
                rec["encrypted"] = line.split(":")[1].strip()
    except Exception as e:
        rec["pdfinfo_error"] = str(e)[:120]
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".txt")
    tmp.close()
    try:
        subprocess.run(["pdftotext", "-l", str(PDF_TEXT_CAP_PAGES), str(p), tmp.name],
                       capture_output=True, timeout=90)
        txt = Path(tmp.name).read_text(errors="ignore")
        rec["extractable_chars_first_pages"] = len(txt.strip())
        rec["scanned_no_text"] = len(txt.strip()) < 20
    except Exception as e:
        rec["pdftotext_error"] = str(e)[:120]
    finally:
        Path(tmp.name).unlink(missing_ok=True)
    return rec


def analyze_sqlite(p: Path):
    rec = {}
    try:
        con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
        cur = con.cursor()
        tables = cur.execute(
            "SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        rec["tables"] = [t[0] for t in tables]
        counts = {}
        for t in rec["tables"]:
            try:
                counts[t] = cur.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
            except Exception:
                counts[t] = None
        rec["row_counts"] = counts
        con.close()
    except Exception as e:
        rec["sqlite_error"] = str(e)[:120]
    return rec


def analyze_json(text: str):
    rec = {}
    try:
        obj = json.loads(text)
    except Exception as e:
        rec["json_ok"] = False
        rec["json_error"] = str(e)[:120]
        return rec
    rec["json_ok"] = True
    if isinstance(obj, dict):
        rec["json_type"] = "object"
        rec["json_keys"] = len(obj)
        rec["json_top_keys"] = list(obj.keys())[:15]
    elif isinstance(obj, list):
        rec["json_type"] = "array"
        rec["json_len"] = len(obj)
    else:
        rec["json_type"] = type(obj).__name__
    return rec


records = []
for p in sorted(ROOT.rglob("*")):
    if not p.is_file():
        continue
    rp = p.resolve()
    if ROOT not in rp.parents or rp == ROOT:
        continue
    rel = rp.relative_to(ROOT).as_posix()
    if rel.startswith(".git/"):
        continue

    rec = {"path": rel}
    try:
        size = rp.stat().st_size
    except OSError:
        continue
    rec["size"] = size

    if size == 0:
        rec["kind"] = "empty"
        records.append(rec)
        continue

    try:
        head = read_head(rp)
    except OSError as e:
        rec["kind"] = "unreadable"
        rec["error"] = str(e)[:120]
        records.append(rec)
        continue

    kind = magic_kind(head)
    ext = rp.suffix.lower()

    # binary kinds
    if kind in ("pdf",):
        rec["kind"] = "pdf"
        rec.update(analyze_pdf(rp))
        records.append(rec)
        continue
    if kind == "sqlite":
        rec["kind"] = "sqlite"
        rec.update(analyze_sqlite(rp))
        records.append(rec)
        continue
    if kind in ("gzip", "wasm", "elf", "exe", "png", "jpeg", "npy"):
        rec["kind"] = "binary:" + kind
        records.append(rec)
        continue
    if kind in ("ttf", "woff") or ext in (".ttf", ".woff2", ".otf"):
        rec["kind"] = "font"
        records.append(rec)
        continue
    if ext == ".pyc":
        rec["kind"] = "bytecode"
        records.append(rec)
        continue

    # treat as text: decode
    try:
        if size > BIG:
            data = read_head(rp, 2 * 1024 * 1024)
            text = data.decode("utf-8", errors="replace")
            rec["truncated_for_text"] = True
        else:
            text = rp.read_text(errors="replace")
        rec["kind"] = "text"
    except OSError as e:
        rec["kind"] = "unreadable"
        rec["error"] = str(e)[:120]
        records.append(rec)
        continue

    rec["lines"] = text.count("\n") + 1
    rec["chars"] = len(text)
    rec["nonascii_ratio"] = round(
        sum(1 for c in text[:100000] if ord(c) > 127) / max(1, min(len(text), 100000)), 3)
    rec["placeholder_hits"] = len(PLACEHOLDER.findall(text))
    rec["todo_hits"] = len(re.findall(r"\bTODO\b", text))

    if ext == ".py" or text.startswith("#!") and "python" in text[:60] or ext == ".source":
        rec["kind"] = "python"
        rec.update(analyze_python(text))
    elif ext == ".json":
        rec["kind"] = "json"
        rec.update(analyze_json(text))
    elif ext in (".ts", ".js"):
        rec["kind"] = "js"
    elif ext in (".md", ".tex", ".txt", ".html", ".xml", ".xsd", ".sh",
                 ".log", ".cfg", ".example", ".gitignore", ".tag", ".14"):
        rec["kind"] = "doc"
    records.append(rec)

(AUD / "content.json").write_text(json.dumps(records))

# summary
from collections import Counter
kinds = Counter(r["kind"] for r in records)
print("files analyzed:", len(records))
print("kinds:", dict(kinds))
py = [r for r in records if r["kind"] == "python"]
print("python total:", len(py),
      "syntax_ok:", sum(1 for r in py if r.get("syntax_ok")),
      "stub:", sum(1 for r in py if r.get("stub")))
print("python with module docstring:", sum(1 for r in py if r.get("module_doc")))
jsons = [r for r in records if r["kind"] == "json"]
print("json ok:", sum(1 for r in jsons if r.get("json_ok")), "/", len(jsons))
pdfs = [r for r in records if r["kind"] == "pdf"]
print("pdfs:", len(pdfs),
      "no-extractable-text:", sum(1 for r in pdfs if r.get("scanned_no_text")))
print("placeholders total:", sum(r.get("placeholder_hits", 0) for r in records))
print("files with placeholders:", sum(1 for r in records if r.get("placeholder_hits", 0) > 0))

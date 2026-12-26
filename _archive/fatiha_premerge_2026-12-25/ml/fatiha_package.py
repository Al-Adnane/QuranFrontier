"""Pack the al-Fātiḥa model into one standalone folder.

    python -m research.cqrf.ml.fatiha_package      # writes dist/fatiha-model/ and dist/fatiha-model.zip

Code is copied byte for byte. Data files are cut to their al-Fātiḥa rows and nothing in a kept row is changed.
A folder this script did not write is never touched."""
from __future__ import annotations

import hashlib
import json
import zipfile
from importlib.metadata import version
from pathlib import Path
from typing import Any, Dict

from research.cqrf.core import naskh_audit

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "dist" / "fatiha-model"
MANIFEST = "MANIFEST.json"
C = "research/cqrf/"

CODE = [*(C + f"core/{n}.py" for n in ("discipline_map", "naskh_audit", "normalizer", "store_paths")),
        *(C + f"ml/{n}.py" for n in ("fatiha_math", "fatiha_model", "fatiha_page", "fatiha_protocol", "fatiha_sound")),
        *(C + f"qmath/{n}.py" for n in ("__init__", "dispute", "errors", "formula", "kernel", "layers", "model",
                                        "records", "store", "text")),
        C + "tests/test_fatiha_model.py", C + "tests/test_fatiha_page.py"]
WHOLE = [C + "ml/fatiha_sources.json", C + "qmath/data/signature.json", C + "qmath/data/sura_001.json",
         C + "data/surah_001_1_7_cqrf.json", "docs/fatiha_model.html", "LICENSE"]
PACKAGES = ["research", "research/cqrf", C + "core", C + "ml"]

RUN = '''""".venv/bin/python run.py [--reading nafi.warsh] [--math] [--json]   the model and its checks
.venv/bin/python run.py page                                     write docs/fatiha_model.html again"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import z3  # noqa: F401
except ImportError:
    sys.exit("The Z3 solver is missing. In this folder, run these once:\\n"
             "  python3 -m venv .venv\\n  .venv/bin/python -m pip install -r requirements.txt\\n"
             "Then: .venv/bin/python run.py")

if sys.argv[1:] == ["page"]:
    from research.cqrf.ml.fatiha_page import main
    sys.exit(main())
from research.cqrf.ml.fatiha_model import main
sys.exit(main(sys.argv[1:]))
'''

README = '''# The al-Fātiḥa model

A formal model of sura 1: its text in twenty transmissions, seven verses as formulas, sound, pauses, grammar links,
and conclusions proved from named sources. It needs no internet connection once installed.

## Run

Once, inside this folder (needs internet):

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt

Then, offline:

    .venv/bin/python run.py                          # the model, its proofs and its checks
    .venv/bin/python run.py --reading nafi.warsh     # another reading
    .venv/bin/python run.py --math                   # symbols only
    .venv/bin/python -m pytest research              # the tests (install pytest first)

The first step makes a private Python in `.venv`, so nothing else on the computer changes. On Windows, write
`.venv\\Scripts\\python` in place of `.venv/bin/python` (not tested there).

Open `docs/fatiha_model.html` in a browser for the page without words. It needs nothing installed.

## What is inside

- `research/cqrf/qmath/data/sura_001.json`: every claim, with its source and exact quotation.
- `research/cqrf/qmath/data/passages.json`: the quoted passages of al-Saʿdī, al-Baghawī and Ibn Kathīr.
- `research/cqrf/qmath/data/signature.json`: what each symbol refers to. The formulas cannot say this themselves.
- `research/cqrf/ml/`: the model, sound rules and page. `research/cqrf/qmath/`: formulas and prover.
- `MANIFEST.json`: the SHA-256 of every file, and which data files are extracts.

## What it does not settle

It is a translation into mathematics, not a tafsir or a ruling. `run.py` ends with the list of open points: premises with
no source, and places where the sources disagree. Where they disagree, both sides are kept.

The quoted texts and records come from other publishers. Check their terms before publishing this folder.
'''


def _load(p: str) -> Any:
    return json.loads((ROOT / p).read_text("utf-8"))


def _extracts() -> Dict[str, Any]:
    """The al-Fātiḥa rows of the shared data files."""
    corpus = str(naskh_audit.CORPUS.relative_to(ROOT))
    ids = {g["recordId"] for g in naskh_audit.audit()["graded"] if str(g["mansukh"]).split(":")[0] == "1"}
    whole, waqf = _load(corpus), _load(C + "data/waqf_tiers_snapshot.json")
    about = {k: waqf[k] for k in ("work", "author", "editor", "source", "collectedAt")}
    return {
        corpus: {"records": [r for r in whole["records"] if r["recordId"] in ids]},
        C + "data/waqf_tiers_snapshot.json": {**about, "rows": [r for r in waqf["rows"] if (r["verseKey"] or "").startswith("1:")]},
        C + "qmath/data/passages.json": {k: v for k, v in _load(C + "qmath/data/passages.json").items() if "/1:" in k},
    }


def main() -> int:
    cut = _extracts()                       # before anything is written
    if OUT.exists():
        if not (OUT / MANIFEST).is_file():
            raise SystemExit(f"{OUT} was not written by this script; left as it is")
        known = set(json.loads((OUT / MANIFEST).read_text("utf-8"))["files"]) | {MANIFEST}
        extra = [str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file() and str(p.relative_to(OUT)) not in known
                 and not {"__pycache__", ".pytest_cache", ".venv"} & set(p.relative_to(OUT).parts)]
        if extra:
            raise SystemExit(f"files added by hand, nothing changed: {extra}")
        for f in known:                     # only its own files; an installed .venv stays
            (OUT / f).unlink(missing_ok=True)

    written = []

    def put(name: str, data: bytes) -> None:
        (OUT / name).parent.mkdir(parents=True, exist_ok=True)
        (OUT / name).write_bytes(data)
        written.append(OUT / name)

    for f in CODE + WHOLE:
        put(f, (ROOT / f).read_bytes())
    for p in PACKAGES:
        put(p + "/__init__.py", b"")
    for f, d in cut.items():
        put(f, json.dumps(d, ensure_ascii=False, indent=1).encode("utf-8"))
    put("run.py", RUN.encode("utf-8"))
    put("README.md", README.encode("utf-8"))
    put("requirements.txt", f"z3-solver=={version('z3-solver')}\n".encode("utf-8"))
    files = sorted(written)
    put(MANIFEST, json.dumps({"extracts": sorted(cut), "files": {
        str(p.relative_to(OUT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}}, indent=1).encode("utf-8"))
    files = [p for p in files if p != OUT / MANIFEST]
    with zipfile.ZipFile(OUT.with_suffix(".zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for p in [*files, OUT / MANIFEST]:
            z.write(p, Path(OUT.name) / p.relative_to(OUT))
    print(f"{OUT}: {len(files) + 1} files, {sum(p.stat().st_size for p in files) // 1024} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

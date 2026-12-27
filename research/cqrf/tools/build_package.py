"""Build the installable package of the proof model.

    python -m research.cqrf.tools.build_package        # writes dist/quran-model/*.whl

Code and model data are copied unchanged. The verse records are cut to the suras the model encodes,
and the third-party English translation in them is left out."""
from __future__ import annotations

import gzip
import json
import shutil
import subprocess
import sys
from pathlib import Path

from research.cqrf.qmath import model, store

ROOT = Path(__file__).resolve().parents[3]
STAGE = ROOT / "build" / "quran-model"
OUT = ROOT / "dist" / "quran-model"
C = "research/cqrf/"
VERSION = "0.1.0"

CODE = [*(C + f"core/{n}.py" for n in ("discipline_map", "guardrails", "naskh_audit", "normalizer", "store_paths")),
        *(C + f"qmath/{n}.py" for n in ("__init__", "audit", "dispute", "errors", "formula", "kernel", "lean",
                                        "layers", "model", "records", "render", "store", "text", "verse", "worlds")),
        C + "tools/draft_to_sura.py", *(C + f"ml/{n}.py" for n in ("autonomous", "cli", "one", "fatiha_master"))]

ATTRIBUTION = """Commentary passages and word sciences: Tafsir Center for Quranic Studies
(tafsircenter/tafsir-mcp-data), CC BY 4.0. Commentaries quoted: al-Saʿdi, al-Tabari, Ibn Kathir, al-Baghawi.

Formulas were written by a machine from those commentaries. No person has reviewed them.
This is not tafsir and issues no ruling.
"""

README = """# quran-model

One model. For every verse of the Quran it gives the Arabic, the letter counts, what is on file in 57
layers, and estimates from a trained part. For al-Fatiha and juz' 30 it also gives formulas with their
sources. Every verse also has a formula of its grammar. Works offline after installation.

    python3 -m pip install quran_model-{v}-py3-none-any.whl
    quran-model auto 2:255
    quran-model page al-fatiha.html    # al-Fatiha in symbols only: open it first
    quran-model translate 2:255
    quran-model fatiha
    quran-model info
    quran-model verse 112:1 --plain
    quran-model layers 112:1
    quran-model prove "A u:B. un(u) -> u = b1" --sources saadi
    quran-model selftest

Needs Python 3.11 or later and the z3-solver package (pip fetches it at install time).

Limits: formulas exist for al-Fatiha and juz' 30 only. The trained part's estimates were computed when the
package was built; they were learned from this project's own labels and are not commentary. `prove` answers are checked by the Z3 solver, not by Lean.
A layer entry says a named source takes up the verse on that subject, not that the verse has
the property. The abrogation (naskh) records are not included.
"""

PYPROJECT = """[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[project]
name = "quran-model"
version = "{v}"
description = "A mathematical model of the Quran: 57 layers for every verse, formulas for al-Fatiha and juz' 30"
readme = "README.md"
requires-python = ">=3.11"
dependencies = ["z3-solver>=4.12"]

[project.scripts]
quran-model = "research.cqrf.ml.cli:main"

[tool.setuptools]
packages = {packages}
include-package-data = false

[tool.setuptools.package-data]
"research.cqrf" = ["data/*.json", "data/*.html", "data/model/*.json.gz", "ml/*.json", "qmath/data/*.json", "ATTRIBUTION.txt"]
"""


def records(n: int) -> None:
    src = sorted(store.RECORDS.glob(f"surah_{n:03d}_*_cqrf.json"))[0]
    doc = store.load_json(src)
    for r in doc["records"]:
        r["level1_textualFoundation"].pop("translation", None)
    (STAGE / C / "data" / src.name).write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")


def translations() -> int:
    """The trained translator's output for every verse, so the package runs without its libraries."""
    from research.cqrf.ml.quran_math_translator import QuranMathTranslator
    m, out = QuranMathTranslator.load(), STAGE / C / "data" / "model"
    out.mkdir(parents=True)
    total = 0
    for n in range(1, 115):
        rows = m.translate_surah(n)
        for r in rows:
            r.pop("translation", None)
            r.pop("translationProvenance", None)
        with gzip.open(out / f"sura_{n:03d}.json.gz", "wt", encoding="utf-8") as f:
            json.dump({r["verseKey"]: r for r in rows}, f, ensure_ascii=False)
        total += len(rows)
        print(f"sura {n:3}  {total} verses", flush=True)
    return total


def main() -> int:
    shutil.rmtree(STAGE, ignore_errors=True)
    OUT.mkdir(parents=True, exist_ok=True)
    for rel in CODE:
        (STAGE / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, STAGE / rel)
    packages = ["research", "research.cqrf", "research.cqrf.core", "research.cqrf.ml", "research.cqrf.qmath",
                "research.cqrf.tools"]
    for p in packages:
        (STAGE / p.replace(".", "/") / "__init__.py").touch()     # no project __init__ is carried over
    (STAGE / C / "__init__.py").touch()
    (STAGE / C / "qmath" / "__init__.py").write_bytes((ROOT / C / "qmath" / "__init__.py").read_bytes())
    (STAGE / C / "data").mkdir(exist_ok=True)
    (STAGE / C / "qmath" / "data").mkdir(exist_ok=True)
    names = ["signature.json", "passages.json", *(f"sura_{n:03d}.json" for n in model.available())]
    for name in names:
        shutil.copyfile(store.DATA / name, STAGE / C / "qmath" / "data" / name)
    for n in model.available():
        records(n)
    shutil.copyfile(store.RECORDS / "waqf_tiers_snapshot.json", STAGE / C / "data" / "waqf_tiers_snapshot.json")
    shutil.copyfile(ROOT / C / "ml" / "fatiha_sources.json", STAGE / C / "ml" / "fatiha_sources.json")
    shutil.copyfile(ROOT / "docs" / "fatiha_master.html", STAGE / C / "data" / "fatiha_master.html")
    if translations() != 6236:
        raise SystemExit("not every verse was translated")
    (STAGE / C / "ATTRIBUTION.txt").write_text(ATTRIBUTION, encoding="utf-8")
    (STAGE / "README.md").write_text(README.format(v=VERSION), encoding="utf-8")
    (STAGE / "pyproject.toml").write_text(PYPROJECT.format(v=VERSION, packages=json.dumps(packages)),
                                          encoding="utf-8")
    r = subprocess.run([sys.executable, "-m", "pip", "wheel", "--no-deps", "--no-build-isolation", "-w", str(OUT),
                        str(STAGE)], capture_output=True, text=True)
    if r.returncode:
        print(r.stdout[-2000:], r.stderr[-2000:])
        return r.returncode
    shutil.copyfile(STAGE / "README.md", OUT / "README.md")
    for w in sorted(OUT.glob("*.whl")):
        print(w.relative_to(ROOT), f"{w.stat().st_size / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())

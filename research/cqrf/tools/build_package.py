"""Build the installable package of the proof model.

    python -m research.cqrf.tools.build_package        # writes dist/quran-model/*.whl

Code and model data are copied unchanged. The verse records are cut to the suras the model encodes,
and the third-party English translation in them is left out."""
from __future__ import annotations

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

CODE = [*(C + f"core/{n}.py" for n in ("discipline_map", "naskh_audit", "normalizer", "store_paths")),
        *(C + f"qmath/{n}.py" for n in ("__init__", "audit", "dispute", "errors", "formula", "kernel", "lean",
                                        "layers", "model", "records", "render", "store", "text", "verse", "worlds")),
        C + "tools/draft_to_sura.py", C + "ml/cli.py"]

ATTRIBUTION = """Commentary passages and word sciences: Tafsir Center for Quranic Studies
(tafsircenter/tafsir-mcp-data), CC BY 4.0. Commentaries quoted: al-Saʿdi, al-Tabari, Ibn Kathir, al-Baghawi.

Formulas were written by a machine from those commentaries. No person has reviewed them.
This is not tafsir and issues no ruling.
"""

README = """# quran-model

Formulas, with their sources, for al-Fatiha and juz' 30. Works offline after installation.

    python3 -m pip install quran_model-{v}-py3-none-any.whl
    quran-model info
    quran-model verse 112:1 --plain
    quran-model prove "A u:B. un(u) -> u = b1" --sources saadi
    quran-model selftest

Needs Python 3.11 or later and the z3-solver package (pip fetches it at install time).
"""

PYPROJECT = """[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[project]
name = "quran-model"
version = "{v}"
description = "Machine-written, machine-checked formulas of Quran commentary (al-Fatiha and juz' 30)"
readme = "README.md"
requires-python = ">=3.11"
dependencies = ["z3-solver>=4.12"]

[project.scripts]
quran-model = "research.cqrf.ml.cli:main"

[tool.setuptools]
packages = {packages}
include-package-data = false

[tool.setuptools.package-data]
"research.cqrf" = ["data/*.json", "qmath/data/*.json", "ATTRIBUTION.txt"]
"""


def records(n: int) -> None:
    src = sorted(store.RECORDS.glob(f"surah_{n:03d}_*_cqrf.json"))[0]
    doc = store.load_json(src)
    for r in doc["records"]:
        r["level1_textualFoundation"].pop("translation", None)
    (STAGE / C / "data" / src.name).write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")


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

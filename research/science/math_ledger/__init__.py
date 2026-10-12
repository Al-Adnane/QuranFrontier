"""math_ledger — exhaustive per-file mathematical extraction for QuranFrontier.

Walks every file in the repository and emits a mathematical record for each:

* ``.py`` / ``.ts``  -> AST-extracted formulas (functions, math expressions,
  docstring formula lines, numeric constants, imported math libraries).
* ``.json`` / ``.db`` / ``.csv`` / ``.xml`` -> structural mathematical
  descriptors (cardinality, tree depth, entropy of key distributions).
* text / pdf / other -> information-theoretic, statistical and graph measures
  over the byte/symbol stream.

Output: ``Math_Ledger.json`` (machine) + ``Math_Ledger.md`` (merged document).

Usage:
    python3 -m math_ledger.pipeline            # full walk of the repo
    python3 -m math_ledger.pipeline --limit 50 # small smoke run
"""

from __future__ import annotations

from research.science.math_ledger.extract_python import extract_python_file, PythonFormulaRecord
from research.science.math_ledger.extract_data import extract_data_file, DataFormulaRecord
from research.science.math_ledger.extract_corpus import extract_text_file, TextFormulaRecord

__all__ = [
    "extract_python_file",
    "PythonFormulaRecord",
    "extract_data_file",
    "DataFormulaRecord",
    "extract_text_file",
    "TextFormulaRecord",
]

__version__ = "1.0.0"
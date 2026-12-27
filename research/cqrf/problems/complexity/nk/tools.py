"""External tools used by the NK treewidth experiment.

kissat is expected on PATH (Homebrew), drat-trim is built from the vendored
source in ``vendor/drat-trim`` into ``bin/drat-trim``, and PySAT is a Python
package in the project virtual environment.
"""

from __future__ import annotations

import importlib.util
import shutil
from pathlib import Path

DRAT_TRIM: Path = Path(__file__).resolve().parent / "bin" / "drat-trim"


def tools_present() -> dict[str, bool]:
    """Report which of the three tools are available."""
    return {
        "kissat": shutil.which("kissat") is not None,
        "drat-trim": DRAT_TRIM.exists(),
        "pysat": importlib.util.find_spec("pysat") is not None,
    }

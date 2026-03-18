"""Root conftest.py — adds project root to sys.path for all test modules."""
import sys
from pathlib import Path

root_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(root_dir))

# Add quran/quran-core/src to sys.path to support "frontierqu" imports
# The src directory contains all modules, and we alias them as "frontierqu"
quran_core_src = root_dir / "quran" / "quran-core" / "src"
if quran_core_src.exists():
    sys.path.insert(0, str(quran_core_src))

    # Create a module alias so "from frontierqu.xxx import yyy" works
    # by redirecting to the actual src modules
    import sys
    import types

    # Create the frontierqu module that will redirect to src
    frontierqu = types.ModuleType('frontierqu')
    frontierqu.__path__ = [str(quran_core_src)]
    frontierqu.__file__ = str(quran_core_src / '__init__.py')
    sys.modules['frontierqu'] = frontierqu

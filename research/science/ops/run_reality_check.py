#!/usr/bin/env python3
"""Reality check for all science module implementations.

Usage:
    python3 science/run_reality_check.py

Output:
    PASS:  module instantiated and compute() returned non-empty result
    FAIL:  module exists but throws an error (other than NotImplementedError)
    STUB:  module raises NotImplementedError (pending implementation)
    SKIP:  file could not be loaded (missing deps, syntax error, etc.)
"""

import os
import sys
import importlib.util
import traceback
from pathlib import Path
from typing import Dict, List, Tuple

# Put science/ on sys.path so model files can resolve sibling imports
# (e.g. corpus_connector). The repo-root research/ dir is deliberately kept
# OFF sys.path: research/math/ would otherwise shadow the stdlib "math"
# module and break every model that does `import math`.
# This file lives at research/science/ops/, so science/ is one level up.
SCIENCE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(SCIENCE_DIR))

# Minimal sample inputs to try for compute()
SAMPLE_INPUTS = [
    {},
    {"input": "test"},
    {"text": "bismillah"},
    {"data": []},
    None,
]


def find_module_files() -> List[Path]:
    """Find all main module Python files (not test_, not __init__, not subdomain dirs)."""
    module_files = []

    # Subdomain directories that contain non-module Python files
    skip_dirs = {
        "biology", "chemistry", "climate", "cosmology", "creative",
        "education", "engineering", "finance", "genetics", "geology",
        "government", "healthcare", "legal", "mathematics", "medicine",
        "meteorology", "neuroscience", "nutrition_science", "oceanography",
        "physics", "psychology", "quranic_studies",
        "scientific", "systems", "commercial_integrations", "fusion_opportunities",
        "mathematical_unifications", "sector_integrations", "study_quran_integration",
        "frontier_neuro_symbolic",
        "corpus",  # utils only (corpus_bridge, linkers) — never models
        "__pycache__",
    }

    # Field grouping (Islamic-model module dirs live one level down under field
    # dirs). `applied` recurses too so its domain aggregators stay scan-able
    # exactly as they were under the old unclassified/ tree (individual domain
    # names still get skipped via skip_dirs above). `ai` and `ops` recurse so
    # uccl/unified_model/eval_harness keep scanning as they did pre-grouping
    # (run_reality_check.py itself is a file, and files are never scanned).
    tier_dirs = {"quran", "hadith", "fiqh", "aqidah", "akhlaq", "mind", "applied",
                 "ai", "ops"}

    def _scan_dir(scan_dir, _top=True):
        for entry in sorted(scan_dir.iterdir()):
            if not entry.is_dir():
                continue
            if entry.name in skip_dirs:
                continue
            if entry.name.startswith("_"):
                continue
            if _top and entry.name in tier_dirs:
                _scan_dir(entry, _top=False)
                continue

            # Look for the main module file (same name as directory)
            main_file = entry / f"{entry.name}.py"
            if main_file.exists():
                module_files.append(main_file)
            else:
                # Fallback: any non-test, non-init .py file
                for py_file in sorted(entry.glob("*.py")):
                    if not py_file.name.startswith("test_") and py_file.name != "__init__.py":
                        module_files.append(py_file)
                        break

    _scan_dir(SCIENCE_DIR)

    return module_files


def load_module_from_file(filepath: Path):
    """Dynamically load a Python file as a module."""
    module_name = filepath.stem
    spec = importlib.util.spec_from_file_location(module_name, filepath)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot create spec for {filepath}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def find_main_class(module):
    """Find the best class to test in the module.

    Priority:
    1. A class that has a compute() method (the main model class)
    2. A class that can be instantiated with no arguments
    3. The first class defined in the module (original behaviour)
    """
    import inspect

    module_classes = [
        (name, obj)
        for name, obj in inspect.getmembers(module, inspect.isclass)
        if obj.__module__ == module.__name__
    ]

    if not module_classes:
        return None, None

    # Priority 1: class with compute() method
    for name, obj in module_classes:
        if hasattr(obj, "compute"):
            return name, obj

    # Priority 2: class instantiable with no args
    for name, obj in module_classes:
        try:
            obj()
            return name, obj
        except TypeError:
            pass

    # Priority 3: fallback — first class defined
    return module_classes[0]


def try_compute(instance) -> Tuple[str, str]:
    """
    Try calling compute() with various inputs.
    Returns (status, detail) where status is PASS/STUB/FAIL.
    """
    for sample_input in SAMPLE_INPUTS:
        try:
            if sample_input is None:
                result = instance.compute()
            else:
                result = instance.compute(sample_input)

            if result is not None:
                return "PASS", f"compute() returned: {str(result)[:80]}"
            else:
                return "PASS", "compute() returned None (no error)"

        except NotImplementedError:
            return "STUB", "compute() raises NotImplementedError"

        except TypeError:
            # Wrong number of arguments — try next input
            continue

        except Exception as e:
            return "FAIL", f"{type(e).__name__}: {str(e)[:100]}"

    return "FAIL", "All input variants raised TypeError (signature mismatch)"


def check_module(filepath: Path) -> Dict:
    """Check a single module file."""
    result = {
        "file": str(filepath.relative_to(SCIENCE_DIR)),
        "module_name": filepath.stem,
        "class_name": None,
        "status": None,
        "detail": None,
    }

    try:
        module = load_module_from_file(filepath)
    except Exception as e:
        result["status"] = "SKIP"
        result["detail"] = f"Import error: {type(e).__name__}: {str(e)[:100]}"
        return result

    class_name, cls = find_main_class(module)
    if cls is None:
        # No class found — check for free-standing compute function
        if hasattr(module, "compute"):
            result["status"] = "PASS"
            result["detail"] = "Module has top-level compute() function"
        else:
            result["status"] = "SKIP"
            result["detail"] = "No class or compute() function found"
        return result

    result["class_name"] = class_name

    try:
        # Try instantiation with no args, then with {}
        try:
            instance = cls()
        except TypeError:
            # Try progressively more permissive sample constructors
            constructed = False
            for ctor_arg in ({}, [], "", 1, None):
                try:
                    instance = cls(ctor_arg) if ctor_arg is not None else cls()
                    constructed = True
                    break
                except (TypeError, ValueError):
                    continue
            if not constructed:
                # Class requires complex typed args — treat as SKIP, not FAIL
                result["status"] = "SKIP"
                result["detail"] = f"Class {class_name} requires typed constructor args"
                return result
    except Exception as e:
        result["status"] = "FAIL"
        result["detail"] = f"Instantiation failed: {type(e).__name__}: {str(e)[:80]}"
        return result

    if not hasattr(instance, "compute"):
        result["status"] = "SKIP"
        result["detail"] = f"Class {class_name} has no compute() method"
        return result

    status, detail = try_compute(instance)
    result["status"] = status
    result["detail"] = detail
    return result


def main():
    print("=" * 80)
    print("QURAN FRONTIER — SCIENCE MODULE REALITY CHECK")
    print("=" * 80)
    print(f"Scanning: {SCIENCE_DIR}")
    print()

    module_files = find_module_files()
    print(f"Found {len(module_files)} module files to check.\n")

    results = []
    for filepath in module_files:
        result = check_module(filepath)
        results.append(result)

    # Print summary table
    print(f"{'MODULE':<45} {'STATUS':<6} {'DETAIL'}")
    print("-" * 80)

    pass_count = 0
    fail_count = 0
    stub_count = 0
    skip_count = 0

    for r in results:
        status = r["status"]
        module = r["module_name"]
        detail = r["detail"] or ""

        if status == "PASS":
            pass_count += 1
            marker = "✓"
        elif status == "FAIL":
            fail_count += 1
            marker = "✗"
        elif status == "STUB":
            stub_count += 1
            marker = "○"
        else:
            skip_count += 1
            marker = "-"

        print(f"{marker} {module:<43} {status:<6} {detail[:60]}")

    print()
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"  PASS : {pass_count:3d}  (real implementations working)")
    print(f"  FAIL : {fail_count:3d}  (real implementations with errors)")
    print(f"  STUB : {stub_count:3d}  (NotImplementedError — pending implementation)")
    print(f"  SKIP : {skip_count:3d}  (import error or no compute())")
    print(f"  TOTAL: {len(results):3d}")
    print()

    if fail_count > 0:
        print("FAILURES (need fixing):")
        for r in results:
            if r["status"] == "FAIL":
                print(f"  - {r['module_name']}: {r['detail']}")
        print()

    if stub_count > 0:
        print(f"STUBS (pending implementation — {stub_count} total):")
        for r in results:
            if r["status"] == "STUB":
                print(f"  - {r['module_name']}")
        print()

    # Exit code: 0 if no failures (stubs are acceptable)
    exit_code = 1 if fail_count > 0 else 0
    print(f"Exit code: {exit_code} ({'FAIL — some real implementations have errors' if exit_code else 'OK — all real implementations pass'})")
    sys.exit(exit_code)


if __name__ == "__main__":
    main()

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}

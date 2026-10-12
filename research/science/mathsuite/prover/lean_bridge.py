"""Real Lean 4 kernel bridge (v6 frontier upgrade).

Replaces the placeholder external_checker with an actual subprocess
interface to `lake env lean`. If Lean is absent, degrades honestly to
UNAVAILABLE — never fakes MACHINE_CHECKED.
"""
from __future__ import annotations
import shutil, subprocess, tempfile, os
from dataclasses import dataclass
from typing import List, Optional

_ELAN_BIN = os.path.expanduser("~/.elan/bin")
for _exe in ("lean", "lake", "elan"):
    _p = os.path.join(_ELAN_BIN, _exe)
    if os.path.isfile(_p) and os.environ.get("PATH", "").find(_ELAN_BIN) < 0:
        os.environ["PATH"] = _ELAN_BIN + os.pathsep + os.environ.get("PATH", "")

LEAN_AVAILABLE = shutil.which("lean") is not None or shutil.which("lake") is not None

@dataclass
class LeanResult:
    ok: bool
    stdout: str
    stderr: str
    unavailable: bool = False

def check_lean_snippet(code: str, timeout: int = 60) -> LeanResult:
    """Write snippet to temp file, run `lake env lean`, return verdict.
    Success = exit 0 AND no 'error' in stderr/stdout."""
    if not LEAN_AVAILABLE:
        return LeanResult(False, "", "lean/lake not installed", unavailable=True)
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "Check.lean")
        with open(f, "w") as fh:
            fh.write(code)
        try:
            p = subprocess.run(["lake", "env", "lean", f],
                               capture_output=True, text=True, timeout=timeout)
        except FileNotFoundError:
            try:
                p = subprocess.run(["lean", f], capture_output=True,
                                   text=True, timeout=timeout)
            except Exception as e:
                return LeanResult(False, "", str(e), unavailable=True)
        except subprocess.TimeoutExpired:
            return LeanResult(False, "", "lean timeout")
        out = (p.stdout or "") + (p.stderr or "")
        ok = (p.returncode == 0 and "error" not in out.lower())
        return LeanResult(ok, p.stdout or "", p.stderr or "")

def checker_for_problem(lean_code_by_problem: dict):
    """Build ConstitutionalProver-compatible checker: problem_id -> bool."""
    def fn(problem_id: str) -> bool:
        code = lean_code_by_problem.get(problem_id, "")
        if not code:
            return False
        return check_lean_snippet(code).ok
    return fn

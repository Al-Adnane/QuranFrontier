"""Axiom audit for the formal layer — the Lean-side analogue of the RH replay gate.

Rationale (2026-11-20).  A Lean file compiling proves nothing about what it *rests on*:
`sorry` compiles (and admits `sorryAx`), a declared `axiom` compiles silently, and
`native_decide` compiles while trusting the compiled evaluator rather than the kernel.
Only `#print axioms` answers the question.  This script asks it for every theorem and
lemma in `research/math/formal/*.lean`, then classifies the answer:

  KERNEL_SAFE      depends only on Lean's three standard axioms (or on none)
  TRUSTED_NATIVE   depends on `Lean.ofReduceBool` / `Lean.trustCompiler` (native_decide)
  SORRY            depends on `sorryAx` — the statement is *not* proved
  UNEXPECTED       anything else — a local axiom or an unaccounted dependency

The gate is a whitelist, not a blacklist: an unknown constant fails the audit.  That
mirrors the replay's rule of rejecting anything beyond
{propext, Classical.choice, Quot.sound}, with one deliberate widening — we do not use
Mathlib, so nothing else is expected.

Three stages, matching `rohanarun/alpoge-rh-replay` (2026-11-20):

  1. SOURCE_BUILD       `lake build` — the pinned toolchain elaborates every file
  2. AXIOM_AUDIT        this script's verdicts — `collectAxioms` whitelist per theorem
  3. FRESH_KERNEL       `leanchecker --fresh` per module — kernel replays the olean

Stages 1 and 3 need a build; stage 2 needs only `lean`.  Run all three with:

    lake build && python3 -m research.math.formal.axiom_audit --strict --fresh

Usage:
    python -m research.math.formal.axiom_audit            # human report
    python -m research.math.formal.axiom_audit --json     # machine record
    python -m research.math.formal.axiom_audit --strict   # exit 1 on any non-KERNEL_SAFE
    python -m research.math.formal.axiom_audit --fresh    # also run the fresh-kernel stage
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, asdict
from pathlib import Path

HERE = Path(__file__).resolve().parent

STD_AXIOMS = frozenset({"propext", "Classical.choice", "Quot.sound"})
NATIVE_AXIOMS = frozenset({"Lean.ofReduceBool", "Lean.trustCompiler"})
SORRY_AXIOMS = frozenset({"sorryAx"})

STATUS_ORDER = ("SORRY", "DOES_NOT_COMPILE", "UNEXPECTED", "TRUSTED_NATIVE", "KERNEL_SAFE")

_DECL = re.compile(r"^(?:theorem|lemma)\s+([A-Za-z_][A-Za-z0-9_'.]*)", re.M)
_DEPENDS = re.compile(r"^'([^']+)' depends on axioms:\s*\[(.*?)\]", re.M)
_NONE = re.compile(r"^'([^']+)' does not depend on any axioms", re.M)


@dataclass(frozen=True)
class Verdict:
    file: str
    name: str
    status: str
    axioms: list[str]

    @property
    def ok(self) -> bool:
        return self.status == "KERNEL_SAFE"


def declarations(text: str) -> list[str]:
    return _DECL.findall(text)


def _probe_text(text: str, names: list[str]) -> str:
    """Insert `#print axioms` lines inside the file's namespace, not after `end`."""
    prints = "\n".join(f"#print axioms {n}" for n in names)
    lines = text.splitlines()
    for i in range(len(lines) - 1, -1, -1):
        if re.match(r"^end\b", lines[i].strip()):
            return "\n".join(lines[:i] + ["", prints] + lines[i:]) + "\n"
    return text + "\n\n" + prints + "\n"


def classify(axioms: list[str]) -> str:
    found = set(axioms)
    if found & SORRY_AXIOMS:
        return "SORRY"
    if found <= STD_AXIOMS:
        return "KERNEL_SAFE"
    if found <= (STD_AXIOMS | NATIVE_AXIOMS):
        return "TRUSTED_NATIVE"
    return "UNEXPECTED"


def audit_file(path: Path) -> list[Verdict]:
    text = path.read_text(encoding="utf-8")
    names = declarations(text)
    if not names:
        return []

    probe = _probe_text(text, names)
    with tempfile.TemporaryDirectory() as tmp:
        probe_path = Path(tmp) / path.name
        probe_path.write_text(probe, encoding="utf-8")
        # cwd=HERE so elan resolves `lean-toolchain`, not the machine default.
        proc = subprocess.run(
            ["lean", str(probe_path)],
            capture_output=True, text=True, timeout=600, cwd=HERE,
        )

    out = proc.stdout + proc.stderr
    if proc.returncode != 0 and not (_DEPENDS.search(out) or _NONE.search(out)):
        # The file itself does not elaborate: every declaration in it is unproved.
        return [Verdict(path.name, n, "DOES_NOT_COMPILE", []) for n in names]

    seen: dict[str, list[str]] = {}
    # Lean reports names fully qualified (CQRFMathLab.foo); declarations are written bare.
    for name, body in _DEPENDS.findall(out):
        seen[name.rsplit(".", 1)[-1]] = [a.strip() for a in body.split(",") if a.strip()]
    for name in _NONE.findall(out):
        seen[name.rsplit(".", 1)[-1]] = []

    missing = [n for n in names if n not in seen]
    if missing:
        raise RuntimeError(f"{path.name}: no axiom report for {missing}\n{out[-2000:]}")

    return [Verdict(path.name, n, classify(seen[n]), seen[n]) for n in names]


def pinned_toolchain() -> Path | None:
    """The nearest `lean-toolchain` at or above this directory — one pin for the repo."""
    for parent in (HERE, *HERE.parents):
        candidate = parent / "lean-toolchain"
        if candidate.exists():
            return candidate
    return None


def toolchain() -> str:
    """The exact Lean build used, read from the repo rather than the machine default."""
    try:
        out = subprocess.run(["lean", "--version"], capture_output=True, text=True,
                             timeout=60, cwd=HERE).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return "unavailable"
    pinfile = pinned_toolchain()
    pin = pinfile.read_text().strip() if pinfile else "UNPINNED"
    return f"{out} | {pin}"


def audit_all() -> list[Verdict]:
    verdicts: list[Verdict] = []
    for path in sorted(HERE.glob("*.lean")):
        verdicts.extend(audit_file(path))
    return verdicts


def summarise(verdicts: list[Verdict]) -> dict[str, int]:
    counts = {s: 0 for s in STATUS_ORDER}
    for v in verdicts:
        counts[v.status] += 1
    return counts


def fresh_kernel() -> dict[str, str]:
    """Stage 3 of the replay gate: re-check each module with a fresh kernel.

    `leanchecker --fresh` replays the proof terms from the olean with the kernel alone,
    independent of the elaborator that produced them.  Only meaningful after a build.
    """
    repo = HERE.parents[2]
    oleans = repo / ".lake" / "build" / "lib" / "lean"
    results: dict[str, str] = {}
    for path in sorted(HERE.glob("*.lean")):
        if not (oleans / f"{path.stem}.olean").exists():
            results[path.stem] = "NOT_BUILT"
            continue
        proc = subprocess.run(
            ["lake", "env", "leanchecker", "--fresh", path.stem],
            capture_output=True, text=True, timeout=900, cwd=repo,
        )
        out = (proc.stdout + proc.stderr).strip()
        results[path.stem] = "ok" if proc.returncode == 0 and not out else out[:200]
    return results


def main(argv: list[str]) -> int:
    strict = "--strict" in argv
    verdicts = audit_all()
    counts = summarise(verdicts)

    fresh: dict[str, str] | None = None
    if "--fresh" in argv:
        fresh = fresh_kernel()

    if "--json" in argv:
        record = {"toolchain": toolchain(), "counts": counts,
                  "verdicts": [asdict(v) for v in verdicts]}
        if fresh is not None:
            record["fresh_kernel"] = fresh
        print(json.dumps(record, indent=2, ensure_ascii=False))
    else:
        width = max((len(v.name) for v in verdicts), default=0)
        for v in verdicts:
            mark = {"KERNEL_SAFE": "ok  ", "TRUSTED_NATIVE": "TRUST", "SORRY": "SORRY",
                    "DOES_NOT_COMPILE": "NOCOMP", "UNEXPECTED": "FAIL"}[v.status]
            ax = ", ".join(v.axioms) if v.axioms else "—"
            print(f"{mark} {v.file:22} {v.name:{width}}  {ax}")
        print()
        for status in STATUS_ORDER:
            if counts[status]:
                print(f"{status:15} {counts[status]}")
        print(f"{'total':15} {len(verdicts)}")
        if fresh is not None:
            print()
            for module, outcome in fresh.items():
                print(f"{'fresh: ' + module:28} {outcome}")

    failed = any(not v.ok for v in verdicts)
    if fresh is not None:
        failed = failed or any(o != "ok" for o in fresh.values())
    if strict and failed:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

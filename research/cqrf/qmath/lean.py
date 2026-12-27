"""Second, independent proof of every proved theorem, in Lean 4."""
from __future__ import annotations

import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, FrozenSet, List, Optional, Tuple

from .errors import ProverMissing, QMathError
from .formula import Signature, symbols, to_lean
from .kernel import Verdict, question
from .model import Sura

OUT = Path(__file__).resolve().parent / "lean" / "QuranKernel.lean"


@dataclass(frozen=True)
class Theorem:
    name: str
    statement: str                      # Lean source from the binders to the conclusion
    proof: str
    about: FrozenSet[str]               # the formulas it settles together
    holds: bool                         # True: they hold together in some world. False: they cannot
    before: str = ""                    # definitions used by the proof only

    def __post_init__(self) -> None:
        if self.holds and self.statement.startswith(" :\n    ∃ ("):
            _bundle(self)

    @property
    def text(self) -> str:
        return f"{self.before}theorem {self.name}{self.statement} := {self.proof}\n"


_PART = 100      # witnesses in one structure: Lean's cost of declaring one grows with the square


def _bundle(t: Theorem) -> None:
    """State a world as `∃ sorts, ∃ zz0 zz1 …, …`, the other witnesses being the fields of a few
    structures, and prove each formula by itself. With one `∃` per witness Lean copies every formula
    once per witness, which for a shared world of hundreds of symbols takes more than 10 GB. The
    formulas are the same."""
    head, body = t.statement.split(",\n      ", 1)
    fields = [(n, ty) for names, ty in re.findall(r"\((\w+(?: \w+)*) : ([^()]*)\)", head) for n in names.split()]
    sorts = [n for n, ty in fields if ty == "Type"]
    rest = [(n, ty) for n, ty in fields if ty != "Type"]
    parts = [rest[i:i + _PART] for i in range(0, len(rest), _PART)]
    where = {n: f"zz{k}" for k, part in enumerate(parts) for n, _ in part}
    formulas = body.split(" ∧\n      ")
    ns = "W_" + t.name[len("world_"):]

    def of_world(f: str) -> str:
        bound = set(re.findall(r"\((\w+) : ", f))              # a quantified variable hides a field
        return re.sub(r"(?<![\w.'])\w+(?![\w'])",
                      lambda m: f"{where[m[0]]}.{m[0]}" if m[0] in where and m[0] not in bound else m[0], f)

    # elaboration time budget only: the default is too small for statements of this length
    budget = "set_option maxHeartbeats 4000000 in\n"
    given, over = " ".join(sorts), f"({' '.join(sorts)} : Type)"
    structures = "".join(f"{budget}structure {ns}.Part{k} {over} : Type where\n  make_part ::\n"
                         + "".join(f"  {n} : {ty}\n" for n, ty in part) for k, part in enumerate(parts))
    lemmas = "".join(f"private theorem holds{i} : {f} := by decide +kernel\n" for i, f in enumerate(formulas))
    witnesses = [f"{ns}.{n}" for n in sorts] \
        + ["{ " + ", ".join(f"{n} := {ns}.{n}" for n, _ in part) + " }" for part in parts] \
        + [f"{ns}.holds{i}" for i in range(len(formulas))]
    statement = (f" :\n    ∃ {over}" + "".join(f" (zz{k} : {ns}.Part{k} {given})" for k in range(len(parts)))
                 + ",\n      " + " ∧\n      ".join(map(of_world, formulas)))
    for field, value in (
            ("name", t.name + "_w"),                        # a new name, so that an old file counts as stale
            ("statement", statement.replace(" :\n    ∃ (", " : ∃ (", 1)),
            ("proof", f"⟨{', '.join(witnesses)}⟩"),
            ("before", f"{t.before}{structures}namespace {ns}\n{lemmas}end {ns}\n"
                       f"{budget}set_option autoImplicit false in\n")):
        object.__setattr__(t, field, value)


def _name(s: Sura, t: Dict[str, Any], i: int) -> str:
    return f"S{s.number}_{t['id']}_{i}"


def _nested(f: Any) -> bool:
    """∀ … → ∀ …: `grind` may not see that the inner variable can be filled first."""
    while f[0] == "all" and f[2][0] == "->":
        f = f[2][2]
        if f[0] == "all":
            return True
    return False


def _tactic(goal: Any, hyps: Dict[str, Any], consts: List[str], sig: Signature) -> str:
    """`grind`, and for a universal goal a second attempt in which each hypothesis is also
    given at the constants and at the goal's own variables. Lean checks either way."""
    universal = goal is not None and goal[0] == "all"
    if not universal and not any(_nested(f) for f in hyps.values()):
        return "grind"
    own = [(f"g{i}", s) for i, (_, s) in enumerate(goal[1])] if universal else []
    terms = [(x, sig.consts[x]) for x in consts] + own
    steps = ["intro " + " ".join(x for x, _ in own)] if own else []
    for k in sorted(hyps):
        f, before = hyps[k], []
        while f[0] in ("all", "->"):
            for s in ([s for _, s in f[1]] if f[0] == "all" else [None]):
                for x, sort in terms:
                    if sort == s:
                        fun = f"fun {' '.join(before)} => " if before else ""
                        steps.append(f"have := {fun}h{k} {' '.join([*before, x])}")
                before.append(f"a{len(before)}")
            f = f[2]
    return f"first | grind | ({'; '.join(steps)}; grind)"


def proof(name: str, hyps: Dict[str, Any], goal: Any, sig: Signature) -> Theorem:
    """The premises give the goal; with no goal, they cannot all hold. A hypothesis is named after
    its claim, `h` + id, and the id must already be a Lean name."""
    trees = [*hyps.values(), *([] if goal is None else [goal])]
    used: FrozenSet[str] = frozenset().union(*(symbols(f, sig) for f in trees))
    cs = [x for x in sig.consts if x in used]
    lines = [" {" + " ".join(sig.sorts) + " : Type}"]
    lines += [f"    ({p} : {' → '.join([*sig.preds[p], 'Prop'])})" for p in sig.preds if p in used]
    lines += [f"    ({x} : {sig.consts[x]})" for x in cs]
    lines += [f"    (h{k} : {to_lean(hyps[k], sig)})" for k in sorted(hyps)]
    lines += [f"    : {'False' if goal is None else to_lean(goal, sig)}"]
    return Theorem(name, "\n".join(lines), "by " + _tactic(goal, hyps, cs, sig),
                   question([*hyps.values(), *([] if goal is None else [["~", goal]])]), False)


def kernel(suras: List[Tuple[Sura, list]], sig: Signature) -> List[Theorem]:
    """One theorem for each minimal core of each declared result."""
    out = []
    for s, res in suras:
        by_id = {c.id: c.formula for c in s.claims}
        for i, (t, c, r) in enumerate(res):
            if r.verdict not in (Verdict.PROVED, Verdict.REFUTED):
                continue
            goal: Any = t["formula"] if r.verdict is Verdict.PROVED else ["~", t["formula"]]
            out += [proof(f"{_name(s, t, i)}_{j}", {k: by_id[k] for k in core}, goal, sig)
                    for j, core in enumerate(r.cores)]
    return out


def source(suras: List[Tuple[Sura, list]], sig: Signature) -> Tuple[str, List[str]]:
    ts = kernel(suras, sig)
    head = ("/- Generated by `python -m research.cqrf.qmath`. Do not edit.\n"
            "   Each theorem takes as hypotheses exactly one minimal core found by Z3. -/\n\n")
    return head + "".join(t.text + "\n" for t in ts) + "".join(f"#print axioms {t.name}\n" for t in ts), \
        [t.name for t in ts]


def lean_binary() -> str:
    lean = shutil.which("lean") or str(Path.home() / ".elan" / "bin" / "lean")
    if not Path(lean).exists():
        raise ProverMissing("Lean 4 is required")
    return lean


def foreign_axioms(name: str, out: str) -> Optional[FrozenSet[str]]:
    """Axioms beyond Lean's three that `#print axioms name` reported; None if it reported nothing."""
    m = re.search(rf"'{re.escape(name)}' (does not depend on any axioms|depends on axioms: \[([^\]]*)\])", out)
    if not m:
        return None
    return frozenset(a.strip() for a in (m.group(2) or "").split(",") if a.strip()) - {
        "propext", "Classical.choice", "Quot.sound"}


def verify(path: Path, names: List[str]) -> None:
    """Raise unless Lean accepts every theorem with standard axioms only."""
    r = subprocess.run([lean_binary(), str(path)], capture_output=True, text=True, timeout=300)
    out = r.stdout + r.stderr
    if r.returncode != 0 or "error" in out or "sorry" in out:
        raise QMathError("Lean rejected the kernel:\n" + out[:2000])
    for n in names:
        extra = foreign_axioms(n, out)
        if extra is None:
            raise QMathError(f"Lean did not report on {n}")
        if extra:
            raise QMathError(f"{n} uses non-standard axioms: {set(extra)}")

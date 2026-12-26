"""Hold Lean to everything the model claims.

    python -m research.cqrf.ml.certify            # write the Lean files, build, check
    python -m research.cqrf.ml.certify --check    # write nothing; fail on any gap

While the model is built for every reading, each question it puts to Z3 is recorded with the answer
(`Prover.asked`). Each answer must follow from a Lean theorem: "these cannot all hold" from a proof
about some of those formulas, "these can all hold" from a world in which at least those hold. So
nothing is listed by hand, and a new sura is not certified until Lean has its proofs.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, FrozenSet, List, Mapping, Tuple

from research.cqrf.core import model as core
from research.cqrf.ml import fatiha_master as fm
from research.cqrf.qmath import lean, model, render, verse, worlds
from research.cqrf.qmath.errors import QMathError
from research.cqrf.qmath.kernel import Inconsistent, Prover, Result, question
from research.cqrf.qmath.lean import Theorem
from research.cqrf.qmath.text import READINGS

ROOT = Path(__file__).resolve().parents[3]
OUT = lean.OUT.parent
PARTS = 4                                   # world files, so that Lean can check them side by side
BAQARAH = ROOT / "research" / "cqrf" / "data" / "surah_002_1_286_cqrf.json"

Asked = Dict[FrozenSet[str], Tuple[List[Any], Any, Any]]


def ask() -> Tuple[Asked, List[Tuple[Any, list]], Dict[str, str]]:
    """Build the whole model once per reading; return each question to Z3, and a name per formula."""
    for f in (fm._built_protocol, fm._proved, fm._built, fm._rechecked):
        f.cache_clear()                     # a cached answer would not be asked, so not be seen
    Prover.asked, names = {}, {}
    try:
        sig = model.signature()
        p, suras = Prover(sig), []
        name = lambda f, n: names.setdefault(next(iter(question([f]))), re.sub(r"\W", "_", n))
        for n in model.available():
            s = model.load(n, sig)
            suras.append((s, model.results(s, p)))
            for c in s.claims:
                name(c.formula, f"{n}_{c.id}")
        render.symbols_only(suras, sig, p)
        for k, f in fm.premises().items():
            name(f, f"P_{k}")
        for r in READINGS:
            m = fm.build(r)
            bad = [k for k, ok in fm.verify(m).items() if not ok]
            if bad:
                raise QMathError(f"{r}: {bad}")
            fm.commentator_conflicts(r)
            for v in m["verses"]:
                for i, l in enumerate(v["math"]["lines"], 1):
                    name(l["tree"], f"{v['verseKey']}_{i}")
        return Prover.asked, suras, names
    finally:
        Prover.asked = None


def inventory(asked: Asked, suras: List[Tuple[Any, list]], names: Mapping[str, str]) -> Dict[str, List[Theorem]]:
    """The fewest theorems, by file, from which every recorded answer follows."""
    sig = model.signature()
    if any(a is None for _, _, a in asked.values()):
        raise QMathError("Z3 left a question undecided")
    kernel = lean.kernel(suras, sig)
    no = [k for k, (_, _, a) in asked.items() if a is False]
    no = [k for k in no if not any(x < k for x in no) and not any(t.about <= k for t in kernel)]
    yes = [k for k, (_, _, a) in asked.items() if a]
    yes = [k for k in yes if not any(k < x for x in yes)]
    proofs = []
    for k in no:
        fs, goal, _ = asked[k]
        hyps = {names.get(next(iter(question([f]))), f"x{i}"): f for i, f in enumerate(fs)}
        if len(hyps) != len(k) - (goal is not None):
            raise QMathError(f"two premises share a name: {sorted(hyps)}")
        t = lean.proof("proof", hyps, goal, sig)
        proofs.append(Theorem("proof_" + hashlib.sha256(t.statement.encode()).hexdigest()[:12],
                              t.statement, t.proof, t.about, False))
    found = sorted((worlds.world([json.loads(f) for f in sorted(k)], sig) for k in yes), key=lambda t: t.name)
    return {"QuranKernel": kernel, "QuranProofs": sorted(proofs, key=lambda t: t.name),
            **{f"QuranWorlds{i + 1}": found[i::PARTS] for i in range(PARTS)}}


def baqarah(block: int = 22) -> str:
    """P8, with ℓ and α computed by Lean from the letters of the 286 verses. The verses are proved in
    blocks, so that Lean frees its memory between them."""
    recs = json.loads(BAQARAH.read_text("utf-8"))["records"]
    if [r["verseKey"] for r in recs] != [f"2:{i}" for i in range(1, 287)]:
        raise QMathError("al-Baqarah is not 2:1 to 2:286 in order")
    rows = [sum((core._INDEX[c] + 1) << 5 * i for i, c in enumerate(core.nu(r["level1_textualFoundation"]["textUthmani"])))
            for r in recs]
    says = [r["level4_auxiliaryMetrics"]["letterFunctionals"] for r in recs]
    says = [f"({v['ell']}, {v['alpha']})" for v in says]
    parts = range(0, len(rows), block)
    n = range(len(parts))
    each = "\n".join(
        f"def p{k} : List Nat := [\n  " + ",\n  ".join(map(str, rows[a:a + block])) + "]\n"
        f"def v{k} : List (Nat × Nat) := [{', '.join(says[a:a + block])}]\n"
        f"theorem letters{k} : p{k}.all whole = true := by decide +kernel\n"
        f"theorem values{k} : p{k}.map value = v{k} := by decide +kernel\n" for k, a in enumerate(parts))
    return f"""/- Generated by `python -m research.cqrf.ml.certify`. Do not edit.
   P8: the letters of each verse of al-Baqarah. A verse is one number in base 32, first letter
   lowest; digit d is letter d of Σ₂₈, counted from 1. -/
namespace Baqarah

def abjad : List Nat := {list(core.A)}

/-- The 28 weights in one number, ten bits each, so that a weight is read in one step. -/
def weights : Nat := {sum(a << 10 * i for i, a in enumerate(core.A))}

def weight (d : Nat) : Nat := weights / 2 ^ (10 * (d - 1)) % 1024

theorem P8_weights : (List.range 28).map (fun i => weight (i + 1)) = abjad := by decide +kernel

/-- The digits of a number, each read directly at its own place. -/
def letters (n : Nat) : List Nat := (List.range (n.log2 / 5 + 1)).map fun i => n / 2 ^ (5 * i) % 32

/-- (ℓ, α) of a verse. -/
def value (n : Nat) : Nat × Nat := ((letters n).length, ((letters n).map weight).sum)

/-- No digit is left unread, and every digit is one of the 28 letters. -/
def whole (n : Nat) : Bool :=
  decide (n < 32 ^ (letters n).length) && (letters n).all fun d => decide (1 ≤ d) && decide (d ≤ 28)

/-- The places from `j` on, in a list, that hold `x`, each paired with `i`. -/
def later {{α : Type}} [BEq α] (x : α) (i : Nat) : (j : Nat) → List α → List (Nat × Nat)
  | _, [] => []
  | j, y :: ys => cond (x == y) ((i, j) :: later x i (j + 1) ys) (later x i (j + 1) ys)

/-- Pairs (i, j), i < j, of places holding equal things; the first place is numbered `i`. -/
def same {{α : Type}} [BEq α] : (i : Nat) → List α → List (Nat × Nat)
  | _, [] => []
  | i, x :: xs => later x i (i + 1) xs ++ same (i + 1) xs

{each}
def packed : List Nat := {' ++ '.join(f'p{k}' for k in n)}

/-- (ℓ, α) of each verse, as the model states them. -/
def values : List (Nat × Nat) := {' ++ '.join(f'v{k}' for k in n)}

theorem P8_count : packed.length = 286 := by decide +kernel

theorem P8_letters : packed.all whole = true := by
  simp only [packed, List.all_append, Bool.and_self, {', '.join(f'letters{k}' for k in n)}]

/-- Lean's own count of the letters and of their Abjad sum gives the model's numbers. -/
theorem P8_values : packed.map value = values := by
  simp only [packed, values, List.map_append, {', '.join(f'values{k}' for k in n)}]

/-- Equal (ℓ, α) happens for two pairs only. -/
theorem P8_pairs : same 1 (packed.map value) = [(47, 122), (134, 141)] := by
  rw [P8_values]; decide +kernel

/-- Both are the same letters in the same order, since a verse is its number. -/
theorem P8_verbatim : same 1 packed = [(47, 122), (134, 141)] := by decide +kernel

end Baqarah
"""


def files(inv: Mapping[str, List[Theorem]]) -> Dict[str, str]:
    head = "/- Generated by `python -m research.cqrf.ml.certify`. Do not edit.\n   {} -/\n\n"
    about = {"QuranProofs": "What follows, or cannot hold together, beyond the results in QuranKernel.",
             "QuranWorlds": "Small worlds: what the sources can hold together, and what does not follow from them."}
    out = {f: head.format(about[f.rstrip("1234")]) + ("set_option maxRecDepth 100000\n\n" if "Worlds" in f else "")
           + "\n".join(t.text for t in ts) for f, ts in inv.items() if f != "QuranKernel"}
    return {**out, "QuranBaqarah": baqarah()}


def gaps(asked: Asked, inv: Mapping[str, List[Theorem]], text: Mapping[str, str], axioms: str) -> List[str]:
    """What the model relies on that Lean has not proved. `axioms` is what `#print axioms` answered."""
    out, good = [], []
    for f, ts in inv.items():
        for t in ts:
            extra = lean.foreign_axioms(t.name, axioms)
            if f"theorem {t.name}{t.statement} := " not in text.get(f, ""):
                out.append(f"{f}: {t.name} is missing or says something else")
            elif extra is None:
                out.append(f"{f}: Lean did not accept {t.name}")
            elif extra:
                out.append(f"{f}: {t.name} rests on {sorted(extra)}")
            else:
                good.append(t)
    no, yes = [t.about for t in good if not t.holds], [t.about for t in good if t.holds]
    for k, (_, _, a) in asked.items():
        if not (any(x <= k for x in no) if a is False else a and any(k <= x for x in yes)):
            out.append(f"no Lean theorem behind {'¬' if a is False else ''}Sat{sorted(k)}")
    return out


def stale(want: Mapping[str, str], text: Mapping[str, str]) -> List[str]:
    """Files that no longer match the model. Z3 may pick another world for the same statement, and any
    world Lean accepts will do, so for the worlds only the theorems are compared."""
    same = lambda f: (declared(want[f]) == declared(text.get(f, "")) if "Worlds" in f else want[f] == text.get(f))
    return [f for f in want if not same(f)]


def lake(*args: str, cwd: Path = ROOT) -> subprocess.CompletedProcess:
    exe = shutil.which("lake") or str(Path(lean.lean_binary()).with_name("lake"))
    return subprocess.run([exe, *args], cwd=cwd, capture_output=True, text=True, timeout=1800,
                          env={**os.environ, "LEAN_NUM_THREADS": "2"})      # each Lean needs ~1 GB


def declared(text: str) -> List[str]:
    """Full names of the theorems in a Lean file with at most one open namespace at a time."""
    space, out = "", []
    for line in text.splitlines():
        if m := re.match(r"(namespace|end|theorem|lemma)\s+([^\s:({\[]+)", line):
            if m[1] in ("theorem", "lemma"):
                out.append(space + m[2])
            elif m[1] == "namespace":
                space = m[2] + "."
            elif space == m[2] + ".":
                space = ""
    return out


def axioms(text: Mapping[str, str], cwd: Path = ROOT) -> str:
    """Build, then let Lean say what every theorem of every module rests on."""
    r = lake("build", cwd=cwd)
    if r.returncode or "sorry" in r.stdout + r.stderr:
        return ""
    with tempfile.TemporaryDirectory() as d:
        q = Path(d) / "Audit.lean"
        q.write_text("".join(f"import {f}\n" for f in text)
                     + "".join(f"#print axioms {n}\n" for t in text.values() for n in declared(t)), encoding="utf-8")
        r = lake("env", "lean", str(q), cwd=cwd)
    return r.stdout + r.stderr


def prove(formula: Any, sources: List[str], reading: str) -> Result:
    """`verse.prove`, given out only after Lean has proved every answer it rests on."""
    for n in model.available():
        verse._sura(n)                      # certified already; only what this question adds is recorded
    Prover.asked, refused, r = {}, None, None
    try:
        try:
            r = verse.prove(formula, sources, reading)
        except Inconsistent as e:
            refused = e
        asked = Prover.asked
    finally:
        Prover.asked = None
    inv = inventory(asked, [], {})
    text = {f: "".join(t.text for t in ts) for f, ts in inv.items()}
    with tempfile.TemporaryDirectory() as d:
        q = Path(d) / "Answer.lean"
        q.write_text("set_option maxRecDepth 100000\n" + "".join(text.values())
                     + "".join(f"#print axioms {t.name}\n" for ts in inv.values() for t in ts), encoding="utf-8")
        said = lake("env", "lean", str(q))
    missing = gaps(asked, inv, text, "" if said.returncode else said.stdout)
    if missing:
        raise QMathError("Lean does not confirm this answer: " + missing[0])
    if refused:
        raise refused
    return r


def main(argv: List[str]) -> int:
    asked, suras, names = ask()
    inv = inventory(asked, suras, names)
    want = {**files(inv), "QuranKernel": lean.source(suras, model.signature())[0]}
    if "--check" not in argv:
        for f, t in want.items():
            if not (OUT / f"{f}.lean").exists() or stale({f: t}, {f: (OUT / f"{f}.lean").read_text("utf-8")}):
                (OUT / f"{f}.lean").write_text(t, encoding="utf-8")
    text = {f: (OUT / f"{f}.lean").read_text("utf-8") for f in want if (OUT / f"{f}.lean").exists()}
    said = axioms(text)
    out = [f"{f}.lean differs from what the model gives" for f in stale(want, text)]
    out += gaps(asked, inv, text, said)
    out += [f"{n} is not proved" for n in declared(want["QuranBaqarah"]) if lean.foreign_axioms(n, said) != frozenset()]
    for x in out[:20]:
        print("GAP:", x)
    print(f"{len(asked)} answers relied on; theorems: "
          + ", ".join(f"{f} {len(declared(t))}" for f, t in sorted(text.items())) + f"; gaps: {len(out)}")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

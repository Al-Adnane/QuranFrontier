"""Generate the Lean abjadTable from cqrf/core/abjad.py (single source of truth).

Sigma-28 index order is Arabic-alphabetical (ARABIC_ALPHABET_28), NOT abjad order.
Run: python3 research/science/mathsuite/lean/gen_tables.py  (exits nonzero on drift)
"""
import pathlib
import sys

sys.path.insert(0, ".")
from research.cqrf.core.normalizer import ARABIC_ALPHABET_28
from research.cqrf.core.abjad import ABJAD_MASHRIQI

LEAN_FILES = [
    "research/science/mathsuite/lean/Sigma28Letter.lean",
    "research/science/mathsuite/lean/TopBoundary.lean",
    "research/science/mathsuite/lean/GapLaw.lean",
]


def table_lines() -> list:
    vals = [ABJAD_MASHRIQI[c] for c in ARABIC_ALPHABET_28]
    assert len(vals) == 28 and set(vals) == set(ABJAD_MASHRIQI.values())
    lines = []
    for i in range(0, 28, 7):
        chunk = " | ".join(f"{i + j} => {vals[i + j]}" for j in range(7))
        lines.append("  | " + chunk)
    lines.append("  | _ => 0")
    return lines


def main() -> None:
    body = "\n".join(table_lines())
    for f in LEAN_FILES:
        p = pathlib.Path(f)
        text = p.read_text()
        start = text.index("def abjadTable : Nat → Nat\n")
        end = text.index("| _ => 0", start) + len("| _ => 0")
        new = "def abjadTable : Nat → Nat\n" + body
        p.write_text(text[:start] + new + text[end:])
        print(f"regenerated table in {f}")


if __name__ == "__main__":
    main()

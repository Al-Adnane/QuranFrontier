"""PROTOTYPE — one verse, every layer that can be computed, both dagger-alif conventions.

The point is not to ship a number. It is to make the central ambiguity **visible**: the
dagger alif (U+0670) is a real letter in `ٱلْكِتَـٰبُ` and a writing convention in `ذَٰلِكَ`,
and the project's pinned policy strips both. That choice changes ℓ by 2 and α by 2 on 2:2,
and every downstream count inherits it.

So this prototype computes the verse under BOTH conventions, side by side, and every layer
that follows from each. Nothing is picked for the reader.

    python3 -m cqrf.tools.prototype_verse 2 2
"""
from __future__ import annotations

import json
import sys
from typing import Any, Dict

import numpy as np

from research.cqrf.core.model import SIGMA28, letter_functionals, ngram_counts_padded, pi

DAGGER = "\u0670"


# --------------------------------------------------------------------------
# the two conventions
# --------------------------------------------------------------------------
def nu_strip(text: str) -> str:
    """Pinned convention: the dagger alif is STRIPPED (combining mark)."""
    from research.cqrf.core.model import nu
    return nu(text)


def nu_convert(text: str) -> str:
    """Alternative: the dagger alif is a REAL alif, converted before normalising."""
    from research.cqrf.core.model import nu
    return nu(text.replace(DAGGER, "\u0627"))


CONVENTIONS = {
    "strip (pinned)": nu_strip,
    "convert to alef": nu_convert,
}


# --------------------------------------------------------------------------
# layers that depend on ν
# --------------------------------------------------------------------------
def letter_layers(letters: str) -> Dict[str, Any]:
    v = pi(letters)
    lf = letter_functionals(v)
    return {
        "letters": letters,
        "length": len(letters),
        "parikh": {SIGMA28[i]: n for i, n in enumerate(v) if n},
        "letterFunctionals": lf,
        "support": sum(1 for n in v if n),
    }


def ngram_layer(letters: str, n: int = 2) -> Dict[str, Any]:
    if len(letters) < n:
        return {"defined": False}
    c = ngram_counts_padded(letters, n)
    return {"defined": True, "n": n, "distinct": len(c), "total": sum(c.values())}


def word_layer(letters: str) -> Dict[str, Any]:
    """Word-combinatorics quantities are ALPHABET-agnostic: they read the string as is."""
    from research.cqrf.core import word_combinatorics as WC
    if len(letters) < 4:
        return {"defined": False}
    return {
        "defined": True,
        "distinctSquares": WC.distinct_squares(letters)["distinctSquares"],
        "runs": WC.runs(letters)["runs"],
        "maxExponent": WC.max_exponent(letters),
        "distinctPalindromes": WC.palindromic_complexity(letters)["distinctPalindromes"],
        "abelianSquares": WC.abelian_squares(letters)["abelianSquares"],
    }


def quantum_layer(letters: str) -> Dict[str, Any]:
    """ρ from the transition operator over Σ₂₈ — built on the letter string, so ν matters."""
    from research.cqrf.core.quantum_info import (
        density_matrix, purity, spectral_gap, transition_matrix, von_neumann_entropy,
    )
    if len(letters) < 4:
        return {"defined": False}
    rho = density_matrix(letters)
    return {
        "defined": True,
        "trace": round(float(np.trace(rho)), 9),
        "vonNeumannEntropy": round(von_neumann_entropy(rho), 6),
        "purity": round(purity(rho), 6),
        "spectralGap": round(spectral_gap(transition_matrix(letters)), 6),
    }


def information_layer(letters: str) -> Dict[str, Any]:
    import collections
    import math
    if len(letters) < 2:
        return {"defined": False}
    n = len(letters)
    c = collections.Counter(letters)
    H = -sum((k / n) * math.log2(k / n) for k in c.values())
    return {"defined": True, "letterEntropy": round(H, 4),
            "log2_28": round(math.log2(28), 4),
            "redundancy": round(1 - H / math.log2(28), 4)}


# --------------------------------------------------------------------------
def run_verse(text: str, surah: int, ayah: int) -> Dict[str, Any]:
    out: Dict[str, Any] = {
        "verse": f"{surah}:{ayah}",
        "textUthmani": text.strip(),
        "daggerAlifCount": text.count(DAGGER),
        "conventions": {},
    }
    for name, fn in CONVENTIONS.items():
        letters = fn(text)
        out["conventions"][name] = {
            "nu": letters,
            "letter": letter_layers(letters),
            "ngram": ngram_layer(letters),
            "words": word_layer(letters),
            "quantum": quantum_layer(letters),
            "information": information_layer(letters),
        }
    # the divergence, stated as a number
    a = out["conventions"]["strip (pinned)"]["letter"]
    b = out["conventions"]["convert to alef"]["letter"]
    out["divergence"] = {
        "deltaLength": b["length"] - a["length"],
        "deltaAlpha": b["letterFunctionals"]["alpha"] - a["letterFunctionals"]["alpha"],
        "sameString": a["letters"] == b["letters"],
    }
    return out


def main() -> None:
    surah = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    ayah = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    data = json.loads(open(
        f"research/cqrf/data/surah_{surah:03d}_1_{'286' if surah == 2 else '7'}_cqrf.json",
        encoding="utf-8").read())
    rec = next(r for r in data["records"] if r["verseKey"] == f"{surah}:{ayah}")
    text = rec["level1_textualFoundation"]["textUthmani"]

    doc = run_verse(text, surah, ayah)
    print(json.dumps(doc, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

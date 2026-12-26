"""Proof-hygiene ledger: apply the algorithm's disclosure protocol to a MATHEMATICAL claim.

This is the transferable instrument, demonstrated on our own result (THEOREM.md). It is
not a theorem prover and it is not a discovery engine. It records, per claim, **what kind
of evidence exists** — and it refuses to let a hand-proof be reported as a checked one.

    python3 -m cqrf.tools.proof_ledger     # -> cqrf/data/theorem_ledger.json

Grades, in descending strength:

    machine_complete   discharged by a checker on the full stated domain 
    machine_bounded    discharged by exhaustive computation on a stated finite domain
    hand_proof         a written proof; NOT machine-checked, and could be wrong
    cited              appealed to a classical theorem (the proof is in the literature)
    measured           an empirical count over a corpus or search domain
    assumption         taken as given; not verified at all

The point is the last two columns: how much of a result rests on things that were checked,
and how much on things that merely looked checked.
"""
from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

_ROOT = Path(__file__).resolve().parents[2]
_DATA = _ROOT / "cqrf" / "data"

GRADES = ("machine_complete", "machine_bounded", "hand_proof", "cited", "measured",
          "assumption")

# the claims of THEOREM.md, graded individually
THEOREM_CLAIMS: List[Dict[str, str]] = [
    {"id": "T1", "claim": "Φ_n(w) determines w ⟸ G_n(w) has a unique Eulerian path",
     "grade": "machine_complete",
     "evidence": "LEAN 4.34.1, every alphabet, every n >= 2: `P10`, right to left",
     "checker": "research/math/formal/CoreModel.lean :: P10", "upgraded_from": "hand_proof"},
    {"id": "T2", "claim": "Φ_n(w) determines w ⟹ G_n(w) has a unique Eulerian path",
     "grade": "machine_complete",
     "evidence": "LEAN 4.34.1, every alphabet, every n >= 2: `P10`, left to right",
     "checker": "research/math/formal/CoreModel.lean :: P10", "upgraded_from": "hand_proof"},
    {"id": "T3", "claim": "words sharing a deck and Eulerian paths correspond one to one",
     "grade": "machine_complete",
     "evidence": "LEAN 4.34.1: `P10_path` and `P10_word`. Also counted on 938/938 distinct decks "
                 "(words of length 2-9, alphabet {a,b})",
     "checker": "research/math/formal/CoreModel.lean :: P10_word", "domain": "every alphabet, every n >= 2", "upgraded_from": "machine_bounded"},
    {"id": "T4", "claim": "C1: no two n-grams begin with the same n-1 letters ⟹ Φ_n determines w",
     "grade": "machine_complete",
     "evidence": "LEAN 4.34.1: `P10_when_starts_differ`. Corrected 2026-12-25: the condition was 'all "
                 "n-grams distinct', on a hand proof; `P10_distinct_not_enough` refutes it (abaca, acaba).",
     "checker": "research/math/formal/CoreModel.lean :: P10_when_starts_differ", "upgraded_from": "hand_proof"},
    {"id": "T5", "claim": "C2: kernel size = Eulerian trail count = BEST-theorem value",
     "grade": "machine_bounded",
     "evidence": "BEST implemented (directed Matrix-Tree arborescence count + factorials) "
                 "and verified against exponential enumeration on 1836/1836 cases "
                 "(|w|<=7 over {a,b}, |w|<=5 over {a,b,c}, n in (2,3,4)). Two corrections "
                 "were required and were found by calibration, not by trusting the "
                 "citation: self-loops must come off the Laplacian diagonal, and parallel "
                 "edges must be divided out because a word cannot distinguish two copies "
                 "of the same n-gram.",
     "checker": "cqrf/tests/test_deck_kernel.py::test_polynomial_formula_matches_brute_force_exhaustively",
     "upgraded_from": "cited"},
    {"id": "T6", "claim": "P10 as originally shipped is FALSE",
     "grade": "machine_complete",
     "evidence": "LEAN 4.34.1, research/math/formal/DeckKernel.lean: `phi_three_not_injective` and "
                 "`same_deck` discharged by `decide` in the KERNEL — no sorry, no axioms, "
                 "no Mathlib. Three distinct words over {0,1} share one trigram deck and "
                 "are pairwise unequal. Independently corroborated in Python: 2,358 "
                 "collisions at n=3 over |w| <= 11, 2,106 of them non-reversal.",
     "checker": "research/math/formal/DeckKernel.lean :: phi_three_not_injective (by decide)",
     "upgraded_from": "machine_bounded"},
    {"id": "T8", "claim": "T1 image strip: ell <= alpha <= 1000*ell, and the lower strip "
                          "[ell, 2*ell] is FULLY realised",
     "grade": "machine_complete",
     "evidence": "LEAN 4.34.1, research/math/formal/Sigma28Image.lean: `strip_bounds` and "
                 "`lower_strip_realized` — no sorry, no Mathlib, no axioms. The Abjad table "
                 "in that file is GENERATED from cqrf/core/abjad.py, not hand-written.",
     "checker": "research/math/formal/Sigma28Image.lean :: strip_bounds, lower_strip_realized"},
    {"id": "T9", "claim": "the dense prefix law: for every ell >= 2, every alpha in "
                          "[ell, 1000*ell - 1890] is realised (first gap at 1000*ell - 1889)",
     "grade": "machine_complete",
     "evidence": "LEAN 4.34.1, research/math/formal/GapLaw.lean: `dense_prefix_all` — "
                 "excess reformulation, nextE interval lemma by decide, base ell=2 by "
                 "decide over letter pairs, induction via peel-one-letter step. "
                 "No sorry, no Mathlib, no axioms. Abjad table GENERATED from "
                 "cqrf/core/abjad.py. DP cross-check (ell in [2,60]) retained in "
                 "cqrf/tests/test_image_law.py.",
     "checker": "research/math/formal/GapLaw.lean :: dense_prefix_all",
     "domain": "all ell >= 2"},
    {"id": "T7", "claim": "reversal is sometimes in the kernel, not always",
     "grade": "machine_complete",
     "evidence": "LEAN 4.34.1: aaba/abaa share a bigram deck (`reversal_pair`); ab/ba do not "
                 "(`P10_reversal_not_always`). Corrected 2026-12-25: this entry claimed 'always', "
                 "on a hand proof that forgot that reversal exchanges the two sentinels.",
     "checker": "research/math/formal/CoreModel.lean :: P10_reversal_not_always",
     "upgraded_from": "hand_proof"},
]

# what is NOT checked, and cannot be here
NOT_CHECKED = [
    {"item": "BEST-theorem arithmetic on the GENERAL domain",
     "why": "the formula is computed and agrees with enumeration on a bounded domain; the "
            "general statement still rests on the cited theorem, not on our computation"},
]


def _find_lean() -> str:
    """Locate lean, including an elan install that is not on the current PATH."""
    import os
    found = shutil.which("lean")
    if found:
        return found
    cand = Path.home() / ".elan" / "bin" / "lean"
    return str(cand) if cand.exists() else ""


def main() -> None:
    have_lean = bool(_find_lean())
    have_z3 = bool(shutil.which("z3"))
    counts: Dict[str, int] = {}
    for c in THEOREM_CLAIMS:
        counts[c["grade"]] = counts.get(c["grade"], 0) + 1
    n = len(THEOREM_CLAIMS)
    checked = counts.get("machine_complete", 0) + counts.get("machine_bounded", 0)

    doc = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "subject": "cqrf/THEOREM.md — the corrected P10",
        "claims": THEOREM_CLAIMS,
        "counts": counts,
        "claimsTotal": n,
        "claimsMachineChecked": checked,
        "percentMachineChecked": round(100 * checked / n, 1),
        "notChecked": NOT_CHECKED,
        "toolchains": {"lean": have_lean, "z3": have_z3},
        "verdict": (
            "The theorem itself, its first corollary and the refutation of the first draft are "
            "machine_complete in Lean 4.34.1, for every alphabet and every n >= 2. That the BEST "
            "formula counts the Eulerian paths is cited, and checked against enumeration on a "
            "bounded domain only: reporting that part as formalised would be false."
        ),
    }
    dest = _DATA / "theorem_ledger.json"
    dest.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"claims: {n} | machine-checked: {checked} ({doc['percentMachineChecked']}%)")
    for g in GRADES:
        if counts.get(g):
            print(f"  {g:16} {counts[g]}")
    print(f"toolchains: lean={have_lean} z3={have_z3}")
    print(f"NOT checked: {len(NOT_CHECKED)} items, each with a reason")
    print(f"-> {dest.relative_to(_ROOT)}")


if __name__ == "__main__":
    main()

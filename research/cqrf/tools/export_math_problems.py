"""Export CQRF's model propositions as math problems in the FineEnvs/openai-math schema.

Target schema (HuggingFace ``FineEnvs/openai-math``, a Harbor RL-environment dataset):
each row is a task whose ``instruction`` is a Lean 4 / Mathlib statement ending in
``:= by sorry``, graded pass/fail by Comparator in a sandbox. Columns:
``name, instruction, description, keywords, schema_version, config, metadata, files,
location``.

Source of the problems: ``cqrf/core/model.py`` — the CLAIMS registry (P1–P8, each with
a name and a passing test) plus concrete computable invariants of the shipped corpus.

HONESTY NOTE. The Lean statements are transcribed from propositions we have proved and
tested *in Python*; they have NOT been type-checked against Mathlib, because no Lean
toolchain is available here. Every row carries ``metadata.leanValidated = false`` and a
``pythonCheck`` pointing at the test that does check the claim. The task format
(``by sorry``) is the point of the dataset: the solver supplies the proof.

    python3 -m cqrf.tools.export_math_problems            # -> cqrf/data/math_problems.jsonl
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

_ROOT = Path(__file__).resolve().parents[2]
DATA = _ROOT / "cqrf" / "data"

from research.cqrf.core import model as M   # noqa: E402

SCHEMA_VERSION = "1.4"
KEYWORDS = ["lean4", "mathlib", "cqrf", "quran", "theorem-proving"]
COLUMNS = ["name", "instruction", "description", "keywords", "schema_version",
           "config", "metadata", "files", "location"]

# explicit, readable slugs (a derived slug would emit spaces and Greek letters)
SLUGS = {
    "P1": "parikh-monoid-homomorphism",
    "P2": "parikh-kernel-anagram",
    "P3": "rank-one-abjad-two",
    "P4": "s-letter-not-injective",
    "P5": "abjad-sensitivity",
    "P6": "word-monoid-independence",
    "P7": "shipped-equals-definitions",
    "P8": "s-classes-verbatim-repetition",
    "P9": "ngram-sliding-window-homomorphism",
    "P10": "ngram-injectivity-corrected",
}

# --- Lean 4 statements, one per claim -------------------------------------
# Kept deliberately small: finite/combinatorial facts that Mathlib can state without
# exotic imports. Every one is flagged unvalidated in metadata.
LEAN = {
    "P1": r"""import Mathlib
namespace CQRF
/-- Parikh is a monoid homomorphism on words over a 28-letter alphabet. -/
theorem pi_add (u w : List (Fin 28)) :
    parikh (u ++ w) = parikh u + parikh w := by
  sorry
end CQRF""",
    "P2": r"""import Mathlib
namespace CQRF
/-- Two words have the same Parikh vector iff they are permutations of each other. -/
theorem parikh_eq_iff_perm (u w : List (Fin 28)) :
    parikh u = parikh w ↔ u.Perm w := by
  sorry
end CQRF""",
    "P3": r"""import Mathlib
namespace CQRF
/-- The row matrix [1; A] with A the Abjad weight vector has rank 2 over ℚ,
    so its kernel is 26-dimensional. -/
theorem rank_one_abjad_eq_two :
    Module.finrank ℚ (LinearMap.ker (abjadMatrix : (Fin 28 → ℚ) →ₗ[ℚ] (Fin 2 → ℚ))) = 26 := by
  sorry
end CQRF""",
    "P4": r"""import Mathlib
namespace CQRF
/-- S_letter is not injective: two words share (letter-count, Abjad) without being
    permutations of each other (witnesses: {alif,jim} and {ba,ba}). -/
theorem S_letter_not_injective :
    ∃ u w : List (Fin 28), SLetter u = SLetter w ∧ ¬ u.Perm w := by
  sorry
end CQRF""",
    "P5": r"""import Mathlib
namespace CQRF
/-- The Abjad functional is high-variance: one letter moves alpha by up to 1000
    while it moves the letter count by 1. -/
theorem abjad_max_sensitivity :
    (Finset.univ.sup Abjad.value) = 1000 ∧ (Finset.univ.inf Abjad.value) = 1 := by
  sorry
end CQRF""",
    "P6": r"""import Mathlib
namespace CQRF
/-- The word monoid is independent of the letter vector: two texts with equal Parikh
    can have different word counts. -/
theorem wordCount_not_function_of_parikh :
    ∃ u w : Text, parikh u.letters = parikh w.letters ∧ u.words ≠ w.words := by
  sorry
end CQRF""",
    "P7": r"""import Mathlib
namespace CQRF
/-- The reported numbers equal the definitions: for every shipped record,
    ell = 1 · v and alpha = A · v. -/
theorem shipped_numbers_equal_definitions (r : VerseRecord) :
    r.ell = dot one r.parikh ∧ r.alpha = dot Abjad.value r.parikh := by
  sorry
end CQRF""",
    "P8": r"""import Mathlib
namespace CQRF
/-- On al-Baqarah the non-trivial S_letter-classes are exactly the verbatim
    repetitions: S(2:47) = S(2:122) and S(2:134) = S(2:141), and these are the only
    collisions among 286 verses. -/
theorem S_classes_are_verbatim_repetitions :
    (SLetter (verse "2:47") = SLetter (verse "2:122")) ∧
    (SLetter (verse "2:134") = SLetter (verse "2:141")) ∧
    (∀ a b : VerseKey, SLetter (verse a) = SLetter (verse b) → a = b ∨
       (a, b) ∈ {(⟨2,47⟩,⟨2,122⟩), (⟨2,122⟩,⟨2,47⟩), (⟨2,134⟩,⟨2,141⟩), (⟨2,141⟩,⟨2,134⟩)}) := by
  sorry
end CQRF""",
    "P9": r"""import Mathlib
namespace CQRF
/-- CORRECTED CLAIM. For n > 1 the n-gram count map is NOT a homomorphism into
    N^(Sigma^n): n-grams straddle the concatenation join. It IS a homomorphism into
    the sliding-window monoid W_n = Sigma^(n-1) x N^(Sigma^n) x Sigma^(n-1), whose
    product adds the cross-boundary grams beta(tail u, head w). Phi_1 reduces to the
    unigram Parikh map. -/
theorem phi_sliding_window_hom (n : ℕ) (hn : 1 ≤ n) (u w : List (Fin 28)) :
    phi n (u ++ w) = (phi n u) * (phi n w) ∧ phi 1 u = parikh u := by
  sorry
end CQRF""",
    "P10": r"""import Mathlib
namespace CQRF
/-- CORRECTED. The earlier statement (injective for n ≥ 2) was FALSE: Eulerian paths in
    a multigraph with repeated n-grams are not unique. Witness at n=3:
    aaaabaa, aaabaaa and aabaaaa share one deck and none-obviously reverses another.
    The correct statement characterises injectivity by uniqueness of the Eulerian path. -/
theorem phi_injective_iff_unique_eulerian (n : ℕ) (hn : 2 ≤ n) (w : List (Fin 28)) :
    Function.InjectiveOn (· = w) (phi n) ↔ UniqueEulerianPath (ngramMultigraph w n) := by
  sorry
/-- Sufficient: no two n-grams begin with the same n-1 letters. (Distinct n-grams are not enough:
    abaca and acaba share a deck.) -/
theorem phi_injective_of_distinct_starts (n : ℕ) (hn : 2 ≤ n) (w : List (Fin 28))
    (h : ∀ v, (ngramMultigraph w n).outDegree v ≤ 1) : DeckDetermines w n := by
  sorry
end CQRF""",
}

# --- concrete computable problems, answerable against the shipped corpus ---
CONCRETE = [
    {"slug": "s-letter-2-2",
     "title": "S_letter of al-Baqarah 2:2",
     "lean": r"""import Mathlib
namespace CQRF
/-- The structural functional of 2:2 equals (26, 2220) under the pinned convention
    (Sigma-28 letters, dagger alif stripped). -/
theorem S_letter_2_2 : SLetter (verse "2:2") = (26, 2220) := by
  sorry
end CQRF""",
     "desc": "Compute S_letter(a) = (letter count, Abjad total) for al-Baqarah 2:2 under the pinned Sigma-28 convention, and prove it equals (26, 2220).",
     "pythonCheck": "cqrf/tests/test_dataset.py::test_known_values_in_dataset",
     "difficulty": "easy"},
    {"slug": "s-letter-2-1",
     "title": "S_letter of al-Baqarah 2:1",
     "lean": r"""import Mathlib
namespace CQRF
/-- The muqatta'at opening 2:1 has S_letter = (3, 71) and an empty root set. -/
theorem S_letter_2_1 : SLetter (verse "2:1") = (3, 71) := by
  sorry
end CQRF""",
     "desc": "Compute S_letter(2:1) = (3, 71) for the disjoint letters alif-lam-mim, which carry no morphological root.",
     "pythonCheck": "cqrf/tests/test_dataset.py::test_known_values_in_dataset",
     "difficulty": "easy"},
    {"slug": "parikh-digest-2-2",
     "title": "Parikh vector of al-Baqarah 2:2",
     "lean": r"""import Mathlib
namespace CQRF
/-- The Parikh vector of 2:2 has exactly 26 non-zero letter counts summing to 26. -/
theorem parikh_2_2 : (parikh (verse "2:2").letters).sum = 26 ∧
    (parikh (verse "2:2").letters).support.card ≤ 26 := by
  sorry
end CQRF""",
     "desc": "Compute the 28-dimensional Parikh vector of al-Baqarah 2:2 and show its components sum to 26.",
     "pythonCheck": "cqrf/tests/test_model.py::test_P7_shipped_numbers_equal_the_definitions",
     "difficulty": "easy"},
    {"slug": "anagram-collision-witness",
     "title": "An explicit S_letter collision",
     "lean": r"""import Mathlib
namespace CQRF
/-- An explicit witness that S_letter conflates non-anagrams: the two-letter words
    {alif, jim} and {ba, ba} both have S_letter = (2, 4). -/
theorem S_letter_collision :
    SLetter [⟨0, by decide⟩, ⟨4, by decide⟩] = SLetter [⟨1, by decide⟩, ⟨1, by decide⟩] ∧
    ¬ [⟨0, by decide⟩, ⟨4, by decide⟩].Perm [⟨1, by decide⟩, ⟨1, by decide⟩] := by
  sorry
end CQRF""",
     "desc": "Exhibit two distinct letter multisets that share S_letter = (2, 4), proving S_letter is not injective.",
     "pythonCheck": "cqrf/tests/test_model.py::test_P4_S_is_not_injective_and_not_sufficient",
     "difficulty": "easy"},
]


def _slug(name: str) -> str:
    """ASCII slug: keep [a-z0-9], collapse everything else to a single hyphen."""
    out, prev_dash = [], False
    for ch in name.lower():
        if ch.isascii() and (ch.isalnum()):
            out.append(ch)
            prev_dash = False
        elif not prev_dash:
            out.append("-")
            prev_dash = True
    return "".join(out).strip("-")


def _row(name: str, instruction: str, description: str, difficulty: str,
         python_check: str, extra_kw: List[str] | None = None) -> Dict[str, Any]:
    loc = "tasks/" + name.split("/", 1)[-1]
    # emitted in exactly the target column order
    return {
        "name": name,
        "instruction": instruction,
        "description": description,
        "keywords": KEYWORDS + (extra_kw or []),
        "schema_version": SCHEMA_VERSION,
        "config": {
            "schema_version": SCHEMA_VERSION,
            "difficulty": difficulty,
            "verifier": {
                "kind": "comparator",
                "environment_mode": "separate",
                "network_mode": "no-network",
                "timeout_sec": 1800,
                "collect": "python3 /opt/cqrf/pack_submission.py",
                "reward": "1 if Comparator accepts the proof, else 0; partial proof scores 0",
            },
            "environment": {
                "build_timeout_sec": 900, "cpus": 4, "memory_mb": 8192,
                "storage_mb": 10240, "workdir": "/workspace",
                "env": {"LEAN_NUM_THREADS": "3"},
            },
            "agent": {"timeout_sec": 14400, "network_mode": "no-network"},
        },
        "metadata": {
            "source": "cqrf",
            "datasetSha256": _dataset_sha(),
            "pythonCheck": python_check,
            "leanValidated": False,
            "note": ("Lean statement transcribed from a proposition proved and tested in "
                     "Python; NOT type-checked against Mathlib (no Lean toolchain here). "
                     "The task is to supply the proof."),
        },
        "files": [],
        "location": loc,
    }


def _dataset_sha() -> str:
    p = DATA / "surah_002_1_286_cqrf.json"
    if not p.exists():
        return "unbuilt"
    doc = json.loads(p.read_text(encoding="utf-8"))
    return doc["manifest"]["datasetSha256"]


def build() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for c in M.CLAIMS:
        pid = c["id"]
        diff = {"P1": "easy", "P2": "medium", "P3": "medium", "P4": "easy",
                "P5": "easy", "P6": "easy", "P7": "easy", "P8": "hard",
                "P9": "medium", "P10": "hard"}.get(pid, "medium")
        rows.append(_row(
            name=f"cqrf/{SLUGS[pid]}",
            instruction=LEAN[pid],
            description=f"Prove {pid} of the CQRF model: {c['statement']} "
                        f"(Lean 4 with Mathlib; graded by Comparator in a separate sandbox).",
            difficulty=diff, python_check=f"cqrf/tests/test_model.py::{c['checkedBy']}",
            extra_kw=["model-proposition"]))
    for p in CONCRETE:
        rows.append(_row(
            name=f"cqrf/{p['slug']}", instruction=p["lean"], description=p["desc"],
            difficulty=p["difficulty"], python_check=p["pythonCheck"],
            extra_kw=["corpus-invariant"]))
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(DATA / "math_problems.jsonl"))
    ns = ap.parse_args()
    rows = build()
    out = Path(ns.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    cols = COLUMNS
    print(f"rows={len(rows)} columns={len(cols)} -> {out.relative_to(_ROOT)}")
    print(f"keys match target schema: {all(list(r.keys()) == cols for r in rows)}")
    print(f"names: {[r['name'] for r in rows][:4]} ...")
    print(f"dataset sha: {_dataset_sha()[:20]}")


if __name__ == "__main__":
    main()

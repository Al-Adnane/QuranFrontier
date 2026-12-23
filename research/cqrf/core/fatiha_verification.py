"""
Verification chain: axiom → citation → tafsir claim → formal proposition.

Each step in the chain is a machine-readable record so that:
  1. A human verifier can trace *exactly* which tafsir passage grounds each axiom.
  2. A computational agent can flag axioms whose citations are CONFLICT or ABSTAIN.
  3. The chain is extensible: add more sources by extending CITATIONS in
     fatiha_citations.py and CORPUS in fatiha_tafsir_corpus.py.

This module does NOT assert religious authority — it documents the mapping from
formal axiom to scholarly evidence.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Optional

from .fatiha_citations import (
    CITATIONS, CitationRef, SupportType, VerificationStatus, all_citations, primary,
)
from .fatiha_tafsir_corpus import (
    CORPUS, LAYER_NAMES, VERSES, STATUS_R_PLUS, STATUS_R_MINUS, STATUS_ABSTAIN,
    get_cell, corpus_summary,
)


# ---------------------------------------------------------------------------
# Formal axiom stubs (mirror of fatiha_theory.py predicates)
# ---------------------------------------------------------------------------
AXIOM_FORMAL: dict[str, str] = {
    "A_RABB":         "∀x. Rabb(d, x) → Creator(d, x) ∧ Owner(d, x) ∧ Governor(d, x)",
    "A_MERCY":        "∀x. MercyU(d, x)  ∧  ∀x. Believer(x) → MercyP(d, x)",
    "A_DAY":          "∀x. x ≠ d → ¬Owns(x, D)",
    "A_WORSHIP":      "∀x. Worship(a, x) ↔ x = d",
    "A_HELP":         "∀x. SeekHelp(a, x) ↔ x = d",
    "A_PATH":         "∃!p. StraightPath(p) ∧ PathOf(d, p)",
    "A_KNOWS_W":      "∀x. MaghdubAlayhim(x) → Knows(x, Truth) ∧ ¬Follows(x, Truth)",
    "A_NOT_KNOWS_S":  "∀x. Daallin(x) → ¬Knows(x, Truth)",
}


@dataclass
class VerificationStep:
    """One link in the axiom → citation chain."""
    axiom_id:      str
    formal:        str
    verse:         str
    claim_ar:      str
    source_name:   str
    support_type:  SupportType
    status:        VerificationStatus
    notes:         str = ""


@dataclass
class VerificationResult:
    axiom_id: str
    verdict:  str                        # "VERIFIED" | "PARTIAL" | "CONFLICT" | "ABSTAIN"
    steps:    List[VerificationStep]
    gaps:     List[str] = field(default_factory=list)   # human-readable gap descriptions


def verify_axiom(axiom_id: str) -> VerificationResult:
    """
    Return a VerificationResult for one axiom by walking its citation chain.

    Verdict logic:
      • All citations VERIFIED → "VERIFIED"
      • At least one PARTIAL, none CONFLICT → "PARTIAL"
      • Any CONFLICT → "CONFLICT"
      • No citations → "ABSTAIN"
    """
    cits = CITATIONS.get(axiom_id, [])
    if not cits:
        return VerificationResult(
            axiom_id=axiom_id,
            verdict="ABSTAIN",
            steps=[],
            gaps=[f"No citations registered for {axiom_id}"],
        )

    formal = AXIOM_FORMAL.get(axiom_id, "(formal expression not registered)")
    steps: list[VerificationStep] = []
    gaps:  list[str] = []

    for c in cits:
        steps.append(VerificationStep(
            axiom_id    = c.axiom_id,
            formal      = formal,
            verse       = c.verse,
            claim_ar    = c.claim_ar,
            source_name = c.source_name,
            support_type= c.support_type,
            status      = c.status,
            notes       = c.notes,
        ))
        if c.status == VerificationStatus.CONFLICT:
            gaps.append(
                f"{c.source_slug}: disagreement with another position — "
                f"see alternatives list"
            )
        if c.support_type == SupportType.IMPLICIT:
            gaps.append(
                f"{c.source_name}: IMPLICIT support — one inference step needed; "
                f"mark as gap until a more direct source is found"
            )

    statuses = {s.status for s in steps}
    if VerificationStatus.CONFLICT in statuses:
        verdict = "CONFLICT"
    elif all(s == VerificationStatus.VERIFIED for s in statuses):
        verdict = "VERIFIED"
    else:
        verdict = "PARTIAL"

    return VerificationResult(
        axiom_id=axiom_id,
        verdict=verdict,
        steps=steps,
        gaps=gaps,
    )


def full_chain_report() -> dict[str, VerificationResult]:
    """Run verify_axiom for all 8 axioms and return a results map."""
    return {ax_id: verify_axiom(ax_id) for ax_id in AXIOM_FORMAL}


def disagreement_map() -> dict[str, list[str]]:
    """Return axiom_id → list of gap descriptions for any non-VERIFIED axioms."""
    return {
        ax_id: result.gaps
        for ax_id, result in full_chain_report().items()
        if result.verdict != "VERIFIED" or result.gaps
    }


def print_report() -> None:
    """Human-readable verification report to stdout."""
    report = full_chain_report()
    print("=" * 70)
    print("CQRF FĀTIḤA VERIFICATION CHAIN REPORT")
    print("=" * 70)
    for ax_id, result in report.items():
        icon = "✓" if result.verdict == "VERIFIED" else "△" if result.verdict == "PARTIAL" else "✗"
        print(f"\n{icon} {ax_id}  [{result.verdict}]")
        print(f"   Formal: {AXIOM_FORMAL.get(ax_id, '—')}")
        for step in result.steps:
            print(f"   Citation: {step.source_name}")
            print(f"     Arabic: «{step.claim_ar[:80]}…»" if len(step.claim_ar) > 80
                  else f"     Arabic: «{step.claim_ar}»")
            print(f"     Verse: {step.verse}  |  Support: {step.support_type.value}")
        if result.gaps:
            for g in result.gaps:
                print(f"   GAP: {g}")

    print("\n" + "=" * 70)
    print("CORPUS COVERAGE (7 verses × 20 layers = 140 cells)")
    summ = corpus_summary()
    print(f"  R+  (covered):  {summ['R+']} / 140")
    print(f"  R-  (absent):   {summ['R-']} / 140")
    print(f"  A   (abstain):  {summ['A']} / 140")
    print("=" * 70)


# ---------------------------------------------------------------------------
# Layer-to-axiom bridge (which layers ground which axioms)
# ---------------------------------------------------------------------------
LAYER_AXIOM_MAP: dict[str, list[str]] = {
    "tafsir":          ["A_RABB", "A_MERCY", "A_DAY", "A_WORSHIP", "A_HELP", "A_PATH",
                        "A_KNOWS_W", "A_NOT_KNOWS_S"],
    "asbab":           [],
    "naskh":           [],
    "wujuh":           ["A_MERCY", "A_DAY", "A_KNOWS_W"],
    "amthal":          [],
    "qisas":           [],
    "fawasil":         [],
    "irab":            ["A_WORSHIP", "A_HELP"],   # hasr via taqdim al-ma'mul
    "gharib_lexemes":  ["A_RABB", "A_DAY"],
    "qiraat":          ["A_DAY"],                 # maliki vs maliki — both ground A_DAY
    "tawjih":          ["A_DAY", "A_WORSHIP"],
    "tajwid":          [],
    "munasabat":       ["A_MERCY"],
    "ahkam":           ["A_WORSHIP"],
    "mutashabih":      [],
    "usuli":           ["A_RABB", "A_WORSHIP", "A_KNOWS_W", "A_NOT_KNOWS_S"],
    "waqf_pauses":     [],
    "waqf_marks":      [],
    "balagha":         ["A_WORSHIP", "A_HELP", "A_PATH"],
    "lexicon_roots":   [],
}


def axiom_layer_support(axiom_id: str) -> list[str]:
    """Which layers provide supporting evidence for a given axiom?"""
    return [layer for layer, axioms in LAYER_AXIOM_MAP.items() if axiom_id in axioms]


if __name__ == "__main__":
    print_report()

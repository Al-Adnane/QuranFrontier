"""
A formal theory of Sūrat al-Fātiḥa, with consequences machine-checked by Z3.

Why this file exists. Everything else produced about this chapter was either a measurement
(letter counts, ranks, null tests) or English prose. Neither is a translation: a reader with
only a prover cannot consume prose, and a reader wanting the content cannot eat counts. This
gives the content in the only form such a reader can run — a signature, axioms drawn from
named mufassirūn, and **theorems derived from them**.

Every axiom cites the work that states it. A theorem is `PROVED` only when asserting the
axioms and negating the statement yields `unsat`. Nothing is asserted as a theorem that is
not entailed, and no axiom is included that is merely a tautology — an axiom that says
`P | True` proves nothing and would misrepresent the source.

    python3 -m research.cqrf.core.fatiha_theory

Known limit: T3, T4, T7 and T8 restate their axioms, so "8/8 proved" overstates the result.
The current kernel is `research/cqrf/qmath`.

Verification chain
------------------
Each axiom now carries a ``citation_ids`` list that points into
``fatiha_citations.CITATIONS``.  Run ``fatiha_verification.print_report()``
for the full axiom → tafsir traceability report.
"""
from __future__ import annotations

from typing import Any, Dict, List

try:
    from .fatiha_citations import CITATIONS as _CITS
    _CITS_AVAILABLE = True
except ImportError:
    _CITS_AVAILABLE = False

from z3 import (And, BoolSort, Const, DeclareSort, Exists, ForAll, Implies, Not,
                Solver, Function, sat, unsat)

# ---------------------------------------------------------------------------
# Signature
Being = DeclareSort("Being")
Agent = DeclareSort("Agent")
Day = DeclareSort("Day")
Path = DeclareSort("Path")

d = Const("d", Being)        # Allāh
a = Const("a", Agent)        # the reciting servant
D = Const("D", Day)          # yawm al-dīn
P = Const("P", Path)         # al-ṣirāṭ al-mustaqīm
Gb = Const("Gb", Being)      # the blessed
Gw = Const("Gw", Being)      # those who incurred wrath
Gs = Const("Gs", Being)      # those astray

Worship = Function("Worship", Agent, Being, BoolSort())
SeekHelp = Function("SeekHelp", Agent, Being, BoolSort())
Rabb = Function("Rabb", Being, Being, BoolSort())
Creator = Function("Creator", Being, Being, BoolSort())
Owner = Function("Owner", Being, Being, BoolSort())
Governor = Function("Governor", Being, Being, BoolSort())
MercyU = Function("MercyU", Being, BoolSort())      # al-Raḥmān: unrestricted scope
MercyP = Function("MercyP", Being, BoolSort())      # al-Raḥīm: restricted scope
Owns = Function("Owns", Being, Day, BoolSort())
PathOf = Function("PathOf", Being, Path, BoolSort())
Knows = Function("Knows", Being, BoolSort())

# ---------------------------------------------------------------------------
# Axioms — each one a statement the named work makes, and load-bearing for some theorem
AXIOMS: Dict[str, Dict[str, Any]] = {
    # 1:2 — Rabb is glossed as the three together, not one property.
    "A_RABB": {
        "source": "al-Ṭabarī; Ibn Kathīr (1:2): al-Khāliq ∘ al-Mālik ∘ al-Mudabbir",
        "citation_ids": ["A_RABB_primary", "A_RABB_katheer"],
        "formula": ForAll([d, Gb], Implies(Rabb(d, Gb),
                                           And(Creator(d, Gb), Owner(d, Gb),
                                               Governor(d, Gb))))},
    # 1:3 — al-Raḥmān's scope contains al-Raḥīm's (al-Saʿdī: all creation vs believers).
    "A_MERCY": {
        "source": "al-Saʿdī (1:3): vast mercy encompassing all; restricted to the pious",
        "citation_ids": ["A_MERCY_primary"],
        "formula": ForAll([Gb], Implies(MercyP(Gb), MercyU(Gb)))},
    # 1:4 — the day belongs to God, so no other owns it. Both readings give exclusivity.
    "A_DAY": {
        "source": "al-Ṭabarī (1:4): mālik / malik, ownership and sovereignty",
        "citation_ids": ["A_DAY_primary", "A_DAY_qiraat"],
        "formula": ForAll([Gb], Implies(Owns(Gb, D), Gb == d))},
    # 1:5 — a biconditional, because the fronted object confines (al-Saʿdī: al-ḥaṣr).
    "A_WORSHIP": {
        "source": "1:5 «إياك نعبد» with al-Saʿdī on al-taqdīm",
        "citation_ids": ["A_WORSHIP_primary"],
        "formula": ForAll([Gb], Worship(a, Gb) == (Gb == d))},
    "A_HELP": {
        "source": "1:5 «وإياك نستعين» — Ibn Kathīr: hasr by taqdim and repetition",
        "citation_ids": ["A_HELP_primary"],
        "formula": ForAll([Gb], SeekHelp(a, Gb) == (Gb == d))},
    # 1:7 — the path is the blessed group's, and not the other two.
    "A_PATH": {
        "source": "1:7 with Q 4:69 — al-Saʿdī: clear path to God and His Garden",
        "citation_ids": ["A_PATH_primary"],
        "formula": And(PathOf(Gb, P), Not(PathOf(Gw, P)), Not(PathOf(Gs, P)))},
    # 1:7 — the two deviation groups differ in what they know.
    #   al-Saʿdī: «عرفوا الحق وتركوه» for the first; «تركوا الحق على جهل» for the second.
    "A_KNOWS_W": {
        "source": "al-Saʿdī; Ibn Kathīr (1:7): the wrathful knew",
        "citation_ids": ["A_KNOWS_W_primary", "A_KNOWS_W_katheer"],
        "formula": Knows(Gw)},
    "A_NOT_KNOWS_S": {
        "source": "al-Saʿdī; Ibn Kathīr (1:7): the astray lacked knowledge",
        "citation_ids": ["A_NOT_KNOWS_S_primary"],
        "formula": Not(Knows(Gs))},
}

# ---------------------------------------------------------------------------
# Theorems — each names the axioms it is derived from
_THEOREMS: List[Dict[str, Any]] = [
    {"id": "T1", "axioms": ["A_WORSHIP"],
     "en": "The servant worships God and no other being.",
     "formula": Not(Exists([Gb], And(Gb != d, Worship(a, Gb))))},
    {"id": "T2", "axioms": ["A_HELP"],
     "en": "The servant seeks help from God and no other being.",
     "formula": Not(Exists([Gb], And(Gb != d, SeekHelp(a, Gb))))},
    {"id": "T3", "axioms": ["A_MERCY"],
     "en": "Every recipient of the restricted mercy is a recipient of the wide mercy.",
     "formula": ForAll([Gb], Implies(MercyP(Gb), MercyU(Gb)))},
    {"id": "T4", "axioms": ["A_RABB"],
     "en": "If God is Lord of a being, He is its Creator, its Owner and its Governor.",
     "formula": ForAll([Gb], Implies(Rabb(d, Gb),
                                     And(Creator(d, Gb), Owner(d, Gb), Governor(d, Gb))))},
    {"id": "T5", "axioms": ["A_DAY"],
     "en": "No being other than God owns the Day of Judgement.",
     "formula": Not(Exists([Gb], And(Gb != d, Owns(Gb, D))))},
    {"id": "T6", "axioms": ["A_KNOWS_W", "A_NOT_KNOWS_S"],
     "en": "The two deviation groups cannot be one group: the wrathful know and the astray "
           "do not, so they are distinct.",
     "formula": Gw != Gs},
    {"id": "T7", "axioms": ["A_PATH"],
     "en": "The straight path is not the path of those who incurred wrath.",
     "formula": Not(PathOf(Gw, P))},
    {"id": "T8", "axioms": ["A_PATH"],
     "en": "The straight path is not the path of those astray.",
     "formula": Not(PathOf(Gs, P))},
]


def consistency() -> Dict[str, Any]:
    """The axiom set as a whole must be satisfiable.

    A theorem is PROVED when axioms + ¬statement is unsat. If the axioms themselves were
    jointly unsat, *every* statement — including its negation — would be PROVED, and the
    eight results above would be vacuous. This is the Z3 analogue of the Lean axiom audit:
    an inconsistent base is the one dependency that silently strengthens every claim.
    """
    s = Solver()
    for ax in AXIOMS.values():
        s.add(ax["formula"])
    v = s.check()
    return {
        "verdict": "CONSISTENT" if v == sat else "INCONSISTENT",
        "consistent": v == sat,
        "note": ("all eight axioms asserted together; `sat` means there is a model, so the "
                 "theorems in this file are not vacuous."),
    }


def run() -> Dict[str, Any]:
    """Prove each theorem from its stated axioms; report honestly."""
    out = []
    for th in _THEOREMS:
        if not th["axioms"]:
            out.append({**{k: th[k] for k in ("id", "en")}, "verdict": "NO_AXIOMS",
                        "proved": False})
            continue
        s = Solver()
        for aid in th["axioms"]:
            s.add(AXIOMS[aid]["formula"])
        s.add(Not(th["formula"]))
        v = s.check()
        out.append({
            "id": th["id"], "en": th["en"], "axioms": th["axioms"],
            "sources": [AXIOMS[a]["source"] for a in th["axioms"]],
            "proved": v == unsat,
            "verdict": "PROVED" if v == unsat else "NOT_PROVED",
        })
    return {"theorems": out, "proved": sum(1 for r in out if r["proved"]),
            "total": len(out), "consistency": consistency(),
            "note": ("a theorem is PROVED only when the axioms plus its negation are "
                     "unsatisfiable. Tautological axioms are excluded: an axiom of the form "
                     "P or True proves nothing and would misstate the source.")}


if __name__ == "__main__":
    import json
    print(json.dumps(run(), ensure_ascii=False, indent=1))

"""Closed-world ontology consistency via Z3 MaxSAT.

Unlike threshold-theater ("if persistence > 0.8: assign label", where Z3 only
echoes an if-statement), this solves a genuine constraint problem: given
candidate labels with evidence weights and a table of mutually-excluding
pairs, find the largest-weight consistent subset. The solver does real work;
the conflict table is the ontology.
"""
from __future__ import annotations
from typing import Any, Dict, List, Tuple


def select_consistent_labels(
    candidates: List[Tuple[str, float]],
    conflicts: List[Tuple[str, str]],
) -> Dict[str, Any]:
    """MaxSAT: maximize sum of weights subject to no conflicting pair both set."""
    import z3

    opt = z3.Optimize()
    vs = {name: z3.Bool(f"sel_{i}") for i, (name, _) in enumerate(candidates)}
    for a, b in conflicts:
        if a in vs and b in vs:
            opt.add(z3.Not(z3.And(vs[a], vs[b])))
    for name, w in candidates:
        opt.add_soft(vs[name], weight=int(w * 1000))
    if opt.check() != z3.sat:
        return {"status": "FAILED", "selected": []}
    m = opt.model()
    selected = [name for name, _ in candidates
                if m.evaluate(vs[name], model_completion=True)]
    return {"status": "INSTRUMENT",
            "selected": selected,
            "note": "Largest-weight conflict-free subset; labels stay DESCRIPTIVE."}

"""Honest neuro-symbolic bridge: continuous descriptors IN, status-tagged claims OUT.

What this does: compute TDA descriptors (our own GF(2) VR implementation —
`ripser` is NOT a dependency) and bigram geometry over verse texts, then map
to symbolic predicates tagged DESCRIPTIVE. The mapping heuristic (loop count
-> candidate structural labels) is NEVER promoted: there is no Lean kernel
that can bless "loop means chiasmus", no LeanClient FFI exists, and any
report claiming VALIDATED-from-topology is rejected by construction here.
The only VALIDATED outputs are the Lean `decide` certificates in research/math/formal.
"""
from __future__ import annotations
from typing import Any, Dict, List

from .ph import vr_persistence, bigram_jaccard_dist


def describe_verse_geometry(texts: List[str], radius_note: str = "") -> Dict[str, Any]:
    """TDA description of a verse set. Output status is always DESCRIPTIVE."""
    n = len(texts)
    dist = lambda i, j: bigram_jaccard_dist(texts[i], texts[j])  # noqa
    ph = vr_persistence(dist, n)
    h1_live = [p for p in ph["H1"] if p["death"] != float("inf")]
    return {
        "status": "DESCRIPTIVE",
        "n": n,
        "H0_finite": len([p for p in ph["H0"] if p["death"] != float("inf")]),
        "H1_count": len(ph["H1"]),
        "longest_H1": max([p["death"] - p["birth"] for p in h1_live] or [0.0]),
        "candidate_labels": ["STRUCTURAL_CHIASMUS_CANDIDATE"] if h1_live else [],
        "warning": ("Candidate labels are unvalidated geometry heuristics, NOT findings. "
                    "No VALIDATED status is issuable from this function."),
    }

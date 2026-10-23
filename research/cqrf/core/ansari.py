"""Ansari (ansari.chat) as a SOURCE in the model — what it may and may not be used for.

Ansari answers Islamic questions with citations. In this framework it has exactly two
legitimate roles, and one that must be refused:

  PERMITTED  scholarly consultation — asking about classical positions, the status of a
             register, whether a report is authentic. This is how four decisions in this
             project were actually settled (dalālah per-claim; tafwīḍ not as a default;
             the dagger alif as a real letter; the four-level hierarchy and its conditions).

  PERMITTED  the answers are recorded as *citations* in the record, with the question and
             the attribution to ansari.chat, so a claim can be traced to the consultation
             that produced it.

  REFUSED    generating tafsīr. Ansari is a retrieval source like al-Ṭabarī is; its output
             enters the record as a cited position, never as the framework's own
             interpretation, and never filling a verse field that should hold transmitted
             text.

The distinction matters because Ansari is itself a model. A framework whose entire
discipline is "retrieved, not generated" cannot launder generated prose through a retrieval
label. So every Ansari-derived entry carries `source: "ansari.chat"`, the question asked,
and `generatedBy: "model"` — it is a consultation, not a manuscript.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

SOURCE = "ansari.chat"
NOTE = ("Scholarly consultation, not a fatwa and not a manuscript. Recorded as a cited "
        "position; it does not enter Level 2 as transmitted text.")


def consultation(question: str, answer: str, *, decided: Optional[str] = None,
                 used_for: Optional[str] = None) -> Dict[str, Any]:
    """Record one Ansari consultation as a traceable entry."""
    return {
        "source": SOURCE,
        "generatedBy": "model",
        "question": question,
        "answer": answer,
        "decided": decided,
        "usedFor": used_for,
        "note": NOTE,
    }


# The consultations that actually settled decisions in this build. Kept as data so a
# claim in the model can be traced to the consultation behind it.
DECISIONS: List[Dict[str, Any]] = [
    {"decision": "dalālah is per-claim, never per-verse",
     "ruling": "a blanket per-verse qatʿī/dhannī label is methodological overreach; "
               "dalālah is a property of a specific dalīl for a specific ḥukm",
     "effect": "`dalalahClaims` is empty by design and requires school + source"},
    {"decision": "Ω must not default to tafwīḍ",
     "ruling": "taking tafwīḍ as default privileges an Ashʿarī/Salafī position; record the "
               "range of classical positions and take no side",
     "effect": "Ω is a catalogue with `normativeStance: none`"},
    {"decision": "the dagger alif is a real letter and is counted",
     "ruling": "in كِتَـٰب and ذَٰلِكَ the alif is genuine; the dagger is a rasm convention",
     "effect": "v1.2 reverses the v1.1 strip; 4,367 verses corrected"},
    {"decision": "the four-level hierarchy is sound, with conditions",
     "ruling": "show Level 4 AFTER classical tafsir; confine it to concordance and indexing; "
               "make no iʿjāz or numerology claim",
     "effect": "verse_framework presents tradition first; L4 is narrowed and last"},
]


def coverage(records) -> Dict[str, Any]:
    """Do any records carry an Ansari attribution, and are the decisions recorded?"""
    n = sum(1 for r in records if SOURCE in str(r))
    return {"recordsCitingAnsari": n, "decisionsRecorded": len(DECISIONS),
            "roles": ["scholarly consultation", "cited position", "REFUSED: generating tafsīr"]}

"""Autonomous end-to-end runner: one verse in, one graded record out, no manual step.

Chains the four subsystems that used to be called separately:

    1 FETCH     core.fetch_verse ......... all network/static sources for the verse
    2 ASSEMBLE  core.record_layers ....... the layers block + evidence over the 47 disciplines
    3 REASON    agent.pipeline.reason .... the 7 stages, the weighing, the refusals
    4 CHECK     core.guardrails .......... forbidden-key scan + the epistemic-safety assertion
    5 RECEIPT   sha256 over the canonical output (deterministic when online=False)

    python -m research.cqrf.agent.autonomy 2 60            # with the network fleet
    python -m research.cqrf.agent.autonomy 2 60 --offline  # deterministic, no network

Nothing here writes commentary: every stage returns retrieved text with a locator or is
reported as not retrieved. The runner's own job is orchestration and a receipt.
"""
from __future__ import annotations

import hashlib
import json
import sys
from typing import Any, Dict, List, Optional

from research.cqrf.core import guardrails as G
from research.cqrf.core import record_layers as RL
from research.cqrf.core.model import DISCIPLINES

RUNNER_SCHEMA = "A-1.0"


def _sha(obj: Any) -> str:
    return hashlib.sha256(
        json.dumps(obj, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


#: Disciplines that cannot apply at every verse by definition, not by absence of effort.
#: `ijaz` (wujūh al-iʿjāz) is NOT_REPRESENTABLE in the taxonomy; fawātih al-suwar concerns
#: the opening verse of a sūra only.
_ALWAYS_NA = {"ijaz"}
_NA_BY_POSITION = {"fawatih_suwar": lambda surah, ayah: ayah != 1}


def not_applicable(surah: int, ayah: int) -> List[str]:
    out = sorted(_ALWAYS_NA)
    out += sorted(d for d, f in _NA_BY_POSITION.items() if f(surah, ayah))
    return out


def coverage(ev: Dict[str, str], surah: Optional[int] = None,
             ayah: Optional[int] = None) -> Dict[str, Any]:
    """The 47-discipline coverage of one verse, measured from the evidence map.

    ``covered / missing`` cover all 47 ids. ``applicable`` removes the ids that cannot
    apply at this verse by definition (not by missing data); the grade-relevant fraction
    is ``coveredCount / applicableCount``.
    """
    ids = [d["id"] for d in DISCIPLINES]
    covered = sorted(d for d in ids if d in ev)
    missing = sorted(d for d in ids if d not in ev)
    na = not_applicable(surah, ayah) if (surah is not None and ayah is not None) else []
    out: Dict[str, Any] = {"total": len(ids), "coveredCount": len(covered), "covered": covered,
                           "missingCount": len(missing), "missing": missing}
    out["notApplicable"] = na
    out["applicableCount"] = len(ids) - len(na)
    return out


def run(surah: int, ayah: int, *, online: bool = True,
        question: Optional[str] = None) -> Dict[str, Any]:
    """Run the full agentic path for one verse and return a receipted record."""
    ev = RL.evidence(surah, ayah, fetch_ext=online)
    layers = RL.layers_block(surah, ayah, fetch_ext=online)

    from research.cqrf.agent import pipeline as PL
    reasoned = PL.reason(surah, ayah, question=question)

    violations = G.scan_for_violations(layers)

    cov = coverage(ev, surah, ayah)
    out: Dict[str, Any] = {
        "schemaVersion": RUNNER_SCHEMA,
        "verse": f"{surah}:{ayah}",
        "online": bool(online),
        "generated": False,
        "coverage": cov,
        "stages": sorted(reasoned.get("stages", {}).keys()),
        "refusals": reasoned.get("refusals", []),
        "weighing": reasoned.get("weighing", {}),
        "guardrailViolations": violations,
        "guardrailsOk": violations == [],
        "layersKeys": sorted(layers.keys()),
        "evidenceSources": dict(sorted(ev.items())),
    }
    out["receipt"] = {
        "digest": _sha({"verse": out["verse"], "coverage": cov,
                        "stages": out["stages"], "refusals": out["refusals"],
                        "evidenceSources": out["evidenceSources"],
                        "guardrailsOk": out["guardrailsOk"]}),
        "algorithm": "sha256",
    }
    return out


def main(argv: Optional[List[str]] = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    online = "--offline" not in args
    pos = [a for a in args if not a.startswith("--")]
    if len(pos) < 2:
        print("usage: python -m research.cqrf.agent.autonomy SURAH AYAH [--offline]")
        return 2
    surah, ayah = int(pos[0]), int(pos[1])
    r = run(surah, ayah, online=online)
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0 if r["guardrailsOk"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

"""Emit the formal verification artefacts.

Writes ``cqrf/data/formalization.json`` (the catalogue plus every SMT-LIB2 query) and
``cqrf/data/smt/<claim>.smt2`` so the queries can be re-discharged with any solver:

    z3 cqrf/data/smt/chsh_classical_bound.smt2      # expect: unsat  (proved)

    python3 -m cqrf.tools.formalize
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_DATA = _ROOT / "cqrf" / "data"

from research.cqrf.core import prover   # noqa: E402


def main() -> None:
    cat = prover.formalization_catalogue()
    cat["generatedAt"] = datetime.now(timezone.utc).isoformat()

    smt_dir = _DATA / "smt"
    smt_dir.mkdir(parents=True, exist_ok=True)
    for q in cat["smtQueries"]:
        (smt_dir / f"{q['id']}.smt2").write_text(q["smt2"], encoding="utf-8")

    dest = _DATA / "formalization.json"
    dest.write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"prover={cat['prover']} claims={len(cat['claims'])} "
          f"formalized={cat['percentFormalized']}% {cat['counts']}")
    for q in cat["smtQueries"]:
        print(f"  {q['id']:32} {q['expected']:6} -> {q['verdict']:6}")
    print(f"-> {dest.relative_to(_ROOT)} and {smt_dir.relative_to(_ROOT)}/*.smt2")


if __name__ == "__main__":
    main()

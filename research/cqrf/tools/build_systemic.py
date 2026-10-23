"""Build the systemic object A[i] for every verse and verify it.

    python3 -m cqrf.tools.build_systemic        # -> cqrf/data/systemic.json

Every verse becomes one expression over all levels, and every verse is checked against
the four invariants (1·v = ℓ, tr ρ = 1, κ = ∅, α = A·v). A verse that fails is REPORTED,
never shipped as if it passed.
"""
from __future__ import annotations

import glob
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]      # research/
_DATA = _ROOT / "cqrf" / "data"

from research.cqrf.core import systemic as S   # noqa: E402


def _load(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def main() -> None:
    records = []
    for f in sorted(glob.glob(str(_DATA / "surah_*_cqrf.json"))):
        records += _load(Path(f)).get("records", [])

    mined = _load(_DATA / "source_mining.json")
    edges = (mined.get("crossReferences") or {}).get("degrees") or {}
    dimrows = (_load(_DATA / "dimension_matrix.json") or {}).get("matrix") or {}

    terms = {r["verseKey"]: S.build_A(r) for r in records}
    check = S.annotate_corpus(terms, edges, dimrows)

    body = json.dumps(terms, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(body.encode("utf-8")).hexdigest()

    kappa_all_empty = all(t["kappa"] is None for t in terms.values())
    doc = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "object": ("A[i] = (nu, omega, v, r, (ell,alpha), Phi, rho, W, E, Q, sigma, Omega, "
                   "kappa, delta) — one expression per verse over all levels"),
        "verses": len(terms),
        "integrity": check,
        "kappaAlwaysEmpty": kappa_all_empty,
        "invariants": {
            "I1": "1.v = ell",
            "I2": "tr rho = 1",
            "I3": "kappa = empty (the reader is never modelled; L9/L10 unrepresentable)",
            "I4": "alpha = A.v",
        },
        "systemicSha256": digest,
        "terms": terms,
        "note": ("A verse whose A[i] violates an invariant is listed in integrity.violations "
                 "and must not be used. kappa is empty by construction on every verse: the "
                 "surface exists so its emptiness is stated, not silently omitted."),
    }
    dest = _DATA / "systemic.json"
    dest.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"verses: {len(terms)}")
    print(f"integrity: {'ALL PASS' if check['verified'] else str(len(check['violations'])) + ' FAILED'}")
    print(f"kappa empty on every verse: {kappa_all_empty}")
    print(f"systemic sha256: {digest[:24]}")
    print(f"-> {dest}")


if __name__ == "__main__":
    main()
